"""Every connection of the arm's electronics: Uno Q, CNC shield, drivers, motors, limit switches, servo and the two supplies.

Electronics guide, chapter 4, end of step 8. The shield on the Uno Q in the
middle; motors above and below; limit switches and the gripper servo on the
right; USB-C and the 12 V supply on the left. Wires are coloured by role.

Invariants (asserted below): every connection comes from one table, which is
the chapter's; 12 V goes to the screw terminal only; the servo's power comes
from its own supply and is not on the 12 V net; the servo's ground, its
supply's minus and the shield's ground are one net; no header is used twice.
Not to scale.
"""
from figkit import LAB, SVG
from figkit.assets.electronics import board as bd
from figkit.assets.electronics.blocks import motor_icon, supply
from figkit.assets.electronics.servo import servo
from figkit.assets.electronics.switch import micro_switch
from figkit.assets.electronics.wire import offset, wire, wire_legend

PROFILES = {"web": 552 / 459}

# The chapter's connections (chapter 4, steps 4 to 7).
JOINTS = {            # joint -> (name, shield socket, motor)
    1: ("waist", "X", "NEMA 17"),
    2: ("shoulder", "Y", "NEMA 17"),
    3: ("elbow", "Z", "NEMA 17"),
    4: ("wrist", "A", "pancake"),
}
SWITCHES = {1: ("Y", "D10"), 2: ("Z", "D11"), 3: ("Abort", "A0"), 4: ("Hold", "A1")}
SERVO = ("X", "D9")


def components(links):
    """Union-find over [(a, b)]: {node: representative}."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in links:
        parent[find(a)] = find(b)
    return {a: find(a) for a in list(parent)}


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W = theme, p.fs, p.W
    u = W / 552                           # the layout below is in 552ths of the width
    small = max(p.min_fs, fs * 0.86)
    lw = p.stroke
    links = []                            # (from, to) of every wire drawn

    def text2(x, y, head, sub, anchor="start", color=None):
        s.text(x, y, head, small, anchor=anchor, weight="semibold", fill=color or t.ink)
        if sub:
            s.text(x, y + small * 1.3, sub, small, anchor=anchor, fill=t.muted_strong)

    # ---- the facts ---------------------------------------------------------------
    for _, sock, _ in JOINTS.values():
        assert sock in bd.SHIELD_SOCKETS
    pins = {**bd.SHIELD_ENDSTOP_PIN, **bd.SHIELD_CONTROL_PIN}
    assert pins[SERVO[0]] == SERVO[1] and all(pins[h] == pin for h, pin in SWITCHES.values())
    headers = [SERVO[0]] + [h for h, _ in SWITCHES.values()]
    assert len(headers) == len(set(headers)) == 5, "no header has two things plugged in"

    # ---- Uno Q underneath, shield on top ---------------------------------------------
    bd.board(s, 134 * u, 134 * u, 264 * u, 191 * u, fill=t.primary_soft, stroke=t.primary,
             id="uno-q")
    sh = bd.cnc_shield(s, 158 * u, 138 * u, 236 * u, labels=False, letters=False,
                       fitted=tuple("XYZA"), axis4=("D12", "D13"), microstep_pins=False,
                       id="shield")
    x0, y0, x1, y1 = sh["box"]
    xs, zs = sh["sockets"]["X"], sh["sockets"]["Z"]
    band_y = (xs["box"][3] + zs["box"][1]) / 2
    band_x = (xs["box"][0] + sh["endstops"]["X+"]["signal"][0]) / 2 - fs * 0.3
    band = "CNC Shield V3, four A4988 drivers"
    s.text(band_x, band_y + small * 0.36, band, small, anchor="middle", fill=t.ink)
    assert s.measure(band, small) < sh["endstops"]["X+"]["signal"][0] - xs["box"][0] - fs
    text2(124 * u, 150 * u, "Arduino Uno Q", "under the shield", anchor="end", color=t.primary)

    # USB-C: the Uno Q's power and its link to the laptop
    uy = 205 * u
    s.line(22 * u, uy, 124 * u, uy, t.muted, lw * 3, cap="butt")
    s.rect(118 * u, uy - 6 * u, 22 * u, 12 * u, fill=t.surface, stroke=t.primary, width=lw,
           r=3 * u)
    text2(22 * u, uy + fs * 1.4, "USB-C cable: power", "and programming")
    assert 22 * u + s.measure("USB-C cable: power", small, "semibold") < 130 * u

    # ---- motors: one four-wire cable from each socket's connector -------------------------
    motor_at = {1: (262, 52, 44), 2: (330, 52, 44), 3: (262, 392, 44), 4: (330, 388, 34)}
    for j, (name, sock, kind) in JOINTS.items():
        mx, my, size = (v * u for v in motor_at[j])
        m = motor_icon(s, mx, my, size, id=f"motor-{j}")
        conn = sh["sockets"][sock]["motor"]
        pitch = sh["pitch"]
        cx_ = conn[0][0]
        if my < y0:                         # above the board: leave the connector upward
            a, b, jog = (cx_, conn[0][1] - pitch * 0.4), m["bottom"], 104 * u
            letter_y = conn[-1][1] + pitch * 0.5 + fs * 1.05      # the letter under it
        else:
            a, b, jog = (cx_, conn[-1][1] + pitch * 0.4), m["top"], 346 * u
            letter_y = conn[0][1] - pitch * 0.5 - fs * 0.3        # the letter above it
        s.text(cx_, letter_y, sock, anchor="middle", weight="bold")
        wire(s, [a, (a[0], jog), (b[0], jog), b], role="coil", ends=None, id=f"cable-{j}")
        links.append((f"shield.{sock}.motor", f"motor.{j}"))
        left = j in (1, 3)
        tx = m["left"][0] - fs * 0.6 if left else m["right"][0] + fs * 0.6
        anchor = "end" if left else "start"
        s.text(tx, my - small * 0.95, f"Joint {j}", small, anchor=anchor, weight="semibold")
        s.text(tx, my - small * 0.95 + small * 1.3, name, small, anchor=anchor, fill=t.muted_strong)
        s.text(tx, my - small * 0.95 + small * 2.6, kind, small, anchor=anchor, fill=t.muted_strong)

    # ---- a two-pin plug on a header, and a signal + ground pair leaving it ---------------
    def plug(row):
        px, py = row["signal"]
        s.rect(px - 3.2 * u, py - 3.6 * u, x1 + 4.5 * u - (px - 3.2 * u), 7.2 * u,
               fill=t.muted_strong, r=1.5 * u)
        return (x1 + 4.5 * u, py)

    es, ctl = sh["endstops"], sh["control"]
    half = 1.7 * u                         # half the gap between a pair's two wires

    # ---- limit switches, down the right ------------------------------------------------------
    sw_x, sw_w = 520 * u, 48 * u
    sw_y = {1: 40 * u, 2: 110 * u, 3: 326 * u, 4: 396 * u}
    channel = {2: 404 * u, 1: 414 * u, 4: 404 * u, 3: 414 * u}
    starts = {}
    for j, (hdr, pin) in SWITCHES.items():
        row = es[f"{hdr}+"] if hdr in "XYZ" else ctl[hdr]
        cy = sw_y[j]
        sw = micro_switch(s, sw_x, cy, sw_w, labels=False, id=f"switch-{j}")
        assert sw["closed"] == "NC", "the switches are drawn with the lever free"
        start = (x1 + 4.5 * u, row["signal"][1])
        starts[j] = row
        # the pair runs under the switch: ground turns up at COM, signal goes on to NC
        level = sw["COM"][1] + 11 * u
        mid = [start, (channel[j], start[1]), (channel[j], level), (sw["NC"][0], level)]
        sig = offset(mid, half)[:-1] + [(sw["NC"][0], level + half), sw["NC"]]
        gnd = offset(mid, -half)[:-1] + [(sw["COM"][0], level - half), sw["COM"]]
        assert sw["COM"][0] < sw["NO"][0] < sw["NC"][0], "COM is reached first, NO is passed by"
        wire(s, gnd, role="ground", ends="end", radius=2 * u)
        wire(s, sig, role="signal", ends="end", radius=2 * u)
        links += [(f"shield.{hdr}.sig", f"switch.{j}.NC"), (f"shield.{hdr}.gnd", f"switch.{j}.COM")]
        where = f"{hdr} end stop" if hdr in "XYZ" else hdr
        text2(490 * u, cy - small * 0.2, f"Joint {j} switch", f"{where}, {pin}", anchor="end")
        assert 490 * u - s.measure(f"{where}, {pin}", small) > 418 * u, "a switch label is on the wires"

    # ---- the gripper servo and its own supply ---------------------------------------------------
    sv = servo(s, 505 * u, 186 * u, 26 * u, angle=90, id="servo")
    cab_y = sv["cable"][1]
    lead = {"signal": 501 * u, "power": 505 * u, "ground": 509 * u}      # across the servo's lead
    sp = supply(s, 436 * u, 252 * u, 62 * u, 30 * u, "5–6 V", sub="supply", id="servo-supply")
    start = (x1 + 4.5 * u, es[f"{SERVO[0]}+"]["signal"][1])
    wire(s, [(start[0], start[1] - half), (426 * u, start[1] - half), (426 * u, 246 * u),
             (lead["signal"], 246 * u), (lead["signal"], cab_y)], role="signal", ends=None,
         radius=2 * u)
    node = (lead["ground"], sp["-"][1])                                   # where the grounds join
    wire(s, [(start[0], start[1] + half), (422 * u, start[1] + half), (422 * u, 287 * u),
             (lead["ground"], 287 * u), node, (lead["ground"], cab_y)], role="ground", ends=None,
         radius=2 * u)
    wire(s, [sp["-"], node], role="ground", ends="end")
    wire(s, [sp["+"], (lead["power"], sp["+"][1]), (lead["power"], cab_y)], role="power",
         ends=None, radius=2 * u)
    links += [(f"shield.{SERVO[0]}.sig", "servo.signal"), (f"shield.{SERVO[0]}.gnd", "node.ground"),
              ("servo-supply.-", "node.ground"), ("servo.ground", "node.ground"),
              ("servo-supply.+", "servo.power")]
    text2(486 * u, 171 * u, "Gripper servo", f"{SERVO[0]} end stop, {SERVO[1]}", anchor="end")
    s.text(465 * u, 287 * u + small * 1.25, "grounds joined", small, anchor="middle", fill=t.ink)
    for row in list(starts.values()) + [es[f"{SERVO[0]}+"]]:
        plug(row)

    # ---- the 12 V supply, to the screw terminal only -----------------------------------------------
    pw = sh["power"]
    m12 = supply(s, 22 * u, 262 * u, 88 * u, 42 * u, "12 V supply", sub="motor power",
                 plus_first=False, id="supply-12v")
    ty = pw["-"][1]
    wire(s, [m12["-"], (146 * u, m12["-"][1]), (146 * u, ty), (pw["-"][0] - 5 * u, ty)],
         role="ground", radius=2 * u)
    wire(s, [m12["+"], (140 * u, m12["+"][1]), (140 * u, 313 * u), (pw["+"][0], 313 * u),
             (pw["+"][0], pw["box"][3] - 1 * u)], role="power", radius=2 * u)
    links += [("supply-12v.-", "shield.terminal.-"), ("supply-12v.+", "shield.terminal.+")]

    wire_legend(s, 14 * u, 14 * u, names={"power": "power, +", "ground": "ground, −",
                                           "signal": "signal", "coil": "motor cable, 4 wires"})

    # ---- what the wires drawn amount to -----------------------------------------------------------
    for j, (_, sock, _) in JOINTS.items():
        assert (f"shield.{sock}.motor", f"motor.{j}") in links, f"joint {j}'s motor"
    for j, (hdr, _) in SWITCHES.items():
        assert (f"shield.{hdr}.sig", f"switch.{j}.NC") in links, "switches are wired COM and NC"
        assert (f"shield.{hdr}.gnd", f"switch.{j}.COM") in links
    net = components(links)
    twelve = {a for a in net if net[a] == net["supply-12v.+"]}
    assert twelve == {"supply-12v.+", "shield.terminal.+"}, "12 V goes to the screw terminal only"
    assert {a for a in net if net[a] == net["servo.power"]} == {"servo.power", "servo-supply.+"}, \
        "the servo's power comes from its own supply and from nothing else"
    assert net["servo.ground"] == net["servo-supply.-"] == net[f"shield.{SERVO[0]}.gnd"], \
        "the grounds are joined"
    assert len(links) == 4 + 8 + 5 + 2, "every wire drawn is in the table"
    return s
