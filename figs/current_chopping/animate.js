/* current_chopping animation: the coil current and the driver's output draw
   left to right together behind a cursor: the first long rise with the
   output on, then the sawtooth under the limit as the output switches off
   for a fixed time and on again. The "fixed off-time" bracket appears once
   the cursor has passed it. Ends on the static figure (checked by
   figures-animate); every state is a pure function of t.

   Element ids come from figure.py: current-window, output-window (the clip
   rectangles that reveal the tracks), cursor (data-x = rest position), toff
   (data-t = the time its bracket ends), geo (the time axis).
*/
(() => {
  const fk = figkit;
  const { span } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const T0 = G.tl.t0, T1 = G.tl.t1, X0 = G.tl.x0, X1 = G.tl.x1;

  const INTRO = 0.7;                  // s before the trace starts
  const SWEEP = 9.5;                  // s to draw the whole trace
  const HOLD = 2.3;                   // s on the finished figure
  const END = INTRO + SWEEP;
  const at = (time) => INTRO + ((time - T0) / (T1 - T0)) * SWEEP;

  const cursor = fk.el("cursor"), xRest = parseFloat(cursor.dataset.x);
  const windows = ["current", "output"].map((id) => {
    const r = fk.el(`${id}-window`);
    return { r, x: r.x.baseVal.value };
  });
  const toff = fk.el("toff"), tToff = at(parseFloat(toff.dataset.t));

  function seek(t) {
    const u = span(t, INTRO, SWEEP);                 // linear: time runs at one speed
    const x = X0 + u * (X1 - X0);
    windows.forEach(({ r, x: wx }) =>
      fk.set(r, "@width", u >= 1 ? null : u <= 0 ? "0" : (x - wx).toFixed(2)));
    fk.shift(cursor, x - xRest, 0);
    fk.opacity(cursor, Math.min(span(t, INTRO - 0.3, 0.3), 1 - span(t, END, 0.4)), 0);
    fk.opacity(toff, span(t, tToff, 0.4));
  }

  fk.scene({ duration: END + HOLD, seek });
})();
