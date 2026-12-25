#!/bin/sh
# Start here: prepares a computer to become a classroom box (see README.md).
# After it, run setup-iiab, and then start-iiab.
#
#   sh install.sh
#
# Makes sure Python is installed, then lets wce-box do the rest. Uses the
# wce-box file next to this script, or downloads it if there is none.
# Can be run again after a failure.
set -eu

URL=${WCE_BOX_URL:-https://raw.githubusercontent.com/ntai/wce-iiab/main/wce-box}
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export PATH

die() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

[ -f "$0" ] || die "Save this script to a file first, then run: sh install.sh"
command -v apt-get >/dev/null || die "This needs Debian 13."

if [ "$(id -u)" -ne 0 ]; then
    command -v sudo >/dev/null ||
        die "sudo is not installed. Run this as root instead:  su -c 'sh $0'"
    echo "Administrator rights are needed; sudo may ask for your password."
    exec sudo --preserve-env=WCE_BOX_URL,BOX_DOMAIN \
        sh "$0"
fi

if ! python3 -c '' 2>/dev/null; then
    echo "Installing Python"
    export DEBIAN_FRONTEND=noninteractive
    { apt-get -q update && apt-get -qy install python3 ca-certificates; } ||
        die "Could not install Python. Check the internet connection and try again."
fi

box=$(dirname "$0")/wce-box
if [ ! -f "$box" ]; then
    echo "Downloading wce-box"
    dir=$(mktemp -d)
    trap 'rm -rf "$dir"' EXIT
    box=$dir/wce-box
    python3 -I -c 'import sys, urllib.request as u; u.urlretrieve(*sys.argv[1:])' \
        "$URL" "$box" 2>/dev/null ||
        die "Could not download $URL. Check the internet connection and try again."
fi

python3 -I "$box" install
