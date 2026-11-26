"""A limit switch wired normally closed, in three states: lever free, lever pressed, a wire off.

Electronics guide, chapter 4, step 5. Each panel: the micro switch with COM
to ground and NC to the input pin, the pin's pull-up to 3.3 V drawn inside
the Uno Q, and what the pin reads.

Invariants (asserted below): the pin reads LOW, HIGH, HIGH in the three
states, by one rule (LOW only while the switch connects the pin to ground);
each switch is drawn in the state the rule was given; NO has no wire. Not to
scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics.switch import micro_switch
from figkit.assets.electronics.wire import wire

PROFILES = {"web": 552 / 318}

# (heading, lever pressed, both wires in place, note under the reading)
STATES = (
    ("Lever free", False, True, "the switch connects the pin to ground"),
    ("Lever pressed", True, True, "the pull-up pulls the pin high"),
    ("A wire has come off", False, False, "same as pressed: the joint stops"),
)


def reads(pressed, wired):
    """What the pin reads with its pull-up on: LOW only while the switch
    joins it to ground through COM and NC."""
    return "LOW" if (not pressed and wired) else "HIGH"


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)
    lw = p.stroke

    assert [reads(pr, wi) for _, pr, wi, _ in STATES] == ["LOW", "HIGH", "HIGH"]

    n = len(STATES)
    pw = W / n
    sw_w = pw * 0.47
    sw_y = H * 0.28
    box_y0, box_y1 = H * 0.565, H * 0.80
    for i, (head, pressed, wired, note) in enumerate(STATES):
        cx = pw * (i + 0.5)
        level = reads(pressed, wired)
        if i:
            s.line(pw * i, H * 0.05, pw * i, H * 0.95, t.border, lw)
        s.text(cx, H * 0.085, head, anchor="middle", weight="semibold", fill=t.ink)

        # ---- the switch ---------------------------------------------------------
        sw = micro_switch(s, cx, sw_y, sw_w, pressed=pressed, labels=False, id=f"sw-{i}")
        assert (sw["closed"] == "NC") == (not pressed), "the contact drawn matches the lever"
        s.text(sw["COM"][0] - fs * 0.55, sw["COM"][1] - small * 0.1, "COM", small, anchor="end")
        s.text(sw["NC"][0] + fs * 0.55, sw["NC"][1] - small * 0.1, "NC", small)
        s.text(sw["NO"][0], sw["NO"][1] + small * 1.15, "NO", small, anchor="middle")
        s.text(sw["NO"][0], sw["NO"][1] + small * 2.35, "not used", small, anchor="middle",
               fill=t.muted_strong)

        # ---- the Uno Q: ground, the input pin and its pull-up ------------------------
        bx0, bx1 = cx - pw * 0.42, cx + pw * 0.42
        s.rect(bx0, box_y0, bx1 - bx0, box_y1 - box_y0, fill=t.primary_soft, stroke=t.primary,
               width=lw, r=fs * 0.5)
        gnd = (sw["COM"][0], box_y0)
        pin = (sw["NC"][0], box_y0)
        for q in (gnd, pin):
            s.circle(*q, fs * 0.3, fill=t.surface, stroke=t.primary, width=lw * 1.2)
        s.text(gnd[0], box_y0 + fs * 1.45, "GND", small, anchor="middle", weight="semibold")
        s.text(bx0 + fs * 0.6, box_y1 - fs * 0.6, "Uno Q", small, fill=t.primary, weight="semibold")
        # pull-up: from the pin, through a resistor, to 3.3 V
        rx = pin[0]
        r0, r1 = box_y0 + fs * 1.0, box_y0 + fs * 2.9
        s.line(rx, box_y0 + fs * 0.3, rx, r0, t.ink, lw)
        s.rect(rx - fs * 0.32, r0, fs * 0.64, r1 - r0, fill=t.surface, stroke=t.ink, width=lw)
        s.line(rx, r1, rx, box_y1 - fs * 1.6, t.ink, lw)
        s.text(rx, box_y1 - fs * 0.55, "3.3 V", small, anchor="middle", weight="semibold")
        s.text(rx - fs * 0.75, (r0 + r1) / 2 + small * 0.36, "pull-up", small, anchor="end",
               fill=t.muted_strong)
        s.text(rx + fs * 0.75, box_y0 + fs * 1.45, "pin", small, fill=t.primary, weight="semibold")
        assert rx + fs * 0.75 + s.measure("pin", small, "semibold") < bx1

        # ---- the two wires: COM to ground, NC to the pin ----------------------------
        wire(s, [sw["COM"], (gnd[0], box_y0 - fs * 0.3)], role="ground", ends="start")
        top, bottom = sw["NC"], (pin[0], box_y0 - fs * 0.3)
        if wired:
            wire(s, [top, bottom], role="signal", ends="start")
        else:                       # the signal wire has come off: a gap, marked
            mid = (top[1] + bottom[1]) / 2 + fs * 0.9
            g = fs * 0.55
            wire(s, [top, (top[0], mid - g)], role="signal", ends="start")
            wire(s, [(top[0], mid + g), bottom], role="signal", ends=None)
            for dy in (-g, g):
                s.line(top[0] - fs * 0.4, mid + dy + fs * 0.2, top[0] + fs * 0.4, mid + dy - fs * 0.2,
                       t.accent, lw * 1.3)

        # ---- what the pin reads -------------------------------------------------------
        color = t.primary if level == "LOW" else t.accent
        ry = box_y1 + fs * 2.0
        s.text(cx, ry, f"pin reads {level}", fs * 1.15, anchor="middle", weight="bold", fill=color)
        s.text(cx, ry + fs * 1.45, note, small, anchor="middle", fill=t.muted_strong)
        assert s.measure(note, small) < pw - fs * 0.8, f"{note!r} is wider than its panel"
        assert ry + fs * 2.2 < H
    return s
