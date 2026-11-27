# Chapter 5: App Lab: set up and first app

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 4: Wiring the arm](electronics-4-wiring.md) · [Electronics guide](electronics-guide.md) · [Chapter 6: Programming the motors →](electronics-6-programming.md)

---

The Uno Q is programmed with **Arduino App Lab**. This chapter installs it, sets up the
board for the first time, and runs a first program that blinks an LED. Nothing in this
chapter moves a motor, so you can do it with a bare board, or with the shield fitted and
the 12 V supply off.

> **TO CONFIRM:** the menu and button names in this chapter follow Arduino's
> documentation for App Lab 1.0. They have not been checked click by click, and the
> chapter has no screenshots yet. Everything that happens on the board (the app's files,
> build times, what the program prints) was tested on a course Uno Q.

## What App Lab is

On a classic Arduino you write one sketch and upload it. The Uno Q has two processors, so
its programs come in two parts, and App Lab bundles them into an **app**:

![An App Lab app as a folder: app.yaml holds the name and icon, python/main.py runs on Linux, sketch/sketch.ino runs on the microcontroller, and sketch/sketch.yaml lists the sketch's libraries](../../figs/app_structure/out/app_structure_web.png)

| File | Runs on | Needed? |
|---|---|---|
| `sketch/sketch.ino` | Microcontroller | Only if the app uses the pins |
| `sketch/sketch.yaml` | | Lists the sketch's libraries. App Lab writes it for you |
| `python/main.py` | Linux | Always |
| `app.yaml` | | The app's name and icon. App Lab writes it for you |

When you click **Run**, App Lab compiles the sketch, loads it onto the microcontroller,
and starts the Python script. Both keep running until you click **Stop**.

Your apps are stored **on the board**, in `/home/arduino/ArduinoApps/`, not on your
laptop. Whichever computer you connect, the apps are there.

## Three ways to work

| | Connected (USB) | Network | Single-board computer (SBC) |
|---|---|---|---|
| App Lab runs on | Your laptop | Your laptop | The Uno Q itself |
| Connection | USB-C cable | Wi-Fi, same network as the board | None: a screen, keyboard and mouse plug into the board |
| Use it when | First setup, and most of the time | The board is on the arm and you don't want a cable to it | You have no laptop to hand |
| Needs | App Lab installed | App Lab installed, board already on Wi-Fi | A powered USB-C hub, an HDMI screen, a keyboard, a mouse |

Start with the USB connection. Steps 9 to 13 use it. The other two are described at the
[end of the chapter](#working-over-the-network).

## Step 9: Install App Lab

1. Go to the Arduino software page, [arduino.cc/en/software](https://www.arduino.cc/en/software/),
   and download **Arduino App Lab** for your computer.
2. Install it:
   - **Windows 10 or 11:** run the installer. If Windows asks whether to allow
     `mdns-discovery.exe` through the firewall, allow it. App Lab uses it to find the
     board.
   - **macOS:** open the `.dmg` and drag App Lab into Applications.
   - **Linux:** follow [Arduino's Linux instructions](https://docs.arduino.cc/software/app-lab/setup/linux/),
     which include one extra package and a rules file for USB access.

**Check:** App Lab opens and shows a screen asking you to connect a board.

## Step 10: Connect and set up the board

**Parts:** Uno Q, USB-C cable.

1. Plug the Uno Q into your computer with the USB-C cable. The LED matrix shows the
   Arduino logo while Linux starts. **Wait about a minute.**
2. In App Lab, select the board when it appears.
3. The first time a board is connected, App Lab asks a few questions:
   - **Keyboard layout and board name.** The name identifies the board on the network.
     Choose something short and unique to your team, in lower-case letters with no
     spaces, such as `team3arm`. You will type it again in
     [Chapter 8](electronics-8-ssh.md).
   - **Wi-Fi network and password.** The board needs the internet to download libraries.
     The university Wi-Fi doesn't work for this, so join the board to a **phone
     hotspot**, as students did in Spring 2026. Use the hotspot's name and password, and
     turn the hotspot on whenever the board needs to download something.
   - **Linux password.** This is the password of the board's `arduino` user. **Set it to
     `iloverobots`**, the password every board in the course uses, so that any teammate
     or TA can log in to any board. You need it for network mode, for SSH and for SBC
     mode.
   - **Arduino account.** Optional. You can skip it.
4. If App Lab offers updates, install them. This can take several minutes. Don't unplug
   the board while it updates.

**Check:** App Lab shows its main screen, with **Apps** in the sidebar on the left.

The board only needs the hotspot to download libraries and updates. Everything else,
including running apps and logging in with SSH, goes over the USB cable
([Chapter 8](electronics-8-ssh.md)).

## Step 11: Create the blink app

1. Click **Apps** in the left sidebar.
2. Click **Create new App +** and choose **Create new App**. Name it `blink`.
3. App Lab creates the app with an empty sketch and a short Python file. Open
   `sketch/sketch.ino` and replace its contents with:

<!-- code: apps/blink/sketch/sketch.ino -->
```cpp
/*
 * blink: the first app.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * Blinks the red channel of RGB LED 3 and counts on the Serial Monitor.
 * The Uno Q's LEDs are active low: LOW turns one on, HIGH turns it off.
 */

int count = 0;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);     // LED_BUILTIN is LED 3, red
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);   // on
  delay(500);
  digitalWrite(LED_BUILTIN, HIGH);  // off
  delay(500);

  count++;
  Serial.print("Blink ");
  Serial.println(count);
}
```

4. Leave `python/main.py` as App Lab made it. Every app needs that file, even when the
   sketch does all the work.

What the sketch does:

- **`setup()`** runs once when the sketch starts. It makes the LED's pin an output and
  starts `Serial`.
- **`loop()`** then runs over and over. It turns the LED on, waits half a second, turns it
  off, waits half a second, and prints a line.
- **`LOW` turns the LED on.** The Uno Q's LEDs are wired the opposite way round from a
  classic Arduino's ([Chapter 3](electronics-3-uno-q.md#the-on-board-leds)).
- **`Serial.println`** sends text to App Lab. On the Uno Q, what the sketch prints travels
  over the Bridge to the Linux side, and App Lab shows it in the Serial Monitor tab.

## Step 12: Run it

1. Click the **Run** button (▶).
2. Wait. The first run of a new app takes about **two minutes**: App Lab compiles the
   sketch, loads it onto the microcontroller, and prepares Python. Later runs take under
   a minute.
3. Open the **Serial Monitor** tab in the console at the bottom of the window.

**Check:** LED 3 on the board blinks red once a second, and the Serial Monitor counts:

```text
Blink 1
Blink 2
Blink 3
```

The console has four tabs. You will use the first three:

| Tab | Shows |
|---|---|
| App launch | The compile and upload log. Look here when an app won't start |
| Python | Whatever `main.py` prints |
| Serial Monitor | Whatever the sketch prints with `Serial` |
| Brick logs | Logs from add-ons called Bricks, which this guide doesn't use |

## Step 13: Change it

1. Click **Stop**.
2. In the sketch, change both `delay(500)` lines to `delay(100)`.
3. Change `LED_BUILTIN` to `LED3_G` everywhere it appears in the code (three places).
4. Click **Run** again.

**Check:** the LED now blinks green, five times a second.

You have now been round the whole cycle: edit, run, watch, stop. Every program in the rest
of the guide is made the same way.

## Adding a library

A library is code someone else wrote that your sketch can use. The motor programs in
[Chapter 6](electronics-6-programming.md) need two.

1. Open the app's sketch.
2. Click the **Add sketch library** button. Its icon is an open book with a plus sign.
3. Search for the library by name, for example `AccelStepper`, and click **Install**.

Things to know:

- **Libraries are installed per app.** A library added to one app is not available in
  another. Add it again there.
- **The board must be online**, because it downloads the library itself.
- App Lab records the library in `sketch/sketch.yaml`. You don't edit that file by hand.
- **This is not the Arduino IDE.** Tutorials that say *Sketch → Include Library → Manage
  Libraries* are describing a different program.

The two libraries this guide uses:

| Library | Used for | Version tested |
|---|---|---|
| AccelStepper | Stepper motors with acceleration | 1.64.0 |
| Arduino_HardwareServo | The gripper servo | 0.0.1 |

## Working over the network

Once the board has joined a Wi-Fi network (Step 10), you don't need the USB cable to
program it. The board only needs power.

1. Power the Uno Q from a USB-C charger.
2. Connect your laptop to the **same Wi-Fi network** as the board. In class that means
   the same phone hotspot. (**TO CONFIRM:** not yet tried on a hotspot.)
3. Open App Lab. The board appears in the list as a network device. Select it and enter
   the Linux password, `iloverobots`.

If the board doesn't appear, the network may be blocking the discovery messages the two
use to find each other. Go back to the USB cable.

## Working on the board itself (SBC mode)

The Uno Q is a complete Linux computer. With a screen, keyboard and mouse attached, it
runs App Lab itself and needs no laptop.

You need:

- A **USB-C hub with its own power input**. The Uno Q doesn't power the hub: the hub
  powers the Uno Q.
- A 5 V, 3 A USB-C power supply, plugged into the hub.
- An HDMI screen, a USB keyboard and a USB mouse, plugged into the hub.
- A board with **4 GB** of memory. Arduino doesn't recommend the 2 GB board for this.

Then:

1. Connect the screen, keyboard, mouse and power supply to the hub.
2. Plug the hub into the Uno Q's USB-C port.
3. Wait for the Linux desktop and log in as `arduino` with the password `iloverobots`.
4. Open **Arduino App Lab** from the desktop. It works the same way as on a laptop, and
   your apps are already there.

> **TO CONFIRM:** SBC mode has not been tried on a course board. Arduino lists some hubs
> as incompatible, including Apple's, so the course's hub needs testing.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| App Lab doesn't find the board over USB | Linux is still starting, or the cable only carries power | Wait a minute. Try another USB-C cable |
| The app won't start | A compile error in the sketch | Read the **App launch** tab from the bottom up for a line containing `error` |
| `fatal error: SomeLibrary.h: No such file or directory` | The library hasn't been added to this app | Add it with **Add sketch library** |
| The app runs but the Serial Monitor is empty | `Serial.begin(115200)` is missing from `setup()`, or the wrong console tab is open | Add it. Open the **Serial Monitor** tab, not **Python** |
| The LED is on when you expect it off | The LEDs are active low | `LOW` is on, `HIGH` is off |
| A library won't install | The board is not online | Turn on the phone hotspot. Check the board's Wi-Fi in App Lab's settings |
| The board doesn't appear in network mode | Different network, or the network blocks discovery | Use the USB cable |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Button and menu names | As in Arduino's App Lab documentation | Not checked click by click, and no screenshots yet |
| SBC mode | Works with the course's USB-C hub and a 4 GB board | Not tried |
| Network mode | A laptop on the same phone hotspot as the board can find it | Not tried on a hotspot |

## Sources

- Arduino, [Setup Arduino App Lab](https://docs.arduino.cc/software/app-lab/setup/overview/): Connected and SBC modes, and the install pages for [Windows](https://docs.arduino.cc/software/app-lab/setup/windows/) (`mdns-discovery.exe`), [macOS](https://docs.arduino.cc/software/app-lab/setup/macos/), [Linux](https://docs.arduino.cc/software/app-lab/setup/linux/) and [SBC mode](https://docs.arduino.cc/software/app-lab/setup/standalone/).
- Arduino, [Connect, Configure, and Update boards](https://docs.arduino.cc/software/app-lab/configure/config/): the setup questions, and that the Linux password is needed for network mode, SSH and SBC mode.
- Arduino, [Network Configuration](https://docs.arduino.cc/software/app-lab/configure/network-configuration/): the setup accepts WPA/WPA2 Personal networks, which a phone hotspot is, but not WPA2-Enterprise or networks with a login page.
- Arduino, [Using Arduino App Lab](https://docs.arduino.cc/software/app-lab/getting-started/quickstart/) and [Develop Apps](https://docs.arduino.cc/software/app-lab/apps/develop-apps/): creating, running and changing an app, and adding a sketch library.
- Arduino, [UNO Q user manual](https://docs.arduino.cc/tutorials/uno-q/user-manual/): the board's LEDs.
