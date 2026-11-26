"""Full step and quarter step: the two coil currents over one electrical cycle, and the rotor positions they give.

Electronics guide, chapter 1. Top: full-step mode, both currents at 70.7 %
and only changing sign, 4 rotor positions. Bottom: quarter-step mode, each
current stepping along a cosine or sine, 16 positions.

Invariants (asserted below): the quarter-step currents are cos and sin of
k x 22.5 degrees with magnitudes 0, 38.27, 70.71, 92.39, 100 % (A4988
datasheet, Table 2); the full-step currents are +/-70.71 %; one full step
is exactly 4 quarter steps and starts at the same angle; 200 x 4 = 800.
Element ids (row-*, cursor-*, dial-*-pointer, geo) are for animate.js.
"""
import json
import math

from figkit import LAB, SVG
from figkit.assets.electronics.stepper import dial
from figkit.assets.electronics.timing import Timeline, analog, bracket, cursor

PROFILES = {"web": 1.6}

HOME = 45.0                               # degrees: the A4988's home position
DATASHEET_LEVELS = (0.0, 38.27, 70.71, 92.39, 100.0)   # % of the current limit
FULL_STEPS_PER_REV = 200
MODES = {                                 # name -> steps per electrical cycle
    "full": 4,
    "quarter": 16,
}


def currents(mode):
    """[(angle, coil A, coil B)] for each step of one cycle from home."""
    n = MODES[mode]
    out = []
    for k in range(n):
        ang = HOME + 360 / n * k
        out.append((ang, math.cos(math.radians(ang)), math.sin(math.radians(ang))))
    return out


def pct(v):
    return f"{'+' if v > 0 else '−'}{abs(v) * 100:.3g} %"


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    full, quarter = currents("full"), currents("quarter")
    per_full = MODES["quarter"] // MODES["full"]
    assert per_full == 4 and FULL_STEPS_PER_REV * per_full == 800
    for _, a, b in full:
        assert round(abs(a) * 100, 2) == round(abs(b) * 100, 2) == 70.71
    seen = set()
    for k, (ang, a, b) in enumerate(quarter):
        assert ang == HOME + 22.5 * k
        for v in (a, b):
            assert round(abs(v) * 100, 2) in DATASHEET_LEVELS, (ang, v)
            seen.add(round(abs(v) * 100, 2))
    assert seen == set(DATASHEET_LEVELS), "the quarter-step levels are the datasheet's five"
    for i, (ang, a, b) in enumerate(full):
        assert quarter[per_full * i] == (ang, a, b), "a full step starts where 4 quarter steps start"

    # ---- layout --------------------------------------------------------------------
    cycle = MODES["quarter"]                  # time in quarter steps: one cycle = 16
    tl = Timeline(fs * 5.6, W * 0.60, 0, cycle)
    amp = H * 0.052
    dial_x, dial_r = W * 0.845, H * 0.118
    rows = {                                  # mode -> (title y, zero line of lane A, of lane B)
        "full": (H * 0.04, H * 0.19, H * 0.34),
        "quarter": (H * 0.49, H * 0.64, H * 0.79),
    }
    text = {
        "full": ("Full step", f"{FULL_STEPS_PER_REV} steps per revolution",
                 "both currents stay at 70.7 % of the limit and only change sign"),
        "quarter": ("Quarter step", f"{FULL_STEPS_PER_REV * per_full} steps per revolution",
                    "each current steps through 0, 38.3, 70.7, 92.4 and 100 % of the limit"),
    }
    top = rows["full"][1] - amp - fs * 0.4
    bottom = rows["quarter"][2] + amp + fs * 0.4
    for k in range(MODES["full"] + 1):        # full-step boundaries, through both rows
        x = tl.x(k * per_full)
        s.line(x, top, x, bottom, t.border, p.stroke * 0.8, cap="butt")

    geo = {"tl": tl.geo(), "rows": {}}
    for mode, (ty, ya, yb) in rows.items():
        data = currents(mode)
        n = MODES[mode]
        dt = cycle / n
        head, sub, detail = text[mode]
        with s.group(f"row-{mode}"):
            s.text(tl.x0, ty + fs * 0.75, head, weight="semibold", fill=t.primary)
            s.text(tl.x0 + s.measure(head, weight="semibold") + fs * 0.7, ty + fs * 0.75, sub)
            s.text(tl.x0, ty + fs * 0.75 + small * 1.4, detail, small, fill=t.muted_strong)
            peak = max(abs(a) for _, a, _ in data)
            for y0, name, col in ((ya, "coil A", 1), (yb, "coil B", 2)):
                s.line(tl.x0, y0, tl.x1, y0, t.border, p.stroke * 0.8)
                analog(s, tl, y0 + amp, y0 - amp, [(k * dt, row[col]) for k, row in enumerate(data)],
                       vmin=-1, vmax=1, step=True, label=name, id=f"{mode}-{name[-1]}")
                for sign in (1, -1):
                    s.text(tl.x1 + fs * 0.5, y0 - sign * peak * amp + small * 0.36,
                           pct(sign * peak), small, fill=t.muted_strong)
            cy = (ya + yb) / 2
            d = dial(s, dial_x, cy, dial_r, deg=data[0][0], ticks=[ang for ang, _, _ in data],
                     id=f"dial-{mode}")
            assert d["deg"] == HOME
            s.text(dial_x, cy + dial_r + fs * 1.5, "simplified motor:", small, anchor="middle",
                   fill=t.muted_strong)
            s.text(dial_x, cy + dial_r + fs * 1.5 + small * 1.35,
                   f"{n} steps of {360 / n:g}°", anchor="middle", weight="semibold")
        cursor(s, tl, tl.t1, ya - amp - fs * 0.4, yb + amp + fs * 0.4, opacity=0,
               id=f"cursor-{mode}")
        geo["rows"][mode] = {"n": n, "step_deg": 360 / n}
        assert dial_x - dial_r > tl.x1 + fs * 0.5 + s.measure(pct(-1), small) + fs, \
            "the dial collides with the level labels"

    # one full step = 4 quarter steps: the same stretch of both rows
    by = (rows["full"][2] + amp + rows["quarter"][0]) / 2 + fs * 0.1
    bracket(s, tl, 0, per_full, by, f"1 full step = {per_full} quarter steps",
            label_at="right", color=t.accent, weight="semibold")
    cy_ = bottom + fs * 1.3
    bracket(s, tl, 0, cycle, cy_, "one electrical cycle", side="below", color=t.muted_strong,
            size=small)
    assert cy_ + fs * 2 < H, "the cycle bracket runs off the figure"

    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
