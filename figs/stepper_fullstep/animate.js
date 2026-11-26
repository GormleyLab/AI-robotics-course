/* stepper_fullstep animation: the motor steps through the four full-step
   states twice. At each step one coil reverses (its poles swap colour), the
   rotor then snaps a quarter turn, and the outline in the strip moves to the
   active state. Ends on state 1, the static figure (checked by
   figures-animate). Every state is a pure function of t; see figkit/anim.js.

   Element ids come from figure.py: motor-A-pos, motor-A-neg, motor-B-pos,
   motor-B-neg (polarity overlays, data-rest = static opacity), motor-rotor,
   hl-0..3 (the outline round each state), geo (the sequence).
*/
(() => {
  const fk = figkit;
  const { span, ease } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const SEQ = G.sequence;             // [[a, b], ...] current direction per state
  const N = SEQ.length;

  const INTRO = 1.2;                  // s on state 1 before the first step
  const STEP = 1.1;                   // s per step
  const STEPS = 2 * N;                // twice round
  const FLIP = 0.18;                  // s for a coil to reverse
  const SNAP = 0.32;                  // s for the rotor to move, after the coil
  const HOLD = 2.2;                   // s on the finished figure
  const END = INTRO + STEPS * STEP;

  const overlay = {};
  for (const ph of ["A", "B"]) for (const sg of ["pos", "neg"]) {
    const el = fk.el(`motor-${ph}-${sg}`);
    overlay[`${ph}-${sg}`] = { el, rest: parseFloat(el.dataset.rest) };
  }
  const rotor = fk.el("motor-rotor");
  const hl = SEQ.map((_, i) => fk.el(`hl-${i}`));

  function seek(t) {
    // the last step that has started sets the coils and the outline
    let a = SEQ[0][0], b = SEQ[0][1], deg = 0;
    const active = new Array(N).fill(0);
    active[0] = 1;
    for (let k = 1; k <= STEPS; k++) {
      const t0 = INTRO + (k - 1) * STEP;
      const u = ease.inOut(span(t, t0, FLIP));
      if (u > 0) {
        const [a0, b0] = SEQ[(k - 1) % N], [a1, b1] = SEQ[k % N];
        a = fk.lerp(a0, a1, u);
        b = fk.lerp(b0, b1, u);
        active.fill(0);
        active[(k - 1) % N] = 1 - u;
        active[k % N] = u;
      }
      deg += 90 * ease.out(span(t, t0 + FLIP * 0.6, SNAP));   // the rotor follows the coil
    }
    const level = { "A-pos": Math.max(a, 0), "A-neg": Math.max(-a, 0),
                    "B-pos": Math.max(b, 0), "B-neg": Math.max(-b, 0) };
    for (const [key, o] of Object.entries(overlay)) fk.opacity(o.el, level[key], o.rest);
    fk.rotate(rotor, deg);
    hl.forEach((el, i) => fk.opacity(el, active[i], i === 0 ? 1 : 0));
  }

  fk.scene({ duration: END + HOLD, seek });
})();
