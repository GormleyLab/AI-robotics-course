"""One move as a sequence diagram: Python leaves a target, the sketch runs the move and says when it is done.

Electronics guide, chapter 7. Two lifelines, Python (main.py) and Sketch
(loop()), time running down. move_to(...) arrives, leaves a note and returns
at once; then the sketch's loop runs the move (the tall bar) while Python
waits and sends nothing; when the bar ends the sketch sends move_done, and
Python continues with the next command. Not to scale.

Invariants (asserted below): move_to has returned before the move starts;
nothing crosses from Python to the sketch while the move runs; move_done
leaves the sketch as the move ends and is the only message the sketch
starts; Python continues only after it.
"""
import math

from figkit import LAB, SVG
from figkit.svg import _f

PROFILES = {"web": 2.0}

CALL_MS = 6                # one Bridge call, there and back (chapter 7, measured)
DELAY_MS = 0.5             # how late one pulse is when the sketch answers a call mid-move
DONE = "move_done"         # Bridge.notify("move_done", ...) at the end of a move


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- layout: two lifelines, time down ------------------------------------------------
    xp, xs = W * 0.285, W * 0.715
    head_w, head_h = fs * 7.2, fs * 3.7
    top = fs * 0.9
    life0 = top + head_h
    dy = fs * 1.7                                  # a call to its return
    y_call = life0 + fs * 2.6
    y_ret = y_call + dy
    bar0 = y_ret + fs * 1.2                        # the move starts
    bar1 = bar0 + fs * 9.6                         # the move ends
    y_done = bar1                                  # ... and the sketch says so
    y_go = y_done + fs * 2.6                       # Python continues from here
    bottom = y_go + fs * 2.9
    assert bottom < H - fs * 0.4, f"the diagram is {bottom - H + fs * 0.4:.0f} pt too tall"
    bar_w = fs * 1.15
    lw = p.stroke * 1.3

    # ---- the facts ---------------------------------------------------------------
    # every arrow between the lifelines: (y, from, to, label)
    messages = [(y_call, "python", "sketch", "move_to(…)"),
                (y_ret, "sketch", "python", "returns at once"),
                (y_done, "sketch", "python", DONE)]
    assert y_call < y_ret < bar0, "move_to returns before the move starts"
    during = [m for m in messages if bar0 <= m[0] < bar1]
    assert not during, "nothing crosses the Bridge while the move runs"
    assert [m[3] for m in messages if m[1] == "python"] == ["move_to(…)"], \
        "Python sends one thing per move: the target"
    assert messages[-1] == (bar1, "sketch", "python", DONE), "the sketch says when it is done"
    assert y_go > y_done, "Python continues only after move_done"

    # ---- lifelines and their heads ---------------------------------------------------------
    for x, title, detail in ((xp, "Python", "main.py"), (xs, "Sketch", "loop()")):
        s.line(x, life0, x, bottom, t.muted, p.stroke * 0.8,
               dash=f"{fs * 0.4:.2f},{fs * 0.4:.2f}", cap="butt")
        s.rect(x - head_w / 2, top, head_w, head_h, fill=t.primary_soft, r=fs * 0.7)
        s.text(x, top + head_h / 2 - fs * 0.12, title, anchor="middle", weight="semibold",
               fill=t.primary)
        s.text(x, top + head_h / 2 - fs * 0.12 + small * 1.3, detail, small, anchor="middle",
               fill=t.muted_strong)

    # ---- the sketch's activity ---------------------------------------------------------------
    # move_to: a short activation that only leaves the note
    note0, note1 = y_call - fs * 0.45, y_ret + fs * 0.45
    s.rect(xs - bar_w / 2, note0, bar_w, note1 - note0, fill=t.surface, stroke=t.primary,
           width=p.stroke, r=fs * 0.2)
    assert note1 < bar0 - fs * 0.3, "the note and the move are separate activities"
    rx = xs + bar_w / 2 + fs * 0.8
    s.text(rx, (note0 + note1) / 2 + fs * 0.36, "leaves a note")
    # the move: one tall bar
    s.rect(xs - bar_w / 2, bar0, bar_w, bar1 - bar0, fill=t.primary, r=fs * 0.2)
    my = (bar0 + bar1) / 2
    s.text(rx, my - fs * 0.3, "runs the move:", weight="semibold", fill=t.primary)
    s.text(rx, my - fs * 0.3 + fs * 1.3, "makes pulses", weight="semibold", fill=t.primary)
    assert rx + s.measure("runs the move:", weight="semibold") < W - fs * 0.5, \
        "the bar's label runs off the figure"

    # ---- messages ---------------------------------------------------------------------------
    clear = fs * 0.25
    xa, xb = xp + clear, xs - bar_w / 2 - clear
    xm = (xp + xs - bar_w / 2) / 2

    def span(ya, yb, lines, color, bold_first=False):
        """A dimension line left of the Python lifeline, named on its left."""
        x, tick = xp - fs * 1.1, fs * 0.32
        s.add(f'<path d="M{_f(x - tick)},{_f(ya)} H{_f(x + tick)} M{_f(x)},{_f(ya)} V{_f(yb)} '
              f'M{_f(x - tick)},{_f(yb)} H{_f(x + tick)}" fill="none" stroke="{color}" '
              f'stroke-width="{_f(p.stroke)}" stroke-linecap="round"/>')
        lh = fs * 1.3
        y = (ya + yb) / 2 + fs * 0.36 - lh * (len(lines) - 1) / 2
        for i, text in enumerate(lines):
            weight = "semibold" if bold_first and i == 0 else "normal"
            s.text(x - fs * 0.8, y + i * lh, text, anchor="end", weight=weight, fill=color)
            assert x - fs * 0.8 - s.measure(text, weight=weight) > fs * 0.5, \
                f"{text!r} runs off the figure"

    # the target goes over, and the call returns at once
    s.arrow(xa, y_call, xb, y_call, t.primary, lw)
    s.text(xm, y_call - fs * 0.55, messages[0][3], anchor="middle", weight="semibold",
           fill=t.primary)
    hs = fs * 0.75
    s.line(xb, y_ret, xa + hs * 0.9, y_ret, t.muted_strong, lw,
           dash=f"{fs * 0.42:.2f},{fs * 0.34:.2f}", cap="butt")
    s.head(xa, y_ret, math.pi, t.muted_strong, hs)
    s.text(xm, y_ret - fs * 0.5, messages[1][3], anchor="middle", fill=t.muted_strong)
    span(y_call, y_ret, [f"about {CALL_MS} ms"], t.muted_strong)

    # during the move Python is silent, and why
    span(y_ret + fs * 0.9, y_done, ["waits:", "sends nothing", "during the move"], t.ink,
         bold_first=True)
    why = ("why: a call during a move", f"would delay a pulse by about {DELAY_MS:g} ms")
    for i, text in enumerate(why):
        s.text(xm, my - small * 0.3 + i * small * 1.4, text, small, anchor="middle",
               fill=t.muted_strong)
        assert s.measure(text, small) < xb - xa - fs * 1.5, f"{text!r} does not fit between the lifelines"

    # the move ends: the sketch tells Python
    s.arrow(xb, y_done, xa, y_done, t.accent, lw)
    s.text(xm, y_done - fs * 0.55, DONE, anchor="middle", weight="semibold", fill=t.accent)
    s.text(xm, y_done + fs * 1.45, "the sketch says when it is done", anchor="middle",
           fill=t.accent)
    assert my + small * 1.4 + fs * 0.6 < y_done - fs * 1.6, "the reason sits on the move_done label"

    # ---- Python carries on ---------------------------------------------------------------------
    s.arrow(xp, y_go, xp, bottom, t.primary, lw * 1.2)
    gy = (y_go + bottom) / 2
    s.text(xp + fs * 0.9, gy - fs * 0.1, "Python continues", weight="semibold", fill=t.primary)
    s.text(xp + fs * 0.9, gy - fs * 0.1 + small * 1.35, "with the next command", small,
           fill=t.muted_strong)
    assert y_done + fs * 1.45 + fs * 0.4 < gy - fs * 0.1 - fs * 0.8 or \
        xp + fs * 0.9 + s.measure("Python continues", weight="semibold") < \
        xm - s.measure("the sketch says when it is done") / 2 - fs * 0.5, \
        "'Python continues' collides with the note under move_done"
    return s
