"""Current chopping: the driver switches 12 V on and off to hold a coil's current at the limit.

Electronics guide, chapter 1. Top: the coil current rising to the limit,
then a sawtooth just under it. Bottom: the driver's output switching on and
off (this is the PWM in a stepper driver). Qualitative: no numbers on the
time axis.

Invariants (asserted below): every off-interval has the same length (fixed
off-time); the current never exceeds the limit and every on-interval ends
exactly at it; the switching track's edges are the trace's peaks and
valleys; the ripple is under 15 %. Element ids (current, output, cursor,
toff, geo) are for animate.js.
"""
import json
import math

from figkit import LAB, SVG
from figkit.assets.electronics.timing import Timeline, analog, bracket, cursor, digital, time_axis

PROFILES = {"web": 2.0}

# A coil as a resistor and an inductor, in arbitrary units (qualitative).
LIMIT = 1.0          # the current limit
I_SUPPLY = 4.0       # where the current would settle with the supply left on
TAU = 10.0           # coil time constant L / R
T_OFF = 1.3          # the driver's fixed off-time
LEAD = 1.0           # time before the driver switches on
CYCLES = 8           # off/on cycles drawn after the first rise


def simulate():
    """[(t, i)] of the coil current and the on/off toggle times."""
    pts, toggles = [(0.0, 0.0), (LEAD, 0.0)], [LEAD]
    t, i = LEAD, 0.0

    def on():
        nonlocal t, i
        dt = TAU * math.log((I_SUPPLY - i) / (I_SUPPLY - LIMIT))
        n = max(2, round(dt * 4))
        for k in range(1, n + 1):
            u = dt * k / n
            pts.append((t + u, I_SUPPLY - (I_SUPPLY - i) * math.exp(-u / TAU)))
        t, i = t + dt, LIMIT
        pts[-1] = (t, LIMIT)
        toggles.append(t)

    def off():
        nonlocal t, i
        for k in range(1, 5):
            u = T_OFF * k / 4
            pts.append((t + u, i * math.exp(-u / TAU)))
        t, i = t + T_OFF, i * math.exp(-T_OFF / TAU)
        toggles.append(t)

    on()
    for _ in range(CYCLES):
        off()
        on()
    off()
    toggles.pop()                # the drawing ends there, with the output still off
    return pts, toggles


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    pts, toggles = simulate()
    t_end = pts[-1][0]
    ons = list(zip(toggles[0::2], toggles[1::2]))          # (switch on, switch off)
    offs = list(zip(toggles[1::2], toggles[2::2] + [t_end]))
    current = dict(pts)
    assert len({round(b - a, 9) for a, b in offs}) == 1, "the off-time is fixed"
    assert max(i for _, i in pts) == LIMIT, "the current never exceeds the limit"
    assert all(current[b] == LIMIT for _, b in ons), "each on-interval ends at the limit"
    valleys = [current[b] for _, b in offs]
    assert all(v < LIMIT for v in valleys) and LIMIT - min(valleys) < 0.15 * LIMIT, "small ripple"
    assert all(tg in current for tg in toggles), "the output switches at the trace's corners"

    x0 = fs * 9.2
    tl = Timeline(x0, W - fs * 3.6, 0.0, t_end)
    i_zero, i_lim = H * 0.51, H * 0.165
    out_hi, out_lo = H * 0.64, H * 0.74
    label_x = x0 - fs * 0.9

    # ---- coil current ---------------------------------------------------------------
    s.line(tl.x0, i_zero, tl.x1, i_zero, t.border, p.stroke * 0.8)
    s.text(tl.x1 + fs * 0.5, i_zero + small * 0.36, "0", small, fill=t.muted_strong)
    s.line(tl.x0, i_lim, tl.x1, i_lim, t.accent, p.stroke,
           dash=f"{fs * 0.45:.2f},{fs * 0.4:.2f}", cap="butt")
    s.text(tl.x0, i_lim - fs * 0.6, "current limit (set by VREF)", weight="semibold",
           fill=t.accent)
    tr = analog(s, tl, i_zero, i_lim, pts, vmin=0.0, vmax=LIMIT, id="current")
    assert abs(tr["y"](LIMIT) - i_lim) < 1e-9, "the trace's peaks touch the limit line"
    s.text(label_x, (i_zero + i_lim) / 2 + fs * 0.36, "coil current", anchor="end",
           weight="semibold", fill=t.primary)

    # ---- driver output ----------------------------------------------------------------
    out = digital(s, tl, out_lo, out_lo - out_hi, toggles, initial=0, levels=("off", "on"),
                  color=t.muted_strong, id="output")
    assert out["rising"] == [a for a, _ in ons] and out["falling"] == [b for _, b in ons]
    mid = (out_hi + out_lo) / 2
    s.text(label_x, mid - fs * 0.2, "driver output", anchor="end", weight="semibold",
           fill=t.muted_strong)
    s.text(label_x, mid - fs * 0.2 + small * 1.35, "(PWM)", small, anchor="end",
           fill=t.muted_strong)
    note_y = out_lo + fs * 1.55
    s.text(tl.x(LEAD), note_y, "on = 12 V across the coil", fill=t.muted_strong)
    k = 4                                      # the off-interval the bracket marks
    with s.group("toff", data_t=round(offs[k][1], 4)):
        b = bracket(s, tl, offs[k][0], offs[k][1], out_lo + fs * 0.95, "fixed off-time",
                    label_at="right", color=t.ink)
    assert tl.x(LEAD) + s.measure("on = 12 V across the coil") + fs < b["xa"], \
        "the two notes under the output track collide"

    axis_y = note_y + fs * 1.5
    time_axis(s, tl, axis_y, arrow=True, label="time")
    assert axis_y + fs * 2 < H
    cursor(s, tl, tl.t1, i_lim - fs * 0.3, out_lo + fs * 0.4, color=t.ink, opacity=0, id="cursor")

    geo = {"tl": tl.geo()}
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
