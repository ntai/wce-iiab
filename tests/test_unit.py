"""Quick tests; no root or network needed: python3 -m unittest discover tests"""
import contextlib
import io
import sqlite3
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
        self.folder = Path(folder.name)
        self.saved = self.folder / "port"
        self.patch("CONF", self.folder)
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
              contextlib.redirect_stdout(io.StringIO())):
            box.ask_port()
        return self.saved.read_text().strip()

    def test_classroom_ports(self):
        self.assertEqual(box.classroom_ports(), ["eth1", "usb0"])
        box.save_port("eth0")
        self.assertEqual(box.classroom_ports(), ["eth0"])
        box.save_port("enx-replaced")
        self.assertEqual(box.classroom_ports(), [])

    def test_only_port_has_internet(self):
        self.patch("wired_ports", lambda: ["eth0"])
        self.assertEqual(box.classroom_ports(), ["eth0"])

    def test_question(self):
        self.assertEqual(self.ask("x", "9", "0", "2"), "eth1")
        self.assertEqual(self.ask(""), "auto")
        self.assertEqual(self.ask("A"), "auto")

    def test_named_port(self):
        box.ask_port("eth1")
        self.assertEqual(self.saved.read_text(), "eth1\n")
        with self.assertRaises(box.Error):
            box.ask_port("nope")

    def claim(self, port):
        for name in "PORTS_CONF", "NM_CONF", "ENV":
            self.patch(name, self.folder / name)
        for name in "run", "succeeds":
            self.patch(name, lambda *command: True)
        box.ENV.write_text("STAGE=9\nIIAB_WAN_DEVICE=eth1\nIIAB_LAN_DEVICE=br0\n")
        box.save_port(port)
        box.claim_ports()
        return box.PORTS_CONF.read_text(), box.NM_CONF.read_text(), box.ENV.read_text()

    def test_claim_automatically(self):
        ports, manager, env = self.claim("auto")
        self.assertIn("[Match]\nType=ether\nKind=!*\nName=!eth0\n", ports)
        self.assertIn("=type:ethernet;except:interface-name:eth0;interface-name:br0;", manager)
        self.assertEqual(env, "STAGE=9\nIIAB_WAN_DEVICE=none\nIIAB_LAN_DEVICE=br0\n")

    def test_claim_one_port(self):
        ports, manager, env = self.claim("usb0")
        self.assertIn("[Match]\nName=usb0\n", ports)
        self.assertIn("=interface-name:usb0;interface-name:br0;", manager)
        self.assertIn("IIAB_WAN_DEVICE=eth1\n", env)


class Jobs(unittest.TestCase):
    """What "status" says about the downloads of the admin page."""

    def test_jobs(self):
        zim = "wget -c https://example.org/zim/{0}.zim -O /library/{0}.zim"
        jobs = [        # request, message, command, state
            (1, 'INST-ZIMS {"zim_id":"1"}', zim.format("one"), "FAILED"),
            (1, 'INST-ZIMS {"zim_id":"1"}', "move", "CANCELLED"),
            (2, 'INST-ZIMS {"zim_id":"2"}', zim.format("two"), "SUCCEEDED"),
            (2, 'INST-ZIMS {"zim_id":"2"}', "move", "STARTED"),
            (3, 'INST-OSM-VECT-SET {"osm_vect_id":"planet"}', "get", "FAILED"),
            (4, 'INST-ZIMS {"zim_id":"1"}', zim.format("one"), "SUCCEEDED"),
            (4, 'INST-ZIMS {"zim_id":"1"}', "move", "SUCCEEDED"),
            (5, "RUN-ANSIBLE-ROLES", "ansible", "SCHEDULED"),
            (6, "GET-KIWIX-CAT", "wget", "FAILED"),
        ]
        with tempfile.TemporaryDirectory() as name:
            db = sqlite3.connect(Path(name) / "cmdsrv.0.3.db")
            db.execute("CREATE TABLE commands (cmd_msg)")
            db.execute("CREATE TABLE jobs (cmd_rowid, job_command, job_status)")
            for request, message, command, state in jobs:
                db.execute("INSERT OR REPLACE INTO commands (rowid, cmd_msg) VALUES (?, ?)",
                           (request, message))
                db.execute("INSERT INTO jobs VALUES (?, ?, ?)", (request, command, state))
            db.commit()
            db.close()
            with (mock.patch.object(box, "JOBS", Path(name)),
                  mock.patch.object(box, "progress", return_value="  45%"),
                  contextlib.redirect_stdout(io.StringIO()) as shown):
                box.show_jobs()
        self.assertEqual(shown.getvalue(), """\
  from the admin page: 1 done, 1 in progress, 1 waiting, 1 failed
    in progress: two.zim  45%
    failed: planet  (choose it again on the admin page)
""")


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


class Network(unittest.TestCase):
    """What "status" says, for settings and services that are made up."""

    def shown(self, settings, applied, active, taken=False, internet=False):
        with tempfile.TemporaryDirectory() as name:
            settings_file, ini, env = (Path(name) / n for n in ("vars", "ini", "env"))
            settings_file.write_text(settings)
            env.write_text(f"IIAB_GATEWAY_ENABLED={internet}\n")
            ini.write_text("iiab_network_mode = Gateway\n"
                           f"iiab_network_mode_applied = {applied}\n")
            with (mock.patch.multiple(
                    box, VARS=settings_file, INI=ini, ENV=env, has_cable=lambda port: True,
                    has_address=lambda port: True, wired_ports=lambda: [],
                    addresses=lambda: ["192.168.1.5"],
                    succeeds=lambda *command: active,
                    output=lambda *command: box.BOX_IP,
                    dhcp_probe=lambda port: box.TAKEN if taken else box.FREE),
                  contextlib.redirect_stdout(io.StringIO()) as shown):
                failed = box.show_network()
        return failed, shown.getvalue()

    ROLE = "network_enabled: True  # note\ngui_desired_network_role: "

    def test_off(self):
        failed, text = self.shown("network_enabled: False\n", "Gateway", False)
        self.assertFalse(failed)
        self.assertIn("off (start it with: start-iiab)", text)

    def test_lan_controller(self):
        failed, text = self.shown(self.ROLE + "LanController", "LanController", True)
        self.assertFalse(failed)
        self.assertIn("ok    role: LAN Controller", text)
        self.assertNotIn("FAIL", text)

    def test_role_changed_on_the_page(self):
        failed, text = self.shown(self.ROLE + "Appliance", "LanController", True)
        self.assertTrue(failed)
        self.assertIn("The admin page says Appliance.", text)

    def test_other_dhcp_server(self):
        failed, text = self.shown(self.ROLE + "Gateway", "Gateway", False, taken=True)
        self.assertTrue(failed)
        self.assertIn("has its own DHCP server", text)
        self.assertIn("internet for students: off", text)

    def test_internet_for_students(self):
        settings = self.ROLE + "Gateway\niiab_gateway_enabled: "
        failed, text = self.shown(settings + "true", "Gateway", True, internet=True)
        self.assertFalse(failed)
        self.assertIn("ok    internet for students: on", text)
        failed, text = self.shown(settings + "false", "Gateway", True, internet=True)
        self.assertTrue(failed)
        self.assertIn("FAIL  internet for students: on  (the admin page", text)

    def test_appliance(self):
        failed, text = self.shown(self.ROLE + "Appliance", "Appliance", False)
        self.assertFalse(failed)
        self.assertIn("http://192.168.1.5", text)
        self.assertTrue(self.shown(self.ROLE + "Appliance", "Appliance", True)[0])


class Fetch(unittest.TestCase):
    def fetch(self, failures):
        error = box.subprocess.CalledProcessError(128, "git")
        with (mock.patch.object(box, "run", side_effect=[error] * failures + [None]) as run,
              mock.patch.object(box.time, "sleep"),
              contextlib.redirect_stdout(io.StringIO())):
            box.fetch_commit("repo", "abc")
        return run.call_count

    def test_tries_again(self):
        self.assertEqual(self.fetch(0), 1)
        self.assertEqual(self.fetch(3), 4)

    def test_gives_up(self):
        with self.assertRaises(box.subprocess.CalledProcessError):
            self.fetch(len(box.FETCH_WAITS) + 1)


class Vars(unittest.TestCase):
    def test_set_vars(self):
        text = "a: 1  # note\n#b: 5\nab: 2\nlast: 3"
        self.assertEqual(box.set_vars(text, {"a": False, "b": "x"}),
                         "a: False\n#b: 5\nab: 2\nlast: 3\nb: x\n")


if __name__ == "__main__":
    unittest.main()
