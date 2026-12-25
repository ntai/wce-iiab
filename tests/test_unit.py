"""Quick tests; no root or network needed: python3 -m unittest discover tests"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from load import load

box = load()


class Ports(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.saved = Path(folder.name) / "port"
        self.patch("CONF", Path(folder.name))
        self.patch("wired_ports", lambda: ["eth0", "eth1", "usb0"])
        self.patch("uplink_port", lambda: "eth0")
        self.patch("is_usb", lambda port: port.startswith("usb"))

    def patch(self, name, value):
        patcher = mock.patch.object(box, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def ask(self, *answers):
        with (mock.patch("sys.stdin.isatty", return_value=True),
              mock.patch("builtins.input", side_effect=answers),
              contextlib.redirect_stdout(io.StringIO()) as shown):
            box.ask_port()
        return self.saved.read_text().strip(), shown.getvalue()

    def test_candidates(self):
        self.assertEqual(box.candidate_ports(), ["usb0", "eth1"])
        box.save_port("eth0")
        self.assertEqual(box.candidate_ports(), ["eth0"])
        box.save_port("enx-replaced")
        self.assertEqual(box.candidate_ports(), ["usb0", "eth1"])

    def test_question(self):
        self.assertEqual(self.ask("x", "9", "0", "2")[0], "eth1")
        self.assertEqual(self.ask("")[0], "auto")
        self.assertEqual(self.ask("A")[0], "auto")

    def test_question_without_ports(self):
        self.patch("wired_ports", lambda: [])
        port, shown = self.ask("1", "a")
        self.assertEqual(port, "auto")
        self.assertIn("no wired port now", shown)

    def test_named_port(self):
        box.ask_port("eth1")
        self.assertEqual(self.saved.read_text(), "eth1\n")
        with self.assertRaises(box.Error):
            box.ask_port("nope")


class Size(unittest.TestCase):
    def ask(self, *answers, terminal=True, **env):
        with (mock.patch("sys.stdin.isatty", return_value=terminal),
              mock.patch("builtins.input", side_effect=answers),
              mock.patch.dict("os.environ", env),
              contextlib.redirect_stdout(io.StringIO())):
            return box.ask_size()

    def test_size(self):
        self.assertEqual(self.ask(""), "small")
        self.assertEqual(self.ask("4", "x", "2"), "medium")
        self.assertEqual(self.ask("3"), "large")
        self.assertEqual(self.ask(terminal=False), "small")
        self.assertEqual(self.ask(IIAB_SIZE="large"), "large")
        with self.assertRaises(box.Error):
            self.ask(IIAB_SIZE="huge")


class Copy(unittest.TestCase):
    def test_merge(self):
        with tempfile.TemporaryDirectory() as name:
            old, new = Path(name) / "content", Path(name) / "content.incoming"
            for file, text in {old / "a/1": "keep", old / "a/2": "old",
                               new / "a/2": "new", new / "b/c/3": "new"}.items():
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
            box.merge(new, old)
            self.assertFalse(new.exists())
            self.assertEqual({str(p.relative_to(old)): p.read_text()
                              for p in old.rglob("*") if p.is_file()},
                             {"a/1": "keep", "a/2": "new", "b/c/3": "new"})


class Vars(unittest.TestCase):
    def test_set_vars(self):
        text = "a: 1  # note\n#b: 5\nab: 2\nlast: 3"
        self.assertEqual(box.set_vars(text, {"a": False, "b": "x"}),
                         "a: False\n#b: 5\nab: 2\nlast: 3\nb: x\n")


if __name__ == "__main__":
    unittest.main()
