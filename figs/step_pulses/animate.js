/* step_pulses animation: a cursor sweeps the STEP and DIR tracks at constant
   speed, revealing them, and the dial moves one step at every rising edge
   the cursor passes: forward while DIR is HIGH, back once it is LOW. Three
   slow pulses, twelve fast, then eight fast in reverse. Ends on the static
   figure (checked by figures-animate); every state is a pure function of t.

   Element ids come from figure.py: step-window, dir-window (the clip
   rectangles that reveal the tracks), cursor (data-x = its rest position),
   dial-pointer, geo (the time axis, the rising edges, the dial's step).
*/
(() => {
  const fk = figkit;
  const { span, ease } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const T0 = G.tl.t0, T1 = G.tl.t1;
  const X = (ms) => G.tl.x0 + ((ms - T0) / (T1 - T0)) * (G.tl.x1 - G.tl.x0);

  const INTRO = 0.8;                  // s before the cursor starts
  const SWEEP = 12.0;                 // s for the cursor to cross the 40 ms drawn
  const SNAP = 0.14;                  // s for the pointer to take one step
  const HOLD = 2.2;                   // s on the finished figure
  const END = INTRO + SWEEP;
  const at = (ms) => INTRO + ((ms - T0) / (T1 - T0)) * SWEEP;   // when the cursor reaches ms

  const cursor = fk.el("cursor"), xRest = parseFloat(cursor.dataset.x);
  const windows = ["step", "dir"].map((id) => {
    const r = fk.el(`${id}-window`);
    return { r, x: r.x.baseVal.value };
  });
  const pointer = fk.el("dial-pointer");

  function seek(t) {
    const u = span(t, INTRO, SWEEP);                 // linear: time runs at one speed
    const x = X(T0 + u * (T1 - T0));
    windows.forEach(({ r, x: wx }) =>
      fk.set(r, "@width", u >= 1 ? null : u <= 0 ? "0" : (x - wx).toFixed(2)));
    fk.shift(cursor, x - xRest, 0);
    fk.opacity(cursor, Math.min(span(t, INTRO - 0.3, 0.3), 1 - span(t, END, 0.4)), 0);

    let steps = 0;                                   // net steps taken so far
    for (const e of G.rising) {
      steps += (e < G.dir_falls ? 1 : -1) * ease.out(span(t, at(e), SNAP));
    }
    fk.rotate(pointer, steps * G.step_deg - G.final_deg);
  }

  fk.scene({ duration: END + HOLD, seek });
})();
