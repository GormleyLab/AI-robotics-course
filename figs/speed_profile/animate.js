/* speed_profile animation: a cursor sweeps the move left to right at
   constant speed. Behind it the speed curve turns blue and the area under
   it fills, each STEP pulse appears as the cursor passes its rising edge,
   a dot rides the curve, and the count inside the area goes up by one per
   pulse: the area so far is the number of steps so far. Ends on the static
   figure (checked by figures-animate); every state is a pure function of t.

   Element ids come from figure.py: step-window and area-window (the clip
   rectangles that reveal the pulses and the area), cursor (data-x = its
   rest position), dot (data-x, data-y), count-<k> (one label per count,
   only the last visible in the static figure), geo (the time axis, the
   rising edges, the speed profile).
*/
(() => {
  const fk = figkit;
  const { span } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const T0 = G.tl.t0, T1 = G.tl.t1;
  const X = (tm) => G.tl.x0 + ((tm - T0) / (T1 - T0)) * (G.tl.x1 - G.tl.x0);
  // the same speed profile figure.py draws
  const speed = (tm) =>
    tm <= 0 || tm >= G.t_end ? 0 : Math.min(G.accel * tm, G.v_max, G.accel * (G.t_end - tm));
  const Y = (v) => G.v_zero + ((G.v_top - G.v_zero) * v) / G.v_max;

  const INTRO = 1.0;                  // s on the plan before the cursor starts
  const SWEEP = 11.0;                 // s for the cursor to cross the move
  const HOLD = 2.4;                   // s on the finished figure
  const END = INTRO + SWEEP;

  const cursor = fk.el("cursor"), xRest = parseFloat(cursor.dataset.x);
  const dot = fk.el("dot");
  const dotX = parseFloat(dot.dataset.x), dotY = parseFloat(dot.dataset.y);
  const windows = ["step", "area"].map((id) => {
    const r = fk.el(`${id}-window`);
    return { r, x: r.x.baseVal.value };
  });
  const counts = [];
  for (let k = 0; k <= G.n; k++) counts.push(fk.el(`count-${k}`));

  function seek(t) {
    const u = span(t, INTRO, SWEEP);                 // linear: time runs at one speed
    const tm = T0 + u * (T1 - T0);
    const x = X(tm);
    windows.forEach(({ r, x: wx }) =>
      fk.set(r, "@width", u >= 1 ? null : (Math.max(0, x - wx)).toFixed(2)));
    const show = Math.min(span(t, INTRO - 0.3, 0.3), 1 - span(t, END, 0.4));
    fk.shift(cursor, x - xRest, 0);
    fk.opacity(cursor, show, 0);
    fk.shift(dot, x - dotX, Y(speed(tm)) - dotY);
    fk.opacity(dot, show, 0);

    let steps = 0;                                   // pulses the cursor has passed
    for (const e of G.rising) if (u >= 1 || e <= tm) steps++;
    counts.forEach((el, k) => fk.opacity(el, k === steps ? 1 : 0, k === G.n ? 1 : 0));
  }

  fk.scene({ duration: END + HOLD, seek });
})();
