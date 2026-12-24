#!/usr/bin/python3
"""Test the classroom DHCP/DNS service over a virtual cable.

Touches no real network port. Run on a box after "wce-box install":
    sudo tests/serve_test.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from load import load

BOX_NS, CLIENT_NS, PORT, PEER = "wcet-box", "wcet-client", "wcet0", "wcet1"


def service(folder):
    """Run the real service, with only NetworkManager and the port list faked."""
    box = load()
    box.CONF, box.RUN, box.LEASES = folder, folder / "run", folder / "leases"
    box.POLL, box.RECHECK = 1, 3
    box.wired_ports = lambda: [PORT] if (box.NET / PORT).exists() else []
    box.uplink_port = lambda: None
    box.claim_port = lambda port: box.run(
        "ip", "addr", "replace", f"{box.BOX_IP}/24", "dev", port)
    box.delete_profile = lambda: box.succeeds("ip", "addr", "flush", "dev", PORT)
    box.main(["serve"])


def sh(command, **kwargs):
    return subprocess.run(command.split(), text=True, capture_output=True, **kwargs)


class Test:
    def __init__(self, folder):
        self.folder, self.log = folder, folder / "log"
        self.start, self.seen = time.monotonic(), 0

    def step(self, text):
        print(f"[{time.monotonic() - self.start:3.0f}s] {text}", flush=True)

    def wait_for(self, text, seconds=20):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            found = self.log.read_text().find(text, self.seen)
            if found >= 0:
                self.seen = found + len(text)
                self.step(f"ok: {text}")
                return
            time.sleep(0.3)
        sys.exit(f"FAIL: never saw: {text}\n{self.log.read_text()}")

    def expect(self, what, got, want):
        if got != want:
            sys.exit(f"FAIL: {what}: got {got!r}, want {want!r}")
        self.step(f"ok: {what}")

    def client(self, command):
        return sh(f"ip netns exec {CLIENT_NS} {command}").stdout.strip()

    def dig(self, name, kind="A"):
        reply = self.client(f"dig +tries=1 +time=2 @10.10.10.10 {name} {kind}")
        status = reply.partition("status: ")[2].partition(",")[0]
        return status, self.client(f"dig +short +tries=1 +time=2 @10.10.10.10 {name} {kind}")

    def main(self):
        self.wait_for("Waiting for a wired port")
        sh(f"ip link add {PORT} netns {BOX_NS} type veth peer name {PEER} netns {CLIENT_NS}", check=True)
        sh(f"ip -n {BOX_NS} link set {PORT} up", check=True)
        sh(f"ip -n {CLIENT_NS} link set {PEER} up", check=True)
        self.step("adapter plugged in")
        self.wait_for(f"Serving the classroom on {PORT}")

        hook = self.folder / "hook"
        hook.write_text('#!/bin/sh\n[ "$1" = bound ] && ip addr add $ip/24 dev $interface'
                        ' && echo "LEASE $ip $router $dns"\nexit 0\n')
        hook.chmod(0o755)
        lease = self.client(f"busybox udhcpc -i {PEER} -n -q -t 4 -s {hook}")
        ip, *servers = lease.partition("LEASE ")[2].split() or [""]
        self.expect(f"client got an address ({ip})", ip.startswith("10.10.10."), True)
        self.expect("box is router and DNS server", servers, ["10.10.10.10"] * 2)
        for name in "box", "box.lan", "box.wce-classroom.org":
            self.expect(f"{name} resolves", self.dig(name), ("NOERROR", "10.10.10.10"))
        self.expect("box has no IPv6 address, but exists", self.dig("box", "AAAA"), ("NOERROR", ""))
        self.expect("other names do not exist", self.dig("example.org"), ("NXDOMAIN", ""))

        rogue = subprocess.Popen(
            ["ip", "netns", "exec", CLIENT_NS, "/usr/sbin/dnsmasq", "--keep-in-foreground",
             "--conf-file=/dev/null", "--port=0", f"--interface={PEER}", "--user=root",
             "--dhcp-range=10.10.10.100,10.10.10.110", "--pid-file",
             f"--dhcp-leasefile={self.folder}/rogue"], stderr=subprocess.DEVNULL)
        self.step("another DHCP server started")
        self.wait_for("Another DHCP server appeared")
        self.wait_for(f"Not serving on {PORT}")
        rogue.terminate()
        rogue.wait()
        self.step("other DHCP server gone")
        self.wait_for(f"Serving the classroom on {PORT}")
        sh(f"ip -n {CLIENT_NS} link set {PEER} down", check=True)
        self.step("cable pulled")
        self.wait_for(f"Stopped serving on {PORT}")
        self.wait_for("Waiting for a wired port")
        print("All passed.")


def cleanup():
    for ns in BOX_NS, CLIENT_NS:
        for pid in sh(f"ip netns pids {ns}").stdout.split():
            sh(f"kill {pid}")
        sh(f"ip netns del {ns}")


def main():
    if os.geteuid() != 0:
        sys.exit("Run it with sudo.")
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        folder.chmod(0o755)
        (folder / "leases").touch()
        shutil.chown(folder / "leases", "dnsmasq")
        try:
            for ns in BOX_NS, CLIENT_NS:
                sh(f"ip netns add {ns}", check=True)
            with (folder / "log").open("w") as log:
                subprocess.Popen(["ip", "netns", "exec", BOX_NS, sys.executable,
                                  __file__, "--service", name], stdout=log, stderr=log)
            Test(folder).main()
        finally:
            cleanup()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--service"]:
        service(Path(sys.argv[2]))
    else:
        main()
