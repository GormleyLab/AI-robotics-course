"""A move with acceleration: the speed against time, and the STEP pulses that make it.

Electronics guide, chapter 6. Top: speed against time, a trapezoid (ramp
up, top speed, ramp down); the ramp's slope is setAcceleration, the flat
top setMaxSpeed, and the shaded area under it is the distance moved, in
steps. Bottom: the STEP pulses on the same time axis, far apart when slow
and closest together at top speed. Generic units, 32 pulses.

Invariants (asserted below): the k-th pulse rises exactly when the area
under the drawn curve reaches k; the whole area is the number of pulses;
the gaps shrink, hold and grow with the speed; every pulse has the same
width. Element ids (step, area-window, cursor, dot, count-*, geo) are for
animate.js.
"""
import json
import math

from figkit import LAB, SVG
from figkit.assets.electronics.timing import Timeline, cursor, digital, time_axis
from figkit.svg import _f

PROFILES = {"web": 2.2}

# The move, in generic units: time in "ticks", speed in steps per tick.
V_MAX = 4.0                # top speed: what setMaxSpeed sets
T_RAMP = 4.0               # time to reach it; the slope V_MAX / T_RAMP is setAcceleration
T_TOP = 4.0                # time at top speed
ACCEL = V_MAX / T_RAMP
T_END = 2 * T_RAMP + T_TOP
TAIL = 0.6                 # standing still, drawn before and after the move
PULSE = 0.09               # drawn pulse width (the real one is 5 us, far narrower)


def speed(t):
    """Speed at time t for the profile drawn."""
    if t <= 0 or t >= T_END:
        return 0.0
    return min(ACCEL * t, V_MAX, ACCEL * (T_END - t))


def distance(t):
    """Steps moved by time t: the area under speed() from 0 to t."""
    t = min(max(t, 0.0), T_END)
    if t <= T_RAMP:
        return ACCEL * t * t / 2
    ramp = ACCEL * T_RAMP ** 2 / 2
    if t <= T_RAMP + T_TOP:
        return ramp + V_MAX * (t - T_RAMP)
    return 2 * ramp + V_MAX * T_TOP - ACCEL * (T_END - t) ** 2 / 2


def pulse_time(k):
    """When the k-th pulse is due: the time at which distance() reaches k."""
    ramp = ACCEL * T_RAMP ** 2 / 2
    total = 2 * ramp + V_MAX * T_TOP
    if k <= ramp:
        return math.sqrt(2 * k / ACCEL)
    if k <= ramp + V_MAX * T_TOP:
        return T_RAMP + (k - ramp) / V_MAX
    return T_END - math.sqrt(2 * (total - k) / ACCEL)


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    corners = [(0.0, 0.0), (T_RAMP, V_MAX), (T_RAMP + T_TOP, V_MAX), (T_END, 0.0)]
    area = sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(corners, corners[1:]))
    n = round(area)
    assert area == n == 32 and distance(T_END) == area, "the area under the curve is the step count"
    rises = [pulse_time(k) for k in range(1, n + 1)]
    for k, tk in enumerate(rises, start=1):
        assert abs(distance(tk) - k) < 1e-9, f"pulse {k} is not where the distance reaches {k}"
    assert all(abs(speed(c[0]) - c[1]) < 1e-12 for c in corners), "the curve drawn is speed()"
    gaps = [b - a for a, b in zip(rises, rises[1:])]
    n_ramp = round(ACCEL * T_RAMP ** 2 / 2)
    n_top = round(V_MAX * T_TOP)
    assert (n_ramp, n_top) == (8, 16) and 2 * n_ramp + n_top == n
    up, top, down = gaps[:n_ramp - 1], gaps[n_ramp:n_ramp + n_top - 1], gaps[n_ramp + n_top:]
    assert all(a > b for a, b in zip(up, up[1:])), "pulses close up while speeding up"
    assert all(abs(g - 1 / V_MAX) < 1e-9 for g in top), "evenly spaced at top speed"
    assert all(a < b for a, b in zip(down, down[1:])), "pulses spread out while slowing down"
    assert abs(min(gaps) - 1 / V_MAX) < 1e-9 and PULSE < min(gaps) / 2
    assert rises[-1] == T_END, "the last step lands as the move ends"

    # ---- layout --------------------------------------------------------------------
    tl = Timeline(fs * 5.6, W - fs * 1.4, -TAIL, T_END + TAIL)
    v_top, v_zero = H * 0.19, H * 0.535             # y of top speed and of standing still
    step_hi, step_lo = H * 0.70, H * 0.81
    axis_y = step_lo + fs * 1.7
    band_y = (v_zero + step_hi) / 2 + small * 0.36  # the phase names, between the tracks

    def vy(v):
        return v_zero + (v_top - v_zero) * v / V_MAX

    # the three phases, with their boundaries
    phases = (("speeding up", 0.0, T_RAMP), ("top speed", T_RAMP, T_RAMP + T_TOP),
              ("slowing down", T_RAMP + T_TOP, T_END))
    for name, ta, tb in phases:
        s.text(tl.x((ta + tb) / 2), band_y, name, small, anchor="middle", fill=t.muted_strong)
    for tb in (T_RAMP, T_RAMP + T_TOP):
        # down to the pulses, not through them: a pulse rises exactly on each boundary
        for ya, yb in ((v_top, band_y - small * 1.25), (band_y + small * 0.6, step_hi - fs * 0.45)):
            s.line(tl.x(tb), ya, tl.x(tb), yb, t.muted, p.stroke * 0.7,
                   dash=f"{fs * 0.25:.2f},{fs * 0.3:.2f}")

    # ---- speed against time ----------------------------------------------------------
    pts = [(tl.t0, 0.0)] + corners + [(tl.t1, 0.0)]
    xy = [(tl.x(a), vy(v)) for a, v in pts]
    line = "M" + " L".join(f"{_f(x)},{_f(y)}" for x, y in xy)
    lw = p.stroke * 1.4
    # the plan: the whole curve, thin and grey (hidden under the blue one when the move is done)
    s.add(f'<path d="{line}" fill="none" stroke="{t.muted}" stroke-width="{_f(p.stroke * 0.8)}" '
          f'stroke-linejoin="round"/>')
    # what has happened so far: the area and the curve, revealed through area-window
    padw = lw * 1.5
    s.defs.append(f'<clipPath id="area-clip"><rect id="area-window" x="{_f(tl.x0 - padw)}" '
                  f'y="{_f(v_top - padw)}" width="{_f(tl.x1 - tl.x0 + 2 * padw)}" '
                  f'height="{_f(v_zero - v_top + 2 * padw)}"/></clipPath>')
    with s.group("area"):
        s.add('<g clip-path="url(#area-clip)">')
        poly = " ".join(f"{_f(tl.x(a))},{_f(vy(v))}" for a, v in corners)
        s.add(f'<polygon points="{poly}" fill="{t.primary_soft}"/>')
        s.add(f'<path d="{line}" fill="none" stroke="{t.primary}" stroke-width="{_f(lw)}" '
              f'stroke-linejoin="round" stroke-linecap="round"/>')
        s.add("</g>")
    s.text(tl.x0 - fs * 0.9, (v_top + v_zero) / 2 + fs * 0.36, "speed", anchor="end",
           weight="semibold", fill=t.primary)

    # the top is setMaxSpeed, the slope setAcceleration
    s.text(tl.x(T_RAMP + T_TOP / 2), v_top - fs * 0.7, "setMaxSpeed", anchor="middle")
    frac = 0.72                                     # how far up the ramp its name sits
    slope = "slope: setAcceleration"
    sx = tl.x(T_RAMP * frac) - fs * 1.0
    sy = vy(V_MAX * frac)
    s.text(sx, sy, slope, anchor="end")
    assert sx - s.measure(slope) > tl.x0 + fs * 0.3, "the slope label hits the margin"
    assert sy - fs < vy(speed(T_RAMP * frac)) + 1e-6 and v_top - fs * 1.6 > fs * 0.3

    # the area is the distance: a count of steps that the animation runs up
    cx = tl.x(T_END / 2)
    cy = (v_top + v_zero) / 2
    s.text(cx, cy - fs * 0.35, "area = distance moved", anchor="middle", fill=t.muted_strong)
    for k in range(n + 1):
        with s.group(f"count-{k}", opacity=1 if k == n else 0):
            s.text(cx, cy + fs * 1.35, f"{k} step" + ("" if k == 1 else "s"), fs * 1.2,
                   anchor="middle", weight="semibold", fill=t.primary)

    # ---- the pulses, on the same time axis -----------------------------------------------
    edges = [e for r in rises for e in (r, r + PULSE)]
    st = digital(s, tl, step_lo, step_lo - step_hi, edges, label="STEP", rising=t.accent, id="step")
    assert st["rising"] == rises and len(st["falling"]) == n, "every pulse is on the track"
    assert {round(f - r, 9) for r, f in zip(st["rising"], st["falling"])} == {PULSE}
    assert (min(gaps) - PULSE) * tl.scale > lw * 2.2, "the fastest pulses merge into a bar"
    time_axis(s, tl, axis_y, arrow=True, label="time")
    assert axis_y + fs * 0.5 + small + fs * 0.4 < H

    # ---- for the animation: the cursor and the dot that rides the curve --------------------
    cursor(s, tl, tl.t1, v_top - fs * 0.3, step_lo + fs * 0.35, color=t.ink, opacity=0, id="cursor")
    with s.group("dot", opacity=0, data_x=round(tl.x1, 3), data_y=round(v_zero, 3)):
        s.circle(tl.x1, v_zero, fs * 0.38, fill=t.surface, stroke=t.ink, width=lw)
    geo = {"tl": tl.geo(), "rising": [round(r, 6) for r in rises], "n": n,
           "v_zero": round(v_zero, 3), "v_top": round(v_top, 3), "v_max": V_MAX,
           "accel": ACCEL, "t_end": T_END}
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
