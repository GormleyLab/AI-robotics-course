"""SSH: a laptop's terminal logged in to the Uno Q's Linux side over the same Wi-Fi network.

Electronics guide, chapter 8. Left: a laptop whose terminal shows the login
command. Middle: a Wi-Fi router, the network both are joined to. Right: the
Arduino Uno Q, with its Linux side. Below, dashed and grey: the alternative
that needs no network, a USB cable and adb shell.

Invariants (asserted below): the command is ssh <user>@<host> for user
arduino and host <boardname>.local, and the prompt names the same user and
board; the network path is laptop -> network -> board, one network; the USB
path joins laptop and board directly; both paths end at the Linux side.
"""
from figkit import LAB, SVG
from figkit.diagram import arc_path
from figkit.svg import _f

PROFILES = {"web": 3.3}

USER = "arduino"
BOARD = "<boardname>"                 # a literal placeholder: each team types its own
HOST = f"{BOARD}.local"
COMMAND = f"ssh {USER}@{HOST}"
PROMPT = f"{USER}@{BOARD}:~$"         # what the terminal shows once logged in
LINUX = ("Linux side", ("arduino-app-cli", "your apps"))
NETWORK = "the same Wi-Fi network"
USB = "or a USB cable: adb shell"
# paths from the laptop to the board's Linux side
PATHS = {"network": ("laptop", "network", "linux"), "usb": ("laptop", "linux")}


def router(s, cx, cy, w, color):
    """A Wi-Fi router: a box with two antennas and two arcs above it, centred
    on (cx, cy) (the box's centre), `w` wide. One-off helper: figkit's icon
    set has no router or Wi-Fi symbol. Returns the box (x0, y0, x1, y1)."""
    p = s.p
    h = w * 0.32
    x0, y0 = cx - w / 2, cy - h / 2
    s.rect(x0, y0, w, h, fill=s.t.surface, stroke=color, width=p.stroke * 1.3, r=h * 0.3)
    for k in (-1, 0, 1):                           # status lights
        s.circle(cx + k * w * 0.16, cy, p.stroke * 0.9, fill=color)
    for side in (-1, 1):                           # antennas
        ax = cx + side * w * 0.36
        s.line(ax, y0, ax + side * w * 0.07, y0 - w * 0.34, color, p.stroke * 1.3)
    ay = y0 - w * 0.2
    for r in (w * 0.2, w * 0.36):                  # radio waves
        s.add(f'<path d="{arc_path(cx, ay, r, -42, 42)}" fill="none" stroke="{color}" '
              f'stroke-width="{_f(p.stroke * 1.3)}" stroke-linecap="round"/>')
    s.circle(cx, ay, p.stroke * 1.1, fill=color)
    return x0, y0, x0 + w, y0 + h


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert COMMAND == "ssh arduino@<boardname>.local"
    user, host = COMMAND.split()[1].split("@")
    assert PROMPT.startswith(f"{user}@{host.removesuffix('.local')}:"), \
        "the prompt names the user and board the command logged in to"
    assert PATHS["network"] == ("laptop", "network", "linux"), "both are joined to one network"
    assert "network" not in PATHS["usb"], "the USB cable needs no network"
    assert {q[0] for q in PATHS.values()} == {"laptop"} and {q[-1] for q in PATHS.values()} == {"linux"}

    m = fs * 0.6
    clear = fs * 0.4
    lw = p.stroke * 1.3

    # ---- the laptop and its terminal -------------------------------------------------
    tw = max(s.measure(f"$ {COMMAND}", small), s.measure(PROMPT, small)) + fs * 2.6
    scr_w, scr_h = tw + fs * 1.0, fs * 6.6
    yc = fs * 3.0 + scr_h / 2                       # the network path: screen, router, Linux side
    lip = fs * 1.1                                  # the base is wider than the screen
    sx0 = m + lip
    sy0 = yc - scr_h / 2
    s.rect(sx0, sy0, scr_w, scr_h, fill=t.surface, stroke=t.muted_strong, width=lw, r=fs * 0.6)
    s.rect(sx0 - lip, sy0 + scr_h + p.stroke, scr_w + 2 * lip, fs * 0.7, fill=t.muted_strong,
           r=fs * 0.3)
    base_y = sy0 + scr_h + p.stroke + fs * 0.7
    inset = fs * 0.5
    s.rect(sx0 + inset, sy0 + inset, scr_w - 2 * inset, scr_h - 2 * inset, fill=t.primary,
           r=fs * 0.3)
    tx = sx0 + inset + fs * 0.8
    ty = sy0 + scr_h / 2
    s.text(tx, ty - fs * 0.45, f"$ {COMMAND}", small, weight="medium", fill=t.surface)
    s.text(tx, ty - fs * 0.45 + small * 1.75, PROMPT, small, fill=t.primary_soft)
    cur_x = tx + s.measure(PROMPT + " ", small)
    s.rect(cur_x, ty - fs * 0.45 + small * 1.75 - small * 0.8, small * 0.5, small * 0.95,
           fill=t.primary_soft)
    s.text(sx0 + scr_w / 2, sy0 - fs * 0.75, "your laptop", anchor="middle", weight="semibold",
           fill=t.primary)
    laptop_x1 = sx0 + scr_w

    # ---- the board: its Linux side -----------------------------------------------------
    title, detail = LINUX
    bw = max([s.measure(title, weight="semibold")] + [s.measure(d, small) for d in detail]) + fs * 2.2
    bh = fs * 5.6
    pad = fs * 0.9
    pad_l = clear + fs * 0.75 + fs * 0.5            # the outline crosses the arrow on its shaft
    bx = W - m - pad - bw
    by = yc - bh / 2
    board = (bx - pad_l, by - fs * 2.4, bw + pad + pad_l, bh + fs * 2.4 + pad_l)
    s.rect(*board, stroke=t.muted, width=p.stroke, r=fs, dash=f"{fs * 0.5:.2f},{fs * 0.45:.2f}")
    s.text(board[0] + fs * 0.9, board[1] + fs * 1.45, "Arduino Uno Q", small, fill=t.muted_strong)
    s.rect(bx, by, bw, bh, fill=t.primary_soft, r=fs * 0.7)
    top = by + bh / 2 - (fs + small * 1.3 * len(detail)) / 2
    s.text(bx + bw / 2, top + fs * 0.78, title, anchor="middle", weight="semibold", fill=t.primary)
    for i, d in enumerate(detail):
        s.text(bx + bw / 2, top + fs * 0.78 + small * 1.3 * (i + 1), d, small, anchor="middle",
               fill=t.muted_strong)

    # ---- the network both are joined to ---------------------------------------------------
    rx = (laptop_x1 + board[0]) / 2
    rw = fs * 3.6
    r0 = router(s, rx, yc, rw, t.primary)
    s.arrow(laptop_x1 + clear + p.stroke, yc, r0[0] - clear, yc, t.primary, lw)
    s.arrow(r0[2] + clear, yc, bx - clear, yc, t.primary, lw)
    ny = r0[3] + fs * 1.75
    s.text(rx, ny, NETWORK, anchor="middle", weight="semibold", fill=t.accent)
    half = s.measure(NETWORK, weight="semibold") / 2
    assert laptop_x1 + lip + fs * 0.4 < rx - half and rx + half < board[0] - fs * 0.4, \
        "the network label does not fit between the laptop and the board"
    assert min(r0[0] - laptop_x1, bx - r0[2]) > fs * 2.6, "a network arrow is too short"

    # ---- the alternative: a USB cable, straight from laptop to board ------------------------
    ux0 = sx0 + scr_w * 0.5
    ux1 = bx + bw / 2
    uy = max(board[1] + board[3], base_y) + fs * 2.7
    s.path_arrow([(ux0, base_y + clear), (ux0, uy), (ux1, uy), (ux1, by + bh + clear)],
                 color=t.muted_strong, width=lw)
    # path_arrow has no dash option: add it to the path just drawn (the head follows it)
    assert s.body[-2].startswith("<path"), "path_arrow drew its line, then its head"
    s.body[-2] = s.body[-2].replace('stroke-linejoin="round"',
                                    f'stroke-linejoin="round" stroke-dasharray="{fs * 0.5:.2f},{fs * 0.4:.2f}"')
    s.text((ux0 + ux1) / 2, uy - fs * 0.6, USB, anchor="middle", fill=t.muted_strong)
    assert uy + fs * 0.8 < H, "the USB path runs off the figure"
    assert ny + fs * 0.5 < uy - fs * 1.5, "the network label sits on the USB path"
    assert sy0 - fs * 1.6 > 0 and board[1] > fs * 0.3
    return s
