# Chapter 9: Working from your laptop

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 8: SSH and the command line](electronics-8-ssh.md) · [Electronics guide](electronics-guide.md)

---

App Lab and SSH both work on the code where it lives: on the board. This chapter keeps
the code on your **laptop** instead. You edit it there, in any editor you like, such as
VS Code, Cursor or a plain text editor, and copy it to the board over the USB cable to
run it. This has several advantages:

- You use the editor you already know.
- Your work is safe on your laptop, even if a board is swapped or reset.
- An **AI coding agent** on your laptop can make changes and run them on the board for
  you (Step 27).

Everything goes over the USB cable, so the board needs no internet. Only the agent needs
the laptop to be online.

> **Coming later:** this chapter will also cover keeping your team's code in Git and
> GitHub, and installing Claude Code and Codex.

## What you need

- `adb` working in your terminal, with the board connected:
  [Chapter 8, Step 21](electronics-8-ssh.md#step-21-log-in-over-the-usb-cable), steps 1
  to 3. This chapter doesn't need SSH.
- An editor. Any editor that can open a folder works.

## Step 25: Make a project folder

1. Make a folder for your team's apps on your laptop, for example `robot-arm`, somewhere
   that is backed up.
2. Put your apps in it, one folder per app:
   - **The guide's apps:** download them from the guide's [`apps/`](apps/) folder on
     GitHub and copy the ones you need, such as `arm` and `blink`, into `robot-arm`.
   - **An app that so far exists only on the board,** such as one you made in App Lab:
     in a terminal in `robot-arm`, copy it from the board, then delete its `.cache`
     folder. On macOS and Linux:

     ```bash
     adb pull /home/arduino/ArduinoApps/<name> .
     rm -rf <name>/.cache
     ```

     On Windows (PowerShell):

     ```powershell
     adb pull /home/arduino/ArduinoApps/<name> .
     Remove-Item -Recurse -Force <name>\.cache
     ```

     `.cache` holds what the board built from the app, about 14 MB for `blink`. It
     belongs to the board, and copying it back could break the app.

3. Open the `robot-arm` folder in your editor (in VS Code and Cursor: **File > Open
   Folder**).

**Check:** each app in the folder has `app.yaml`, `python/main.py` and `sketch/` with
`sketch.ino` and `sketch.yaml`, and no `.cache` folder:

```text
robot-arm/
├── arm/
└── blink/
    ├── app.yaml
    ├── python/
    │   └── main.py
    └── sketch/
        ├── sketch.ino
        └── sketch.yaml
```

> **Caution:** From now on the copy on your laptop is the one that counts. Don't also
> edit the same app in App Lab: the next copy from your laptop replaces those changes.

## Step 26: Edit, copy and run

Open a terminal in the `robot-arm` folder. VS Code and Cursor have one built in
(**Terminal > New Terminal**) that opens there already.

1. In your editor, open `blink/sketch/sketch.ino`, change `Serial.print("Blink ");` to
   `Serial.print("Hello ");`, and save.

2. Copy the app to the board:

   ```bash
   adb push blink /home/arduino/ArduinoApps/
   ```

   ```text
   blink/: 4 files pushed, 0 skipped. 0.4 MB/s (1007 bytes in 0.003s)
   ```

   The board's copy of `blink` is updated in place.

3. Stop the old version and start the new one. Starting builds the app again, which takes
   about a minute:

   ```bash
   adb shell arduino-app-cli app stop user:blink
   adb shell arduino-app-cli app start user:blink
   ```

   ```text
   ✓ App '"blink" stopped successfully.
   ...
   ✓ App "blink" started successfully
   ```

   Stopping an app that isn't running does no harm.

4. Watch what the sketch prints:

   ```bash
   adb shell arduino-app-cli monitor
   ```

   Press **Ctrl+C** to stop watching. For the Python output, use
   `adb shell arduino-app-cli app logs user:blink --follow`.

**Check:** the monitor shows `Hello` followed by the count, instead of `Blink`.

These are the same `arduino-app-cli` commands as in
[Chapter 8, Step 22](electronics-8-ssh.md#step-22-run-apps-from-the-command-line), with
`adb shell` in front so that they run on the board. The loop, for any app:

| To | Run |
|---|---|
| Copy an app to the board | `adb push <name> /home/arduino/ArduinoApps/` |
| Stop it | `adb shell arduino-app-cli app stop user:<name>` |
| Build and start it | `adb shell arduino-app-cli app start user:<name>` |
| Watch the sketch | `adb shell arduino-app-cli monitor` |
| Watch Python | `adb shell arduino-app-cli app logs user:<name> --follow` |

`adb push` adds and replaces files but never deletes them. If you delete or rename a
file on your laptop, delete the old one on the board too, for example
`adb shell rm ArduinoApps/arm/python/old_test.py`.

> **Caution:** Starting the `arm` app moves the arm. Check that it is clear before you
> start it.

## Step 27: Let an AI agent run the loop

An AI coding agent, such as Cursor's agent, Claude Code or Codex, runs on your laptop. It
reads and edits the files in your project folder and runs commands in your terminal, so
it can do Step 26 itself: change the code, copy it, start it, and read what it prints.
It needs to be told how to reach the board, and what the hardware is. Agents look for
those instructions in a file called `AGENTS.md` in the project folder.

1. Copy the guide's starter files, [`laptop-project/AGENTS.md`](laptop-project/AGENTS.md)
   and [`laptop-project/CLAUDE.md`](laptop-project/CLAUDE.md), into `robot-arm`.
   Codex and Cursor read `AGENTS.md`. Claude Code reads `CLAUDE.md`, which contains only
   `@AGENTS.md`, telling it to read that file.
2. Open `AGENTS.md` and replace `<replace this with the full path to adb>` with the full
   path you found in Chapter 8, Step 21, for example
   `/Users/<you>/Library/Arduino15/packages/arduino/tools/adb/32.0.0/adb` on a Mac.
   The agent doesn't know your short name for `adb`.
3. Open your agent in the `robot-arm` folder and ask it:

   ```text
   Change the blink app so that it prints 'Agent' followed by the count instead of
   'Blink', run it on the board, and show me a few lines of what it prints.
   ```

   Agents normally ask your permission before running a command. Read each one before
   you allow it.

**Check:** the agent changes one line of `blink/sketch/sketch.ino`, copies and starts the
app, and shows you what the board printed, such as:

```text
Agent 4
Agent 5
Agent 6
```

The count starts part-way because the agent starts watching a few seconds after the app
starts. The whole request took a few minutes, most of it building the app.

The starter `AGENTS.md` tells the agent:

- where `adb` is, that the board has no internet, and that the laptop's files are the
  ones to edit;
- the commands of Step 26, including how to read the monitor without it running forever
  (`adb shell "(sleep 12) | timeout 10 arduino-app-cli monitor"`);
- to ask you before it starts any app other than `blink`, and to leave the board's system
  and network settings alone;
- the hardware: the pin map, the 3.3 V pins, steps per revolution and joint ratios, the
  libraries, and the Bridge rules from [Chapter 7](electronics-7-python.md).

Add to it as your project grows: what each of your apps does, and the rules your team
wants the agent to follow.

> **Caution:** An agent can start an app that moves the arm. The starter file tells it
> to ask you first, but you are still responsible for what it runs. Read its changes
> before you let it start the `arm` app, keep the arm clear, and be ready to switch off
> the 12 V supply.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `adb: command not found`, or the agent can't find `adb` | The short name isn't set, or the path in `AGENTS.md` is wrong | Set the short name ([Chapter 8, Step 21](electronics-8-ssh.md#step-21-log-in-over-the-usb-cable)). Check the path in `AGENTS.md` |
| `adb: no devices/emulators found` | The board isn't connected, or the cable only carries power | Plug it in with a data cable. Check with `adb devices` |
| `app restart` gives up with `app "<name>" is running` | It sometimes does | Use `app stop`, then `app start` |
| The board runs the old code | The app wasn't copied, or wasn't started again | `adb push` it, then stop and start it |
| A file you deleted is still used on the board | `adb push` doesn't delete files | Delete it on the board with `adb shell rm` |
| `start` fails with a compile error | A mistake in the sketch | Read the start output from the bottom up for a line containing `error` |
| The monitor shows nothing to the agent | It ran `monitor` without holding its input open | Point it to the monitor command in `AGENTS.md` |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Windows | The `adb` commands, and the quoted monitor command in `AGENTS.md`, work in PowerShell | Tested from macOS only |
| Cursor and Codex | They read `AGENTS.md` and follow it as Claude Code did | Only Claude Code was tried |
| App Lab open at the same time | Copying from the laptop doesn't disturb App Lab | Not checked |
| Git and GitHub | | To be written |
| Installing Claude Code and Codex | | To be written |

## Sources

- Arduino, [Agentic AI Development on UNO Q](https://docs.arduino.cc/tutorials/uno-q/ai-coding-agents/): running an agent on the host computer that works on the board through `adb`, with an `AGENTS.md` that tells it so.
- Arduino, [Manage Apps Using Arduino App CLI](https://docs.arduino.cc/software/app-lab/cli/cli/): `adb push` and `pull`, and the app commands.
- Run on a course board from a Mac, over USB with App Lab's `adb` 32.0.0 and App CLI 0.14.1: the copy, stop, start and monitor loop with `blink`, and the agent request in Step 27 with Claude Code and the starter `AGENTS.md`. In that run `app restart` gave up once with `app "blink" is running`, and `app start` then worked.
