"""One call across the Bridge: Python calls a function by name, the sketch runs it, a pin changes, a reply returns.

Electronics guide, chapter 3. Left panel: Python and its Bridge.call line.
Right panel: the sketch's Bridge.provide line, the function it names
running, and the pulse on pin D9 that the function sets. Between them the
Bridge: the message going over, the reply coming back, and how long the
round trip takes.

Invariants (asserted below): the name called is the name provided, and the
function run is the one registered, with the argument sent; the pulse on D9
is the width for that argument, to scale, and wider than before the call;
the reply runs back below the request. Element ids (hl-*, token-*, func,
reply, returns, timing, d9-trace, d9-note, geo) are for animate.js.
"""
import json
import re

from figkit import LAB, SVG
from figkit.assets.electronics.timing import Timeline, digital, pulse_train
from figkit.diagram import panel

PROFILES = {"web": 2.5}

NAME = "set_gripper"                  # the name on both sides of the Bridge
FUNC = "setGripper"                   # the C++ function registered under it
ARG = 90                              # degrees
CALL = f'Bridge.call("{NAME}", {ARG})'
PROVIDE = f'Bridge.provide("{NAME}", {FUNC});'
RUNS = f"{FUNC}({ARG})"
MESSAGE = f'"{NAME}", {ARG}'
ROUND_TRIP_MS = 6                     # measured on a course board (chapters 3 and 7)
PIN = "D9"                            # SERVO_PIN in the arm sketch
PERIOD_MS = 20.0                      # one servo pulse every 20 ms
US_MIN, US_MAX = 500, 2500            # write(0) and write(180), Arduino_HardwareServo
BEFORE_DEG = 45                       # an arbitrary earlier angle, for the animation


def pulse_us(deg):
    """Pulse width in microseconds for a servo angle in degrees."""
    return US_MIN + (US_MAX - US_MIN) * deg / 180


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    called = re.fullmatch(r'Bridge\.call\("(\w+)", (\d+)\)', CALL).groups()
    provided = re.fullmatch(r'Bridge\.provide\("(\w+)", (\w+)\);', PROVIDE).groups()
    assert called[0] == provided[0] == NAME, "Python calls the name the sketch provides"
    assert RUNS == f"{provided[1]}({called[1]})", "the registered function runs with the argument sent"
    assert pulse_us(ARG) == 1500 and (pulse_us(0), pulse_us(180)) == (500, 2500)
    assert pulse_us(BEFORE_DEG) < pulse_us(ARG), "the pulse gets wider"

    # ---- layout: two panels and the Bridge between them -----------------------------------
    m = fs * 0.6
    pad = fs                                         # as panel() insets its title
    cpad = fs * 0.8                                  # code chip padding
    ch = fs * 2.3                                    # code chip height
    clear = fs * 0.4
    lw = p.stroke * 1.3
    top = fs * 0.9
    wl = s.measure(CALL) + 2 * cpad + 2 * pad
    wr = s.measure(PROVIDE) + 2 * cpad + 2 * pad
    xl, xr = m, W - m - wr
    row1 = top + fs * 5.1                            # the call and the line that provides it
    row2 = row1 + fs * 4.0                           # the function runs; the reply goes back
    sig_hi = row2 + fs * 3.3                         # the pulse on D9
    sig_lo = sig_hi + fs * 1.7
    role_y = sig_lo + fs * 3.9
    bottom = role_y + fs * 1.1
    assert bottom < H - fs * 0.5, f"the panels are {bottom - H + fs * 0.5:.0f} pt too tall"
    gap = xr - (xl + wl)
    assert gap > s.measure(MESSAGE, small) + fs * 1.5, "the Bridge gap is too narrow for its label"

    for x, w, title, sub, role in ((xl, wl, "Python", "on the Linux side", "Python sends targets."),
                                   (xr, wr, "Sketch", "on the microcontroller",
                                    "The sketch makes pulses.")):
        panel(s, x, top, w, bottom - top, title=title)
        s.text(x + fs + s.measure(title, weight="semibold") + fs * 0.6, top + fs * 1.75, sub,
               small, fill=t.muted_strong)
        s.text(x + pad, role_y, role, weight="semibold", fill=t.primary)

    def chip(x, yc, text, ident):
        """A line of code on a white chip, with a scarlet outline the
        animation switches on while that line is the active one."""
        w = s.measure(text) + 2 * cpad
        s.rect(x, yc - ch / 2, w, ch, fill=t.surface, r=fs * 0.5)
        s.text(x + cpad, yc + fs * 0.36, text)
        with s.group(f"hl-{ident}", opacity=0):
            s.rect(x, yc - ch / 2, w, ch, stroke=t.accent, width=p.stroke * 1.6, r=fs * 0.5)
        return x, x + w

    # ---- Python: the call ---------------------------------------------------------------
    c0, c1 = chip(xl + pad, row1, CALL, "call")
    with s.group("returns"):
        s.text(c1, row2 + fs * 0.36, "the call returns", anchor="end", fill=t.muted_strong)

    # ---- the sketch: the name provided, the function it runs, the pin it sets -------------
    p0, p1 = chip(xr + pad, row1, PROVIDE, "provide")
    ax = p0 + fs * 2.0
    with s.group("func"):
        s.arrow(ax, row1 + ch / 2 + clear, ax, row2 - ch / 2 - clear, t.primary, lw)
        f0, f1 = chip(p0, row2, RUNS, "func")
        s.text(f1 + fs * 0.7, row2 + fs * 0.36, "runs", fill=t.muted_strong)
        s.arrow(ax, row2 + ch / 2 + clear, ax, sig_hi - fs * 0.7, t.primary, lw)

    label = f"pin {PIN}"
    tl = Timeline(p0 + s.measure(label, weight="semibold") + fs * 0.9, xr + wr - pad,
                  -3.0, PERIOD_MS + 6.0)
    width_ms = pulse_us(ARG) / 1000
    sig = digital(s, tl, sig_lo, sig_lo - sig_hi, pulse_train(0.0, PERIOD_MS, width_ms, 2),
                  label=label, id="d9")
    with s.group("hl-pin", opacity=0):                # the same track in scarlet, while it changes
        s.add(f'<path d="{sig["d"]}" fill="none" stroke="{t.accent}" '
              f'stroke-width="{p.stroke * 1.4:.2f}" stroke-linejoin="miter"/>')
    r0, r1 = sig["rising"]
    drawn = (tl.x(sig["falling"][0]) - tl.x(r0)) / (tl.x(r1) - tl.x(r0))
    assert r1 - r0 == PERIOD_MS and abs(drawn - 1.5 / 20) < 1e-9, "the pulse is drawn to scale"
    assert tl.x(r0) > ax + fs * 0.9, "the arrow to the pin lands on a pulse"
    note = f"pulse now {pulse_us(ARG):g} µs wide: {ARG}°"
    with s.group("d9-note"):
        s.text(tl.x1, sig_lo + fs * 1.55, note, small, anchor="end", fill=t.muted_strong)
    assert tl.x1 - s.measure(note, small) > xr + pad and sig_lo + fs * 1.55 < role_y - fs * 1.2

    # ---- the Bridge: the message over, the reply back --------------------------------------
    xm = (xl + wl + xr) / 2
    s.text(xm, top + fs * 1.75, "Bridge", anchor="middle", weight="semibold", fill=t.primary)
    xa, xb = c1 + clear, p0 - clear
    s.arrow(xa, row1, xb, row1, t.primary, lw)
    s.text(xm, row1 - fs * 0.6, MESSAGE, small, anchor="middle", weight="semibold", fill=t.primary)
    with s.group("reply"):
        s.arrow(xb, row2, xa, row2, t.primary, lw)
        s.text(xm, row2 - fs * 0.6, "reply", small, anchor="middle", weight="semibold",
               fill=t.primary)
    assert row2 > row1 and f0 == p0, "the reply runs back below the request"
    with s.group("timing"):
        s.text(xm, row2 + fs * 2.6, f"about {ROUND_TRIP_MS} ms", fs * 1.12, anchor="middle",
               weight="semibold", fill=t.accent)
        s.text(xm, row2 + fs * 2.6 + fs * 1.3, "there and back", anchor="middle", fill=t.accent)
    assert s.measure("there and back") < gap - fs * 0.6

    # ---- for the animation: the message and the reply as travelling dots -------------------
    tr = fs * 0.42
    for ident, y in (("token-out", row1), ("token-back", row2)):
        with s.group(ident, opacity=0, data_x=round(xa, 3)):
            s.circle(xa, y, tr, fill=t.accent)
    head = fs * 0.75                                 # SVG.arrow's head length
    geo = {"tl": tl.geo(), "lo": round(sig_lo, 3), "hi": round(sig_hi, 3), "rises": [r0, r1],
           "us": pulse_us(ARG), "us_before": pulse_us(BEFORE_DEG),
           "out": [round(xa + tr, 3), round(xb - head - tr, 3)],     # the message's dot, x from/to
           "back": [round(xb - tr, 3), round(xa + head + tr, 3)]}    # the reply's
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
