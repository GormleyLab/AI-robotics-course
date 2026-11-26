# This app's work is all in sketch/sketch.ino. Every App Lab app still needs
# a Python file that calls App.run(), so this one just idles.
import time

from arduino.app_utils import App


def loop():
    time.sleep(1)


App.run(user_loop=loop)
