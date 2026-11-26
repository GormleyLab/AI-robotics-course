"""What the Arduino sends a stepper driver: STEP pulses and a DIR level, beside the shaft they turn.

Electronics guide, chapter 1. Tracks: STEP (three slow pulses, twelve fast,
then eight more fast after DIR goes LOW) and DIR. Right: a dial for the motor
shaft, one (exaggerated) step per rising edge.

Invariants (asserted below): the dial ends step x (rising edges with DIR
HIGH - rising edges with DIR LOW) from its start; the pulses drawn give
exactly 200 and 800 pulses per second, which at 800 steps per revolution
are 0.25 and 1 rev/s; every pulse has the same width; DIR changes while
STEP is LOW. Element ids (step, dir, cursor, dial-pointer, geo) are for
animate.js.
"""
import json

from figkit import LAB, SVG
from figkit.assets.electronics.stepper import dial
from figkit.assets.electronics.timing import Timeline, cursor, digital, pulse_train, time_axis

PROFILES = {"web": 2.0}

# Time in ms. Three sections: slow, fast, fast with DIR low.
SECTIONS = ((0.0, 15.0, 3), (15.0, 30.0, 12), (30.0, 40.0, 8))   # (start, end, pulses)
PULSE_MS = 0.5                 # drawn pulse width (any width of 1 us or more works)
DIR_FALLS = 30.0
STEPS_PER_REV = 800            # quarter-step on a 200-step motor
DIAL_STEP_DEG = 15.0           # exaggerated: a real step is 360 / 800 = 0.45 degrees


def rate(section):
    t0, t1, n = section
    return n / ((t1 - t0) / 1000)          # pulses per second


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the pulses --------------------------------------------------------------
    edges = []
    for t0, t1, n in SECTIONS:
        period = (t1 - t0) / n
        edges += pulse_train(t0 + (period - PULSE_MS) / 2, period, PULSE_MS, n)
    rates = [rate(sec) for sec in SECTIONS]
    assert rates == [200.0, 800.0, 800.0], rates
    assert [r / STEPS_PER_REV for r in rates] == [0.25, 1.0, 1.0]
    assert 360 / STEPS_PER_REV == 0.45

    tl = Timeline(fs * 5.4, W * 0.70, 0.0, SECTIONS[-1][1])
    step_hi, step_lo = H * 0.25, H * 0.39
    dir_hi, dir_lo = H * 0.61, H * 0.72

    # what each section is
    for (t0, t1, _), r in zip(SECTIONS, rates):
        xm = tl.x((t0 + t1) / 2)
        s.text(xm, H * 0.12, f"{r:g} pulses/s", anchor="middle", weight="semibold")
        s.text(xm, H * 0.12 + fs * 1.25, f"{r / STEPS_PER_REV:g} rev/s", small,
               anchor="middle", fill=t.muted_strong)
    # section boundaries, broken where the notes under STEP are written
    for t0, _, _ in SECTIONS[1:]:
        for ya, yb in ((H * 0.07, step_lo + fs * 0.35), (dir_hi - fs * 0.6, dir_lo + fs * 0.6)):
            s.line(tl.x(t0), ya, tl.x(t0), yb, t.muted, p.stroke * 0.7,
                   dash=f"{fs * 0.25:.2f},{fs * 0.3:.2f}")

    st = digital(s, tl, step_lo, step_lo - step_hi, edges, label="STEP", rising=t.accent,
                 id="step")
    dr = digital(s, tl, dir_lo, dir_lo - dir_hi, [DIR_FALLS], initial=1, label="DIR",
                 color=t.muted_strong, id="dir")
    widths = {round(f - r, 9) for r, f in zip(st["rising"], st["falling"])}
    assert widths == {PULSE_MS}, "every pulse has the same width; only the spacing changes"
    assert all(not (r <= DIR_FALLS <= f) for r, f in zip(st["rising"], st["falling"])), \
        "DIR changes while STEP is low"

    # one step per rising edge
    xr = st["rising_x"][0]
    ay = step_lo + fs * 3.1
    s.arrow(xr, ay, xr, step_lo + fs * 0.55, t.accent, head=fs * 0.6)
    s.text(xr + fs * 0.6, ay + fs * 0.1, "each rising edge = one step", fill=t.accent,
           weight="semibold")
    # the width carries no information: a leader into the second pulse
    xm = (st["rising_x"][1] + st["falling_x"][1]) / 2
    ly = step_lo + fs * 1.0
    s.leader([(xm, step_lo - fs * 0.5), (xm, ly), (xm + fs * 0.9, ly)],
             "pulse width: any, at least 1 µs", size=small, color=t.muted_strong)

    # DIR levels, written in the band between them
    band = (dir_hi + dir_lo) / 2 + fs * 0.36
    s.text(tl.x0 + fs * 0.7, band, "HIGH: one direction", fill=t.muted_strong)
    low = "LOW: reversed"
    s.text(tl.x(DIR_FALLS) + fs * 0.7, band, low, fill=t.muted_strong)
    assert tl.x(DIR_FALLS) + fs * 0.7 + s.measure(low) < tl.x1, "the LOW label must fit its section"

    axis_y = dir_lo + fs * 1.9
    time_axis(s, tl, axis_y, arrow=True, label="time")
    s.text(tl.x0, axis_y + fs * 3.4, f"rev/s for {STEPS_PER_REV} steps per revolution (quarter-step)",
           small, fill=t.muted_strong)
    cursor(s, tl, tl.t1, H * 0.07, dir_lo + fs * 0.6, color=t.ink, opacity=0, id="cursor")

    # ---- the shaft -------------------------------------------------------------------
    n_fwd = sum(1 for e in st["rising"] if e < DIR_FALLS)
    n_rev = sum(1 for e in st["rising"] if e > DIR_FALLS)
    assert (n_fwd, n_rev) == (15, 8) and len(st["rising"]) == sum(n for _, _, n in SECTIONS)
    final = DIAL_STEP_DEG * (n_fwd - n_rev)
    R = H * 0.215
    cx, cy = W * 0.865, H * 0.51
    assert cx - R > tl.x1 + fs * 1.2 and cx + R < W - fs * 0.5, "the dial needs its own column"
    d = dial(s, cx, cy, R, deg=final, ticks=[DIAL_STEP_DEG * k for k in range(int(360 / DIAL_STEP_DEG))],
             id="dial")
    assert d["deg"] == DIAL_STEP_DEG * (len([e for e in st["rising"] if e < DIR_FALLS])
                                        - len([e for e in st["rising"] if e > DIR_FALLS])), \
        "the dial shows the pulses drawn"
    s.line(cx, cy - R - fs * 0.25, cx, cy - R - fs * 0.9, t.muted_strong, p.stroke)
    s.text(cx, cy - R - fs * 1.25, "start", small, anchor="middle", fill=t.muted_strong)
    s.text(cx, cy - R - fs * 2.7, "motor shaft", anchor="middle", weight="semibold",
           fill=t.primary)
    s.text(cx, cy + R + fs * 1.6, f"one step drawn as {DIAL_STEP_DEG:g}°", small,
           anchor="middle", fill=t.muted_strong)
    s.text(cx, cy + R + fs * 1.6 + small * 1.3, f"(really {360 / STEPS_PER_REV:g}°)", small,
           anchor="middle", fill=t.muted_strong)

    geo = {"tl": tl.geo(), "rising": [round(e, 4) for e in st["rising"]], "dir_falls": DIR_FALLS,
           "step_deg": DIAL_STEP_DEG, "final_deg": final}
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
