"""The A4988 driver module's 16 pins, grouped by what they do.

Electronics guide, chapter 1. The module from above with each run of pins
bracketed and named in plain words, and the current-limit trimmer.

Invariants (asserted below): 16 pins in the order printed on the module;
every pin is in exactly one group; every group is a run of neighbouring
pins on one side.
"""
from figkit import LAB, SVG
from figkit.assets.electronics.driver import LEFT, RIGHT, RIGHT_KEYS, a4988
from figkit.svg import _f

PROFILES = {"web": 16 / 9}

# (pin keys, heading, detail, colour role) top to bottom on each side
GROUPS_LEFT = (
    (("ENABLE",), "Control", "ENABLE: LOW = on", "primary"),
    (("MS1", "MS2", "MS3"), "Microstep select", None, "ink"),
    (("RESET", "SLEEP"), "Tied together", None, "ink"),
    (("STEP", "DIR"), "Control", "step and direction", "primary"),
)
GROUPS_RIGHT = (
    (("VMOT", "GND_MOTOR"), "Motor power", "8–35 V", "accent"),
    (("2B", "2A"), "One motor coil", None, "ink"),
    (("1A", "1B"), "The other coil", None, "ink"),
    (("VDD", "GND_LOGIC"), "Logic power", "3–5.5 V", "ink"),
)


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert LEFT == ("ENABLE", "MS1", "MS2", "MS3", "RESET", "SLEEP", "STEP", "DIR")
    assert RIGHT == ("VMOT", "GND", "2B", "2A", "1A", "1B", "VDD", "GND")
    for groups, keys in ((GROUPS_LEFT, LEFT), (GROUPS_RIGHT, RIGHT_KEYS)):
        flat = [k for g in groups for k in g[0]]
        assert tuple(flat) == tuple(keys), "every pin in exactly one group, in pin order"
    assert len(LEFT) + len(RIGHT_KEYS) == 16

    colour = {"primary": t.primary, "accent": t.accent, "ink": t.muted_strong}
    pin_colors = {k: colour[role] for g in (GROUPS_LEFT, GROUPS_RIGHT)
                  for keys, _, _, role in g for k in keys if role != "ink"}
    h = H * 0.76
    m = a4988(s, W / 2, H * 0.445, h, pin_colors=pin_colors, id="module")
    x0, y0, x1, y1 = m["box"]
    pitch = m["pitch"]

    # ---- one bracket and name per group ---------------------------------------------
    for side, groups in ((-1, GROUPS_LEFT), (1, GROUPS_RIGHT)):
        names = [m["names"][k] for g in groups for k in g[0]]
        edge = m["label_x"][0 if side < 0 else 1]
        bx = edge + side * (max(s.measure(n) for n in names) + fs * 0.8)
        for keys, head, detail, role in groups:
            ya = m["pins"][keys[0]][1] - pitch * 0.32
            yb = m["pins"][keys[-1]][1] + pitch * 0.32
            tick = fs * 0.4
            s.add(f'<path d="M{_f(bx - side * tick)},{_f(ya)} H{_f(bx)} V{_f(yb)} '
                  f'H{_f(bx - side * tick)}" fill="none" stroke="{t.muted_strong}" '
                  f'stroke-width="{_f(p.stroke)}" stroke-linejoin="round" stroke-linecap="round"/>')
            tx = bx + side * fs * 0.7
            anchor = "end" if side < 0 else "start"
            mid = (ya + yb) / 2
            head_color = {"primary": t.primary, "accent": t.accent, "ink": t.ink}[role]
            if detail:
                s.text(tx, mid - fs * 0.25, head, anchor=anchor, weight="semibold", fill=head_color)
                s.text(tx, mid - fs * 0.25 + small * 1.35, detail, small, anchor=anchor,
                       fill=t.muted_strong)
            else:
                s.text(tx, mid + fs * 0.36, head, anchor=anchor, weight="semibold", fill=head_color)
            widest = max(s.measure(head, weight="semibold"), s.measure(detail or "", small))
            assert fs * 0.4 < tx + side * widest < W - fs * 0.4, f"{head!r} runs off the figure"

    # ---- the trimmer -------------------------------------------------------------------
    tx, ty, tr = m["trimmer"]
    ly = y1 + fs * 1.7
    s.leader([(tx, ty + tr + p.stroke), (tx, ly), (tx + fs * 0.9, ly)],
             "current-limit trimmer (sets VREF)")
    assert ly + fs < H
    return s
