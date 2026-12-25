#!/bin/sh
# Starts install.sh and then setup-iiab in a terminal window when "wce" logs in
# to the desktop, at every login until Internet-in-a-Box is installed. The USB image puts this file
# in /usr/local/lib/wce, and wce-install.desktop starts it.
[ "$(id -un)" = wce ] || exit 0
[ -e /etc/iiab/install-flags/iiab-complete ] && exit 0

if [ "${1:-}" != in-terminal ]; then
    exec xfce4-terminal --maximize --title "Classroom box" -x sh "$0" in-terminal
fi

echo "This prepares the classroom box. It needs the internet."
echo "First type the password you chose for wce. It stays invisible as you type."
echo
until { [ -x /usr/local/bin/setup-iiab ] || sh "$HOME/install.sh"; } &&
        setup-iiab; do
    echo
    echo "The installation did not finish. Check the internet connection."
    printf 'Press Enter to try again, or close this window to do it later. '
    read -r _ || exit 1
done
echo
printf 'Press Enter to restart the computer. '
read -r _ && systemctl reboot
