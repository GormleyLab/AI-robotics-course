"""The jumper caps to fit on the CNC shield: MS2 under every driver, and D12 and D13 for the fourth axis.

Electronics guide, chapter 4, step 1. Left: one driver socket with the
driver removed and a cap on the middle microstep pair. Middle: the A4988's
table of step sizes with the arm's row marked. Right: the fourth-axis jumper
block with caps on D12 and D13.

Invariants (asserted below): the table equals the A4988 truth table; pulses
per revolution are 200 x microsteps; the cap drawn is the arm's row (MS2
only, 800); the fourth-axis caps are D12 and D13; 4 + 2 = 6 caps. Not to
scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics.board import jumper_cap, pin_row
from figkit.assets.electronics.driver import LEFT, RIGHT_KEYS

PROFILES = {"web": 552 / 288}

FULL_STEPS = 200
# step size -> (microsteps per full step, pairs with a cap); A4988 datasheet, Table 1
MODES = (
    ("Full step", 1, ()),
    ("Half step", 2, ("MS1",)),
    ("Quarter step", 4, ("MS2",)),
    ("Eighth step", 8, ("MS1", "MS2")),
    ("Sixteenth step", 16, ("MS1", "MS2", "MS3")),
)
ARM = "Quarter step"
PAIRS = ("MS1", "MS2", "MS3")
PRINTED = ("M0", "M1", "M2")
AXIS4 = {"D12": "A STEP", "D13": "A DIR"}
SOCKETS = 4


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    truth = {"Full step": (0, 0, 0), "Half step": (1, 0, 0), "Quarter step": (0, 1, 0),
             "Eighth step": (1, 1, 0), "Sixteenth step": (1, 1, 1)}
    for name, micro, caps in MODES:
        assert tuple(int(k in caps) for k in PAIRS) == truth[name], f"{name} is not the A4988's row"
    assert [m for _, m, _ in MODES] == [1, 2, 4, 8, 16]
    arm = next(m for m in MODES if m[0] == ARM)
    assert arm[2] == ("MS2",) and FULL_STEPS * arm[1] == 800
    assert SOCKETS * len(arm[2]) + len(AXIS4) == 6, "six jumper caps in all"

    top = H * 0.16
    head_y = H * 0.085

    def heading(x, text, anchor="start"):
        s.text(x, head_y, text, anchor=anchor, weight="semibold", fill=t.primary)

    # ---- one driver socket, driver removed --------------------------------------------
    sh = H * 0.6
    pitch = sh / 8
    sw = sh * 0.75
    sx, sy = W * 0.035, top
    heading(sx, "Under each driver")
    s.rect(sx, sy, sw, sh, fill=t.surface, stroke=t.muted_strong, width=p.stroke, r=pitch * 0.25)
    for keys, px in ((LEFT, sx + pitch / 2), (RIGHT_KEYS, sx + sw - pitch / 2)):
        pin_row(s, px, sy + pitch / 2, keys, pitch=pitch, axis="y", style="hole",
                pad_r=pitch * 0.22)
    s.text(sx + pitch * 1.05, sy + pitch * 0.5 + small * 0.36, "EN", small, weight="semibold")
    cx = sx + sw / 2
    gap = (sw - 2 * pitch) / 3.1
    pairs = {}
    for i, (key, printed) in enumerate(zip(PAIRS, PRINTED)):
        mx = cx + (i - 1) * gap
        pts = pin_row(s, mx, sy + sh - pitch * 2.0, ["", ""], keys=[f"{key}a", f"{key}b"],
                      pitch=pitch * 1.0, axis="y", style="pin", pad_r=pitch * 0.2)
        pairs[key] = tuple(pts.values())
        s.text(mx, sy + sh - pitch * 2.75, key, small, anchor="middle", weight="semibold",
               fill=t.ink)
    assert gap > s.measure("MS2", small, "semibold") + fs * 0.2, "the pair names collide"
    for key in arm[2]:
        jumper_cap(s, *pairs[key])
    # where the cap goes, and what the board calls the pairs
    capx, capy = pairs["MS2"][1][0], pairs["MS2"][1][1] + pitch * 0.6
    ty = sy + sh + fs * 1.55
    s.line(capx, capy, capx, ty - fs * 0.95, t.accent, p.stroke)
    s.text(capx, ty, "one cap, on the middle pair", small, anchor="middle", weight="semibold",
           fill=t.accent)
    printed = f"(printed {' '.join(PRINTED)} on the board)"
    s.text(capx, ty + small * 1.4, printed, small, anchor="middle", fill=t.muted_strong)
    assert ty + small * 1.4 + fs * 0.5 < H
    for text in ("one cap, on the middle pair", printed):
        assert capx - s.measure(text, small, "semibold") / 2 > fs * 0.3, f"{text!r} runs off"

    # ---- the table of step sizes ---------------------------------------------------------
    tx = sx + sw + fs * 2.4
    heading(tx, "A cap sets that pin HIGH")
    name_w = max(s.measure(n, small, "semibold") for n, _, _ in MODES)
    c0 = tx + name_w + fs * 2.0                 # centre of the MS1 column
    cw = fs * 2.7
    c_end = c0 + 2 * cw + fs * 2.0              # where "pulses per revolution" starts
    row_h = (sy + sh - top - fs * 2.2) / len(MODES)
    hy = top + fs * 0.9
    for i, key in enumerate(PAIRS):
        s.text(c0 + i * cw, hy, key, small, anchor="middle", weight="semibold")
    s.text(c_end, hy - small * 0.65, "pulses per", small, fill=t.ink)
    s.text(c_end, hy + small * 0.65, "revolution", small, fill=t.ink)
    table_x1 = c_end + s.measure("revolution", small) + fs * 0.6
    y = top + fs * 2.2
    s.line(tx - fs * 0.5, y - fs * 0.25, table_x1, y - fs * 0.25, t.muted, p.stroke * 0.8)
    for name, micro, caps in MODES:
        mid = y + row_h / 2
        mine = name == ARM
        if mine:
            s.rect(tx - fs * 0.5, y + row_h * 0.06, table_x1 - tx + fs * 0.5, row_h * 0.88,
                   fill=t.primary_soft, r=fs * 0.4)
        s.text(tx, mid + small * 0.36, name, small, weight="semibold" if mine else "normal",
               fill=t.primary if mine else t.ink)
        for i, key in enumerate(PAIRS):
            px = c0 + i * cw
            a, b = (px, mid - row_h * 0.18), (px, mid + row_h * 0.18)
            for q in (a, b):
                s.rect(q[0] - fs * 0.13, q[1] - fs * 0.13, fs * 0.26, fs * 0.26, fill=t.muted_strong,
                       r=fs * 0.04)
            if key in caps:
                jumper_cap(s, a, b)
        s.text(c_end, mid + small * 0.36, f"{FULL_STEPS * micro}", small,
               weight="semibold" if mine else "normal", fill=t.primary if mine else t.ink)
        if mine:
            arm_mid = mid
        y += row_h
    ax = table_x1 + fs * 0.4

    # ---- the fourth-axis block --------------------------------------------------------------
    gx_label = W * 0.735
    heading(gx_label, "Fourth-axis jumpers")
    gp = H * 0.07
    gx = gx_label + fs * 3.0
    gy = top + fs * 1.3
    rows = ("X", "Y", "Z", "D12")
    grid = {}
    for r_, rname in enumerate(rows):
        pts = pin_row(s, gx, gy + r_ * gp, [""] * 4, keys=[f"{rname}{c}" for c in range(4)],
                      pitch=gp, axis="x", style="pin", pad_r=gp * 0.18)
        grid[rname] = list(pts.values())
        s.text(gx - gp * 0.6, gy + r_ * gp + small * 0.36, rname, small, anchor="end")
    last = grid["D12"]
    s.text(last[3][0] + gp * 0.6, last[3][1] + small * 0.36, "D13", small)
    fitted = {"D12": (last[0], last[1]), "D13": (last[2], last[3])}
    assert set(fitted) == set(AXIS4)
    for pair in fitted.values():
        jumper_cap(s, *pair)
    cy = gy + 3 * gp + gp * 0.55 + small * 1.0
    for (key, role), pair in zip(AXIS4.items(), fitted.values()):
        mx = (pair[0][0] + pair[1][0]) / 2
        s.text(mx, cy, "A.STP" if "STEP" in role else "A.DIR", small, anchor="middle",
               fill=t.muted_strong)
    ny = cy + fs * 2.0
    s.text(gx_label, ny, "D12 becomes the A socket's", small)
    s.text(gx_label, ny + small * 1.3, "STEP pin, D13 its DIR pin.", small)
    s.text(gx_label, ny + small * 1.3 * 2.4, "Leave the rows X, Y, Z open.", small,
           fill=t.muted_strong)
    assert gx_label + s.measure("D12 becomes the A socket's", small) < W - fs * 0.3
    assert last[3][0] + gp * 0.6 + s.measure("D13", small) < W - fs * 0.3
    assert ax < gx_label - fs * 0.5, "the table runs into the fourth-axis block"

    # the arm's row
    s.text(tx, sy + sh + fs * 1.55, f"The arm: {ARM.lower()}, {FULL_STEPS * arm[1]} pulses per revolution",
           small, weight="semibold", fill=t.primary)
    assert arm_mid > top
    return s
