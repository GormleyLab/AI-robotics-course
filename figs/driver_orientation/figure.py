"""Which way round an A4988 goes in its socket: the EN pin into the hole printed EN.

Electronics guide, chapter 4, step 2. Left: the driver above its socket the
right way round, EN over EN. Right: the driver turned half a turn, its EN
pin at the wrong corner and a logic pin over the 12 V hole.

Invariants (asserted below): the right way, each of the 16 pins is over the
hole of the same name; turned round, ENABLE is over the logic-ground hole
and DIR is over the 12 V (VMOT) hole. Not to scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics.board import pin_row
from figkit.assets.electronics.driver import LEFT, RIGHT_KEYS, a4988
from figkit.icons import icon

PROFILES = {"web": 552 / 339}


def socket(s, cx, cy, h):
    """A driver socket: two rows of eight holes, EN printed at the top left.
    Returns {driver pin key: hole centre}."""
    t, p = s.t, s.p
    w, pitch = h * 0.75, h / 8
    x0, y0 = cx - w / 2, cy - h / 2
    s.rect(x0, y0, w, h, fill=t.surface, stroke=t.muted_strong, width=p.stroke, r=pitch * 0.25)
    holes = {}
    for keys, px in ((LEFT, x0 + pitch / 2), (RIGHT_KEYS, x0 + w - pitch / 2)):
        holes.update(pin_row(s, px, y0 + pitch / 2, keys, pitch=pitch, axis="y", style="hole",
                             pad_r=pitch * 0.24))
    small = max(p.min_fs, p.fs * 0.86)
    s.text(x0 + pitch * 1.05, y0 + pitch * 0.5 + small * 0.36, "EN", small, weight="bold",
           fill=t.primary)
    return holes


def over(pins, holes):
    """{driver pin: the socket hole it is over}, matching by position."""
    out = {}
    for k, (x, y) in pins.items():
        out[k] = next(h for h, (hx, hy) in holes.items()
                      if abs(hx - x) < 1e-6 and abs(hy - y - (holes["ENABLE"][1] - min(
                          q[1] for q in pins.values()))) < 1e-6)
    return out


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)
    h = H * 0.35
    pitch = h / 8
    dy_, sy_ = H * 0.31, H * 0.775            # centres of the driver and of the socket
    colors = {"ENABLE": t.primary, "VMOT": t.accent}
    result = {}

    for name, cx, turn in (("right", W * 0.25, 0), ("wrong", W * 0.75, 180)):
        d = a4988(s, cx, dy_, h, pin_colors=colors, rotate=turn, id=f"driver-{name}")
        holes = socket(s, cx, sy_, h)
        result[name] = over(d["pins"], holes)
        x0, y0, x1, y1 = d["box"]
        en_pin, en_hole = d["pins"]["ENABLE"], holes["ENABLE"]
        vx, vy = holes["VMOT"]
        s.text(vx + pitch * 0.75, vy + small * 0.36, "12 V", small, weight="semibold",
               fill=t.accent)
        s.rect(vx - pitch * 0.24, vy - pitch * 0.24, pitch * 0.48, pitch * 0.48, fill=t.accent,
               r=pitch * 0.06)
        ty = H * 0.075
        if name == "right":
            # the EN pin goes straight down into the hole printed EN
            xl = d["label_x"][0] - s.measure("ENABLE") - fs * 0.9
            s.path_arrow([(xl + fs * 0.5, en_pin[1]), (xl, en_pin[1]), (xl, en_hole[1]),
                          (en_hole[0] - pitch * 0.55, en_hole[1])], color=t.primary,
                         width=p.stroke * 1.3, radius=fs * 0.5)
            gap_mid = (y1 + sy_ - h / 2) / 2          # between the driver and the socket
            s.text(xl + fs * 0.6, gap_mid - small * 0.3, "EN pin into", small, weight="semibold",
                   fill=t.primary)
            s.text(xl + fs * 0.6, gap_mid - small * 0.3 + small * 1.3, "the EN hole", small,
                   weight="semibold", fill=t.primary)
            assert xl > fs * 0.6, "the arrow runs off the figure"
            assert xl + fs * 0.6 + s.measure("EN pin into", small, "semibold") < en_hole[0] + pitch
            icon(s, "circle-check", cx - fs * 7.4, ty - fs * 0.36, fs * 1.5, t.primary)
            s.text(cx - fs * 6.3, ty, "Right: match EN to EN", weight="semibold", fill=t.primary)
        else:
            # the pin that is now over the 12 V hole is DIR, a logic pin
            dir_pin = d["pins"]["DIR"]
            xr = d["label_x"][1] + s.measure("ENABLE") + fs * 0.9
            v_end = vx + pitch * 0.75 + s.measure("12 V", small, "semibold") + fs * 0.4
            d_end = d["label_x"][1] + s.measure("DIR") + fs * 0.4
            s.path_arrow([(v_end, vy), (xr, vy), (xr, dir_pin[1]), (d_end, dir_pin[1])],
                         color=t.accent, width=p.stroke * 1.3, radius=fs * 0.5)
            gap_mid = (y1 + sy_ - h / 2) / 2
            for k, text in enumerate(("12 V into", "a logic pin")):
                s.text(xr - fs * 0.6, gap_mid - small * 0.3 + small * 1.3 * k, text, small,
                       anchor="end", weight="semibold", fill=t.accent)
            assert xr < W - fs * 0.6, "the arrow runs off the figure"
            # and the EN pin is at the corner opposite the hole printed EN
            ex = en_hole[0] - pitch * 0.5
            for k, text in enumerate(("EN pin is not", "over the EN hole")):
                s.text(ex, gap_mid - small * 0.3 + small * 1.3 * k, text, small,
                       anchor="end", weight="semibold", fill=t.accent)
            assert ex - s.measure("over the EN hole", small, "semibold") > W / 2 + fs * 0.5
            icon(s, "circle-x", cx - fs * 7.4, ty - fs * 0.36, fs * 1.5, t.accent)
            s.text(cx - fs * 6.3, ty, "Wrong: turned half a turn", weight="semibold", fill=t.accent)
        assert y1 < sy_ - h / 2 - fs, "the driver must sit clear above its socket"
    s.line(W / 2, H * 0.04, W / 2, H * 0.96, t.border, p.stroke)

    # ---- the facts ---------------------------------------------------------------
    assert all(k == v for k, v in result["right"].items()) and len(result["right"]) == 16, \
        "the right way, every pin is over the hole of the same name"
    assert result["wrong"]["ENABLE"] == "GND_LOGIC", "turned round, EN is at the opposite corner"
    assert result["wrong"]["DIR"] == "VMOT", "turned round, a logic pin is over the 12 V hole"
    return s
