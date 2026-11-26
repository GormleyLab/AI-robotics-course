"""How a servo is commanded: one pulse every 20 ms, and its width sets the horn angle.

Electronics guide, chapter 2. Left: two pulses of the control signal, to
scale, with the period and the pulse width bracketed. Right: the servo from
above with its horn at the angle that width commands.

Invariants (asserted below): the angle is linear in the pulse width through
500 us = 0, 1500 us = 90 and 2500 us = 180 degrees (the Arduino_HardwareServo
mapping); the pulses are drawn to scale, one period apart; every width label
the animation shows is paired with the angle the mapping gives; the horn is
drawn at the labelled angle. Element ids (signal-trace, width-line, us-*,
deg-*, servo-horn, geo) are for animate.js.
"""
import json
import math

from figkit import LAB, SVG
from figkit.assets.electronics.servo import horn_tip, servo, servo_scale
from figkit.assets.electronics.timing import Timeline, bracket, digital, pulse_train

PROFILES = {"web": 2.0}

PERIOD_MS = 20.0                      # 50 Hz
US_MIN, US_MAX = 500, 2500            # Arduino_HardwareServo range
DEG_MIN, DEG_MAX = 0, 180
SHOWN_US = 1500                       # the static figure
STEP_US = 100                         # the animation's labels count in these


def angle(us):
    """Horn angle in degrees for a pulse `us` microseconds wide."""
    return DEG_MIN + (us - US_MIN) * (DEG_MAX - DEG_MIN) / (US_MAX - US_MIN)


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert (angle(500), angle(1500), angle(2500)) == (0, 90, 180)
    widths = list(range(US_MIN, US_MAX + 1, STEP_US))
    assert all(angle(w) == round(angle(w)) for w in widths), "whole degrees at every label"
    assert 1000 / PERIOD_MS == 50, "one pulse every 20 ms is 50 pulses per second"

    # ---- the signal, to scale ------------------------------------------------------
    tl = Timeline(fs * 5.4, W * 0.54, -2.0, PERIOD_MS + 6.0)
    lo, hi = H * 0.59, H * 0.41
    sig = digital(s, tl, lo, lo - hi, pulse_train(0.0, PERIOD_MS, SHOWN_US / 1000, 2),
                  label="signal", id="signal")
    r0, r1 = sig["rising"]
    f0 = sig["falling"][0]
    assert r1 - r0 == PERIOD_MS and round(f0 - r0, 9) == SHOWN_US / 1000
    drawn = (tl.x(f0) - tl.x(r0)) / (tl.x(r1) - tl.x(r0))
    assert abs(drawn - SHOWN_US / 1000 / PERIOD_MS) < 1e-9 and abs(drawn - 0.075) < 1e-9, \
        "the pulse is drawn to scale: 7.5 % of the period"

    by = hi - fs * 0.95
    b = bracket(s, tl, r0, f0, by, color=t.accent, id="width")
    lx = b["xa"] - p.stroke
    s.text(lx, by - fs * 2.25, "pulse width", small, fill=t.muted_strong)
    for w in widths:
        with s.group(f"us-{w}", opacity=1 if w == SHOWN_US else 0):
            s.text(lx, by - fs * 0.85, f"{w} µs", fs * 1.15, weight="semibold", fill=t.accent)
    bracket(s, tl, r0, r1, lo + fs * 1.5, "one pulse every 20 ms (50 per second)", side="below",
            color=t.muted_strong)

    # ---- the servo -------------------------------------------------------------------
    w_body = H * 0.2
    cx, cy = W * 0.775, H * 0.47
    sv = servo(s, cx, cy, w_body, angle=angle(SHOWN_US), horn_color=t.accent, id="servo")
    tip = horn_tip(cx, cy, sv["horn"], angle(SHOWN_US))
    assert abs(tip[0] - cx) < 1e-6 and tip[1] < cy, "90 degrees points straight up"
    r = sv["horn"] + w_body * 0.14
    marks = [(angle(w), w) for w in (US_MIN, (US_MIN + US_MAX) // 2, US_MAX)]
    ends = servo_scale(s, cx, cy, r, [(a, None) for a, _ in marks])
    for a, w in marks:
        ex, ey = ends[a]
        c = math.cos(math.radians(a))
        if abs(c) > 0.3:                     # beside the scale: angle over width
            anchor, x = ("start", ex + fs * 0.45) if c > 0 else ("end", ex - fs * 0.45)
            s.text(x, ey + fs * 0.1, f"{a:g}°", anchor=anchor)
            s.text(x, ey + fs * 0.1 + small * 1.3, f"{w} µs", small, anchor=anchor,
                   fill=t.muted_strong)
            edge = x + (1 if c > 0 else -1) * s.measure(f"{w} µs", small)
            assert tl.x1 + fs * 0.5 < edge < W - fs * 0.4, "a scale label is off the figure or on the track"
        else:                                # above it
            s.text(ex, ey - fs * 0.45 - small * 1.3, f"{a:g}°", anchor="middle")
            s.text(ex, ey - fs * 0.45, f"{w} µs", small, anchor="middle", fill=t.muted_strong)
    ry = sv["body"][3] + fs * 1.7
    for w in widths:
        with s.group(f"deg-{w}", opacity=1 if w == SHOWN_US else 0):
            s.text(cx, ry, f"horn at {angle(w):g}°", fs * 1.15, anchor="middle", weight="semibold",
                   fill=t.accent)
    assert ry + fs * 0.6 < H, "the angle label runs off the figure"

    geo = {"tl": tl.geo(), "lo": round(lo, 3), "hi": round(hi, 3), "rises": [r0, r1],
           "bracket": {"y": round(by, 3), "tick": round(b["tick"], 3)},
           "shown": SHOWN_US, "us": [US_MIN, US_MAX], "deg": [DEG_MIN, DEG_MAX],
           "step": STEP_US, "horn_deg": angle(SHOWN_US)}
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
