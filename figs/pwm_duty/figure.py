"""PWM and duty cycle: a 3.3 V square wave at 500 Hz whose average follows its duty cycle.

Electronics guide, chapter 2. Three rows, 25, 50 and 75 % duty: the wave,
the area under its HIGH parts shaded, a dashed line at the average voltage,
and the analogWrite() call that makes it.

Invariants (asserted below): each average line is at duty x 3.3 V and its
label says so; HIGH time is duty x 2 ms in every period; the analogWrite
value is duty x 255 rounded (64, 128, 191); the labels the animation shows
(25..75 % in steps of 5) obey the same rules. Element ids (row-*, wave-0-
trace, fill-0-*, avg-0, live-*, geo) are for animate.js.
"""
import json
from decimal import ROUND_HALF_UP, Decimal

from figkit import LAB, SVG
from figkit.assets.electronics.timing import Timeline, bracket, digital, pulse_train, time_axis

PROFILES = {"web": 2.0}

V_HIGH = Decimal("3.3")               # the Uno Q's logic level, volts
FREQ_HZ = 500                         # the Uno Q's PWM frequency
PERIOD_MS = 1000 / FREQ_HZ            # 2 ms
PERIODS = 4                           # periods drawn
DUTIES = (25, 50, 75)                 # % in the three rows
LIVE = range(25, 80, 5)               # % the top row's labels can show in the animation
MAX_VALUE = 255                       # analogWrite is 8-bit by default


def value(duty):
    """analogWrite value for a duty cycle in %: duty x 255, rounded half up."""
    return int((Decimal(duty) * MAX_VALUE / 100).quantize(Decimal(1), ROUND_HALF_UP))


def average(duty):
    """Average voltage as text, 2 decimals: duty x 3.3 V."""
    return str((Decimal(duty) * V_HIGH / 100).quantize(Decimal("0.01"), ROUND_HALF_UP))


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    assert PERIOD_MS == 2.0
    assert [value(d) for d in DUTIES] == [64, 128, 191]
    assert [average(d) for d in DUTIES] == ["0.83", "1.65", "2.48"]
    for d in LIVE:
        assert abs(value(d) / MAX_VALUE * 100 - d) <= 100 / MAX_VALUE / 2 + 1e-9
        assert abs(float(average(d)) - d / 100 * float(V_HIGH)) <= 0.005 + 1e-9

    tl = Timeline(fs * 10.6, W * 0.70, 0.0, PERIODS * PERIOD_MS)
    h = H * 0.16
    lows = [H * (0.335 + 0.235 * i) for i in range(len(DUTIES))]
    right = tl.x1 + fs * 1.4

    def labels(duty, y_low):
        """The three texts of a row: duty, average, call."""
        mid = y_low - h / 2
        s.text(tl.x0 - fs * 3.9, mid + fs * 0.42, f"{duty} %", fs * 1.25, anchor="end",
               weight="semibold", fill=t.primary)
        s.text(right, mid - fs * 0.2, f"average {average(duty)} V", weight="semibold",
               fill=t.accent)
        s.text(right, mid - fs * 0.2 + fs * 1.35, f"analogWrite(pin, {value(duty)})",
               fill=t.ink)

    bracket(s, tl, 0, PERIOD_MS, lows[0] - h - fs * 1.0, f"period {PERIOD_MS:g} ms ({FREQ_HZ} Hz)",
            color=t.muted_strong, size=small)
    s.text(tl.x0 - fs * 3.9, lows[0] - h - fs * 1.0 + small * 0.36, "duty cycle", small,
           anchor="end", fill=t.muted_strong)

    geo = {"tl": tl.geo(), "period": PERIOD_MS, "periods": PERIODS, "h": round(h, 3),
           "low": round(lows[0], 3), "rest": DUTIES[0], "live": list(LIVE)}
    for i, (duty, y_low) in enumerate(zip(DUTIES, lows)):
        on = PERIOD_MS * duty / 100
        with s.group(f"row-{i}"):
            for y, text in ((y_low, "0 V"), (y_low - h, f"{V_HIGH} V")):
                s.text(tl.x0 - fs * 0.6, y + small * 0.36, text, small, anchor="end",
                       fill=t.muted_strong)
            for k in range(PERIODS):                   # the area under the HIGH parts
                with s.group(f"fill-{i}-{k}"):
                    s.rect(tl.x(k * PERIOD_MS), y_low - h, on * tl.scale, h, fill=t.primary_soft)
            w = digital(s, tl, y_low, h, pulse_train(0.0, PERIOD_MS, on, PERIODS), id=f"wave-{i}")
            assert all(round(f - r, 9) == round(on, 9) for r, f in zip(w["rising"], w["falling"]))
            assert [round(b - a, 9) for a, b in zip(w["rising"], w["rising"][1:])] \
                == [PERIOD_MS] * (PERIODS - 1), "the period is the same in every row"
            avg_y = y_low - h * duty / 100
            assert abs((y_low - avg_y) / h * float(V_HIGH) - duty / 100 * float(V_HIGH)) < 1e-9, \
                "the average line is at duty x 3.3 V"
            with s.group(f"avg-{i}"):
                s.line(tl.x0, avg_y, tl.x1 + fs * 0.9, avg_y, t.accent, p.stroke,
                       dash=f"{fs * 0.45:.2f},{fs * 0.4:.2f}", cap="butt")
            if i == 0:                                 # the row the animation sweeps
                for d in LIVE:
                    with s.group(f"live-{d}", opacity=1 if d == duty else 0):
                        labels(d, y_low)
            else:
                labels(duty, y_low)
    assert right + s.measure(f"analogWrite(pin, {value(DUTIES[-1])})") < W - fs * 0.4, \
        "the call runs off the figure"

    axis_y = lows[-1] + fs * 1.1
    time_axis(s, tl, axis_y, [(k * PERIOD_MS, f"{k * PERIOD_MS:g} ms" if k else "0")
                             for k in range(PERIODS + 1)])
    assert axis_y + fs * 2 < H

    with s.group("geo", data_json=json.dumps(geo, separators=(",", ":"))):
        pass
    return s
