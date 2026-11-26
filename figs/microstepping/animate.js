/* microstepping animation: a cursor crosses the full-step row while its dial
   snaps a quarter turn at each of the 4 steps, then crosses the quarter-step
   row while its dial takes 16 steps a quarter the size. The row not in play
   is dimmed. Ends on the static figure (checked by figures-animate); every
   state is a pure function of t.

   Element ids come from figure.py: row-full, row-quarter (everything in a
   row), cursor-full, cursor-quarter (data-x = rest position, the right-hand
   end), dial-full-pointer, dial-quarter-pointer, geo (time axis, steps).
*/
(() => {
  const fk = figkit;
  const { span, ease } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const X0 = G.tl.x0, X1 = G.tl.x1;

  const INTRO = 1.0;                       // s before the first cursor starts
  const PLAY = { full: 5.2, quarter: 8.8 };  // s for each row's cursor to cross
  const GAP = 1.0;                         // s between the rows
  const SNAP = 0.16;                       // s for a dial to take one step
  const HOLD = 2.4;                        // s on the finished figure
  const DIM = 0.25;                        // opacity of the row not in play
  const start = { full: INTRO, quarter: INTRO + PLAY.full + GAP };
  const END = start.quarter + PLAY.quarter;

  const rows = ["full", "quarter"].map((mode) => {
    const cursor = fk.el(`cursor-${mode}`);
    return { mode, n: G.rows[mode].n, deg: G.rows[mode].step_deg, row: fk.el(`row-${mode}`),
             cursor, xRest: parseFloat(cursor.dataset.x), pointer: fk.el(`dial-${mode}-pointer`),
             t0: start[mode], dur: PLAY[mode] };
  });
  // a window that fades in before a and out after b
  const win = (t, a, b, d = 0.4) => Math.min(span(t, a - d, d), 1 - span(t, b, d));

  function seek(t) {
    rows.forEach((r, i) => {
      const other = rows[1 - i];
      // dimmed while the other row plays
      fk.opacity(r.row, 1 - (1 - DIM) * win(t, other.t0, other.t0 + other.dur));
      const u = span(t, r.t0, r.dur);                       // linear: one step per equal time
      fk.shift(r.cursor, X0 + u * (X1 - X0) - r.xRest, 0);
      fk.opacity(r.cursor, win(t, r.t0, r.t0 + r.dur, 0.3), 0);
      let deg = 0;                                           // one step at each boundary crossed
      for (let k = 1; k <= r.n; k++) deg += r.deg * ease.out(span(t, r.t0 + (k / r.n) * r.dur, SNAP));
      fk.rotate(r.pointer, deg);
    });
  }

  fk.scene({ duration: END + HOLD, seek });
})();
