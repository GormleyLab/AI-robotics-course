"""arm: command the four joints and the gripper from Python.

Smart Prosthetics and Robotic Systems (14:125:444)

The sketch (sketch/sketch.ino) makes the pulses. This file decides where the
arm goes, in degrees, and waits for each move to finish.
"""

import threading
import time

from arduino.app_utils import App, Bridge

# Motor steps for one degree of each joint.
MOTOR_STEPS = 200 * 4                # 200 full steps x quarter-step
GEAR_RATIO = [8, 16, 16, 16]         # J1 belt; J2 gearbox; J3 and J4 belts
STEPS_PER_DEGREE = [MOTOR_STEPS * ratio / 360 for ratio in GEAR_RATIO]

# The sketch tells us when a move has finished, so we never have to ask while
# the motors are running. Each command gets a number, and the sketch sends the
# number back, so a late message about an old move can't be mistaken for news
# about the latest one.
_idle = threading.Event()
_idle.set()
_command = 0


def _move_done(command):
    if command == _command:
        _idle.set()


Bridge.provide("move_done", _move_done)


def _next_command():
    global _command
    _command += 1
    _idle.clear()
    return _command


def wait_until_idle(timeout=60.0):
    """Block until the sketch reports that the move has finished."""
    if _idle.wait(timeout):
        return
    if Bridge.call("is_moving"):         # still going after all this time
        Bridge.call("stop")
        raise TimeoutError("the move did not finish")
    _idle.set()                          # it finished; we missed the message


def enable(on=True):
    """Switch the stepper drivers on (motors hold position) or off."""
    Bridge.call("set_enabled", on)


def set_speed(joint, degrees_per_second, acceleration):
    """Set a joint's top speed (deg/s) and acceleration (deg/s per second)."""
    k = STEPS_PER_DEGREE[joint]
    Bridge.call("set_speed", joint, round(degrees_per_second * k), round(acceleration * k))


def move_to(angles, wait=True):
    """Move all four joints to `angles`, a list of four angles in degrees."""
    steps = [round(angle * k) for angle, k in zip(angles, STEPS_PER_DEGREE)]
    Bridge.call("move_to", *steps, _next_command())
    if wait:
        wait_until_idle()


def stop():
    """Slow down and stop. Safe to call at any time."""
    Bridge.call("stop")


def angles():
    """Where the sketch thinks each joint is, in degrees."""
    return [Bridge.call("position", j) / STEPS_PER_DEGREE[j] for j in range(4)]


def home(joint):
    """Drive a joint to its limit switch and call that zero. True if it worked."""
    Bridge.call("home", joint, _next_command())
    wait_until_idle(timeout=90.0)
    return Bridge.call("is_homed", joint)


def set_gripper(angle):
    """Send the gripper servo to an angle from 0 to 180."""
    Bridge.call("set_gripper", angle)


def demo():
    """A short test: small moves on every joint, then the gripper."""
    for joint in range(4):
        set_speed(joint, degrees_per_second=30, acceleration=60)
    enable(True)

    print("Moving to 10 degrees on every joint", flush=True)
    move_to([10, 10, 10, 10])
    print("Now at", [round(a, 1) for a in angles()], flush=True)

    set_gripper(60)
    time.sleep(1)
    set_gripper(120)
    time.sleep(1)

    print("Moving back to zero", flush=True)
    move_to([0, 0, 0, 0])
    print("Now at", [round(a, 1) for a in angles()], flush=True)
    enable(False)


ran = False


def loop():
    global ran
    if not ran:
        ran = True
        time.sleep(2)                # give the sketch time to start
        demo()
    time.sleep(1)


App.run(user_loop=loop)
