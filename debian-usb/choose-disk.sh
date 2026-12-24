#!/bin/sh
# Runs inside the Debian installer, before partitioning. If the computer has
# one disk besides the USB stick we started from, choose it. Otherwise choose
# nothing, and the installer asks.
. /usr/share/debconf/confmodule

usb=$(sed -n 's|^\([^ ]*\) /cdrom .*|\1|p' /proc/mounts)
chosen=
count=0
for disk in $(list-devices disk); do
    case $usb in "$disk" | "$disk"[0-9]* | "$disk"p[0-9]*) continue ;; esac
    chosen=$disk
    count=$((count + 1))
done
if [ "$count" -eq 1 ]; then
    db_set partman-auto/disk "$chosen"
    db_fset partman-auto/disk seen true
fi
