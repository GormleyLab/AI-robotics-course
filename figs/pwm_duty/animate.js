/* pwm_duty animation: the top row is shown alone and its duty cycle sweeps
   25 -> 75 -> 25 %: the HIGH part of every period widens and narrows, the
   dashed average line rises and falls with it, and the labels count in
   steps of 5 %. Then the 50 % and 75 % rows appear. Ends on the static
   figure (checked by figures-animate); every state is a pure function of t.

   Element ids come from figure.py: row-0..2 (everything in a row),
   wave-0-trace (holds the top row's path), fill-0-k (the shading of period
   k), avg-0 (its average line), live-<duty> (one set of labels per duty,
   only the static one visible), geo (time axis, period, levels).
*/
(() => {
  const fk = figkit;
  const { span, ease, lerp } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const X = (ms) => G.tl.x0 + ((ms - G.tl.t0) / (G.tl.t1 - G.tl.t0)) * (G.tl.x1 - G.tl.x0);
  const SCALE = (G.tl.x1 - G.tl.x0) / (G.tl.t1 - G.tl.t0);      // pt per ms
  const f = (v) => v.toFixed(2);

  // [time s, duty %] of the top row: eased between, held outside
  const KEYS = [[0, 25], [1.2, 25], [4.0, 75], [4.9, 75], [7.7, 25]];
  const ROWS = [8.6, 9.6];            // s at which the 50 % and 75 % rows appear
  const FADE = 0.6;
  const HOLD = 2.4;                   // s on the finished figure
  const END = ROWS[ROWS.length - 1] + FADE;

  function dutyAt(t) {
    if (t <= KEYS[0][0]) return KEYS[0][1];
    for (let i = 1; i < KEYS.length; i++) {
      const [t0, a] = KEYS[i - 1], [t1, b] = KEYS[i];
      if (t <= t1) return lerp(a, b, ease.inOut((t - t0) / (t1 - t0)));
    }
    return KEYS[KEYS.length - 1][1];
  }

  const trace = fk.el("wave-0-trace").querySelector("path");
  const fills = [];
  for (let k = 0; k < G.periods; k++) fills.push(fk.el(`fill-0-${k}`).querySelector("rect"));
  const avg = fk.el("avg-0");
  const live = G.live.map((d) => ({ d, el: fk.el(`live-${d}`), rest: d === G.rest ? 1 : 0 }));
  const later = [fk.el("row-1"), fk.el("row-2")];
  const step = G.live[1] - G.live[0];

  function seek(t) {
    const duty = dutyAt(t);                                  // %
    const on = (G.period * duty) / 100;                      // ms HIGH per period
    if (Math.abs(duty - G.rest) < 1e-6) {                    // the static figure's duty
      fk.set(trace, "@d", null);
      fills.forEach((r) => fk.set(r, "@width", null));
    } else {
      const hi = G.low - G.h;
      let d = `M${f(G.tl.x0)},${f(G.low)}`;
      for (let k = 0; k < G.periods; k++) {
        const a = k * G.period;
        d += ` H${f(X(a))} V${f(hi)} H${f(X(a + on))} V${f(G.low)}`;
      }
      fk.set(trace, "@d", d + ` H${f(G.tl.x1)}`);
      fills.forEach((r) => fk.set(r, "@width", f(on * SCALE)));
    }
    fk.shift(avg, 0, (-G.h * (duty - G.rest)) / 100);         // the average is duty x 3.3 V
    const shown = G.live[0] + Math.round((duty - G.live[0]) / step) * step;
    live.forEach((l) => fk.opacity(l.el, l.d === shown ? 1 : 0, l.rest));
    later.forEach((row, i) => fk.opacity(row, ease.inOut(span(t, ROWS[i], FADE))));
  }

  fk.scene({ duration: END + HOLD, seek });
})();
