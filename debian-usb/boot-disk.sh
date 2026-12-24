#!/bin/sh
# Runs inside the Debian installer, after the base system is installed. Puts
# the boot loader on the disk that Debian is on. The installer's own default is
# the first disk, which can be the USB stick we started from.
. /usr/share/debconf/confmodule

root=$(sed -n 's|^\([^ ]*\) /target .*|\1|p' /proc/mounts)
for disk in $(list-devices disk); do
    case $root in "$disk"[0-9]* | "$disk"p[0-9]*)
        db_set grub-installer/bootdev "$disk"
        db_fset grub-installer/bootdev seen true
    esac
done
exit 0
