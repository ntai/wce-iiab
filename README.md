# wce-box

Turns a laptop or PC into an offline classroom server running
[Internet-in-a-Box](https://internet-in-a-box.org). Students join the classroom
Wi-Fi and open **http://box**. No internet is needed in the classroom.

    students' devices ~~Wi-Fi~~ access point --cable-- box

## Quick start

**All the steps are done on Linux.** Step 1 needs a computer that already runs
Linux (Debian or Ubuntu). If you only have Windows or a Mac, borrow or set up a
Linux computer first. Steps 2 to 4 are done on the box, which gets Linux in step 2.

You also need a USB stick, the computer that becomes the box, and a Wi-Fi access
point. Stay connected to the internet until step 4.

**Step 1. Make the USB stick.** Put the stick in your Linux computer, open a
terminal and type the line below. ⚠️ This erases everything on the stick.

    wget -qO- https://raw.githubusercontent.com/ntai/wce-iiab/main/make-usb.sh | bash

**Step 2. Install the box.** Start the other computer from the USB stick and choose
**Classroom box**. ⚠️ This erases everything on that computer.

Then log in as `wce`. A window opens and installs the rest. Answer its questions,
and press Enter at the end to restart.

**Step 3. Add content.** On the box, open **<http://box/admin>** in the web browser
and log in as `iiab-admin`. Click **Install Content**, then **Get ZIM Files from
Kiwix**. Tick what you want, and click **Install Selected ZIMs**.

**Step 4. Start the classroom.** Turn off DHCP on the access point
([how](#step-4-start-the-classroom)), connect it to the box with a cable, and type:

    start-iiab

Join the Wi-Fi with a phone and open **http://box**. Done!

*Stuck? Each step is explained below. See also
[If something is wrong](#if-something-is-wrong).*

---

# The steps explained

## What you need

- For the box: a 64-bit PC with 2 GB of memory or more, and at least 20 GB of
  free disk space plus room for content
- A Wi-Fi access point and a network cable
- A wired network port on the box, or a USB network adapter. The adapter can be
  added after installation.
- For the USB stick: a stick of 1 GB or larger, and a Linux computer (Debian or
  Ubuntu) with internet and 2 GB of free disk space. The command does not work on
  Windows or a Mac.

## Step 1: Make the USB stick

Do this once. The same stick works for many boxes.

The command downloads the Debian installer (about 800 MB) from debian.org, makes
`wce-debian.iso` from it, and asks which USB stick to write it to. It then
**erases everything on that stick**, so check its size and name first. The
installer includes the firmware that most Wi-Fi cards need.

The files stay in `~/wce-usb`, so making another stick is quick, and a download
that was interrupted continues when you run the command again. Delete that folder
when you are done.

## Step 2: Install the box

**Debian**

1. Connect the computer to the internet, with a cable if possible.
2. Start it from the USB stick. Most computers show a boot menu if you press F12,
   F9 or Esc right after turning them on.
3. Choose **Classroom box (erases the disk)** and press Enter.
4. Choose a password for the user `wce`, and write it down.
5. Check the disk shown on the screen, then answer **Yes** to erase it.
6. When the installation is complete, remove the USB stick, choose Continue, and
   log in as `wce`.

The installer also asks for the Wi-Fi network if there is no cable, and which disk
to use if there are several.

**Internet-in-a-Box**

After you log in, a window opens by itself. It asks for:

- **The password of `wce`.** It stays invisible as you type.
- **The size**: small, medium or large. This chooses the apps. Press Enter for
  small.
- **A new password for `iiab-admin`**, the administrator account. Write it down for
  the school.

The rest runs by itself. Allow 15 minutes to over an hour. If it fails, press Enter
to try again; it continues where it stopped. If you close the window, it opens again
at the next login.

The window runs two scripts: `install.sh` updates Debian and installs the tools of
the box, and `setup-iiab` installs Internet-in-a-Box.

## Step 3: Add content

Do this **before the box goes to the school**, while it still has internet.

1. On the box, open the web browser (the globe at the bottom of the screen) and go to
   **<http://box/admin>**.
2. Log in as `iiab-admin`, with the password you chose in step 2.
3. Click **Install Content** at the top, then **Get ZIM Files from Kiwix** on the
   left. The list has Wikipedia, dictionaries, books and more. For other languages,
   click **Select Languages**.
4. Tick what you want. The page shows how much space it needs, and how much there is.
5. Click **Install Selected ZIMs**.
6. To follow the downloads, click **Utilities**, then **Display Job Status**. Wait
   until every line says `SUCCEEDED`. Large files can take hours.

New content appears on the home page, **<http://box>**.

Kolibri lessons are added in Kolibri itself, at <http://box/kolibri>.

### With a file or an address

If you already have a `.zim` file, or its address from
<https://download.kiwix.org/zim/>, you can add it in a terminal. A USB stick also
works later at the school, without internet.

    sudo wce-box add-zim /media/usb/file.zim
    sudo wce-box add-zim https://download.kiwix.org/zim/...

### Copy the content from another box

When one box has all its content, other boxes can copy it over a cable, without
downloading it again. The new box needs steps 1 and 2 first.

1. **On the finished box**, run `start-iiab` if it is not serving yet. Then:

       share-iiab

2. **Connect the new box** to it with a network cable, directly or through a switch.
3. **On the new box:**

       copy-iiab

It copies the ZIM files, Kolibri lessons and other content modules that the new box
does not have, but no student accounts or passwords. If it stops halfway, run it
again; it continues where it stopped. Several boxes can copy at the same time through
a switch.

When it is done, press Ctrl-C on the finished box, unplug the new box, and go on with
step 4 there.

## Step 4: Start the classroom

**Set up the access point first.** The box gives out the network addresses, so the
access point must not.

1. Turn off the access point's own DHCP server, or set it to "access point" or
   "bridge" mode.
2. Give it a fixed address from `10.10.10.1` to `10.10.10.49`, but not
   `10.10.10.10`, which is the box.
3. Connect the box to one of its **LAN** ports, not the WAN/Internet port.

**Then run `start-iiab`.** It asks which wired port goes to the access point. Choose
`a` if you are unsure, or if the computer has no wired port yet. The box then looks
for one by itself, including USB adapters.

The box starts serving within about a minute, and at every boot. To check it:

    sudo wce-box status

Every line should say `ok`.

## In the classroom

- Turn on the box and the access point. Nobody needs to log in.
- Phones may warn that the Wi-Fi has "no internet". That is normal. Choose to
  stay connected, or turn off mobile data, or `http://box` may not open.
- Type `http://box` with the `http://`; otherwise some browsers try to search.
- The laptop keeps running with its lid closed. Leave it plugged in.

## Commands

| Command | What it does |
|---|---|
| `sudo wce-box status` | Check that everything works |
| `sudo wce-box add-zim FILE-or-URL` | Add content |
| `start-iiab` | Choose the classroom port, and serve now and at every boot |
| `share-iiab` | Let other boxes copy the content of this one, until you press Ctrl-C |
| `copy-iiab` | Copy the content of the box that shares |
| `setup-iiab` | Stop serving, so the port can be used for internet. Installs Internet-in-a-Box if it is missing |

After `setup-iiab`, run `start-iiab` before giving the box back to the school.

## If something is wrong

Run `sudo wce-box status` first. Under "Classroom network" it may say:

| Message | What to do |
|---|---|
| Waiting for a wired port or USB network adapter with a cable | Connect the cable and turn on the access point |
| Not serving on ...: that network has its own DHCP server | Turn off DHCP on the access point. The box also says this, correctly, when plugged into a home or office network |
| off, or not running | `start-iiab` |

For the service's history: `journalctl -u wce-box-dhcp-dns`.
The installation log is `/var/log/wce-box-install.log`.

## Without the classroom USB stick

You can also use the normal Debian 13 installer. Leave the root password blank, so
that your user can run `sudo`, and choose the Xfce desktop, which brings the
NetworkManager that `wce-box` needs. Then open a terminal and type:

    wget https://raw.githubusercontent.com/ntai/wce-iiab/main/install.sh
    sh install.sh
    setup-iiab

If one of them fails, run it again. When `setup-iiab` is done, type `sudo reboot` and
go on with step 3.

## For maintainers

- **Network.** The box is `10.10.10.10` and gives out `10.10.10.50` to
  `10.10.10.250`. It answers to `box`, `box.lan` and `box.wce-classroom.org`;
  every other name gets "no such name", so apps fail fast instead of hanging.
- **Why not IIAB's own network setup?** IIAB guesses the classroom port from
  whichever port has internet during installation. On a one-port laptop that is
  the same port. So `network_enabled` is `False`, and the `wce-box-dhcp-dns`
  service does this job.
- **DHCP safety.** The service serves only where no other DHCP server answers,
  checks again about once a minute, and stops if one appears.
- **Wired ports.** Debian's installer leaves one network profile that works on one
  port at a time, so a computer with two ports could stay offline. `install.sh` adds
  the profile `wce-wired`, which connects all of them. While serving, the classroom
  port uses `wce-classroom` instead.
- **Copying content.** `share-iiab` runs rsync's server mode on `10.10.10.10`, port
  873: no login and no encryption, read-only, and only the folders in `SHARES` in
  `wce-box`. Anyone on the classroom network can read them while it runs. `copy-iiab`
  collects the files in `*.incoming` folders and moves them into place when complete.
- **IIAB version.** Pinned by the `*_COMMIT` lines at the top of `wce-box`. After
  changing them, test a complete installation on a freshly installed computer.
- **USB image.** `make-usb.sh` runs `debian-usb/make-image` and writes the result
  to a stick. `make-image` downloads the current Debian installer and makes
  `wce-debian.iso`, with the answers from `debian-usb/preseed.cfg` built
  in: US English, UTC time, user `wce`, computer name `box`, Xfce desktop. The
  image contains no password. Do not put it on GitHub; everyone makes their own.
  To use a Debian installer you already have, add `--iso FILE`.
- **First login.** The USB image also installs `debian-usb/first-login.sh`, which
  opens a terminal and runs `install.sh` and `setup-iiab` whenever `wce` logs in,
  until Internet-in-a-Box is installed.
- **Unattended install.** Set `BOX_ADMIN_PASSWORD` and `IIAB_SIZE` (`small`,
  `medium` or `large`) for `setup-iiab`, and `BOX_PORT` (a port name or `auto`)
  for `start-iiab`.
- **Code.** `wce-box` is one Python file that uses only the standard library, so
  it runs on a freshly installed Debian. `install.sh` only makes sure Python is
  there, then runs `wce-box install`, which also creates `setup-iiab`,
  `start-iiab`, `share-iiab` and `copy-iiab`. Those only run `wce-box setup` and so on. To use your own copy of `wce-box`, put it in
  the same folder as `install.sh`.
- **Tests.** `python3 -m unittest discover tests` runs anywhere. On an installed
  box, `sudo tests/serve_test.py` tests the DHCP and DNS service over a virtual
  cable in about 35 seconds.

### Not tested yet

Complete installations, from the USB image to an open `http://box` page, were
tested in virtual machines (BIOS and UEFI, and a virtual USB network adapter).
Still to test:

- The USB image on a real laptop, especially its Wi-Fi during installation
- A real USB network adapter
- Internet-in-a-Box in size medium or large
- `share-iiab` and `copy-iiab` between two real boxes (tested between two virtual
  machines)
- Student devices on the Wi-Fi of a real access point (the access point itself
  gets an address from the box)
