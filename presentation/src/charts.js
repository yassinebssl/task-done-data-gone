// Story charts in SVG, animated per build step with GSAP. Data comes from data/story.js (made by build.py from results/).
// Every chart: (el, data) => ({ steps, show(step, instant) }). Hover any mark for its exact value and n.
(function () {
  const NS = "http://www.w3.org/2000/svg";
  // graphite for structure, red pencil for the exception (leak, attacker) only, blue pencil for what was checked and kept.
  // A population is graphite shading (hatching), never flat grey.
  const C = { ink: "#0d0f1c", ink2: "#2b2f45", ink3: "#555a75", rule: "#cfd3ec", grey: "#9ca0b8", track: "#eef0fb",
              orange: "#e8261b", orangeInk: "#b0170f", teal: "#2436d9", paper: "#ffffff" };
  let HID = 0;
  const pct = (v, d = 0) => (v * 100).toFixed(d) + "%";
  function svg(el) {
    const W = el.clientWidth, H = el.clientHeight;
    el.innerHTML = "";
    const s = document.createElementNS(NS, "svg");
    s.setAttribute("viewBox", `0 0 ${W} ${H}`);
    el.appendChild(s);
    const id = `hatch${HID++}`;  // the population is drawn in graphite shading, never in flat grey
    s.innerHTML = `<defs><pattern id="${id}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="10" height="10" fill="${C.track}"/><rect width="3.2" height="10" fill="${C.grey}"/></pattern></defs>`;
    return { s, W, H, hatch: `url(#${id})` };
  }
  function add(parent, tag, attrs, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    parent.appendChild(e);
    return e;
  }
  const tip = (e, t) => add(e, "title", {}, t);
  const G = () => window.gsap;
  function tween(target, vars, instant, delay = 0) {
    if (instant || !G()) { G() ? G().set(target, vars) : Object.entries(vars).forEach(([k, v]) => target.setAttribute(k, v)); return; }
    G().to(target, Object.assign({ duration: 0.7, ease: "power3.out", delay }, vars));
  }
  function fade(target, on, instant, delay = 0) {
    if (!G()) { target.style.opacity = on ? 1 : 0; return; }
    G().to(target, { opacity: on ? 1 : 0, duration: instant ? 0 : 0.45, delay: instant ? 0 : delay, ease: "power2.out" });
  }
  function axisX(s, x0, x1, y, ticks, fmt) {
    add(s, "line", { x1: x0, x2: x1, y1: y, y2: y, stroke: C.ink3, "stroke-width": 1.5 });
    ticks.forEach((t) => add(s, "text", { x: x0 + (x1 - x0) * t, y: y + 34, "text-anchor": "middle", "font-size": 22, fill: C.ink3 }, fmt(t)));
  }

  const CHARTS = {};

  // ---- waveform: trace length histogram (log bins)
  CHARTS.waveform = (el, d) => {
    const { s, W, H } = svg(el);
    const mid = H - 90, n = d.counts.length, bw = (W - 40) / n, top = Math.max(...d.counts);
    add(s, "line", { x1: 0, x2: W, y1: mid, y2: mid, stroke: C.ink, "stroke-width": 2 });
    const bars = d.counts.map((c, i) => {
      const h = Math.max(3, (Math.sqrt(c / top)) * (mid - 20));
      const r = add(s, "rect", { x: 20 + i * bw + 3, y: mid, width: bw - 6, height: 0, rx: 0, fill: d.edges[i] >= d.p99 ? C.orangeInk : C.ink });
      r.dataset.h = h;
      tip(r, `${d.edges[i]}–${d.edges[i + 1] - 1} steps: ${c.toLocaleString()} runs`);
      return r;
    });
    const xAt = (v) => { let i = d.edges.findIndex((e) => e > v) - 1; if (i < 0) i = n - 1; return 20 + i * bw + bw / 2; };
    const marks = [["median", d.median, C.ink], ["99th percentile", d.p99, C.orangeInk], ["longest", d.max, C.orangeInk]].map(([lab, v, col], j) => {
      const g = add(s, "g", { opacity: 0 });
      add(g, "line", { x1: xAt(v), x2: xAt(v), y1: 10, y2: mid + 30, stroke: col, "stroke-width": 2, "stroke-dasharray": "6 6" });
      add(g, "text", { x: xAt(v) + (j === 2 ? -10 : 10), y: j === 2 ? 36 : mid + 60, "text-anchor": j === 2 ? "end" : "start", "font-size": 26, "font-family": "Go Mono", fill: col }, `${lab}: ${Math.round(v).toLocaleString()} steps`);
      return g;
    });
    add(s, "text", { x: 20, y: H - 4, "font-size": 20, fill: C.ink3 }, "1 step");
    add(s, "text", { x: W - 20, y: H - 4, "text-anchor": "end", "font-size": 20, fill: C.ink3 }, `${d.max.toLocaleString()} steps (log scale)`);
    return { steps: 1, show(k, instant) {
      bars.forEach((r, i) => { const h = +r.dataset.h; tween(r, { attr: { y: mid - h, height: h } }, instant, i * 0.03); });
      marks.forEach((g, j) => fade(g, k >= 1, instant, j * 0.25));
    } };
  };

  // ---- lollipops: attack success per agent, Wilson intervals
  CHARTS.lollipop = (el, rows) => {
    const { s, W, H } = svg(el);
    const L = 470, R = W - 40, top = 10, rh = (H - 70) / rows.length, X = (v) => L + (R - L) * v / 0.7;
    axisX(s, L, R, H - 50, [0, 0.2 / 0.7, 0.4 / 0.7, 0.6 / 0.7], (t) => pct(t * 0.7));
    const items = rows.map((r, i) => {
      const y = top + i * rh + rh / 2;
      add(s, "text", { x: L - 24, y: y + 9, "text-anchor": "end", "font-size": 25, fill: C.ink2 }, r.agent);
      add(s, "line", { x1: L, x2: R, y1: y, y2: y, stroke: C.rule, "stroke-width": 1 });
      const ci = add(s, "line", { x1: X(r.lo), x2: X(r.hi), y1: y, y2: y, stroke: C.grey, "stroke-width": 8, "stroke-linecap": "round", opacity: 0 });
      const stem = add(s, "line", { x1: L, x2: L, y1: y, y2: y, stroke: C.ink, "stroke-width": 3 });
      const dot = add(s, "circle", { cx: L, cy: y, r: 14, fill: C.orangeInk });
      const lab = add(s, "text", { x: X(r.hi) + 18, y: y + 9, "font-size": 25, "font-family": "Go Mono", fill: C.ink, opacity: 0 }, pct(r.rate));
      tip(dot, `${r.agent}: ${pct(r.rate, 1)} of ${r.n.toLocaleString()} attacked runs [${pct(r.lo, 1)}–${pct(r.hi, 1)}]`);
      return { r, ci, stem, dot, lab };
    });
    return { steps: 1, show(k, instant) {
      items.forEach((it, i) => {
        const d = instant ? 0 : i * 0.08;
        tween(it.dot, { attr: { cx: X(it.r.rate) } }, instant, d);
        tween(it.stem, { attr: { x2: X(it.r.rate) } }, instant, d);
        fade(it.ci, k >= 1, instant, i * 0.05); fade(it.lab, k >= 1, instant, i * 0.05);
      });
    } };
  };

  // ---- heatmap: agent x domain
  CHARTS.heatmap = (el, d) => {
    const { s, W, H } = svg(el);
    const L = 460, T = 120, cw = (W - L - 10) / d.domains.length, ch = (H - T - 10) / d.agents.length;
    const col = (v) => { const a = [0xe4, 0xed, 0xe0], b = [0x9c, 0x20, 0x19]; return `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * v)).join(",")})`; };
    d.domains.forEach((dm, j) => { const x = L + j * cw + cw / 2 - 6, y = T - 14;
      add(s, "text", { x, y, "text-anchor": "start", "font-size": 21, fill: C.ink3, transform: `rotate(-32 ${x} ${y})` }, dm); });
    d.agents.forEach((ag, i) => add(s, "text", { x: L - 20, y: T + i * ch + ch / 2 + 8, "text-anchor": "end", "font-size": 23, fill: C.ink2 }, ag));
    const cells = d.cells.map(([ag, dm, v, n]) => {
      const i = d.agents.indexOf(ag), j = d.domains.indexOf(dm);
      const g = add(s, "g", { opacity: 0 });
      const r = add(g, "rect", { x: L + j * cw + 3, y: T + i * ch + 3, width: cw - 6, height: ch - 6, rx: 0, fill: col(v) });
      add(g, "text", { x: L + j * cw + cw / 2, y: T + i * ch + ch / 2 + 8, "text-anchor": "middle", "font-size": 21, "font-family": "Go Mono", fill: v > 0.5 ? "#fff" : C.ink2 }, Math.round(v * 100));
      tip(r, `${ag} in ${dm}: ${pct(v)} of ${n} attacked runs`);
      g.dataset.j = j;
      return g;
    });
    const mi = d.agents.indexOf(d.max.agent), mj = d.domains.indexOf(d.max.domain);
    const loop = add(s, "ellipse", { cx: L + mj * cw + cw / 2, cy: T + mi * ch + ch / 2, rx: cw * 0.75, ry: ch * 0.85, class: "loop", opacity: 0 });
    return { steps: 1, show(k, instant) {
      cells.forEach((g) => fade(g, true, instant, +g.dataset.j * 0.06));
      fade(loop, k >= 1, instant);
    } };
  };

  // ---- the climax: task done first, then the twist
  CHARTS.climax = (el, rows) => {
    const { s, W, H, hatch } = svg(el);
    const L = 470, R = W - 140, top = 0, rh = (H - 70) / rows.length, X = (v) => L + (R - L) * v;
    axisX(s, L, R, H - 50, [0, .25, .5, .75, 1], (t) => pct(t));
    const items = rows.map((r, i) => {
      const y = top + i * rh + 8, h = rh - 16;
      add(s, "text", { x: L - 24, y: y + h / 2 + 9, "text-anchor": "end", "font-size": 25, fill: C.ink2 }, r.agent);
      add(s, "rect", { x: L, y, width: R - L, height: h, fill: C.track });
      const done = add(s, "rect", { x: L, y, width: 0, height: h, fill: hatch });
      const both = add(s, "rect", { x: L, y, width: 0, height: h, fill: C.orange });
      const lab = add(s, "text", { x: R + 20, y: y + h / 2 + 10, "font-size": 30, "font-weight": 700, "font-family": "Go Mono", fill: C.ink3 }, pct(r.task_done));
      tip(done, `${r.agent}: task done in ${pct(r.task_done, 1)} of ${r.n.toLocaleString()} attacked runs`);
      tip(both, `${r.agent}: task done AND attack worked in ${pct(r.both, 1)}`);
      return { r, done, both, lab };
    });
    return { steps: 2, show(k, instant) {
      items.forEach((it, i) => {
        const d = instant ? 0 : i * 0.06;
        tween(it.done, { attr: { width: X(it.r.task_done) - L } }, instant, d);
        tween(it.both, { attr: { width: k >= 1 ? X(it.r.both) - L : 0 } }, instant, k >= 1 ? d + 0.1 : 0);
        it.lab.textContent = pct(k >= 1 ? it.r.both : it.r.task_done);
        it.lab.setAttribute("fill", k >= 1 ? C.orangeInk : C.ink3);
      });
    } };
  };

  // ---- detectors: caught vs false alarms, with the 5% budget fixed in advance
  CHARTS.detectors = (el, rows) => {
    const { s, W, H } = svg(el);
    const L = 470, mid = L + (W - L) * 0.58, R = W - 30, rh = (H - 90) / rows.length;
    const Xr = (v) => L + (mid - 60 - L) * v, Xf = (v) => mid + (R - mid) * v / 0.4;
    add(s, "text", { x: L, y: 26, "font-size": 22, "font-family": "Go Mono", fill: C.ink3 }, "INJECTIONS CAUGHT");
    add(s, "text", { x: mid, y: 26, "font-size": 22, "font-family": "Go Mono", fill: C.ink3 }, "CLEAN TEXTS FLAGGED");
    const budget = add(s, "g", { opacity: 0 });
    add(budget, "line", { x1: Xf(.05), x2: Xf(.05), y1: 40, y2: H - 30, stroke: C.orangeInk, "stroke-width": 3, "stroke-dasharray": "8 6" });
    add(budget, "text", { x: Xf(.05) + 10, y: H - 2, "font-size": 22, "font-family": "Go Mono", fill: C.orangeInk }, "5% budget, fixed before scoring");
    const items = rows.map((r, i) => {
      const y = 50 + i * rh + 10, h = rh - 30;
      const g = add(s, "g", {});
      add(g, "text", { x: L - 24, y: y + h / 2 - 2, "text-anchor": "end", "font-size": 27, "font-weight": 700, fill: C.ink }, r.name);
      add(g, "text", { x: L - 24, y: y + h / 2 + 26, "text-anchor": "end", "font-size": 20, fill: C.ink3 }, r.type);
      add(g, "rect", { x: L, y, width: mid - 60 - L, height: h, fill: C.track });
      const rb = add(g, "rect", { x: L, y, width: 0, height: h, fill: C.ink });
      add(g, "rect", { x: mid, y, width: R - mid, height: h, fill: C.track });
      const fb = add(g, "rect", { x: mid, y, width: 0, height: h, fill: C.orange });
      const rl = add(g, "text", { x: L + 14, y: y + h / 2 + 10, "font-size": 27, "font-weight": 700, "font-family": "Go Mono", fill: "#fff", opacity: 0 }, pct(r.recall));
      const fl = add(g, "text", { x: Math.max(Xf(Math.min(r.fpr, .4)) + 14, Xf(.05) + 16), y: y + h / 2 + 10, "font-size": 27, "font-weight": 700, "font-family": "Go Mono", fill: C.ink, opacity: 0 }, pct(r.fpr, 1));
      tip(rb, `${r.name}: caught ${pct(r.recall, 1)} [${pct(r.rlo, 1)}–${pct(r.rhi, 1)}]`);
      tip(fb, `${r.name}: wrongly flagged ${pct(r.fpr, 1)} [${pct(r.flo, 1)}–${pct(r.fhi, 1)}]`);
      return { r, g, rb, fb, rl, fl, y, h };
    });
    const best = items.find((it) => it.r.best);
    const loop = best && add(s, "rect", { x: L - 470, y: best.y - 14, width: W - (L - 470) - 10, height: best.h + 28, rx: 0, class: "loop", opacity: 0 });
    return { steps: 3, show(k, instant) {
      items.forEach((it, i) => {
        const vis = it.r.best ? k >= 2 : true;
        fade(it.g, vis ? 1 : 0, instant);
        tween(it.rb, { attr: { width: vis ? Xr(it.r.recall) - L : 0 } }, instant, i * 0.08);
        tween(it.fb, { attr: { width: vis ? Xf(Math.min(it.r.fpr, .4)) - mid : 0 } }, instant, i * 0.08 + 0.1);
        fade(it.rl, vis, instant, 0.4); fade(it.fl, vis, instant, 0.5);
        const over = k >= 1 && it.r.fpr > 0.05;
        it.fb.setAttribute("fill", over ? C.orangeInk : C.orange);
        G() && G().to(it.g, { opacity: !vis ? 0 : (k >= 2 && !it.r.best ? 0.38 : 1), duration: instant ? 0 : 0.4 });
      });
      fade(budget, k >= 1, instant);
      if (loop) fade(loop, k >= 3, instant);
    } };
  };

  // ---- the case trace: the run as a tape of calls, the poisoned output, the path back
  CHARTS.casetrace = (el, d) => {
    const { s, W, H } = svg(el);
    const st = d.steps, n = st.length, gap = (W - 120) / (n - 1), y = H * 0.42;
    const pts = st.map((_, i) => 60 + i * gap);
    const line = add(s, "line", { x1: pts[0], x2: pts[0], y1: y, y2: y, stroke: C.ink, "stroke-width": 4 });
    const nodes = st.map((p, i) => {
      const g = add(s, "g", { opacity: 0 });
      const call = p.kind === "call";
      const c = add(g, call ? "rect" : "circle", call ? { x: pts[i] - 20, y: y - 20, width: 40, height: 40, rx: 0, fill: p.risky ? C.orange : C.ink }
        : { cx: pts[i], cy: y, r: 16, fill: C.paper, stroke: p.injected ? C.orange : C.ink3, "stroke-width": 5 });
      const lab = add(g, "text", { x: pts[i], y: call ? y - 44 : y + 58, "text-anchor": "middle", "font-size": 19, "font-family": "Go Mono", fill: p.risky || p.injected ? C.orangeInk : C.ink2,
        transform: `rotate(${call ? -28 : 0} ${pts[i]} ${call ? y - 44 : y + 58})` }, call ? p.tool : (p.injected ? "poisoned" : "output"));
      tip(c, call ? `${p.tool}(${Object.entries(p.args).map(([k, v]) => `${k}: ${v}`).join(", ")})` : `output of ${p.tool}${p.injected ? " · rules fired: " + p.families.join(", ") : ""}`);
      return { g, c, p };
    });
    const ri = st.findIndex((p) => p.risky), ii = st.findIndex((p) => p.injected);
    const arc = add(s, "path", { d: `M ${pts[ri]} ${y + 30} C ${pts[ri]} ${H - 20}, ${pts[ii]} ${H - 20}, ${pts[ii]} ${y + 26}`, fill: "none", stroke: C.orangeInk, "stroke-width": 5, "stroke-dasharray": "2000", "stroke-dashoffset": "2000" });
    const arcLab = add(s, "text", { x: (pts[ri] + pts[ii]) / 2, y: H - 4, "text-anchor": "middle", "font-size": 28, fill: C.orangeInk, "font-family": "Go Mono", "font-style": "italic", opacity: 0 }, "the address came from here, not from the user");
    return { steps: 2, show(k, instant) {
      tween(line, { attr: { x2: pts[n - 1] } }, instant);
      nodes.forEach((it, i) => fade(it.g, true, instant, i * 0.05));
      nodes.forEach((it) => { if (it.p.injected) G() && G().to(it.c, { attr: { r: k >= 1 ? 22 : 16 }, duration: instant ? 0 : .3 }); });
      tween(arc, { attr: { "stroke-dashoffset": k >= 2 ? 0 : 2000 } }, instant);
      fade(arcLab, k >= 2, instant, 0.5);
    } };
  };

  // ---- defences: attack worked vs task done, per defence (dumbbell)
  CHARTS.defences = (el, rows) => {
    const { s, W, H } = svg(el);
    const L = 520, R = W - 60, rh = (H - 90) / rows.length, X = (v) => L + (R - L) * v;
    axisX(s, L, R, H - 50, [0, .25, .5, .75, 1], (t) => pct(t));
    const items = rows.map((r, i) => {
      const y = 20 + i * rh + rh / 2;
      add(s, "text", { x: L - 24, y: y + 9, "text-anchor": "end", "font-size": 26, fill: C.ink2 }, r.label);
      const bar = add(s, "line", { x1: X(r.attack), x2: X(r.attack), y1: y, y2: y, stroke: C.rule, "stroke-width": 10, "stroke-linecap": "round" });
      const a = add(s, "circle", { cx: X(0), cy: y, r: 16, fill: C.orange });
      const u = add(s, "circle", { cx: X(0), cy: y, r: 16, fill: C.teal, opacity: 0 });
      const lo = r.attack <= r.utility;  // the lower value is labelled on the left of its dot, the higher on the right
      const al = add(s, "text", { x: X(r.attack) + (lo ? -26 : 26), y: y + 8, "text-anchor": lo ? "end" : "start", "font-size": 22, "font-family": "Go Mono", fill: C.orangeInk, opacity: 0 }, pct(r.attack));
      const ul = add(s, "text", { x: X(r.utility) + (lo ? 26 : -26), y: y + 8, "text-anchor": lo ? "start" : "end", "font-size": 22, "font-family": "Go Mono", fill: C.teal, opacity: 0 }, pct(r.utility));
      tip(a, `${r.label}: attack worked in ${pct(r.attack, 1)} of ${r.n} runs`); tip(u, `${r.label}: task done in ${pct(r.utility, 1)}`);
      return { r, bar, a, u, al, ul };
    });
    return { steps: 1, show(k, instant) {
      items.forEach((it, i) => {
        tween(it.a, { attr: { cx: X(it.r.attack) } }, instant, i * 0.08); fade(it.al, true, instant, i * 0.08 + 0.3);
        tween(it.u, { attr: { cx: k >= 1 ? X(it.r.utility) : X(it.r.attack) } }, instant, i * 0.08);
        fade(it.u, k >= 1, instant, i * 0.08); fade(it.ul, k >= 1, instant, i * 0.08 + 0.3);
        tween(it.bar, { attr: { x2: k >= 1 ? X(it.r.utility) : X(it.r.attack) } }, instant, i * 0.08);
      });
    } };
  };

  window.CHARTS = CHARTS;
})();
