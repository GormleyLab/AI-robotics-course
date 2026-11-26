"""The CNC Shield V3 from above: what each part is on the arm and which Arduino pin it uses.

Electronics guide, chapter 4. Four driver sockets (X, Y, Z, A) with the
joint each drives and its STEP and DIR pins, the motor connector beside each,
the 12 V screw terminal, EN, the fourth-axis jumpers, and the end-stop,
Abort and Hold pins with what the arm connects to them.

Invariants (asserted below): every label is drawn from one pin map, which
equals the chapter's table and agrees with the shield's wiring in
figkit.assets.electronics.board; no Arduino pin is used twice. Not to scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics import board as bd

PROFILES = {"web": 1.6}

# The arm's pin map (chapters 3 and 4).
JOINTS = {            # joint -> (name, shield socket, STEP, DIR)
    1: ("waist", "X", "D2", "D5"),
    2: ("shoulder", "Y", "D3", "D6"),
    3: ("elbow", "Z", "D4", "D7"),
    4: ("wrist", "A", "D12", "D13"),
}
ENABLE = "D8"
SERVO = ("X", "D9")                                   # X end-stop pins
SWITCHES = {1: ("Y", "D10"), 2: ("Z", "D11"), 3: ("Abort", "A0"), 4: ("Hold", "A1")}


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert {j: v[1:] for j, v in JOINTS.items()} == {
        1: ("X", "D2", "D5"), 2: ("Y", "D3", "D6"), 3: ("Z", "D4", "D7"), 4: ("A", "D12", "D13")}
    assert (ENABLE, SERVO) == ("D8", ("X", "D9"))
    assert SWITCHES == {1: ("Y", "D10"), 2: ("Z", "D11"), 3: ("Abort", "A0"), 4: ("Hold", "A1")}
    for _, sock, step, direction in JOINTS.values():
        assert bd.SHIELD_SOCKETS[sock] == (step, direction), f"socket {sock} is wired otherwise"
    assert bd.SHIELD_ENABLE == ENABLE and bd.SHIELD_ENDSTOP_PIN[SERVO[0]] == SERVO[1]
    for where, pin in SWITCHES.values():
        assert {**bd.SHIELD_ENDSTOP_PIN, **bd.SHIELD_CONTROL_PIN}[where] == pin
    used = [x for v in JOINTS.values() for x in v[2:]] + [ENABLE, SERVO[1]] \
        + [pin for _, pin in SWITCHES.values()]
    assert len(used) == len(set(used)) == 14, "no pin is used twice"

    # ---- the shield ----------------------------------------------------------------
    bw = W * 0.6
    bx, by = (W - bw) / 2 + fs * 0.4, H * 0.135
    sh = bd.cnc_shield(s, bx, by, bw, axis4=("D12", "D13"), id="shield")
    x0, y0, x1, y1 = sh["box"]
    assert y1 < H - fs * 0.5

    # in each socket: the joint it drives and its two pins
    for j, (name, sock, step, direction) in JOINTS.items():
        sx0, sy0, sx1, sy1 = sh["sockets"][sock]["box"]
        cx = (sx0 + sx1) / 2
        lines = [(f"Joint {j}", "semibold", t.ink), (name, "normal", t.muted_strong),
                 (f"STEP {step}", "semibold", t.primary), (f"DIR {direction}", "semibold", t.primary)]
        ty = sy0 + (sy1 - sy0) * 0.25
        for text, weight, color in lines:
            assert s.measure(text, small, weight) < (sx1 - sx0) - 2 * sh["pitch"], f"{text!r} too wide"
            s.text(cx, ty, text, small, anchor="middle", weight=weight, fill=color)
            ty += small * 1.32

    def mark(pt):                       # a pin the arm uses, in blue
        r = sh["pitch"] * 0.2
        s.rect(pt[0] - r, pt[1] - r, 2 * r, 2 * r, fill=t.primary, r=r * 0.25)

    # ---- right: what the arm connects to the end-stop, Abort and Hold pins ----------
    rx = x1 + fs * 1.5
    def right(rows, pin, text):
        ys = [r["signal"][1] for r in rows]
        ya, yb = min(ys), max(ys)
        for r in rows:
            mark(r["signal"])
        bxr = x1 + fs * 0.55
        tick = fs * 0.3
        if len(rows) > 1:
            s.add(f'<path d="M{bxr - tick:.2f},{ya:.2f} H{bxr:.2f} V{yb:.2f} H{bxr - tick:.2f}" '
                  f'fill="none" stroke="{t.muted_strong}" stroke-width="{p.stroke:.2f}" '
                  f'stroke-linejoin="round" stroke-linecap="round"/>')
        else:
            s.line(bxr - tick, ya, bxr + tick, ya, t.muted_strong, p.stroke)
        y = (ya + yb) / 2 + small * 0.36
        s.text(rx, y, pin, small, weight="semibold", fill=t.primary)
        s.text(rx + s.measure("D10", small, "semibold") + fs * 0.5, y, text, small, fill=t.ink)
        assert rx + s.measure("D10", small, "semibold") + fs * 0.5 + s.measure(text, small) \
            < W - fs * 0.3, f"{text!r} runs off the figure"

    es, ctl = sh["endstops"], sh["control"]
    right([es["X+"], es["X−"]], SERVO[1], "servo signal")
    for j, (where, pin) in SWITCHES.items():
        rows = [es[f"{where}+"], es[f"{where}−"]] if where in "XYZ" else [ctl[where]]
        right(rows, pin, f"Joint {j} switch")

    # ---- left: EN, the fourth-axis jumpers, the 12 V terminal -----------------------
    lx = x0 - fs * 1.5

    def left(y, head, lines, head_color=None):
        s.line(x0 - fs * 0.9, y, x0 - fs * 0.25, y, t.muted_strong, p.stroke)
        n = 1 + len(lines)
        ty = y - (small * 1.3 * (n - 1)) / 2 + small * 0.36
        s.text(lx, ty, head, small, anchor="end", weight="semibold", fill=head_color or t.ink)
        for k, text in enumerate(lines):
            s.text(lx, ty + small * 1.3 * (k + 1), text, small, anchor="end", fill=t.muted_strong)
            assert lx - s.measure(text, small) > fs * 0.3, f"{text!r} runs off the figure"

    en = sh["rows"]["EN/GND"]
    mark(en[0])
    left(en[0][1], f"EN = {ENABLE}", ["enables all four", "drivers, LOW = on"], t.primary)
    a4 = sh["axis4"]
    left(a4["D12"][0][1], "D12, D13 jumpers", ["give the A socket", "its STEP and DIR"])
    pw = sh["power"]
    left(pw["-"][1], "12 V motor supply", ["screw terminal,", "− and +"], t.accent)

    # ---- top: what a socket and a motor connector are ---------------------------------
    xs = sh["sockets"]["X"]
    ty = y0 - fs * 1.1
    cx = (xs["box"][0] + xs["box"][2]) / 2
    s.line(cx, ty + fs * 0.25, cx, y0 - fs * 0.15, t.muted_strong, p.stroke)
    s.text(cx, ty, "driver socket", small, anchor="middle", fill=t.ink)
    mx = xs["motor"][0][0]
    my = xs["motor"][0][1] - sh["pitch"] * 0.5
    s.add(f'<path d="M{mx:.2f},{my - fs * 0.15:.2f} V{y0 - fs * 1.6:.2f} H{mx + fs * 0.9:.2f}" '
          f'fill="none" stroke="{t.muted_strong}" stroke-width="{p.stroke:.2f}" '
          f'stroke-linejoin="round"/>')
    s.text(mx + fs * 1.2, y0 - fs * 1.6 + small * 0.36, "motor connector, 4 pins, beside each socket",
           small, fill=t.ink)
    assert cx + s.measure("driver socket", small) / 2 < mx - fs * 0.3, "the two top labels collide"
    return s
