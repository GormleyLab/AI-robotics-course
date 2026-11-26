"""The Arduino Uno Q's header pins, with the pins the arm uses named by their job.

Electronics guide, chapter 3. The board from above, USB-C at the top, with
every pin of the two shield headers named in its real order; the arm's pins
in blue with their job beside them; "~" on the PWM pins; and a warning on
the pins that must never see more than 3.3 V.

Invariants (asserted below): the headers are the datasheet's 18 + 14 pins;
every pin of the arm's pin map is on the board and none is used twice; the
"~" pins are D3 D5 D6 D9 D10 D11 and include the servo's pin; the warning is
on D3 and A0 to A5. Not to scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics.board import (UNO_Q_ANALOG, UNO_Q_DIGITAL, UNO_Q_NOT_5V,
                                             UNO_Q_PWM, uno_q)
from figkit.icons import icon

PROFILES = {"web": 552 / 363}

# The arm's pin map (chapter 3, "The pins the arm uses").
JOINTS = {1: ("D2", "D5"), 2: ("D3", "D6"), 3: ("D4", "D7"), 4: ("D12", "D13")}   # STEP, DIR
ENABLE = "D8"
SERVO = "D9"
SWITCHES = {1: "D10", 2: "D11", 3: "A0", 4: "A1"}


def jobs():
    """{pin: what the arm uses it for}; raises if a pin has two jobs."""
    out = {}

    def put(pin, text):
        assert pin not in out, f"{pin} is used twice"
        out[pin] = text

    for j, (step, direction) in JOINTS.items():
        put(step, f"Joint {j} STEP")
        put(direction, f"Joint {j} DIR")
    put(ENABLE, "ENABLE, LOW = on")
    put(SERVO, "Gripper servo")
    for j, pin in SWITCHES.items():
        put(pin, f"Joint {j} limit switch")
    return out


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    job = jobs()
    assert len(UNO_Q_DIGITAL) == 18 and len(UNO_Q_ANALOG) == 14
    on_board = set(UNO_Q_DIGITAL) | set(UNO_Q_ANALOG)
    assert set(job) <= on_board and len(job) == 14, "every arm pin is on the headers"
    assert UNO_Q_PWM == ("D3", "D5", "D6", "D9", "D10", "D11") and SERVO in UNO_Q_PWM
    assert UNO_Q_NOT_5V == ("D3", "A0", "A1", "A2", "A3", "A4", "A5")

    # ---- the board ---------------------------------------------------------------
    size = H * 0.88
    bw = size * 0.78
    bx, by = (W - bw) / 2 - fs * 1.1, H * 0.075
    used = {k: t.primary for k in job}
    b = uno_q(s, bx, by, size, pin_colors=used, label_colors=used, id="board")
    pins, pitch = b["pins"], b["pitch"]
    x0, y0, x1, y1 = b["box"]
    for k in on_board - {"GND"}:
        assert k in pins, f"{k} is not on the drawn headers"

    # ---- the arm's jobs, beside the pin names ------------------------------------
    def name_w(keys):
        return max(s.measure(b["names"][k], min(fs, pitch * 0.82)) for k in keys)

    right = [k for k in job if k in UNO_Q_DIGITAL]
    left = [k for k in job if k in UNO_Q_ANALOG]
    jx_r = b["label_x"][1] + name_w(right) + fs * 0.8
    jx_l = b["label_x"][0] - name_w(left) - fs * 0.8
    for k in right:
        s.text(jx_r, pins[k][1] + small * 0.36, job[k], small, weight="semibold", fill=t.primary)
        assert jx_r + s.measure(job[k], small, "semibold") < W - fs * 0.4, f"{job[k]!r} runs off"
    for k in left:
        s.text(jx_l, pins[k][1] + small * 0.36, job[k], small, anchor="end", weight="semibold",
               fill=t.primary)
        assert jx_l - s.measure(job[k], small, "semibold") > fs * 0.4, f"{job[k]!r} runs off"

    # ---- never above 3.3 V: D3, and A0 to A5 (inside the board, beside the pins) ---
    def warn(x, y, text, anchor):
        ic = fs * 1.15
        w = s.measure(text, small, "semibold")
        if anchor == "end":
            s.text(x, y + small * 0.36, text, small, anchor="end", weight="semibold", fill=t.accent)
            icon(s, "triangle-alert", x - w - ic * 0.75, y, ic, t.accent)
        else:
            icon(s, "triangle-alert", x + ic / 2, y, ic, t.accent)
            s.text(x + ic * 1.25, y + small * 0.36, text, small, weight="semibold", fill=t.accent)

    inner_r = pins["D3"][0] - pitch * 0.75
    warn(inner_r, pins["D3"][1], "never above 3.3 V", "end")
    ya, yb = pins["A0"][1] - pitch * 0.35, pins["A5"][1] + pitch * 0.35
    bxl = pins["A0"][0] + pitch * 0.85
    s.add(f'<path d="M{bxl - fs * 0.35:.2f},{ya:.2f} H{bxl:.2f} V{yb:.2f} H{bxl - fs * 0.35:.2f}" '
          f'fill="none" stroke="{t.accent}" stroke-width="{p.stroke:.2f}" stroke-linejoin="round" '
          f'stroke-linecap="round"/>')
    warn(bxl + fs * 0.5, (ya + yb) / 2 - small * 0.7, "never above", "start")
    s.text(bxl + fs * 0.5 + fs * 1.15 * 1.25, (ya + yb) / 2 - small * 0.7 + small * 1.66, "3.3 V",
           small, weight="semibold", fill=t.accent)
    warned = {"D3"} | {f"A{i}" for i in range(6)}
    assert warned == set(UNO_Q_NOT_5V), "the warning marks D3 and A0 to A5"

    # ---- the rule for every pin, and the key ---------------------------------------
    cx = (x0 + x1) / 2
    ty = y0 + size * 0.2
    s.text(cx, ty, "3.3 V logic", fs * 1.3, anchor="middle", weight="bold", fill=t.ink)
    s.text(cx, ty + fs * 1.5, "a pin set HIGH gives 3.3 V", small, anchor="middle",
           fill=t.muted_strong)
    ky = ty + fs * 3.6
    kx = cx - fs * 4.6
    s.circle(kx, ky - small * 0.33, pitch * 0.27, fill=t.surface, stroke=t.primary,
             width=p.stroke * 1.2)
    s.circle(kx, ky - small * 0.33, pitch * 0.27 * 0.42, fill=t.primary)
    s.text(kx + fs * 0.9, ky, "used by the arm", small, fill=t.primary, weight="semibold")
    s.text(kx, ky + small * 1.6, "~", fs * 1.1, anchor="middle", weight="bold", fill=t.ink)
    s.text(kx + fs * 0.9, ky + small * 1.6, "PWM output", small, fill=t.ink)
    s.text(b["usb"][0], b["usb"][1] - fs * 0.5, "USB-C", small, anchor="middle",
           fill=t.muted_strong)
    assert b["usb"][1] - fs * 0.5 - small > 0 and y1 < H - fs * 0.4
    return s
