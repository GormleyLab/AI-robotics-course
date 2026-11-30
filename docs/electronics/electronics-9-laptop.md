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
- Your team can share the code through **Git and GitHub** (Steps 27–30).
- An **AI coding agent** on your laptop, such as Claude Code or Codex, can make changes
  and run them on the board for you (Steps 31–32).

Everything goes over the USB cable, so the board needs no internet. The laptop needs to
be online for GitHub and for the agent.

## What you need

- `adb` working in your terminal, with the board connected:
  [Chapter 8, Step 21](electronics-8-ssh.md#step-21-log-in-over-the-usb-cable), steps 1
  to 3. This chapter doesn't need SSH.
- An editor. Any editor that can open a folder works.
- For Steps 27–30, your own free [GitHub](https://github.com/) account. Every team member
  needs one.
- For Steps 31–32, your own Claude or ChatGPT account, for the agent you choose
  (Step 31). The course doesn't provide these accounts.

## Step 25: Make a project folder

1. Make a folder for your team's apps on your laptop, called `robot-arm`, in your home
   folder, and go into it:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   mkdir $HOME\robot-arm
   cd $HOME\robot-arm
   ```

   This makes `C:\Users\<you>\robot-arm`. Keep it out of **Documents**, **Desktop** and
   other folders that OneDrive copies to the cloud: OneDrive and Git (Step 28) both try to
   manage the files and get in each other's way. GitHub (Step 29) keeps the backup.

   <!-- /os -->

   <!-- os: macos linux -->

   macOS and Linux:

   ```bash
   mkdir ~/robot-arm
   cd ~/robot-arm
   ```

   <!-- /os -->

2. Put your apps in it, one folder per app:
   - **The guide's apps:** download them from the guide's [`apps/`](apps/) folder on
     GitHub and copy the ones you need, such as `arm` and `blink`, into `robot-arm`.
   - **An app that so far exists only on the board,** such as one you made in App Lab:
     in a terminal in `robot-arm`, copy it from the board, then delete its `.cache`
     folder:

     <!-- os: windows -->

     Windows (PowerShell):

     ```powershell
     adb pull /home/arduino/ArduinoApps/<name> .
     Remove-Item -Recurse -Force <name>\.cache
     ```

     <!-- /os -->

     <!-- os: macos linux -->

     macOS and Linux:

     ```bash
     adb pull /home/arduino/ArduinoApps/<name> .
     rm -rf <name>/.cache
     ```

     <!-- /os -->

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

## Step 27: Install Git and the GitHub CLI

**Git** keeps the history of your project folder: every saved version, who changed what,
and a way back when a change breaks something. **GitHub** keeps a copy online that the
whole team shares. The **GitHub CLI**, `gh`, signs you in to GitHub from the terminal.
Every team member does this step on their own laptop.

1. Install both:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   winget install --id Git.Git -e
   winget install --id GitHub.cli -e
   ```

   `winget` comes with Windows 11 and recent Windows 10. If PowerShell doesn't recognize
   it, download the installers instead: Git from [git-scm.com](https://git-scm.com/) and
   the GitHub CLI from [cli.github.com](https://cli.github.com/). The Git installer asks
   many questions; the defaults are fine.

   <!-- /os -->

   <!-- os: macos -->

   macOS:

   ```bash
   xcode-select --install
   ```

   This installs Apple's command line tools, which include Git. Then install the GitHub
   CLI: `brew install gh` if you have [Homebrew](https://brew.sh/), otherwise the
   installer from [cli.github.com](https://cli.github.com/).

   <!-- /os -->

   <!-- os: linux -->

   Linux (Debian, Ubuntu):

   ```bash
   sudo apt install git
   ```

   For the GitHub CLI, follow the instructions at [cli.github.com](https://cli.github.com/).

   <!-- /os -->

   Then **close the terminal and open a new one**, so that it finds the new commands, and
   check them:

   ```bash
   git --version
   gh --version
   ```

2. Tell Git your name and email, which it writes into every change you save. Use the
   email of your GitHub account:

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

3. Sign in to GitHub:

   ```bash
   gh auth login
   ```

   Answer its questions: **GitHub.com**, **HTTPS**, **Yes** to authenticating Git with
   your GitHub credentials, and **Login with a web browser**. It shows a code, opens
   GitHub in your browser, and asks you to type the code there.

**Check:** `gh auth status` says that you are logged in to github.com with your account.

## Step 28: Put the project in Git

One team member does this, in the project folder from Step 25.

1. Make a file called `.gitignore` in `robot-arm`, with this in it:

   ```text
   # Build files the board makes. They belong on the board, not in Git.
   .cache/
   # Secrets such as API keys.
   .env
   ```

   Git leaves out anything listed here. Later in the course your Python code will need
   an API key for the language model. Keep it in a file called `.env`, never in your
   code: a key pushed to GitHub can be copied and used by anyone who sees it.

2. Start the history and save the first version, which Git calls a **commit**:

   ```bash
   git init -b main
   git add .
   git commit -m "Start the project"
   ```

   ```text
   Initialized empty Git repository in .../robot-arm/.git/
   ...
   ```

**Check:**

```bash
git status
```

```text
On branch main
nothing to commit, working tree clean
```

## Step 29: Share it on GitHub

1. The same team member creates a private repository on GitHub from the folder and
   uploads it:

   ```bash
   gh repo create robot-arm --private --source=. --push
   ```

2. On the repository's page on github.com, open **Settings > Collaborators** and add
   each teammate by their GitHub username. They get an email invitation to accept.
3. Each teammate then downloads their own copy, which Git calls a **clone**, and works
   in it from now on:

   ```bash
   cd ~
   gh repo clone <owner>/robot-arm
   cd robot-arm
   ```

   `<owner>` is the GitHub username of the team member who created the repository.

**Check:** the repository's page on github.com shows your apps and `.gitignore`, with no
`.cache` folders.

The repository belongs to the team member who created it, in their own GitHub account.

## Step 30: Work as a team

Each teammate has a copy of the project on their laptop, and GitHub has the shared one.
Git moves changes between them.

1. **At the start of every session,** get your teammates' changes:

   ```bash
   git pull
   ```

   If someone changed an app, copy it to the board before you run it (Step 26).

2. **When a change works on the board,** save it and share it:

   ```bash
   git add -A
   git commit -m "Home J2 before every move"
   git push
   ```

   The message says what the change does, so your team can find it later. `git status`
   shows what you have changed since the last commit, and `git diff` shows the changes
   line by line.

**Check:** your commit appears on the repository's page on github.com, under
**Commits**.

Two things catch people out:

- `git push` sends your commits to **GitHub**. `adb push` copies an app to the
  **board**. They are not related, and you often need both.
- If `git push` is refused because the remote contains work that you do not have
  locally, a teammate pushed first. Run `git pull`, then `git push` again. If `git pull`
  reports a **conflict**, you and a teammate changed the same lines. Git marks both
  versions in the file between `<<<<<<<` and `>>>>>>>`. Keep the right one, delete the
  markers, then `git add -A` and `git commit`. An AI agent (Step 31) can do this for you,
  and a TA can help.

> **Caution:** Commit before you ask an AI agent for a big change. If the change goes
> wrong, `git restore .` puts every file back as it was at your last commit. (Files the
> agent created stay; delete them yourself.)

## Step 31: Install an AI agent

The course has instructions for two agents. You need one, with your own account; the
course doesn't provide one:

| | Claude Code | Codex |
|---|---|---|
| Made by | Anthropic | OpenAI |
| Account | A paid Claude plan (Pro or higher) or an Anthropic Console account. The free Claude plan doesn't include Claude Code | A ChatGPT account. The Free plan includes Codex, with lower limits than the paid plans |
| Reads | `CLAUDE.md` | `AGENTS.md` |
| In VS Code and Cursor | Anthropic's **Claude Code** extension | OpenAI's **Codex** extension |

**Cursor**, an editor built on VS Code, also has a coding agent of its own and is a
useful choice if you prefer to work in an editor. This guide doesn't cover it.

Claude Code and Codex both run in a terminal, in your project folder. Both ask before
running a command or changing a file, depending on the permission mode you choose.

### Claude Code

1. Install it:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

   You don't need administrator rights. Git for Windows, from Step 27, lets Claude Code
   use Bash on Windows; without it, it uses PowerShell.

   <!-- /os -->

   <!-- os: macos linux -->

   macOS and Linux:

   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```

   <!-- /os -->

2. Open a new terminal and check it:

   ```bash
   claude --version
   ```

3. Start it in your project folder:

   ```bash
   cd ~/robot-arm
   claude
   ```

   The first time, it asks you to log in, in your browser.

The bottom of Claude Code's screen shows its **permission mode**. **Shift+Tab** changes
it. Use a mode that asks before it runs commands while you work with the arm.

### Codex

1. Install it:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```

   `-ExecutionPolicy ByPass` lets this one install script run. It doesn't change your
   Windows settings.

   <!-- /os -->

   <!-- os: macos linux -->

   macOS and Linux:

   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```

   <!-- /os -->

   Then open a new terminal.

2. Start it in your project folder:

   <!-- os: windows -->

   Windows (PowerShell):

   ```powershell
   cd ~/robot-arm
   adb start-server
   codex
   ```

   <!-- /os -->

   <!-- os: macos linux -->

   macOS and Linux, with network access switched on in its sandbox:

   ```bash
   cd ~/robot-arm
   codex -c sandbox_workspace_write.network_access=true
   ```

   <!-- /os -->

   The first time, choose **Sign in with ChatGPT**.

Codex runs commands in a **sandbox** that limits what they can reach. `adb` talks to its
own server, a program running in the background on your laptop, through a network
connection. On macOS the sandbox blocks that connection, so every `adb` command fails with
`Operation not permitted`; the `-c` setting allows it. On Windows the sandbox lets `adb`
reach a server that is already running, but `adb` can't start one from inside it: it
fails with `failed to start daemon`. `adb start-server` starts the server outside Codex,
and it keeps running until you restart the laptop. **/permissions** inside Codex chooses
what it may do without asking.

**Check:** the agent starts in `robot-arm` and answers when you ask it what the folder
contains.

## Step 32: Let the agent run the loop

The agent reads and edits the files in your project folder and runs commands, so it can
do Step 26 itself: change the code, copy it, start it, and read what it prints. It needs
to be told how to reach the board, and what the hardware is.

1. Copy the guide's starter files,
   [`laptop-project/AGENTS.md`](laptop-project/AGENTS.md) and
   [`laptop-project/CLAUDE.md`](laptop-project/CLAUDE.md), into `robot-arm`. Codex reads
   `AGENTS.md`. Claude Code reads `CLAUDE.md`, which contains only `@AGENTS.md`, telling
   it to read that file.
2. Commit them, so your teammates' agents get them too:

   ```bash
   git add AGENTS.md CLAUDE.md
   git commit -m "Add instructions for AI agents"
   git push
   ```

3. Start your agent in `robot-arm` (Step 31) and ask it:

   ```text
   Change the blink app so that it prints 'Agent' followed by the count instead of
   'Blink', run it on the board, and show me a few lines of what it prints.
   ```

   Read each command before you allow it.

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

- where App Lab keeps `adb` on each system, so it finds it on your laptop;
- that the board has no internet, that the laptop's files are the ones to edit, and to
  leave Git alone unless you ask;
- the commands of Step 26, including how to read the monitor without it running forever
  (`adb shell "(sleep 12) | timeout 10 arduino-app-cli monitor"`);
- to ask you before it starts any app other than `blink`, and to leave the board's system
  and network settings alone;
- the hardware: the pin map, the 3.3 V pins, steps per revolution and joint ratios, the
  libraries, and the Bridge rules from [Chapter 7](electronics-7-python.md).

Add to it as your project grows: what each of your apps does, and the rules your team
wants the agent to follow. Commit it after each change.

> **Caution:** An agent can start an app that moves the arm. The starter file tells it
> to ask you first, but you are still responsible for what it runs. Read its changes
> before you let it start the `arm` app, keep the arm clear, and be ready to switch off
> the 12 V supply.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `adb: command not found`, or on Windows `The term 'adb' is not recognized` | `adb`'s folder isn't on the PATH | Add it ([Chapter 8, Step 21](electronics-8-ssh.md#step-21-log-in-over-the-usb-cable)), then open a new terminal |
| `adb: no devices/emulators found` | The board isn't connected, or the cable only carries power | Plug it in with a data cable. Check with `adb devices` |
| A copy stops halfway, and then `adb` finds no devices | The USB connection to the board dropped. It comes back by itself within a few seconds | Run `adb devices` until the board is listed, then run the copy again. If App Lab is open, close and reopen it |
| App Lab shows **Failed** when you click Stop, or its Serial Monitor stays empty | App Lab lost its connection to the board, for example when the USB connection dropped | Close App Lab and open it again |
| `app restart` gives up with `app "<name>" is running` | It sometimes does | Use `app stop`, then `app start` |
| The board runs the old code | The app wasn't copied, or wasn't started again | `adb push` it, then stop and start it |
| A file you deleted is still used on the board | `adb push` doesn't delete files | Delete it on the board with `adb shell rm` |
| `start` fails with a compile error | A mistake in the sketch | Read the start output from the bottom up for a line containing `error` |
| `git status` lists `.cache` folders | `.gitignore` is missing or misspelt | Make it as in Step 28. The name starts with a dot |
| `git push` is refused | A teammate pushed first | `git pull`, then `git push` |
| `git commit` asks who you are | Git doesn't know your name and email | Do Step 27, step 2 |
| `claude` or `codex`: command not found, or `not recognized` on Windows | The terminal was open during the install | Open a new terminal |
| Windows: `winget` is not recognized | An older Windows 10 | Use the installers from git-scm.com and cli.github.com (Step 27) |
| Windows: Git reports files it can't lock or that changed by themselves | The project is in a folder that OneDrive syncs | Clone it again into `C:\Users\<you>\robot-arm` (Step 25) |
| Codex: `adb` fails with `Operation not permitted` (macOS) | Its sandbox blocks network access | Start Codex with `-c sandbox_workspace_write.network_access=true` (Step 31) |
| Codex: `adb` fails with `failed to start daemon` (Windows) | `adb`'s server isn't running, and Codex's sandbox can't start it | Run `adb start-server` in a terminal outside Codex, then ask again (Step 31) |
| The monitor shows nothing to the agent | It ran `monitor` without holding its input open | Point it to the monitor command in `AGENTS.md` |

## Sources

- Arduino, [Agentic AI Development on UNO Q](https://docs.arduino.cc/tutorials/uno-q/ai-coding-agents/): running an agent on the host computer that works on the board through `adb`, with an `AGENTS.md` that tells it so.
- Arduino, [Manage Apps Using Arduino App CLI](https://docs.arduino.cc/software/app-lab/cli/cli/): `adb push` and `pull`, and the app commands.
- Anthropic, Claude Code [setup](https://code.claude.com/docs/en/setup) and [quickstart](https://code.claude.com/docs/en/quickstart): install commands, the accounts that include Claude Code, logging in; [memory](https://code.claude.com/docs/en/memory): `CLAUDE.md` and importing `AGENTS.md`. Read 27 November 2026.
- OpenAI, [Codex CLI](https://learn.chatgpt.com/docs/codex/cli), [pricing](https://learn.chatgpt.com/docs/pricing) and [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md): install commands, signing in, the plans that include Codex, how it reads `AGENTS.md`. Read 27 November 2026.
- GitHub CLI manual, [`gh auth login`](https://cli.github.com/manual/gh_auth_login) and [`gh repo create`](https://cli.github.com/manual/gh_repo_create).
- Run on a course board from a Mac, over USB with App Lab's `adb` 32.0.0 and App CLI 0.14.1:
  - the copy, stop, start and monitor loop with `blink`;
  - the agent request in Step 32 with Claude Code (in that run `app restart` gave up once with `app "blink" is running`, and `app start` then worked);
  - the starter `AGENTS.md` with no path filled in: Claude Code found App Lab's `adb` and listed the board's apps;
  - Codex CLI 0.169.0: `adb` failed with `Operation not permitted` in its default sandbox and in `workspace-write`, and worked with `-c sandbox_workspace_write.network_access=true`. The same setting in the project's `.codex/config.toml` was not picked up, so Step 31 gives it on the command line;
  - the `.gitignore` and first commit of Step 28, in a scratch folder. `gh repo create` was not run, so as not to create a repository.
- Run on a course board from a Windows 11 PC, in PowerShell 7.7 with the same `adb`: Step 25's `adb pull` and `Remove-Item` with `blink`, and Step 26's copy, stop, start and monitor loop. The starter `AGENTS.md`'s monitor command printed the sketch's `Hello` lines; a plain `adb shell arduino-app-cli monitor` started from a script with no input printed nothing. With App Lab open on `blink`, the loop worked and App Lab kept up: its editor showed the copied change, its Serial Monitor showed the new output, and its Stop and Run buttons worked. Twice that day the USB connection dropped in the middle of copying `blink` with its 14 MB `.cache`, and came back by itself; once the board restarted. After the drop App Lab could no longer stop the app or show its output, until it was closed and opened again. The Windows `winget` installs and the Claude Code installer were not run, because those tools were already installed on that PC.
- Codex CLI 0.172.0 on the same Windows PC, installed with the PowerShell command in Step 31, in its `workspace-write` sandbox: the sandbox refused writes outside the project folder and connections to the internet. With `adb`'s server already running, `adb devices`, `adb push` and the starter `AGENTS.md`'s monitor command worked, with or without `-c sandbox_workspace_write.network_access=true` (which Codex accepted). With no server running, `adb` failed with `failed to start daemon` with or without the setting, and worked after `adb start-server` outside Codex.
