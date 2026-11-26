# Chapter 8: SSH and the command line

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 7: Python control with the Bridge](electronics-7-python.md) · [Electronics guide](electronics-guide.md)

---

The Uno Q's Linux side is a full computer, and you can log in to it from another
computer's terminal with **SSH**. From there you can start and stop apps, watch what they
print, and copy files, without opening App Lab. This is how you work with a board that is
mounted on the arm with no cable to your laptop, and it is how programs later in the
course will be run and debugged.

The commands in this chapter were run on a course Uno Q from a Mac, and the output shown
is what the board printed. Board names and addresses are replaced by placeholders such as
`<boardname>`.

## What you need

- The board has finished its first-time setup in App Lab
  ([Chapter 5, Step 10](electronics-5-app-lab.md#step-10-connect-and-set-up-the-board)).
  Setup joins the board to Wi-Fi and switches SSH on.
- You know the board's **name**, chosen during setup. The username is `arduino` and the
  password is `iloverobots` on every board in the course.
- Your computer and the board are on the **same network**.
- A terminal: **Terminal** on macOS and Linux, **PowerShell** or **Windows Terminal** on
  Windows 10 and 11. All of them include the `ssh` command.

![A laptop and the Uno Q joined through the same Wi-Fi network, with the laptop's terminal logged in to the board over SSH](../../figs/ssh_network/out/ssh_network_web.png)

## Step 21: Log in

1. Open a terminal on your computer.
2. Type this, with your board's name in place of `<boardname>`:

   ```bash
   ssh arduino@<boardname>.local
   ```

   `arduino` is the user on the board. `<boardname>.local` is the board's address on the
   local network.

3. The first time you connect, SSH asks whether you trust this computer:

   ```text
   The authenticity of host '<boardname>.local' can't be established.
   ED25519 key fingerprint is SHA256:...
   Are you sure you want to continue connecting (yes/no/[fingerprint])?
   ```

   Type `yes` and press Enter.

4. Enter the password, `iloverobots`. Nothing appears on the screen as you type it. That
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

### If the name doesn't work

Some networks don't pass on the `.local` names. Use the board's IP address instead.

1. Connect the board by USB and open a shell on it with `adb shell`, as described in
   [Arduino's ADB guide](https://docs.arduino.cc/tutorials/uno-q/adb/). `adb` works over
   the USB cable, so it needs no network. Then run:

   ```bash
   hostname -I
   ```

   The first number in the reply, for example `192.168.1.57`, is the address.

2. Connect with it:

   ```bash
   ssh arduino@192.168.1.57
   ```

The address can change when the board reconnects to the network, so check it again if it
stops working. Name lookups can also fail for a while on a network where they normally
work. It happened once while this guide was being tested, and the IP address still
worked.

## Step 22: Run apps from the command line

The board has a command, `arduino-app-cli`, that does what App Lab's buttons do.

1. List your apps:

   ```bash
   arduino-app-cli app list
   ```

   ```text
   ID                  NAME           ICON
   user:arm            arm            🦾
   user:blink          blink          🔴
   user:gripper-servo  gripper-servo  🤏
   user:homing         homing         🏠
   user:stepper-accel  stepper-accel  📈
   user:stepper-pulses stepper-pulses 👣
   ```

   The **ID** is what the other commands take. Apps you made start with `user:`.

2. Start one. This compiles the sketch, loads it and starts Python, exactly like the
   **Run** button, and prints the build log as it goes:

   ```bash
   arduino-app-cli app start user:blink
   ```

   ```text
   ...
   ✓ App "blink" started successfully
   ```

3. See what is running:

   ```bash
   arduino-app-cli app ps
   ```

   ```text
   ID         STATUS  NAME
   user:blink running blink
   ```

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

**Check:** LED 3 blinks while the app is running and stops when you stop it.

The commands you will use most:

| Command | What it does |
|---|---|
| `arduino-app-cli app list` | List your apps |
| `arduino-app-cli app ps` | Show which app is running |
| `arduino-app-cli app start user:<name>` | Build and start an app |
| `arduino-app-cli app stop user:<name>` | Stop it |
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
**on your computer**, not inside the SSH session.

Copy a whole app from your computer to the board. This is how to install one of the
example apps from this guide's [`apps/`](apps/) folder:

```bash
scp -r arm arduino@<boardname>.local:ArduinoApps/
```

Copy an app from the board to your computer, to back it up or to commit it to Git:

```bash
scp -r arduino@<boardname>.local:ArduinoApps/arm .
```

`-r` means "the folder and everything in it". Each command asks for the password.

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

2. Copy the public half of the key to the board. On macOS and Linux:

   ```bash
   ssh-copy-id arduino@<boardname>.local
   ```

   On Windows, which has no `ssh-copy-id`, run this in PowerShell instead:

   ```powershell
   type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh arduino@<boardname>.local "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
   ```

3. Enter the password one last time.

**Check:** `ssh arduino@<boardname>.local` now logs in without asking for a password.

> **TO CONFIRM:** the Windows command. Key login itself was tested from a Mac, by adding
> the key to `~/.ssh/authorized_keys` on the board.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `Could not resolve hostname <boardname>.local` | The network doesn't pass on `.local` names, or the name is wrong | Use the IP address. Check the name in App Lab |
| `Connection timed out` or `No route to host` | Your computer and the board are on different networks | Join the same Wi-Fi. Guest networks often keep devices apart |
| `Connection refused` | SSH is not switched on | Finish the first-time setup in App Lab |
| `Permission denied, please try again` | Wrong password, or the board was set up with a different one | The user is `arduino` and the password is `iloverobots`. If that fails, the board was given another password at setup |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | The board was re-flashed or renamed since you last connected | Run `ssh-keygen -R <boardname>.local` on your computer, then connect again |
| `app path is not valid: ... no such file or directory` | The app ID is misspelt | Check it with `arduino-app-cli app list` |
| `monitor` shows nothing | The sketch isn't printing, or it printed before you attached | Start `monitor` first, then the app |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Classroom network | Laptops can reach the boards over the classroom Wi-Fi | Depends on the network chosen |
| Windows | `ssh`, `scp` and the key command work as shown in PowerShell | Tested from macOS only |

## Sources

- Arduino, [SSH on the UNO Q](https://docs.arduino.cc/tutorials/uno-q/ssh/): requirements, the login command, finding the IP address.
- Arduino, [Arduino App CLI](https://docs.arduino.cc/software/app-lab/cli/cli/): the `arduino-app-cli` commands.
- Run on a course board: App CLI 0.14.1 on Debian 13.
