# Chapter 4: Wiring the arm

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 3: The Arduino Uno Q](electronics-3-uno-q.md) · [Electronics guide](electronics-guide.md) · [Chapter 5: App Lab: set up and first app →](electronics-5-app-lab.md)

---

This chapter connects the four stepper motors, the limit switches and the gripper servo to
the Arduino Uno Q. Everything goes through one board, the **CNC Shield V3**, which plugs
onto the Uno Q and carries the four A4988 drivers.

> **TO CONFIRM:** this chapter was written from the datasheets and from published drawings
> of the CNC Shield V3. The diagrams are schematic and not to scale. It has not yet been checked against a wired course arm. Items that
> need a bench check are marked, and they are collected in [Open items](#open-items) at
> the end.

## Safety rules

Read these before you touch anything. Each one protects a part that is easy to destroy.

1. **Switch the 12 V supply off before you plug in or unplug a motor.** Unplugging a
   motor from a powered driver can destroy the driver.
2. **Check the direction of each driver before powering it.** A driver fitted backwards
   is destroyed at once.
3. **Check the polarity of the 12 V supply at the screw terminal.** The shield has no
   protection against a reversed supply.
4. **12 V goes only to the shield's screw terminal.** Never to the Uno Q, a servo, or a
   header pin.
5. **Set the current limit before connecting a motor.**
6. **Keep fingers, hair and cables out of the arm when the 12 V supply is on.**

## The CNC Shield V3

![The CNC Shield V3 from above, showing the four driver sockets, the motor connectors, the 12 V screw terminal, the endstop pins and which Arduino pin each one uses](../../figs/shield_pinmap/out/shield_pinmap_web.png)

The shield was designed for small CNC machines, so its labels say **X**, **Y**, **Z** and
**A** (axes) and "endstop" (limit switch). On the arm they mean:

| Shield label | Arm | Arduino pins |
|---|---|---|
| X driver socket and motor pins | Joint 1, waist | STEP D2, DIR D5 |
| Y driver socket and motor pins | Joint 2, shoulder | STEP D3, DIR D6 |
| Z driver socket and motor pins | Joint 3, elbow | STEP D4, DIR D7 |
| A driver socket and motor pins | Joint 4, wrist | STEP D12, DIR D13 |
| EN | Enable for all four drivers, low = on | D8 |
| X endstop pins (X+ and X− are the same pin) | Gripper servo signal | D9 |
| Y endstop pins | Joint 1 limit switch | D10 |
| Z endstop pins | Joint 2 limit switch | D11 |
| Abort | Joint 3 limit switch | A0 |
| Hold | Joint 4 limit switch | A1 |
| Screw terminal, + and − | 12 V motor supply | none |

What the shield does for you:

- It connects each driver's STEP and DIR pins to the Arduino pins in the table.
- It connects each driver's motor outputs to a four-pin motor connector beside it.
- It feeds 12 V from the screw terminal to all four drivers, with a capacitor beside each
  one to absorb voltage spikes.
- It feeds the drivers' logic supply from the Arduino's 5V pin.
- It joins every driver's RESET pin to its SLEEP pin.

## Parts

| Part | Qty | Notes |
|---|---|---|
| Arduino Uno Q | 1 | |
| CNC Shield V3 | 1 | |
| A4988 driver with heat sink | 4 | |
| NEMA 17 stepper, 48 mm, 2 A | 3 | Joints 1 to 3 |
| NEMA 17 pancake stepper, 1 A | 1 | Joint 4 |
| MG996R servo | 1 | Gripper |
| Roller-lever micro switch | 4 | One per joint |
| 12 V supply | 1 | Motor power |
| 5 to 6 V supply | 1 | Servo power |
| USB-C cable | 1 | Uno Q power and programming |
| Jumper caps (come with the shield) | 6 | |
| Jumper wires, hookup wire | | |

**Tools:** a multimeter, and a small screwdriver for the trimmers. A ceramic or plastic
screwdriver is safest. With a metal one, take care not to touch anything but the trimmer.

## Step 1: Set the jumpers

**Parts:** shield, 6 jumper caps. Do this before any driver is fitted, because the
microstep jumpers are underneath the drivers.

![The three pairs of microstep pins under a driver socket with a jumper cap on the middle pair, and the two fourth-axis jumpers](../../figs/shield_jumpers/out/shield_jumpers_web.png)

1. Under each of the four driver sockets there are three pairs of pins, side by side.
   They are usually printed **M0**, **M1** and **M2**, and they connect to the driver's
   MS1, MS2 and MS3 in that order. A jumper cap on a pair sets that pin **high**.
2. On **each of the four** sockets, fit **one jumper cap on the middle pair (M1, which is
   MS2)**. Leave
   the other two pairs open. This sets quarter-step mode: 800 pulses per motor revolution.
3. Find the two pairs of pins marked **D12** and **D13**, in the block of jumper pins
   beside the driver sockets. Fit a jumper cap on each. This gives the A socket its own
   STEP (D12) and DIR (D13) pins. Without them the fourth driver gets no signals.
4. Leave the **EN/GND** pair open. A cap there would force the drivers on all the time, so
   the program couldn't switch them off.

**Check:** four caps on MS2 positions, one on D12, one on D13, none anywhere else.

> **TO CONFIRM:** on the course's shield, that the microstep pairs are printed M0, M1, M2
> and connect to MS1, MS2, MS3 in that order, and which pair of the fourth-axis block is
> D12 and which is D13. After Step 8, the test is simple: a motor that turns four times
> too far or not far enough has the wrong microstep jumper.

## Step 2: Fit the shield and the drivers

**Parts:** Uno Q (unplugged), shield, 4 drivers, 4 heat sinks.

![An A4988 driver above its socket: the right way round, its EN pin goes into the hole marked EN; turned half a turn, the EN pin is at the wrong corner and a logic pin sits on the 12 V hole](../../figs/driver_orientation/out/driver_orientation_web.png)

1. With nothing powered, line the shield's pins up with the Uno Q's headers and press it
   down evenly. Every pin must be in a hole, with none bent outside the header.
2. If the drivers' heat sinks are not on yet, peel the backing and press one onto the
   black chip on each driver. It must not touch any of the pins.
3. Look at the labels printed on the shield beside a socket. One corner is marked **EN**.
   Find the pin marked **EN** (or **ENABLE**) on the underside of a driver.
4. Fit the driver so that **its EN pin goes into the hole marked EN**. All sixteen pins
   must be in the socket, with none overhanging the end.
5. Repeat for all four sockets. All four drivers face the same way.

**Check:** look at each driver again before going on. The trimmers should all be at the
same end, and each EN pin at the corner marked EN.

> **Caution:** A driver that is turned round, or shifted along by one pin, connects 12 V
> to its logic pins. It is destroyed the moment the supply is switched on, and it can take
> the Uno Q with it.

> **TO CONFIRM:** that the shield seats fully on the Uno Q and clears the parts on top of
> the board.

## Step 3: Set the current limits

**Parts:** multimeter, small screwdriver. **The 12 V supply is off and no motor is
connected.**

The current limit is set by a reference voltage, VREF, on each driver
([Chapter 1](electronics-1-steppers.md#current-limiting)). You set VREF with the
trimmer and measure it with the multimeter.

1. Read the value of the current-sense resistors on your drivers. They are the two small
   black parts near the motor-output pins, and they are marked:

   | Marking | R<sub>S</sub> |
   |---|---|
   | R050 | 0.05 Ω |
   | R068 | 0.068 Ω |
   | R100 | 0.1 Ω |

2. Find the VREF you need. VREF = 8 × R<sub>S</sub> × current limit.

   | Driver socket | Motor | Current limit | VREF if R050 | VREF if R068 | VREF if R100 |
   |---|---|---|---|---|---|
   | X, Y, Z (joints 1 to 3) | 2 A motor | 1.0 A | 0.40 V | 0.54 V | 0.80 V |
   | A (joint 4) | 1 A pancake motor | 0.8 A | 0.32 V | 0.44 V | 0.64 V |

3. Plug the USB-C cable into the Uno Q. This powers the drivers' logic, which is all the
   measurement needs.
4. Set the multimeter to DC volts. Hold the black probe on a **GND** pin of the shield.
5. Touch the red probe to the **metal top of the trimmer** on the first driver. The
   reading is VREF.
6. Turn the trimmer a little and measure again. Small movements make a large difference,
   so turn it a few degrees at a time, until VREF is within 0.02 V of the value you need.
7. Repeat for the other three drivers. Remember that the A socket has a different value.
8. Unplug the USB-C cable.

**Check:** write the four VREF values down. All four are within 0.02 V of the table.

The limit for joints 1 to 3 is 1.0 A although the motors are rated for 2 A. The A4988
can't carry 2 A without a fan, and 1.0 A keeps the driver within what its heat sink can
handle.

> **TO CONFIRM:** that 1.0 A and 0.8 A give enough torque on the built arm without the
> drivers overheating, and which way the trimmer turns to raise VREF on the course's
> drivers.

## Step 4: Connect the motors

**Parts:** 4 motors with their cables. **The 12 V supply is off.**

Each motor has four wires in two pairs. Each pair is one coil. The shield's four-pin
motor connector expects one coil on the first two pins and the other coil on the last
two.

1. **Find the pairs.** Set the multimeter to resistance (or continuity). Two wires that
   belong to the same coil show a few ohms between them. Two wires from different coils
   show no connection. On the course's motors the pairs are usually black with green and
   red with blue, but measure to be sure.
2. Check that the connector on the cable has the pairs side by side: one pair on pins 1
   and 2, the other on pins 3 and 4. If a pair is split across the middle, the motor will
   buzz and not turn.
3. Plug each motor into the four-pin connector beside its driver:

   | Motor | Shield connector |
   |---|---|
   | Joint 1, waist | X |
   | Joint 2, shoulder | Y |
   | Joint 3, elbow | Z |
   | Joint 4, wrist (pancake) | A |

**Check:** each connector is fully seated and each motor is on the right socket. Follow
each cable from the motor to the shield with your finger.

A plug fitted the other way round is not a fault. The motor just turns the opposite way,
and you can correct that in the program.

## Step 5: Connect the limit switches

**Parts:** 4 micro switches, two-wire leads.

A limit switch tells the program that a joint has reached a known position. The arm uses
it for **homing** ([Chapter 6](electronics-6-programming.md)).

The switch has three terminals: **COM** (common), **NO** (normally open) and **NC**
(normally closed). COM is connected to NC while the lever is free, and to NO while it is
pressed.

![A micro switch wired normally closed: COM to ground and NC to the input pin, so the pin reads low until the lever is pressed or a wire comes off](../../figs/limit_switch_wiring/out/limit_switch_wiring_web.png)

1. On each switch, connect one wire to **COM** and one to **NC**. Leave **NO** empty.
2. Connect the two wires to the two pins of the header for that joint. One pin of each
   pair is the signal and the other is ground. A switch works either way round, so it
   doesn't matter which wire goes on which.

   | Switch | Shield header | Arduino pin |
   |---|---|---|
   | Joint 1 | Y endstop (Y+ or Y−) | D10 |
   | Joint 2 | Z endstop (Z+ or Z−) | D11 |
   | Joint 3 | Abort | A0 |
   | Joint 4 | Hold | A1 |

Wired this way, the program turns on a pull-up resistor inside the Uno Q, and the pin
reads:

| Switch | Pin reads | Meaning |
|---|---|---|
| Lever free | **LOW** | The switch connects the pin to ground |
| Lever pressed | **HIGH** | The switch opens and the pull-up pulls the pin high |
| A wire has come off | **HIGH** | Same as pressed |

That last row is the reason for using the normally closed contact. A broken wire looks
like a pressed switch, so the joint stops. With the normally open contact, a broken wire
would look like a switch that is never pressed, and the joint would drive into its end
stop.

**Check:** with the multimeter on continuity across each header pair, the meter beeps
with the lever free and stops when you press the lever.

> **TO CONFIRM:** where each switch mounts on the arm and which direction of travel
> reaches it.

## Step 6: Connect the gripper servo

**Parts:** MG996R servo, 5 to 6 V supply, 3 jumper wires. **The servo supply is off.**

| Servo wire | Connect to |
|---|---|
| Orange (signal) | The signal pin of the **X endstop** header (D9) |
| Brown (ground) | The ground pin of the X endstop header **and** the servo supply's negative terminal |
| Red (power) | The servo supply's positive terminal, 5 to 6 V |

1. Find out which pin of the X endstop pair is ground. With everything unpowered, set the
   multimeter to continuity and touch one probe to a pin marked **GND** on the shield.
   The pin of the pair that beeps is ground. The other is the signal (D9).
2. Connect the brown wire to the servo supply's negative terminal, and from there run a
   wire to the ground pin of the X endstop header. This joins the grounds.
3. Connect the orange wire to the signal pin of the X endstop header.
4. Connect the red wire to the servo supply's positive terminal.

**Check:** the red wire goes only to the 5 to 6 V supply. It doesn't touch the shield,
the Uno Q or the 12 V supply.

> **TO CONFIRM:** the supply the course will use for the servo.

## Step 7: Connect the 12 V supply

**Parts:** 12 V supply, **switched off or unplugged**.

1. Connect the supply's positive wire to the screw terminal marked **+** and its negative
   wire to the terminal marked **−**. Go by the markings printed on the board, not by
   which terminal is on the left. Tighten both screws and pull gently on each wire.
2. Before switching on, set the multimeter to DC volts and measure at the supply's
   output. The wire going to **+** must read +12 V against the wire going to **−**.

**Check:** nothing is powered yet. The red probe on **+** gave a positive reading.

## Step 8: Power up for the first time

1. Go round the whole board once more: four drivers the right way round, six jumper caps,
   four motors plugged in, 12 V polarity correct.
2. Plug the USB-C cable into the Uno Q and wait for it to start.
3. Switch on the 12 V supply.
4. Touch each driver's heat sink after a minute. They should be cold or barely warm,
   because no program has switched the drivers on yet.

**Check:** no smell, no smoke, nothing hot. The motor shafts turn freely by hand, because
the drivers are still disabled.

When you finish working, **switch the 12 V supply off first**, then unplug the USB cable.

![The whole system: the Uno Q under the CNC shield, four drivers and motors, four limit switches, the servo with its own supply, and the 12 V supply on the screw terminal](../../figs/wiring_overview/out/wiring_overview_web.png)

**The wiring is finished.** The next chapter sets up the software.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| A motor does nothing and turns freely by hand | Drivers not enabled, or no 12 V | The program must set D8 low. Check the 12 V supply and the screw terminal |
| A motor holds its position but won't step | No STEP signal | For joint 4, check the D12 and D13 jumpers. Check that the driver is fully in its socket |
| A motor buzzes or twitches and doesn't turn | Coil pairs split across the connector, or one wire not connected | Redo Step 4.1 with the multimeter |
| A motor turns the wrong way | Plug orientation | Turn the plug round (12 V off first), or change the direction in the program |
| A motor turns four times too far or too little | Wrong microstep jumpers | One cap on MS2 under that driver, nothing else |
| A motor stalls or loses position under load | Current limit too low, or speed too high | Recheck VREF. Lower the speed and acceleration in the program |
| A driver is too hot to touch | Current limit too high | Lower VREF. Check the heat sink is on |
| The Uno Q restarts when the motors move | The servo or a motor is drawing power through the board | The servo's red wire must go to its own supply |
| A limit switch always reads pressed | A wire is off, or it is on NO instead of NC | Check continuity across the header pair |
| The servo jitters or doesn't respond | Grounds not joined, or weak supply | Check the brown wire reaches both the supply and the shield |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Shield fit | The CNC Shield V3 seats on the Uno Q's headers | Not yet tried on a course board |
| Logic levels | The A4988s respond reliably to the Uno Q's 3.3 V STEP and DIR signals | The shield powers the drivers' logic from 5 V. The A4988 datasheet then asks for at least 3.5 V for a high, and the Uno Q gives 3.3 V. This often works in practice but is outside the datasheet, so it needs a bench test for missed steps |
| Jumper labels | Microstep pairs are printed M0, M1, M2 (MS1, MS2, MS3); fourth-axis jumpers are marked D12 and D13 | Taken from the shield designer's drawing and another maker's pinout, not from the course's shield |
| Header pins | In each endstop pair, one pin is the signal and one is ground | Which is which is not confirmed, so Step 6 has you test it |
| Current limits | 1.0 A for joints 1 to 3 and 0.8 A for joint 4 | To be checked for torque and driver temperature on the arm |
| Servo supply | A separate 5 to 6 V supply | Not in the parts inventory yet |
| Limit switch positions | One switch per joint, wired normally closed | Mounting positions on the arm are not defined yet |
