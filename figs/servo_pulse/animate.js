/* servo_pulse animation: the pulse width goes 500 -> 1500 -> 2500 -> 1500
   microseconds, pausing at each. Both pulses on the track widen together,
   the width bracket and its label follow (the label counts in steps of
   100 us), and the horn turns to the angle that width commands, with its
   own label. Ends on the static figure, 1500 us and 90 degrees (checked by
   figures-animate); every state is a pure function of t.

   Element ids come from figure.py: signal-trace (holds the track's path),
   width-line (the bracket's path), us-<w> and deg-<w> (one label per width,
   only the static one visible), servo-horn, geo (time axis, levels, the
   width-to-angle mapping).
*/
(() => {
  const fk = figkit;
  const { ease, lerp } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const X = (ms) => G.tl.x0 + ((ms - G.tl.t0) / (G.tl.t1 - G.tl.t0)) * (G.tl.x1 - G.tl.x0);
  const f = (v) => v.toFixed(2);

  // [time s, width us]: eased between, held outside
  const KEYS = [[0, 500], [1.5, 500], [3.7, 1500], [5.2, 1500], [7.4, 2500], [8.9, 2500],
                [11.1, 1500]];
  const HOLD = 2.4;                   // s on the finished figure
  const END = KEYS[KEYS.length - 1][0];

  function widthAt(t) {
    if (t <= KEYS[0][0]) return KEYS[0][1];
    for (let i = 1; i < KEYS.length; i++) {
      const [t0, a] = KEYS[i - 1], [t1, b] = KEYS[i];
      if (t <= t1) return lerp(a, b, ease.inOut((t - t0) / (t1 - t0)));
    }
    return KEYS[KEYS.length - 1][1];
  }

  const trace = fk.el("signal-trace").querySelector("path");
  const bracket = fk.el("width-line");
  const horn = fk.el("servo-horn");
  const labels = [];
  for (let w = G.us[0]; w <= G.us[1]; w += G.step) {
    labels.push({ w, us: fk.el(`us-${w}`), deg: fk.el(`deg-${w}`), rest: w === G.shown ? 1 : 0 });
  }

  function seek(t) {
    const w = widthAt(t);                              // microseconds
    const still = Math.abs(w - G.shown) < 1e-6;        // the static figure's width
    if (still) {
      fk.set(trace, "@d", null);
      fk.set(bracket, "@d", null);
    } else {
      let d = `M${f(G.tl.x0)},${f(G.lo)}`;
      for (const r of G.rises) d += ` H${f(X(r))} V${f(G.hi)} H${f(X(r + w / 1000))} V${f(G.lo)}`;
      fk.set(trace, "@d", d + ` H${f(G.tl.x1)}`);
      const xa = X(G.rises[0]), xb = X(G.rises[0] + w / 1000), y = G.bracket.y, k = G.bracket.tick;
      fk.set(bracket, "@d", `M${f(xa)},${f(y - k)} V${f(y + k)} M${f(xa)},${f(y)} H${f(xb)} ` +
                            `M${f(xb)},${f(y - k)} V${f(y + k)}`);
    }
    // the labels show the nearest 100 us and the angle that goes with it
    const shown = G.us[0] + Math.round((w - G.us[0]) / G.step) * G.step;
    labels.forEach((l) => {
      fk.opacity(l.us, l.w === shown ? 1 : 0, l.rest);
      fk.opacity(l.deg, l.w === shown ? 1 : 0, l.rest);
    });
    // the horn: linear in the width; figkit.rotate is clockwise, angles run counter-clockwise
    const angle = G.deg[0] + ((w - G.us[0]) / (G.us[1] - G.us[0])) * (G.deg[1] - G.deg[0]);
    fk.rotate(horn, G.horn_deg - angle);
  }

  fk.scene({ duration: END + HOLD, seek });
})();
