"""The arm's whole control chain: Python, the Bridge, the sketch, and the hardware the sketch drives.

Electronics guide, overview page. Inside a dashed outline (the Arduino Uno
Q): Python -> Bridge -> sketch. To its right, three rows of hardware, all
connected to the sketch: STEP and DIR to the CNC shield's drivers and on to
the stepper motors; the limit switches, reporting back; a pulse to the
gripper servo. The two supplies are grey, a separate layer from the signals.
Signal flow, not wiring.

Invariants (asserted below): every actuator is reached from Python, and only
through the Bridge and the sketch; the limit switches feed only the sketch;
each supply feeds exactly one thing and neither feeds the Uno Q; the counts
(drivers, motors, switches, joints) agree.
"""
from figkit import LAB, SVG

PROFILES = {"web": 16 / 9}

JOINTS = 4
# block -> (title, detail lines)
BLOCKS = {
    "python": ("Python", ("Linux side", "decides where to go")),
    "sketch": ("Sketch", ("microcontroller", "makes the pulses")),
    "shield": ("CNC shield", (f"{JOINTS} × A4988 drivers",)),
    "motors": (f"{JOINTS} stepper motors", (f"joints 1–{JOINTS}",)),
    "switches": (f"{JOINTS} limit switches", ("one per joint",)),
    "servo": ("Gripper servo", ()),
}
SUPPLIES = {"v12": "12 V supply", "v5": "5–6 V supply"}
ON_BOARD = ("python", "sketch")                 # inside the Arduino Uno Q
BRIDGE = "Bridge"
# signal arrows: (from, to, label)
SIGNALS = (
    ("python", "sketch", BRIDGE),
    ("sketch", "shield", "STEP, DIR"),
    ("shield", "motors", None),
    ("switches", "sketch", None),
    ("sketch", "servo", "pulse width"),
)
POWER = (("v12", "shield"), ("v5", "servo"))    # (supply, what it feeds)
ACTUATORS = ("motors", "servo")


def reachable(start, edges):
    seen, todo = set(), [start]
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += [b for a, b, *_ in edges if a == n]
    return seen


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert set(ACTUATORS) <= reachable("python", SIGNALS), "an actuator Python cannot reach"
    no_sketch = [e for e in SIGNALS if "sketch" not in e[:2]]
    assert not set(ACTUATORS) & reachable("python", no_sketch), \
        "every path from Python to an actuator passes through the sketch"
    assert [e for e in SIGNALS if e[0] == "python"] == [("python", "sketch", BRIDGE)], \
        "Python talks only to the sketch, over the Bridge"
    assert [b for a, b, _ in SIGNALS if a == "switches"] == ["sketch"]
    assert sorted(a for a, _ in POWER) == sorted(SUPPLIES), "each supply feeds exactly one thing"
    assert not {b for _, b in POWER} & set(ON_BOARD), "no motor or servo supply into the Uno Q"
    assert dict(POWER) == {"v12": "shield", "v5": "servo"}
    assert all(str(JOINTS) in BLOCKS[k][0] + BLOCKS[k][1][0]
               for k in ("shield", "motors", "switches")), "the counts agree"

    # ---- layout --------------------------------------------------------------------
    def width(key):
        title, detail = BLOCKS[key]
        return max([s.measure(title, weight="semibold")]
                   + [s.measure(d, small) for d in detail]) + fs * 1.5

    m = fs * 0.6                                   # outer margin
    pad = fs * 0.9                                 # board outline to its blocks
    clear = fs * 0.4                               # arrow end to a block
    rows = [H * 0.28, H * 0.5, H * 0.72]       # motors, switches, servo
    bh = fs * 4.3
    box = {}
    # the right-hand column: one block per row
    col_w = max(width(k) for k in ("motors", "switches", "servo"))
    for k, y in zip(("motors", "switches", "servo"), rows):
        box[k] = (W - m - col_w, y - bh / 2, col_w, bh)
    # the drivers, left of the motors
    sw = width("shield")
    box["shield"] = (box["motors"][0] - fs * 2.1 - sw, rows[0] - bh / 2, sw, bh)
    # the board: Python, a gap for the Bridge arrow, the sketch
    pw, kw = width("python"), width("sketch")
    bridge_gap = s.measure(BRIDGE, weight="semibold") + fs * 2.3
    ph = fs * 5.6
    box["python"] = (m + pad, rows[1] - ph / 2, pw, ph)
    kx = m + pad + pw + bridge_gap
    box["sketch"] = (kx, rows[0] - bh / 2, kw, rows[2] - rows[0] + bh)
    # the outline crosses the arrows on their shafts, clear of the arrowheads
    pad_r = clear + fs * 0.75 + fs * 0.5
    board = (m, rows[0] - bh / 2 - fs * 2.4, kx + kw + pad_r - m, 0)
    board = (*board[:3], rows[2] + bh / 2 + pad - board[1])
    board_x1 = board[0] + board[2]

    s.rect(*board, stroke=t.muted, width=p.stroke, r=fs,
           dash=f"{fs * 0.5:.2f},{fs * 0.45:.2f}")
    s.text(board[0] + fs * 0.9, board[1] + fs * 1.45, "Arduino Uno Q", small,
           fill=t.muted_strong)

    for k, (bx, by, bw, bh_) in box.items():
        title, detail = BLOCKS[k]
        s.rect(bx, by, bw, bh_, fill=t.primary_soft, r=fs * 0.7)
        top = by + bh_ / 2 - (fs + small * 1.3 * len(detail)) / 2
        s.text(bx + bw / 2, top + fs * 0.78, title, anchor="middle", weight="semibold",
               fill=t.primary)
        for i, d in enumerate(detail):
            s.text(bx + bw / 2, top + fs * 0.78 + small * 1.3 * (i + 1), d, small,
                   anchor="middle", fill=t.muted_strong)

    def right(k):
        return box[k][0] + box[k][2]

    def label(xa, xb, y, text):
        """A signal's name above its arrow, centred in the clear span xa..xb."""
        assert s.measure(text, small, "semibold") < xb - xa - fs * 0.3, f"{text!r} does not fit"
        s.text((xa + xb) / 2, y - fs * 0.6, text, small, anchor="middle", weight="semibold",
               fill=t.primary)

    # ---- signals -------------------------------------------------------------------
    lw = p.stroke * 1.3
    for a, b, text in SIGNALS:
        y = rows[1] if "python" in (a, b) or "switches" in (a, b) else \
            rows[0] if "shield" in (a, b) else rows[2]
        if box[a][0] < box[b][0]:
            xa, xb = right(a) + clear, box[b][0] - clear
        else:                                       # the switches report back, right to left
            xa, xb = box[a][0] - clear, right(b) + clear
        assert abs(xb - xa) > fs * 1.2, f"the arrow {a} -> {b} is too short"
        names = text.split(", ") if text and text != BRIDGE else [text]
        if len(names) == 2:                         # two signals: two arrows, named above and below
            dy = fs * 0.62
            for sign, name in zip((-1, 1), names):
                s.arrow(xa, y + sign * dy, xb, y + sign * dy, t.primary, lw)
                assert s.measure(name, small, "semibold") < xb - board_x1 - fs * 0.5, \
                    f"{name!r} does not fit"
                s.text((board_x1 + xb) / 2, y + sign * (dy + fs * 0.55) + (small * 0.72 if sign > 0 else 0),
                       name, small, anchor="middle", weight="semibold", fill=t.primary)
            continue
        s.arrow(xa, y, xb, y, t.primary, lw)
        if text == BRIDGE:
            s.text((xa + xb) / 2, y - fs * 0.6, text, anchor="middle", weight="semibold",
                   fill=t.primary)
        elif text:                                  # outside the board outline
            label(board_x1 + p.stroke, max(xa, xb), y, text)
    assert right("sketch") < board_x1 < box["shield"][0], "the hardware sits outside the board"

    # ---- power: grey, from above the drivers and from below the servo -----------------
    th = fs * 2.1
    for key, target in POWER:
        text = SUPPLIES[key]
        bx, by, bw, bh_ = box[target]
        tw = s.measure(text) + fs * 1.4
        cx = bx + bw / 2
        above = target == "shield"
        ty = by - fs * 2.5 - th if above else by + bh_ + fs * 2.5
        s.rect(cx - tw / 2, ty, tw, th, fill=t.muted_soft, r=fs * 0.55)
        s.text(cx, ty + th / 2 + fs * 0.36, text, anchor="middle", fill=t.muted_strong)
        if above:
            s.arrow(cx, ty + th + clear * 0.7, cx, by - clear, t.muted_strong, lw)
        else:
            s.arrow(cx, ty - clear * 0.7, cx, by + bh_ + clear, t.muted_strong, lw)
        assert fs * 0.3 < ty and ty + th < H - fs * 0.3, f"{text!r} runs off the figure"
    assert board[1] > fs * 0.3 and board[1] + board[3] < H - fs * 0.3
    return s
