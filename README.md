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
and log in as `iiab-admin`. Click **Install Content**, then **Quick Pick**. For a school
in English, choose **English speaking School 128G Sampler**, and click **Install
Selected Collection**. ([Other collections](#step-3-add-content)) It downloads about
90 GB, which can take many hours. To see how far it is, open a terminal and type:

    sudo wce-box status

**Step 4. Start the classroom.** On the same page, click **Configure**, then
**Network Parameters**. Choose **LAN Controller**, and click **Save Configuration**.
Turn off DHCP on the access point ([how](#step-4-start-the-classroom)), connect it to
the box with a cable, open a terminal and type:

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
  added after installation, but before step 4.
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

   ![The boot menu, with "Classroom box (erases the disk)" selected](docs/install/1-boot-menu.png)

4. Choose a password for the user `wce`, type it twice, and write it down. Click
   **Continue**.

   ![Two boxes for the password](docs/install/2-password.png)

5. Check the disk shown on the screen. Here it is "Virtual disk 1"; yours has another
   name. **Everything on it will be erased.** Choose **Yes**, and click **Continue**.

   ![The question "Write the changes to disks?", with Yes selected](docs/install/3-erase-disk.png)

6. Wait. The computer downloads and installs Debian by itself.

   ![A progress bar](docs/install/4-progress.png)

7. When it says **Installation complete**, remove the USB stick, and click **Continue**.
   The computer restarts.

   ![The message "Installation complete"](docs/install/5-complete.png)

8. Type `wce` in the upper box and your password from number 4 in the lower one. Click
   **Log In**.

   ![The login screen: type wce above, and the password below](docs/install/6-login.png)

The installer also asks for the Wi-Fi network if there is no cable, and which disk
to use if there are several.

**Internet-in-a-Box**

After you log in, a window opens by itself:

![A window that asks for the password of wce](docs/install/7-first-window.png)

It asks for:

- **The password of `wce`.** It stays invisible as you type. Press Enter after it.
- **A new password for `iiab-admin`**, the administrator account. Use at least 8
  characters, and type it twice. Write it down for the school.

The rest runs by itself. Allow 15 minutes to over an hour. If the screen goes dark, the
installation goes on. Press a key, and log in again as `wce` to see it.

When it is finished, it says so. Press Enter to restart the computer:

![The message "Internet-in-a-Box is installed"](docs/install/8-finished.png)

If it fails, press Enter to try again; it continues where it stopped. If you close the
window, it opens again at the next login.

The window runs two scripts: `install.sh` updates Debian and installs the tools of
the box, and `setup-iiab` installs Internet-in-a-Box.

## Step 3: Add content

Do this **before the box goes to the school**, while it still has internet.

1. On the box, open the web browser (the globe at the bottom of the screen) and go to
   **<http://box/admin>**.
2. Log in as `iiab-admin`, with the password you chose for it in step 2.

   ![The sign-in window, with the user name iiab-admin](docs/admin/1-sign-in.png)

3. Click **Install Content** at the top, then **Quick Pick** on the left.
4. Choose **one** collection from the table below.
5. Click **Install Selected Collection**. It also installs the apps that the collection
   needs.

   ![The Quick Pick page. Red frames show where to click](docs/admin/2-quick-pick.png)

   The red frames show where to click. If **Storage for Preset** is red, as it is here,
   the collection does not fit on this computer. Choose a smaller one. Orange means
   that it fits, but almost fills the disk.

| Collection | Choose it for | Download |
|---|---|---|
| **English speaking School 128G Sampler** | **Most schools.** Popular Wikipedia articles, Wikipedia for Schools, Khan Academy, science simulations, maps | 90 GB |
| French Speaking School | Schools in French: the full French Wikipedia, Vikidia for children, Khan Academy, books, maps | 115 GB |
| School Server in Spanish | Schools in Spanish: the full Spanish Wikipedia, Khan Academy, books, health, maps | 125 GB |
| Medical Content for English Speakers | Clinics and health workers | 30 GB |
| Technology Reference for English Speakers | Programming and electronics | 7 GB |
| IIAB Starter Edition | The full English Wikipedia, travel guide, TED talks and maps | 215 GB |
| English speaking School 256G Starter | The full English Wikipedia, the Project Gutenberg books and Khan Academy. Despite its name it does not fit on a 256 GB disk | 390 GB |

Do not choose **Test**; it is for the developers. The sizes are those of
Internet-in-a-Box, and are not exact. The page shows how much space the box has under
**Available Storage**. Leave some free.

**Is it finished?** The admin page does not make this clear. Type this in a terminal, as
often as you like:

    sudo wce-box status

It says how many downloads are done, in progress, waiting and failed. Leave the box on
and connected until none are in progress or waiting. If some failed, choose the same
collection again; it skips the Wikipedia-type (ZIM) files that are already there. The details are on the admin page under
**Utilities**, **Display Job Status**.

**To add single items**, such as a dictionary or another language, click **Install
Content**, then **Get ZIM Files from Kiwix**. Tick what you want, and click **Install
Selected ZIMs**.

The rest of the admin page is not needed, except **Network Parameters** in step 4.

New content appears on the home page, **<http://box>**.

More Kolibri lessons are added in Kolibri itself, at <http://box/kolibri>.

### With a file or an address

If you already have a `.zim` file, or its address from
<https://download.kiwix.org/zim/>, you can add it in a terminal. A USB stick also
works later at the school, without internet.

    sudo wce-box add-zim /media/usb/file.zim
    sudo wce-box add-zim https://download.kiwix.org/zim/...

### Copy the content from another box

When one box has all its content, other boxes can copy it over a cable, without
downloading it again. The new box needs steps 1 and 2 first.

1. **On the finished box**, do step 4 if it is not serving yet. Then:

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

**Choose the box's role in the network.** Internet-in-a-Box has three. You choose one
on the admin page, <http://box/admin>, under **Configure**, **Network Parameters**:

| Role | When to use it | Who gives out the network addresses |
|---|---|---|
| **LAN Controller** | A classroom with its own access point. **This is the usual one** | The box |
| **Gateway** | The same, and the box also has an internet connection on a second port or Wi-Fi. Students get internet only if you also tick **Check to Enable traffic from LAN to WAN** | The box |
| **Appliance** | The school already has a network, and the box joins it | The school's router |

![The Network Parameters page. Red frames show where to click](docs/admin/3-network-role.png)

With LAN Controller, leave everything else on that page as it is. Click **Save
Configuration**. This only saves your choice; `start-iiab` puts it to work. You do not
need **Install Configured Options**.

**Set up the access point** (LAN Controller and Gateway). The box gives out the network
addresses, so the access point must not.

1. Turn off the access point's own DHCP server, or set it to "access point" or
   "bridge" mode.
2. Give it a fixed address from `10.10.10.1` to `10.10.10.9`.
3. Connect the box to one of its **LAN** ports, not the WAN/Internet port.

**Warning: keep the classroom network apart from any other network.** Do not run a cable
from the access point to your home, office or school network. Both networks would give
out addresses, and computers on either could lose their connection.

**Then run `start-iiab`.** It asks which wired port goes to the access point. Choose
`a` if you are unsure; then a different USB adapter works later, too. Setting up the
network takes a minute or two, and is needed only once. From then on it starts with the
computer. To check it:

    sudo wce-box status

Every line should say `ok`.

**With Appliance**, connect the box to the school's network. `http://box` does not work
there. `sudo wce-box status` shows the address that students can open instead. Ask for a
fixed address for the box, or it may change.

**To change the role later**, choose and save it on the admin page, and run `start-iiab`
again.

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
| `start-iiab` | Start the network role chosen on the admin page, now and at every boot |
| `share-iiab` | Let other boxes copy the content of this one, until you press Ctrl-C |
| `copy-iiab` | Copy the content of the box that shares |
| `setup-iiab` | Turn the classroom network off, so the port can be used for internet. Installs Internet-in-a-Box if it is missing |

After `setup-iiab`, run `start-iiab` before giving the box back to the school.

## If something is wrong

Run `sudo wce-box status` first. Under "Network" it may say:

| Message | What to do |
|---|---|
| off | `start-iiab` |
| The admin page says ... | You chose another role, but it is not used yet. Run `start-iiab` |
| connect the cable, and turn on the access point | Do that, and wait a minute |
| That network has its own DHCP server | Turn off DHCP on the access point. The box also says this, correctly, when plugged into a home or office network |
| Starting | Wait a minute and run it again |

**A computer lost its internet when it joined the classroom network?** A computer that is
on your own network and on the classroom network at the same time may send its internet
traffic to the box, which has none. Disconnect it from the classroom network, and its
internet comes back. To stay on both, on Linux, find the name of the classroom connection
with `nmcli connection`, and type this with that name:

    nmcli connection modify "Wired connection 2" ipv4.never-default yes ipv4.ignore-auto-dns yes

Then disconnect and connect again, and open <http://10.10.10.10> instead of `http://box`.

If `start-iiab` says that Internet-in-a-Box could not set up its network, run it again.
The log of the installation and the network setup is `/var/log/wce-box-install.log`.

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

- **Network.** It is IIAB's own: the bridge `br0` with the address `10.10.10.10`, and
  Debian's `dnsmasq` service, which gives out `10.10.10.11` to `10.10.10.254`.
  `start-iiab` reads the role that the admin page saved in
  `/etc/iiab/local_vars.yml`, and runs IIAB's `iiab-network`. `wce-box status`
  compares that choice with what runs.
- **What `wce-box` adds to it.** IIAB's setup is mostly for a hotspot on the computer's
  own Wi-Fi. For a cabled access point `start-iiab` also
  - puts the classroom port in `br0`, and tells NetworkManager to leave it alone
    (`10-wce-classroom.network`, `wce-classroom.conf`)
  - starts the network at boot (`systemd-networkd`)
  - removes the classroom network when the role is Appliance; IIAB leaves it running
  - makes all names of the box resolve, and with LAN Controller every other name fail
    at once, so apps do not hang (`/etc/dnsmasq.d/wce-box.conf`)
  - checks that IIAB really finished; `iiab-network` reports success either way

  `install.sh` adds the package `networkd-dispatcher`, which IIAB needs but does not
  install.
- **DHCP safety.** `dnsmasq` starts only if no other DHCP server answers on `br0`. The
  service `wce-box-guard` checks again about once a minute, stops `dnsmasq` if one
  appears, and starts it again when it is gone.
- **Wired ports.** Debian's installer leaves one network profile that works on one
  port at a time, so a computer with two ports could stay offline. `install.sh` adds
  the profile `wce-wired`, which connects all of them except the classroom port.
- **Copying content.** `share-iiab` runs rsync's server mode on `10.10.10.10`, port
  873: no login and no encryption, read-only, and only the folders in `SHARES` in
  `wce-box`. Anyone on the classroom network can read them while it runs. `copy-iiab`
  collects the files in `*.incoming` folders and moves them into place when complete.
- **IIAB version.** Pinned by `IIAB_COMMITS` at the top of `wce-box`. After
  changing it, test a complete installation on a freshly installed computer.
- **Ansible collections.** IIAB gets them from galaxy.ansible.com, which is down at
  times. `setup-iiab` downloads them from GitHub instead, in the versions pinned by
  `COLLECTIONS`, and rewrites IIAB's `collections.yml` to use those. When you change
  the IIAB version, compare the list with IIAB's own `collections.yml`.
- **USB image.** `make-usb.sh` runs `debian-usb/make-image` and writes the result
  to a stick. `make-image` downloads the current Debian installer and makes
  `wce-debian.iso`, with the answers from `debian-usb/preseed.cfg` built
  in: US English, UTC time, user `wce`, computer name `box`, Xfce desktop. The
  image contains no password. Do not put it on GitHub; everyone makes their own.
  To use a Debian installer you already have, add `--iso FILE`.
- **First login.** The USB image also installs `debian-usb/first-login.sh`, which
  opens a terminal and runs `install.sh` and `setup-iiab` whenever `wce` logs in,
  until Internet-in-a-Box is installed.
- **Apps.** `setup-iiab` installs IIAB's smallest set. The collections on the admin page
  add the apps they need.
- **Unattended install.** Set `BOX_ADMIN_PASSWORD` for `setup-iiab`, and `BOX_PORT`
  (a port name or `auto`) for `start-iiab`.
- **Code.** `wce-box` is one Python file that uses only the standard library, so
  it runs on a freshly installed Debian. `install.sh` only makes sure Python is
  there, then runs `wce-box install`, which also creates `setup-iiab`,
  `start-iiab`, `share-iiab` and `copy-iiab`. Those only run `wce-box setup` and so on. To use your own copy of `wce-box`, put it in
  the same folder as `install.sh`.
- **Tests.** `python3 -m unittest discover tests` runs anywhere. On an installed
  box, `sudo tests/guard_test.py` tests the search for other DHCP servers over a virtual
  cable in about a minute.

### Not tested yet

Complete installations, from the USB image to an open `http://box` page, were
tested in virtual machines (BIOS and UEFI, and a virtual USB network adapter).
A laptop was also set up from a real USB stick, through to `start-iiab`. On that laptop,
with a real USB network adapter and access point, all three network roles were tested,
also after a restart, and with a second DHCP server on the network.
Still to test:

- Installing over Wi-Fi, without a cable
- Appliance over a cable (tested over Wi-Fi), and Gateway with two wired ports
- Installing a complete collection with Quick Pick. **Medical** and **IIAB Starter
  Edition** also turn on IIAB's captive portal, which was not tested with `wce-box`.
- `share-iiab` and `copy-iiab` between two real boxes (tested between two virtual
  machines)
- Student devices on the Wi-Fi of a real access point (a computer on its wired port
  works)
