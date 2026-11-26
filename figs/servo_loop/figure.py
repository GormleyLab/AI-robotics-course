"""What is inside a hobby servo: a closed loop from control circuit to motor, gears and shaft, and back through a potentiometer.

Electronics guide, chapter 2. The forward path runs left to right inside a
dashed outline (the servo's case); the feedback path, in scarlet, returns
the measured angle from the output shaft to the control circuit.

Invariants (asserted below): the blocks form one closed loop that visits
every block once; the control signal enters only at the control circuit.
"""
from figkit import LAB, SVG

PROFILES = {"web": 2.3}

# block -> (title, detail lines)
BLOCKS = {
    "control": ("Control circuit", ("compares the target", "with the measured angle")),
    "motor": ("DC motor", ()),
    "gears": ("Gear train", ()),
    "shaft": ("Output shaft", ("and horn",)),
    "pot": ("Potentiometer", ("on the output shaft",)),
}
# arrows: (from, to, label)
FORWARD = (("control", "motor", None), ("motor", "gears", None), ("gears", "shaft", None))
FEEDBACK = (("shaft", "pot", None), ("pot", "control", "measured angle"))
INPUT = "control"                      # where the control signal enters


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    nxt = {}
    for a, b, _ in FORWARD + FEEDBACK:
        assert a not in nxt, f"{a} has two successors"
        nxt[a] = b
    assert set(nxt) == set(BLOCKS), "every block has exactly one successor"
    seen, node = [], INPUT
    while node not in seen:
        seen.append(node)
        node = nxt[node]
    assert node == INPUT and len(seen) == len(BLOCKS), "one closed loop through every block"

    # ---- layout --------------------------------------------------------------------
    def size(key):
        title, detail = BLOCKS[key]
        w = max([s.measure(title, weight="semibold")] + [s.measure(d, small) for d in detail])
        return w + fs * 1.8

    row = ["control", "motor", "gears", "shaft"]
    widths = {k: size(k) for k in BLOCKS}
    gap = fs * 2.3
    case_x1 = W - fs * 0.9
    total = sum(widths[k] for k in row) + gap * (len(row) - 1)
    x = case_x1 - fs * 1.1 - total
    bh = fs * 4.6
    y_fwd, y_back = H * 0.36, H * 0.74
    box = {}
    for k in row:
        box[k] = (x, y_fwd - bh / 2, widths[k], bh)
        x += widths[k] + gap
    sx = box["shaft"][0] + box["shaft"][2] / 2
    box["pot"] = (box["gears"][0] + box["gears"][2] / 2 - widths["pot"] / 2, y_back - bh / 2,
                  widths["pot"], bh)
    case = (box["control"][0] - fs * 1.1, y_fwd - bh / 2 - fs * 2.4, 0, 0)
    case = (case[0], case[1], case_x1 - case[0], y_back + bh / 2 + fs * 1.1 - case[1])
    assert case[1] > fs * 0.4 and case[1] + case[3] < H - fs * 0.4, "the case runs off the figure"

    s.rect(*case, stroke=t.muted, width=p.stroke, r=fs, dash=f"{fs * 0.5:.2f},{fs * 0.45:.2f}")
    s.text(case[0] + fs * 0.9, case[1] + fs * 1.45, "inside the servo", small, fill=t.muted_strong)

    for k, (bx, by, bw, bh_) in box.items():
        title, detail = BLOCKS[k]
        s.rect(bx, by, bw, bh_, fill=t.primary_soft, r=fs * 0.7)
        lines = 1 + len(detail)
        top = by + bh_ / 2 - (fs + small * 1.3 * (lines - 1)) / 2
        s.text(bx + bw / 2, top + fs * 0.78, title, anchor="middle", weight="semibold",
               fill=t.primary)
        for i, d in enumerate(detail):
            s.text(bx + bw / 2, top + fs * 0.78 + small * 1.3 * (i + 1), d, small,
                   anchor="middle", fill=t.muted_strong)

    # ---- arrows --------------------------------------------------------------------
    clear = fs * 0.4
    for a, b, _ in FORWARD:
        xa = box[a][0] + box[a][2] + clear
        xb = box[b][0] - clear
        assert xb - xa > fs * 1.2, "a forward arrow is too short"
        s.arrow(xa, y_fwd, xb, y_fwd, t.primary, p.stroke * 1.3)
    # the control signal, from outside the case
    cx0 = box["control"][0]
    s.arrow(fs * 0.8, y_fwd, cx0 - clear, y_fwd, t.primary, p.stroke * 1.3)
    in_w = case[0] - fs * 0.8
    s.text(fs * 0.8, y_fwd - fs * 1.9, "control signal", weight="semibold", fill=t.primary)
    s.text(fs * 0.8, y_fwd - fs * 0.7, "(target angle)", small, fill=t.muted_strong)
    assert max(s.measure("control signal", weight="semibold"), s.measure("(target angle)", small)) \
        < in_w - fs * 0.3, "the input label crosses the case outline"
    # feedback: shaft -> potentiometer -> control circuit
    px, py, pw, ph = box["pot"]
    s.path_arrow([(sx, y_fwd + bh / 2 + clear), (sx, y_back), (px + pw + clear, y_back)],
                 color=t.accent, width=p.stroke * 1.3)
    ccx = box["control"][0] + box["control"][2] / 2
    s.path_arrow([(px - clear, y_back), (ccx, y_back), (ccx, y_fwd + bh / 2 + clear)],
                 color=t.accent, width=p.stroke * 1.3)
    label = FEEDBACK[1][2]
    lx = (ccx + px) / 2
    s.text(lx, y_back - fs * 0.6, label, anchor="middle", weight="semibold", fill=t.accent)
    assert s.measure(label, weight="semibold") < px - ccx - fs, "the feedback label does not fit"
    return s
