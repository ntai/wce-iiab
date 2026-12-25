#!/usr/bin/python3
"""Test, over a virtual cable, that the box finds other DHCP servers.

Touches no real network port and no service. Needs dnsmasq:
    sudo tests/guard_test.py
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from load import load

BOX_NS, OTHER_NS, PORT, PEER = "wcet-box", "wcet-other", "wcet0", "wcet1"


def guard():
    """Run the real guard, with only systemctl faked."""
    box = load()
    box.BRIDGE, box.POLL, box.RECHECK = PORT, 1, 3
    state = {"active": True}

    def succeeds(program, action, service):
        if action in ("start", "stop"):
            state["active"] = action == "start"
        return state["active"]

    box.succeeds = succeeds
    box.main(["guard"])


def sh(command, **kwargs):
    return subprocess.run(command.split(), text=True, capture_output=True, **kwargs)


def wait_for(log, text, seconds=30):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if text in log.read_text():
            print(f"ok: {text}")
            return
        time.sleep(0.3)
    sys.exit(f"FAIL: never saw: {text}\n{log.read_text()}")


def test(folder):
    log = folder / "log"
    for ns in BOX_NS, OTHER_NS:
        sh(f"ip netns add {ns}", check=True)
    sh(f"ip link add {PORT} netns {BOX_NS} type veth peer name {PEER} netns {OTHER_NS}",
       check=True)
    sh(f"ip -n {BOX_NS} link set {PORT} up", check=True)
    sh(f"ip -n {OTHER_NS} link set {PEER} up", check=True)
    sh(f"ip -n {OTHER_NS} addr add 192.168.7.1/24 dev {PEER}", check=True)
    with log.open("w") as out:
        subprocess.Popen(["ip", "netns", "exec", BOX_NS, sys.executable, __file__,
                          "--guard"], stdout=out, stderr=out)
    time.sleep(12)      # one search takes 9 seconds
    if log.read_text():
        sys.exit(f"FAIL: it acted without another DHCP server\n{log.read_text()}")
    print("ok: leaves the box alone")
    other = subprocess.Popen(
        ["ip", "netns", "exec", OTHER_NS, "/usr/sbin/dnsmasq", "--keep-in-foreground",
         "--conf-file=/dev/null", "--port=0", f"--interface={PEER}", "--user=root",
         "--dhcp-range=192.168.7.100,192.168.7.110", "--pid-file",
         f"--dhcp-leasefile={folder}/leases"], stderr=subprocess.DEVNULL)
    wait_for(log, "Another DHCP server appeared; stopping ours")
    other.terminate()
    other.wait()
    wait_for(log, "No other DHCP server; starting ours")
    print("All passed.")


def cleanup():
    for ns in BOX_NS, OTHER_NS:
        for pid in sh(f"ip netns pids {ns}").stdout.split():
            sh(f"kill {pid}")
        sh(f"ip netns del {ns}")


def main():
    if os.geteuid() != 0:
        sys.exit("Run it with sudo.")
    with tempfile.TemporaryDirectory() as name:
        try:
            test(Path(name))
        finally:
            cleanup()


if __name__ == "__main__":
    guard() if sys.argv[1:] == ["--guard"] else main()
