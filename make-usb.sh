#!/bin/bash
# Makes the classroom USB stick, which installs Debian on a box (see README.md).
#
#   wget -qO- https://raw.githubusercontent.com/ntai/wce-iiab/main/make-usb.sh | bash
#
# Downloads the Debian installer, makes wce-debian.iso from it in ~/wce-usb, and
# writes that to a USB stick you choose. Can be run again after a failure.
set -euo pipefail

REPO=https://github.com/ntai/wce-iiab/archive/refs/heads/main.tar.gz
WORK=${WCE_USB_DIR:-$HOME/wce-usb}

die() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

as_root() { if [ "$(id -u)" -eq 0 ]; then "$@"; else sudo "$@"; fi; }

# The script itself may be coming in on stdin, so ask on the terminal.
ask() { read -r -p "$1" REPLY </dev/tty || die "No answer."; }

install_tools() {
    local missing=()
    command -v xorriso >/dev/null || missing+=(xorriso)
    command -v python3 >/dev/null || missing+=(python3)
    command -v wget >/dev/null || missing+=(wget ca-certificates)
    [ ${#missing[@]} -gt 0 ] || return 0
    echo "Installing ${missing[*]}; sudo may ask for your password."
    { as_root apt-get -q update && as_root apt-get -qy install "${missing[@]}"; } \
        </dev/null || die "Could not install ${missing[*]}."
}

# USB disks that are big enough and not in use by this computer. A disk mounted
# anywhere but /media or /run/media (where desktops put USB sticks) is in use.
find_sticks() {
    local disk type tran size mounts
    while read -r disk type tran size; do
        [ "$type" = disk ] && [ "$tran" = usb ] && [ "$size" -ge "$1" ] || continue
        mounts=$(lsblk -nlo MOUNTPOINTS "$disk") || continue
        ! grep -qvE '^ *$|^(/run)?/media/' <<<"$mounts" || continue
        echo "$disk"
    done < <(lsblk -dnpbro NAME,TYPE,TRAN,SIZE | grep ' usb ' || true)
}

choose_stick() {
    local sticks i
    while true; do
        mapfile -t sticks < <(find_sticks "$1")
        echo
        if [ ${#sticks[@]} -eq 0 ]; then
            echo "No USB stick of 1 GB or more found."
        else
            echo "USB sticks:"
            for i in "${!sticks[@]}"; do
                echo "  $((i + 1)))  $(lsblk -dnpo NAME,SIZE,VENDOR,MODEL "${sticks[i]}")"
            done
        fi
        ask "Type a number, Enter to look again, or q to quit: "
        case $REPLY in
            q) STICK=; return ;;
            [1-9]) [ "$REPLY" -le ${#sticks[@]} ] || continue
                   STICK=${sticks[REPLY - 1]}; return ;;
        esac
    done
}

write_stick() {
    local iso=$1 stick=$2 mount size
    size=$(stat -c %s "$iso")
    echo "Writing; sudo may ask for your password."
    while IFS= read -r mount; do
        [ -n "$mount" ] || continue
        as_root umount "$mount" </dev/null ||
            die "$mount is in use. Close its windows and try again."
    done < <(lsblk -nlo MOUNTPOINTS "$stick")
    # oflag=direct: otherwise the progress counts what is only in memory so far.
    as_root dd if="$iso" of="$stick" bs=4M oflag=direct conv=fsync status=progress </dev/null ||
        die "Could not write to $stick."
    echo "Checking the stick"
    as_root blockdev --flushbufs "$stick" </dev/null
    as_root cmp -n "$size" "$iso" "$stick" </dev/null ||
        die "The stick does not hold what was written. Try another stick."
}

main() {
    [ "$(uname -s)" = Linux ] && command -v apt-get >/dev/null ||
        die "This needs a computer with Debian or Ubuntu."
    install_tools

    local source iso
    source=$(dirname "${BASH_SOURCE[0]:-/nowhere/x}")
    mkdir -p "$WORK"
    if [ ! -f "$source/debian-usb/make-image" ]; then
        echo "Downloading wce-iiab"
        TEMP=$(mktemp -d)
        trap 'rm -rf "$TEMP"' EXIT
        wget -qO "$TEMP/repo.tar.gz" "$REPO" ||
            die "Could not download $REPO. Check the internet connection and try again."
        tar xzf "$TEMP/repo.tar.gz" -C "$TEMP" --strip-components=1
        source=$TEMP
    fi
    iso=$WORK/wce-debian.iso
    python3 "$source/debian-usb/make-image" --output "$iso" </dev/null

    { : </dev/tty; } 2>/dev/null || { echo "No terminal to ask on, so no stick was written."; exit 0; }
    choose_stick "$(stat -c %s "$iso")"
    if [ -z "$STICK" ]; then
        echo "No stick was written. The image is $iso"
        exit 0
    fi
    echo
    lsblk -po NAME,SIZE,LABEL,MODEL "$STICK"
    ask "This ERASES EVERYTHING on $STICK. Type yes to go on: "
    [ "$REPLY" = yes ] || die "Stopped. Nothing was erased."
    write_stick "$iso" "$STICK"
    echo
    echo "Done. Remove the stick and start the classroom computer from it."
}

main "$@"
