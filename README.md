# wce-box

Turns a laptop or PC into an offline classroom server running
[Internet-in-a-Box](https://internet-in-a-box.org) (IIAB). Students join the
classroom Wi-Fi and open **http://box**. No internet is needed in the classroom.

    students' devices ~~Wi-Fi~~ access point --cable-- box

You need internet only while preparing the box. **Load all content before
shipping it.**

## What you need

- A 64-bit PC with 2 GB of memory or more, and at least 20 GB of free disk
  space plus room for content
- A Wi-Fi access point and a network cable
- A wired network port, or a USB network adapter. The adapter can be added
  after installation.
- To make the USB stick: a USB stick (1 GB or larger), and a computer with Linux
  (Debian or Ubuntu), internet, and 2 GB of free disk space

## Make the USB stick

Do this once, on your own computer. The same stick works for many boxes.

1. Open a terminal and type:

       sudo apt install xorriso wget
       wget -O wce-iiab.tar.gz https://github.com/ntai/wce-iiab/archive/refs/heads/main.tar.gz
       tar xzf wce-iiab.tar.gz
       cd wce-iiab-main
       debian-usb/make-image

   This downloads the Debian installer (about 800 MB) from debian.org, checks
   it, and makes `wce-debian.iso` from it, in the same folder. It includes the
   firmware that most Wi-Fi cards need.

2. Write `wce-debian.iso` to the USB stick, for example with
   [balenaEtcher](https://etcher.balena.io). This **erases everything on the
   stick.**

## Prepare the box

1. **Install Debian 13** from the classroom USB stick. This **erases
   everything on the computer.**

   1. If you have no classroom USB stick yet, [make one](#make-the-usb-stick).
   2. Connect the computer to the internet, with a cable if possible.
   3. Start the computer from the USB stick. Most computers show a boot menu if
      you press F12, F9 or Esc right after turning them on.
   4. Choose **Classroom box (erases the disk)** and press Enter.
   5. Choose a password for the user `wce`, and write it down.
   6. Check the disk shown on the screen, then answer **Yes** to erase it.

   The installer also asks for the Wi-Fi network if there is no cable, and which
   disk to use if there are several. When it says the installation is complete,
   remove the USB stick, choose Continue, and log in as `wce`.

   *With the normal Debian installer instead:* leave the root password blank, so
   that your user can run `sudo`, and choose the Xfce desktop, which brings
   the NetworkManager that `wce-box` needs.

2. **Run the install script.** Open a terminal and type:

       sh install.sh

   The classroom USB stick puts this file on the computer. After a normal Debian
   installation, download it first:

       wget https://raw.githubusercontent.com/ntai/wce-iiab/main/install.sh

   It installs Python if it is missing, then downloads and runs `wce-box`,
   which does the rest. To use your own copy of `wce-box`, for example from a
   USB stick, put it in the same folder as `install.sh`.

   It asks two things:

   - **Which wired port goes to the access point.** Choose `a` if you are
     unsure or if the computer has no wired port yet. The box then looks for
     one by itself, including USB adapters.
   - **A password for `iiab-admin`**, the administrator account. Write it down
     for the school.

   The rest runs by itself. Allow 15 minutes to over an hour, depending on the
   computer and internet speed. If it fails, run the same command again; it continues
   where it stopped.

3. **Restart:** `sudo reboot`

4. **Add content** (see below).

5. **Set up the access point** (see below), connect it, and check:

       sudo wce-box status

   Every line should say `ok`. Then join the Wi-Fi with a phone and open
   `http://box`.

## Add content

Content comes as `.zim` files: Wikipedia, dictionaries, books and more, in many
languages. Browse them at <https://download.kiwix.org/zim/>.

    sudo wce-box add-zim https://download.kiwix.org/zim/...    # download
    sudo wce-box add-zim /media/usb/file.zim                   # from a USB stick

New content appears on the home page. A USB stick also works later at the
school, without internet.

Kolibri lessons are added in Kolibri itself, at `http://box/kolibri`. IIAB's
administration page is `http://box/admin` (user `iiab-admin`).

## Set up the access point

The box gives out the network addresses, so the access point must not.

1. Turn off the access point's own DHCP server, or set it to "access point" or
   "bridge" mode.
2. Give it a fixed address from `10.10.10.1` to `10.10.10.49`, but not
   `10.10.10.10`, which is the box.
3. Connect the box to one of its **LAN** ports, not the WAN/Internet port.

The box starts serving within about a minute, and at every boot.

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
| `sudo wce-box go-live` | Choose the classroom port again, and serve |
| `sudo wce-box maintenance` | Stop serving, so the port can be used for internet |

After `maintenance`, run `go-live` before giving the box back to the school.

## If something is wrong

Run `sudo wce-box status` first. Under "Classroom network" it may say:

| Message | What to do |
|---|---|
| Waiting for a wired port or USB network adapter with a cable | Connect the cable and turn on the access point |
| Not serving on ...: that network has its own DHCP server | Turn off DHCP on the access point. The box also says this, correctly, when plugged into a home or office network |
| not started yet; reboot first | `sudo reboot` |
| off (start it with ...) | `sudo wce-box go-live` |

For the service's history: `journalctl -u wce-box-dhcp-dns`.
The installation log is `/var/log/wce-box-install.log`.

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
- **IIAB version.** Pinned by the `*_COMMIT` lines at the top of `wce-box`. After
  changing them, test a complete installation on a freshly installed computer.
- **USB image.** `debian-usb/make-image` downloads the current Debian installer and
  makes `wce-debian.iso`, with the answers from `debian-usb/preseed.cfg` built
  in: US English, UTC time, user `wce`, computer name `box`, Xfce desktop. The
  image contains no password. Do not put it on GitHub; everyone makes their own.
  To use a Debian installer you already have, add `--iso FILE`.
- **Unattended install.** Set `BOX_PORT` (a port name or `auto`) and
  `BOX_ADMIN_PASSWORD`.
- **Code.** `wce-box` is one Python file that uses only the standard library, so
  it runs on a freshly installed Debian. `install.sh` only makes sure Python is
  there, then runs `wce-box install`.
- **Tests.** `python3 -m unittest discover tests` runs anywhere. On an installed
  box, `sudo tests/serve_test.py` tests the DHCP and DNS service over a virtual
  cable in about 35 seconds.

### Not tested yet

Complete installations, from the USB image to an open `http://box` page, were
tested in virtual machines (BIOS and UEFI, and a virtual USB network adapter).
Still to test:

- The USB image on a real laptop, especially its Wi-Fi during installation
- A real USB network adapter
- Student devices on the Wi-Fi of a real access point (the access point itself
  gets an address from the box)
