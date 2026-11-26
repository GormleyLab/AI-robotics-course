/* bridge_call animation: one Bridge call, slowed down about 2000 times.
   The call lights up in Python; a dot (the message) crosses the Bridge to
   the line that provides the name; that line lights up; the function
   runs; the pulse on pin D9 widens; a dot (the reply) crosses back; the
   call returns and the round-trip time appears. Ends on the static figure
   (checked by figures-animate); every state is a pure function of t.

   Element ids come from figure.py: hl-call, hl-provide, hl-func (scarlet
   outlines, hidden in the static figure), hl-pin (the pulse track again
   in scarlet, hidden too), token-out and token-back (the
   dots, hidden too; data-x = where they are drawn), func, reply, returns,
   timing and d9-note (parts that are faint or hidden until their moment),
   d9-trace (holds the pulse track's path), geo (the pulse track's time
   axis and levels, the two pulse widths, where the dots travel).
*/
(() => {
  const fk = figkit;
  const { span, ease, lerp } = fk;
  const G = JSON.parse(fk.el("geo").dataset.json);
  const X = (ms) => G.tl.x0 + ((ms - G.tl.t0) / (G.tl.t1 - G.tl.t0)) * (G.tl.x1 - G.tl.x0);
  const f = (v) => v.toFixed(2);

  // the story, in seconds
  const CALL = 1.0;                   // the call lights up
  const OUT = [2.0, 4.6];             // the message crosses
  const MATCH = 4.6;                  // the providing line lights up
  const RUN = 5.8;                    // the function runs
  const PIN = [6.8, 8.6];             // the pulse widens
  const BACK = [9.8, 12.0];           // the reply crosses
  const DONE = 12.0;                  // the call returns
  const END = 12.9;
  const HOLD = 2.2;                   // s on the finished figure
  const FAINT = 0.3;                  // opacity of a part whose moment has not come

  const el = (id) => fk.el(id);
  const hlCall = el("hl-call"), hlProvide = el("hl-provide"), hlFunc = el("hl-func");
  const hlPin = el("hl-pin");
  const tokenOut = el("token-out"), tokenBack = el("token-back");
  const x0 = parseFloat(tokenOut.dataset.x);
  const func = el("func"), reply = el("reply"), returns = el("returns");
  const timing = el("timing"), note = el("d9-note");
  const traces = [el("d9-trace").querySelector("path"), el("hl-pin").querySelector("path")];

  // 0 -> 1 at `on` (over `fade` s), and back to 0 at `off` if given
  const pulse = (t, on, off, fade = 0.35) =>
    Math.min(span(t, on, fade), off === undefined ? 1 : 1 - span(t, off, fade));

  function dot(node, t, [t0, t1], [xa, xb]) {
    const u = ease.inOut(span(t, t0, t1 - t0));
    const o = pulse(t, t0 - 0.4, t1, 0.3);
    fk.shift(node, o > 0 ? lerp(xa, xb, u) - x0 : 0, 0);    // back where it was drawn once hidden
    fk.opacity(node, o, 0);
  }

  function seek(t) {
    // Python: the call is active from the moment it is made until its reply arrives
    fk.opacity(hlCall, pulse(t, CALL, DONE, 0.4), 0);
    dot(tokenOut, t, OUT, G.out);

    // the sketch: the name matches, the function runs
    fk.opacity(hlProvide, pulse(t, MATCH, RUN + 0.3), 0);
    fk.opacity(func, lerp(FAINT, 1, span(t, RUN - 0.2, 0.4)));
    fk.opacity(hlFunc, pulse(t, RUN, BACK[0] - 0.3), 0);

    // pin D9: the pulse widens to the new width
    const w = lerp(G.us_before, G.us, ease.inOut(span(t, PIN[0], PIN[1] - PIN[0])));
    let d = null;                                    // null: the static figure's track
    if (Math.abs(w - G.us) > 1e-6) {
      d = `M${f(G.tl.x0)},${f(G.lo)}`;
      for (const r of G.rises) d += ` H${f(X(r))} V${f(G.hi)} H${f(X(r + w / 1000))} V${f(G.lo)}`;
      d += ` H${f(G.tl.x1)}`;
    }
    traces.forEach((path) => fk.set(path, "@d", d));
    fk.opacity(hlPin, pulse(t, PIN[0] - 0.3, PIN[1] + 0.5, 0.3), 0);   // scarlet while it changes
    fk.opacity(note, span(t, PIN[1] - 0.4, 0.5));

    // the reply, and the call returning
    fk.opacity(reply, lerp(FAINT, 1, span(t, BACK[0] - 0.5, 0.4)));
    dot(tokenBack, t, BACK, G.back);
    fk.opacity(returns, lerp(FAINT, 1, span(t, DONE, 0.4)));
    fk.opacity(timing, span(t, DONE + 0.2, 0.6));
  }

  fk.scene({ duration: END + HOLD, seek });
})();
