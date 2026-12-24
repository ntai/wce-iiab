#!/bin/bash
# Test the classroom DHCP/DNS service over a virtual cable. Touches no real
# network port. Run on Debian 13 after "wce-box install"; takes about 40 s:
#   sudo tests/serve-test.sh
# Prints a line per step; any line with FAIL is a failure.
SCRIPT=$(readlink -f "$(dirname "$0")/../wce-box")
[ "$(id -u)" = 0 ] || { echo "Run it with sudo."; exit 1; }
T=$(mktemp -d); chmod 755 $T
cleanup() { kill $(cat $T/pids 2>/dev/null) 2>/dev/null; ip netns pids tsrv 2>/dev/null | xargs -r kill; ip netns pids tcli 2>/dev/null | xargs -r kill; ip netns del tsrv; ip netns del tcli; rm -rf "$T"; }
trap cleanup EXIT
sed '/^# -* main$/,$d' "$SCRIPT" > $T/lib.sh
cat > $T/run.sh <<X
. $T/lib.sh
CONF=$T RUN=$T/run POLL=1
wired_ports() { [ -e /sys/class/net/tusb0 ] && echo tusb0; return 0; }
uplink_port() { :; }
is_usb() { true; }
claim_port() { ip addr replace 10.10.10.10/24 dev \$1; }
delete_profile() { ip addr flush dev tusb0 2>/dev/null; }
eval "\$(declare -f write_dnsmasq_conf | sed 's#/var/lib/wce-box/leases#$T/leases#')"
cmd_serve
X
touch $T/leases; chown dnsmasq: $T/leases
ip netns add tsrv; ip netns add tcli
t0=$(date +%s); st() { echo "[$(( $(date +%s)-t0 ))s] TEST: $*"; }
N=0
wait_for() { for i in $(seq 1 ${2:-25}); do L=$(tail -n +$((N+1)) $T/log | grep -nF "$1" | head -1 | cut -d: -f1); [ -n "$L" ] && { N=$((N+L)); st "saw: $1"; return; }; sleep 1; done; st "FAIL, never saw: $1"; cat $T/log; }
: > $T/log; ip netns exec tsrv bash $T/run.sh >> $T/log 2>&1 &
wait_for "Waiting for a wired port"
ip link add tusb0 netns tsrv type veth peer name tc netns tcli; ip -n tsrv link set tusb0 up; ip -n tcli link set tc up; st "adapter plugged in"
wait_for "Serving the classroom on tusb0"
ip -n tcli addr add 10.10.10.60/24 dev tc
ip netns exec tcli dig +short +tries=1 +time=2 @10.10.10.10 box | sed 's/^/client resolves box: /'
ip netns exec tcli /usr/sbin/dnsmasq --keep-in-foreground --conf-file=/dev/null --port=0 --interface=tc --dhcp-range=10.10.10.100,10.10.10.110 --dhcp-leasefile=$T/leases2 --pid-file --user=root 2>/dev/null & R=$!
st "rogue DHCP started"; wait_for "Another DHCP server appeared"
wait_for "Not serving on tusb0"
kill $R; st "rogue gone"; wait_for "Serving the classroom on tusb0"
ip -n tcli link set tc down; st "cable pulled"; wait_for "Stopped serving"
echo "--- full service log"; cat $T/log
