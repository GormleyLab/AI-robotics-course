# Chapter 8: SSH and the command line

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 7: Python control with the Bridge](electronics-7-python.md) · [Electronics guide](electronics-guide.md) · [Chapter 9: Working from your laptop →](electronics-9-laptop.md)

---

The Uno Q's Linux side is a full computer, and you can log in to it from another
computer's terminal with **SSH**. From there you can start and stop apps, watch what they
print, and copy files, without opening App Lab. This is how programs later in the course
will be run and debugged.

In class you connect over the **USB-C cable**, the same one you use with App Lab. The
university Wi-Fi doesn't let a laptop reach a board, so the cable is the way in. Logging
in over Wi-Fi, for a network you control such as one at home, is described
[at the end of the chapter](#logging-in-over-wi-fi).

The commands in this chapter were run on a course Uno Q from a Mac and, in PowerShell,
from a Windows 11 PC. The output shown is what the board printed. Board names and addresses are replaced by placeholders such as
`<boardname>`.

## What you need

- The board has finished its first-time setup in App Lab
  ([Chapter 5, Step 10](electronics-5-app-lab.md#step-10-connect-and-set-up-the-board)).
  Setup sets the board's password.
- The board's **network mode** is on. Despite its name, it switches the board's SSH
  server on and off, so SSH needs it even over the cable. It was on on the course board;
  if `ssh` replies `Connection closed`, see [Troubleshooting](#troubleshooting).
- The board is connected to your computer with a **USB-C data cable**. A charge-only
  cable powers the board but carries no data.
- **App Lab** is installed on your computer. It brings `adb`, the program that talks to
  the board over the cable.
- A terminal: **Terminal** on macOS and Linux. On Windows 10 and 11, **PowerShell**,
  which opens in the **Terminal** app: the guide's Windows commands are PowerShell
  commands, and some don't work in the older Command Prompt. All of them include the
  `ssh` command.
- The login: user `arduino`, password `iloverobots`, the same on every board in the
  course.

## Step 21: Log in over the USB cable

SSH normally travels over a network. `adb` can carry it down the USB cable instead: it
listens on a port of your computer, **2222**, and passes everything sent there to the
board's SSH server, which listens on port **22**.

1. **Find `adb`.** App Lab keeps it in its own folder, which your terminal doesn't search,
   so typing `adb` on its own gives `command not found` (macOS, Linux) or
   `The term 'adb' is not recognized` (Windows). List the folder to see the version
   number:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   ls $env:LOCALAPPDATA\Arduino15\packages\arduino\tools\adb\
   ```

   The **Name** column shows a version, such as `32.0.0`.

   <!-- /os -->

   <!-- os: macos -->

   macOS:

   ```bash
   ls ~/Library/Arduino15/packages/arduino/tools/adb/
   ```

   The reply is a version, such as `32.0.0`.

   <!-- /os -->

   <!-- os: linux -->

   Linux:

   ```bash
   ls ~/.arduino15/packages/arduino/tools/adb/
   ```

   The reply is a version, such as `32.0.0`.

   <!-- /os -->

2. **Add that folder to your PATH**, the list of folders your terminal searches for
   commands, with your version in place of `32.0.0`. You do this once:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\adb\32.0.0", "User")
   ```

   This changes the PATH for your Windows account only, and needs no administrator
   rights.

   <!-- /os -->

   <!-- os: macos -->

   macOS:

   ```bash
   echo 'export PATH="$PATH:$HOME/Library/Arduino15/packages/arduino/tools/adb/32.0.0"' >> ~/.zshrc
   ```

   <!-- /os -->

   <!-- os: linux -->

   Linux:

   ```bash
   echo 'export PATH="$PATH:$HOME/.arduino15/packages/arduino/tools/adb/32.0.0"' >> ~/.bashrc
   ```

   <!-- /os -->

   Then **close the terminal and open a new one**: a terminal reads the PATH when it
   starts. In VS Code or Cursor, close and reopen the editor. From now on `adb` works in
   every terminal, and an AI agent (Chapter 9) finds it too.

   > **TO CONFIRM:** the Linux folder and command. The macOS ones were run on a Mac, and
   > the Windows ones on a Windows 11 PC, both with App Lab installed.

3. **Check that `adb` sees the board:**

   ```bash
   adb devices
   ```

   ```text
   List of devices attached
   <serial number>	device
   ```

   One line ending in `device` means the board is connected. In place of
   `<serial number>` you see your board's serial number, a long number that is different
   on every board.

4. **Pass port 2222 to the board:**

   ```bash
   adb forward tcp:2222 tcp:22
   ```

   ```text
   2222
   ```

   If the port is already forwarded, it prints nothing.

5. **Log in:**

   ```bash
   ssh -p 2222 arduino@127.0.0.1
   ```

   `-p 2222` is the port `adb` listens on. `127.0.0.1` means "this computer": `adb` takes
   the connection from there to the board. Use the number, not the name `localhost`: on
   Windows, `ssh` can try `localhost` by its newer IPv6 address, where `adb` isn't
   listening, and fail.

6. The first time you connect, SSH asks whether you trust this computer:

   ```text
   The authenticity of host '[127.0.0.1]:2222 ([127.0.0.1]:2222)' can't be established.
   ED25519 key fingerprint is SHA256:...
   Are you sure you want to continue connecting (yes/no/[fingerprint])?
   ```

   Type `yes` and press Enter.

7. Enter the password, `iloverobots`. Nothing appears on the screen as you type it. That
   is normal.

**Check:** the prompt changes to show the board's name. You are now typing on the Uno Q:

```text
arduino@<boardname>:~$
```

Try a few commands to see where you are:

```bash
hostname        # the board's name
uname -m        # aarch64: a 64-bit Arm processor
pwd             # /home/arduino, your home folder on the board
ls ArduinoApps  # your apps
```

To leave, type `exit`. The board carries on running.

The forward lasts until the cable is unplugged, `adb` restarts or App Lab is closed. If
`ssh` replies
`Connection refused`, run `adb forward tcp:2222 tcp:22` again. Steps 3 to 5 are all you
need each time you sit down: check the board, forward the port, log in.

> **Caution:** Every board answers on the same port of `127.0.0.1`, so SSH sees a different
> board as the same computer with a changed key, and refuses to connect
> (`REMOTE HOST IDENTIFICATION HAS CHANGED`). When you change boards, run
> `ssh-keygen -R "[127.0.0.1]:2222"` on your computer, then log in again.

For a quick look you can also type `adb shell`, which opens a shell on the board as the
`arduino` user with no password. App Lab has the same thing as a button: with the board
selected, the **Connect to the board's shell** button (a terminal icon next to the board
name at the bottom of the window) opens a terminal already logged in to the board. SSH is
still worth setting up: `scp`, in Step 23, needs it.

## Step 22: Run apps from the command line

The board has a command, `arduino-app-cli`, that does what App Lab's buttons do. Log in
first (Step 21) and type these on the board.

1. List your apps:

   ```bash
   arduino-app-cli app list
   ```

   ```text
   Note: 'app list' is now a catalog view. The STATUS column has been removed: use 'app ps' to see the apps running on the board. Example apps are no longer listed by default: use --examples to list them, or --all to list apps and examples together.
   ID                  NAME           ICON
   user:arm            arm            🦾
   user:blink          blink          🔴
   user:gripper-servo  gripper-servo  🤏
   user:homing         homing         🏠
   user:stepper-accel  stepper-accel  📈
   user:stepper-pulses stepper-pulses 👣
   ```

   The first line is a note the command prints every time. The **ID** is what the other
   commands take. Apps you made start with `user:`. The path of the app's folder,
   `/home/arduino/ArduinoApps/blink`, works in place of the ID. To include Arduino's
   example apps, add `--all`.

2. Start one. This compiles the sketch, loads it and starts Python, exactly like the
   **Run** button, and prints the build log as it goes:

   ```bash
   arduino-app-cli app start user:blink
   ```

   ```text
   ...
   ✓ App "blink" started successfully
   ```

   The first start of an app takes longest, because the board compiles the sketch and
   downloads what the app needs. Add `--verbose` to see more of what it is doing.

3. See what is running:

   ```bash
   arduino-app-cli app ps
   ```

   ```text
   ID         STATUS  NAME
   user:blink running blink
   ```

   `app ps` shows only apps that are starting, running, stopping or failed, so with
   nothing running it prints just the header. Add `--all` to include stopped apps.

4. Watch what the **sketch** prints with `Serial`. This is the Serial Monitor tab:

   ```bash
   arduino-app-cli monitor
   ```

   ```text
   Blink 7
   Blink 8
   Blink 9
   ```

   Press **Ctrl+C** to stop watching. The app keeps running.

5. Watch what the **Python** side prints. This is the Python tab:

   ```bash
   arduino-app-cli app logs user:blink --follow
   ```

   Press **Ctrl+C** to stop watching.

6. Stop the app:

   ```bash
   arduino-app-cli app stop user:blink
   ```

   ```text
   ✓ App '"blink" stopped successfully.
   ```

   The stray quotation marks are in the board's message as it prints it.

**Check:** LED 3 blinks while the app is running and stops when you stop it.

The commands you will use most:

| Command | What it does |
|---|---|
| `arduino-app-cli app list` | List your apps |
| `arduino-app-cli app ps` | Show which app is running (`--all` adds stopped apps) |
| `arduino-app-cli app start user:<name>` | Build and start an app |
| `arduino-app-cli app stop user:<name>` | Stop it |
| `arduino-app-cli app restart user:<name>` | Stop and start it again, to run a new version. If it gives up with `app ... is running`, use `stop` and then `start` |
| `arduino-app-cli app logs user:<name> --follow` | Follow the Python output |
| `arduino-app-cli monitor` | Follow the sketch's `Serial` output |
| `arduino-app-cli app new "<name>"` | Create an empty app |
| `rm -r ArduinoApps/<name>` | Delete an app for good. (`app destroy` only clears its build files: the app stays in the list) |
| `arduino-app-cli --help` | Everything else |

> **Caution:** Starting the `arm` app from the command line moves the arm, just as the
> Run button does. Check that the arm is clear before you press Enter.

Only messages printed while `monitor` is attached are shown. If a sketch prints something
once at the start, start `monitor` in a second terminal first, and then start the app.

## Step 23: Edit and copy files

An app is a folder of ordinary text files in `/home/arduino/ArduinoApps/`:

```text
ArduinoApps/blink/
├── app.yaml
├── python/
│   └── main.py
└── sketch/
    ├── sketch.ino
    └── sketch.yaml
```

**To edit a file on the board**, use `nano`, a small text editor that runs in the
terminal:

```bash
nano ArduinoApps/blink/sketch/sketch.ino
```

Make your change, press **Ctrl+O** then Enter to save, and **Ctrl+X** to leave. Then stop
and start the app to run the new version.

**To copy files between your computer and the board**, use `scp`. Run it in a terminal
**on your computer**, not inside the SSH session, with the port forwarded as in Step 21.

Copy a whole app from your computer to the board. This is how to install one of the
example apps from this guide's [`apps/`](apps/) folder:

```bash
scp -P 2222 -r arm arduino@127.0.0.1:ArduinoApps/
```

Copy an app from the board to your computer, to back it up or to commit it to Git:

```bash
scp -P 2222 -r arduino@127.0.0.1:ArduinoApps/arm .
```

`-r` means "the folder and everything in it". Note that `scp` takes the port as a
capital `-P`, where `ssh` takes a small `-p`. Each command asks for the password.

`adb` can copy files too, with no SSH and no password. The same two copies:

```bash
adb push arm /home/arduino/ArduinoApps/
adb pull /home/arduino/ArduinoApps/arm .
```

**Check:** after copying an app to the board, `arduino-app-cli app list` shows it, and so
does App Lab.

> **Caution:** Your apps exist only on the board until you copy them off. Copy your work
> to your computer, and commit it to your team's repository, at the end of every session.

## Step 24: Start an app when the board powers on

An arm that needs a laptop to start it is awkward to demonstrate. One app can be marked
as the **default**:

```bash
arduino-app-cli properties set default user:arm
```

```text
Default app: arm (/home/arduino/ArduinoApps/arm)
```

To see which app is the default, and to clear it:

```bash
arduino-app-cli properties get default
arduino-app-cli properties set default none
```

```text
Default app: arm (/home/arduino/ArduinoApps/arm)
No default app set
```

On a course board, with `blink` as the default, the app was running about 50 seconds
after a restart, with nobody logged in.

> **Caution:** If the default app moves the arm, the arm will move whenever the board is
> powered. Only set a default app that waits for a command before moving.

## Logging in without a password

Typing the password for every `ssh` and `scp` gets tedious. An **SSH key** lets your
computer prove who it is instead.

1. On your computer, make a key if you don't have one. Press Enter at each question to
   accept the defaults:

   ```bash
   ssh-keygen -t ed25519
   ```

2. With the port forwarded (Step 21), copy the public half of the key to the board:

   <!-- os: windows -->

   Windows (PowerShell), which has no `ssh-copy-id`:

   ```powershell
   type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh -p 2222 arduino@127.0.0.1 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
   ```

   <!-- /os -->

   <!-- os: macos linux -->

   macOS and Linux:

   ```bash
   ssh-copy-id -p 2222 arduino@127.0.0.1
   ```

   <!-- /os -->

3. Enter the password one last time.

**Check:** `ssh -p 2222 arduino@127.0.0.1` now logs in without asking for a password.

The key is stored on the board, so it works for every way of logging in to that board,
over the cable or over Wi-Fi. Repeat these steps for each board you use.

## Logging in over Wi-Fi

On a network you control, such as one at home, you can log in without the cable. This
also lets you reach a board that is mounted on the arm, away from your laptop. It does
not work on the university Wi-Fi.

You need the board joined to the Wi-Fi network (App Lab's settings, or setup in
Chapter 5, Step 10), your computer on the **same network**, and the board's **name**,
chosen during setup.

![A laptop and the Uno Q joined through the same Wi-Fi network, with the laptop's terminal logged in to the board over SSH](../../figs/ssh_network/out/ssh_network_web.png)

1. Log in by name:

   ```bash
   ssh arduino@<boardname>.local
   ```

   `<boardname>.local` is the board's address on the local network. SSH asks whether you
   trust the board the first time, as in Step 21.

2. If the name doesn't work, use the board's IP address instead. Log in over the cable
   (Step 21) and run:

   ```bash
   ip -4 -br addr show wlan0
   ```

   ```text
   wlan0            UP             192.168.1.57/24
   ```

   The address is the number before the `/`, here `192.168.1.57`. Connect with it:

   ```bash
   ssh arduino@192.168.1.57
   ```

   Don't use `hostname -I` for this: it lists several internal addresses first, and the
   Wi-Fi address comes near the end.

The address can change when the board reconnects to the network, so check it again if it
stops working. Name lookups can also fail for a while on a network where they normally
work. It happened once while this guide was being tested, and the IP address still
worked. Windows 11 found the board by name when this guide was tested; older versions of
Windows don't always look up `.local` names. If yours can't find the board, use the IP
address.

Over Wi-Fi, `ssh` and `scp` need no port: leave out `-p 2222` and `-P 2222`, and use
`<boardname>.local` or the IP address in place of `127.0.0.1`. For example:

```bash
scp -r arm arduino@<boardname>.local:ArduinoApps/
```

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `adb: command not found`, or on Windows `The term 'adb' is not recognized` | `adb`'s folder isn't on the PATH, or the terminal was open when you added it | Do Step 21, steps 1 and 2, then open a new terminal |
| `adb server version (...) doesn't match this client (...); killing...` | Another copy of `adb` is installed, such as Android's, and the two stop each other's server | Use App Lab's copy: remove the other, or put App Lab's folder first in the PATH |
| `adb devices` lists nothing | Charge-only cable, or the board isn't plugged in | Use a USB-C data cable, the one that works with App Lab |
| `ssh: connect to host 127.0.0.1 port 2222: Connection refused` | The port isn't forwarded: the cable was unplugged, `adb` restarted or App Lab was closed | Run `adb forward tcp:2222 tcp:22` again |
| `banner exchange: Connection to UNKNOWN port -1: Connection refused` (Windows) | The command says `localhost`, and `ssh` tried its IPv6 address, where `adb` doesn't listen | Use `127.0.0.1` in place of `localhost`, as in Step 21 |
| `Connection closed by 127.0.0.1 port 2222` | The board's SSH server is off, because network mode is off | Run `adb shell`, then `arduino-app-cli system network-mode enable` on the board. It asks for the password. Type `exit` and log in again |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` for `[127.0.0.1]:2222` | You switched to another board | Run `ssh-keygen -R "[127.0.0.1]:2222"`, then connect again |
| `Permission denied, please try again` | Wrong password, or the board was set up with a different one | The user is `arduino` and the password is `iloverobots`. If that fails, the board was given another password at setup |
| `Could not resolve hostname <boardname>.local` (Wi-Fi) | The network doesn't pass on `.local` names, the name is wrong, or Windows doesn't look them up | Use the IP address. Check the name in App Lab |
| `Connection timed out` or `No route to host` (Wi-Fi) | Your computer and the board are on different networks, or the network keeps devices apart | Join the same Wi-Fi, or use the USB cable |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` for `<boardname>.local` | The board was re-flashed or renamed since you last connected | Run `ssh-keygen -R <boardname>.local`, then connect again |
| Copying an app off the board warns `remote stat ... failed` (`scp`) or `stat failed` (`adb pull`) for `.cache/.venv/bin/python` | Those files in the app's build folder, `.cache`, are links to a Python that exists only where the board runs the app | Nothing: the app's own files are copied. `scp` ends with an error all the same. Delete the copied `.cache` folder ([Chapter 9, Step 25](electronics-9-laptop.md#step-25-make-a-project-folder)) |
| `app path is not valid: ... no such file or directory` | The app ID is misspelt | Check it with `arduino-app-cli app list` |
| `monitor` shows nothing | The sketch isn't printing, or it printed before you attached | Start `monitor` first, then the app |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Linux | `adb` is in `~/.arduino15/packages/arduino/tools/adb/` | Tested from macOS only |

## Sources

- Arduino, [SSH on the UNO Q](https://docs.arduino.cc/tutorials/uno-q/ssh/): requirements, the login command, finding the IP address.
- Arduino, [ADB on the UNO Q](https://docs.arduino.cc/tutorials/uno-q/adb/): logging in over USB with `adb`. It installs `adb` on its own; this guide uses the copy App Lab already installed, found on a Mac in `~/Library/Arduino15`.
- Arduino, [Manage Apps Using Arduino App CLI](https://docs.arduino.cc/software/app-lab/cli/cli/) and the [command reference](https://docs.arduino.cc/software/app-lab/cli/commands/) (App CLI 0.14): the `arduino-app-cli` commands, app IDs, network mode, the App Lab shell button, `adb push` and `pull`.
- Run on a course board: App CLI 0.14.1 on Debian 13, `adb` 32.0.0 from App Lab, over USB from a Mac. On that board, turning network mode off stopped the SSH server, and SSH over the cable failed until it was turned back on; `app destroy` left the app's folder and its place in `app list`.
- Run on a course board from a Windows 11 PC, in PowerShell 7.7 with Windows' own OpenSSH 9.5 and App Lab's `adb` 32.0.0: `adb` was in `%LOCALAPPDATA%\Arduino15`, the PATH command made it work in new terminals, it needed no driver beyond what App Lab installed (the board also appears as a `USB Serial Device` COM port), and `adb devices`, the forward, `ssh`, `scp` both ways, `adb push` and `pull`, and the key command worked as written. Over Wi-Fi, with the PC and the board on the same network, Windows found `<boardname>.local` (it answered with both an IPv6 and an IPv4 address), and `ssh` and `scp` by name worked. App Lab's **Connect to the board's shell** button opened a terminal logged in as `arduino`. With App Lab open the forward kept working; closing App Lab removed it. Later the same day `ssh -p 2222 arduino@localhost` failed with `banner exchange: ... Connection refused`, with App Lab open or closed: `ssh` tried `[::1]`, where nothing listened, and didn't go on to `127.0.0.1`, which worked. The guide uses `127.0.0.1` since.
