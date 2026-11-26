"""How a stepper motor turns: the full-step sequence on a simplified two-phase motor.

Electronics guide, chapter 1. Left: the motor in state 1 (both coils on).
Right: the four states of the A4988's full-step mode in order, and the note
that a real NEMA 17 takes 1.8 degree steps, not the 90 degrees drawn.

Invariants (asserted below): the sequence is (A+,B+) (A-,B+) (A-,B-) (A+,B-);
each step, including the wrap from the last state to the first, reverses
exactly one coil and advances the rest position by 90 degrees; 50 teeth x 4
steps = 200 steps per revolution = 1.8 degrees per step. Element ids
(motor-*, hl-*) are for animate.js.
"""
import json

from figkit import LAB, SVG, wrap
from figkit.assets.electronics.stepper import field_angle, stepper

PROFILES = {"web": 16 / 9}

# (phase A, phase B) current direction in each state, in order (A4988
# datasheet Table 2, full-step mode: 45, 135, 225, 315 electrical degrees).
SEQUENCE = ((1, 1), (-1, 1), (-1, -1), (1, -1))
ROTOR_TEETH, STEPS_PER_TOOTH = 50, 4
STEPS_PER_REV = 200


def name(a, b):
    sign = {1: "+", -1: "−"}
    return f"A{sign[a]} B{sign[b]}"


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts -----------------------------------------------------------
    n = len(SEQUENCE)
    angles = [field_angle(a, b) for a, b in SEQUENCE]
    for i in range(n):
        (a0, b0), (a1, b1) = SEQUENCE[i], SEQUENCE[(i + 1) % n]
        assert abs(a0) == abs(b0) == 1, "both coils are on in every state"
        assert (a0 != a1) + (b0 != b1) == 1, "each step reverses exactly one coil"
        assert (angles[(i + 1) % n] - angles[i]) % 360 == 90, "each step is a quarter turn"
    assert [name(*st) for st in SEQUENCE] == ["A+ B+", "A− B+", "A− B−", "A+ B−"]
    assert ROTOR_TEETH * STEPS_PER_TOOTH == STEPS_PER_REV and 360 / STEPS_PER_REV == 1.8

    # ---- the motor, in state 1 -------------------------------------------------
    R = H * 0.405
    mx, my = fs * 1.2 + R, H * 0.5
    a, b = SEQUENCE[0]
    stepper(s, mx, my, R, a=a, b=b, id="motor")

    # ---- the four states, in order ----------------------------------------------
    x0, x1 = mx + R + fs * 2.2, W - fs * 0.8
    cell = (x1 - x0) / n
    r = min(cell * 0.36, H * 0.1)
    top = H * 0.17
    s.text(x0, top + fs * 0.75, "Full-step sequence: both coils on", weight="semibold",
           fill=t.primary)
    cy = top + fs * 2.4 + r
    label_y = cy + r + fs * 1.5
    box = (cy - r - fs * 0.6, label_y + fs * 0.7)            # top, bottom of a state card
    centres = []
    for i, (a, b) in enumerate(SEQUENCE):
        cx = x0 + cell * (i + 0.5)
        centres.append(cx)
        stepper(s, cx, cy, r, a=a, b=b, labels=False)
        s.text(cx, label_y, name(a, b), anchor="middle", weight="semibold")
        with s.group(f"hl-{i}", opacity=1 if i == 0 else 0):
            s.rect(cx - cell * 0.46, box[0], cell * 0.92, box[1] - box[0], stroke=t.accent,
                   width=p.stroke * 1.4, r=fs * 0.6)
    for ca, cb in zip(centres, centres[1:]):
        s.arrow(ca + r + fs * 0.35, cy, cb - r - fs * 0.35, cy, t.muted_strong,
                head=fs * 0.6)
    assert centres[1] - centres[0] - 2 * r - fs * 0.7 > fs * 0.9, "arrows too short"
    # and round again: from the last state back to the first
    back = box[1] + fs * 0.9
    s.path_arrow([(centres[-1], box[1] + fs * 0.25), (centres[-1], back),
                  (centres[0], back), (centres[0], box[1] + fs * 0.5)],
                 color=t.muted_strong, head=fs * 0.6, radius=fs * 0.5)

    # ---- what the drawing leaves out ----------------------------------------------
    y = back + fs * 1.5
    width = x1 - x0
    how = ("A+ and A− are the two directions of the current in coil A. Each step reverses "
           "one coil, and the rotor turns one step to stay between the two N poles.")
    assert len(wrap(how, width, fs, t.font)) == 3, "the explanation should set as three lines"
    y += s.block(x0, y, how, width) + fs * 0.9
    note = (f"Simplified motor: one step is 90° here.\nA real NEMA 17 has {ROTOR_TEETH} "
            f"rotor teeth, so one full step\nis {360 / STEPS_PER_REV:g}° "
            f"({STEPS_PER_REV} steps per revolution).")
    assert len(wrap(note, width, small, t.font)) == 3, "the note should set as three lines"
    bottom = y + s.block(x0, y, note, width, size=small, fill=t.muted_strong, leading=1.3)
    assert bottom < H - fs * 0.5, "the notes run off the figure"

    geo = {"sequence": SEQUENCE, "angles": angles}
    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
