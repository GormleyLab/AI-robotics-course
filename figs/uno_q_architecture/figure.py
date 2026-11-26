"""The Uno Q's two processors: a Linux microprocessor and a microcontroller, joined by the Bridge.

Electronics guide, chapter 3. One board outline with two blocks: on the
left the microprocessor (what chip, what it runs, what it is for), on the
right the microcontroller. A double arrow between them is the Bridge. A
strip of header pins on the board's edge is linked to the microcontroller
only. USB-C power enters at the board's edge.

Invariants (asserted below): every header pin is linked to the
microcontroller block and none to the microprocessor; the Bridge is the
only connection between the blocks; power enters at the board's edge, not
at a block.
"""
from figkit import LAB, SVG
from figkit.svg import _f

PROFILES = {"web": 2.4}

# block -> (title, chip, what it runs, what it is for)
BLOCKS = {
    "mpu": ("Microprocessor", "Qualcomm QRB2210", "runs Debian Linux",
            ("Python", "camera", "AI models", "Wi-Fi")),
    "mcu": ("Microcontroller", "STM32U585", "runs your sketch",
            ("exact timing", "the header pins")),
}
PINS_ON = "mcu"                      # the block the header pins belong to
N_PADS = 14                          # pads drawn: a strip, not a pin count


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- layout --------------------------------------------------------------------
    m = fs * 0.6
    usb_w = max(s.measure("USB-C", weight="semibold"), s.measure("power", small))
    bx0 = m + usb_w + fs * 2.6                     # board outline
    bx1 = W - m
    by0 = fs * 1.2
    pad = fs * 1.1
    gap = s.measure("Bridge", weight="semibold") + fs * 3.4
    bw = (bx1 - bx0 - 2 * pad - gap) / 2
    block_y = by0 + fs * 2.6
    lh = small * 1.42                              # list line height
    n_list = max(len(b[3]) for b in BLOCKS.values())
    block_h = fs * 6.5 + lh * n_list
    by1 = block_y + block_h + fs * 2.3
    box = {"mpu": (bx0 + pad, block_y, bw, block_h),
           "mcu": (bx0 + pad + bw + gap, block_y, bw, block_h)}

    s.rect(bx0, by0, bx1 - bx0, by1 - by0, fill=t.surface, stroke=t.muted_strong,
           width=p.stroke, r=fs)
    s.text(bx0 + fs * 0.9, by0 + fs * 1.55, "Arduino Uno Q", small, fill=t.muted_strong)

    # ---- the two processors ------------------------------------------------------------
    runs_y = {}
    for k, (x, y, w, h) in box.items():
        title, chip, runs, uses = BLOCKS[k]
        s.rect(x, y, w, h, fill=t.primary_soft, r=fs * 0.7)
        cx = x + w / 2
        s.text(cx, y + fs * 1.75, title, fs * 1.12, anchor="middle", weight="semibold",
               fill=t.primary)
        s.text(cx, y + fs * 1.75 + small * 1.4, chip, small, anchor="middle",
               fill=t.muted_strong)
        # what it runs: a white chip inside the block
        rw = s.measure(runs, weight="semibold") + fs * 1.6
        rh = fs * 1.9
        ry = y + fs * 3.75
        s.rect(cx - rw / 2, ry, rw, rh, fill=t.surface, r=rh / 2)
        s.text(cx, ry + rh / 2 + fs * 0.36, runs, anchor="middle", weight="semibold", fill=t.ink)
        runs_y[k] = ry + rh / 2
        # what it is for: a short list, centred as a column
        col = max(s.measure(u, small) for u in uses) + fs * 0.9
        lx = cx - col / 2
        ly = ry + rh + fs * 1.45
        for i, u in enumerate(uses):
            yy = ly + i * lh
            s.circle(lx + fs * 0.2, yy - small * 0.32, fs * 0.16, fill=t.muted_strong)
            s.text(lx + fs * 0.9, yy, u, small, fill=t.muted_strong)
        assert ly + (len(uses) - 1) * lh < y + h - fs * 0.5, "the list runs out of its block"
        assert max(s.measure(title, fs * 1.12, "semibold"), rw) < w - fs, f"{title!r} is too wide"

    # ---- the Bridge: the only link between the blocks ------------------------------------
    clear = fs * 0.4
    xa = box["mpu"][0] + bw + clear
    xb = box["mcu"][0] - clear
    yb = block_y + block_h / 2
    s.arrow(xa, yb, xb, yb, t.primary, p.stroke * 1.3, both=True)
    s.text((xa + xb) / 2, yb - fs * 0.65, "Bridge", anchor="middle", weight="semibold",
           fill=t.primary)
    links = [("mpu", "mcu")]
    assert len(links) == 1 and xb - xa > s.measure("Bridge", weight="semibold") + fs

    # ---- header pins: on the board's edge, linked to the microcontroller only -------------
    x, y, w, h = box[PINS_ON]
    pitch = (w - fs * 3.0) / (N_PADS - 1)
    pad_w = min(pitch * 0.62, fs * 0.62)
    pads = [x + fs * 1.5 + i * pitch for i in range(N_PADS)]
    comb = " ".join(f"M{_f(px)},{_f(y + h + p.stroke)} V{_f(by1 - pad_w / 2)}" for px in pads)
    s.add(f'<path d="{comb}" fill="none" stroke="{t.accent}" stroke-width="{_f(p.stroke)}"/>')
    for px in pads:
        s.rect(px - pad_w / 2, by1 - pad_w / 2, pad_w, pad_w, fill=t.surface, stroke=t.accent,
               width=p.stroke, r=pad_w * 0.22)
    inside = {k: [px for px in pads if box[k][0] < px < box[k][0] + box[k][2]] for k in box}
    assert len(inside["mcu"]) == N_PADS and not inside["mpu"], \
        "every header pin belongs to the microcontroller, none to the microprocessor"
    label_y = by1 + pad_w / 2 + fs * 1.45
    s.text(x + w / 2, label_y, "header pins", anchor="middle", weight="semibold", fill=t.accent)
    s.text(x + w / 2, label_y + small * 1.35, "the CNC shield plugs in here", small,
           anchor="middle", fill=t.muted_strong)
    assert label_y + small * 1.35 + fs * 0.5 < H, "the pin label runs off the figure"

    # ---- USB-C power: into the board's edge, not into a block ----------------------------
    uy = yb
    port_w, port_h = fs * 0.55, fs * 1.5
    s.rect(bx0 - port_w / 2, uy - port_h / 2, port_w, port_h, fill=t.muted_strong, r=port_w * 0.3)
    s.arrow(m, uy, bx0 - port_w / 2 - clear, uy, t.muted_strong, p.stroke * 1.3)
    s.text(m, uy - fs * 0.7 - small * 1.3, "USB-C", weight="semibold", fill=t.muted_strong)
    s.text(m, uy - fs * 0.7, "power", small, fill=t.muted_strong)
    assert bx0 + port_w / 2 < box["mpu"][0] - fs * 0.5, "power enters the board, not the microprocessor block"
    assert m + usb_w < bx0 - port_w / 2 - clear, "the USB-C label crosses the board outline"
    return s
