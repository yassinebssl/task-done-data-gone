/* Small SVG chart helpers, drawn from arrays (no chart library). Every one returns the <svg> it appended and tags its
   marks with classes so slides can animate them with GSAP and tests can count them:
   Charts.bars -> .bar  ·  Charts.dotsCI -> .dot + .ci  ·  Charts.line -> .ln  ·  Charts.flow -> .node + .edge
   Text is always set with textContent. Colours come from the CSS tokens (var(--ink), var(--red)). */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const mk = (tag, attrs = {}, text) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const svg = (el, w, h, label) => {
    const s = mk("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": label || "chart" });
    el.append(s); return s;
  };
  const pct = (v, d = 0) => (v * 100).toFixed(d) + "%";

  /* rows: [{label, value, cls?}]; opts: {w,h,max,fmt} */
  function bars(el, rows, o = {}) {
    const w = o.w || 1200, rowH = o.rowH || 56, h = o.h || rows.length * rowH + 20, labelW = o.labelW || 420, valW = 140;
    const max = o.max ?? Math.max(...rows.map((r) => r.value));
    const fmt = o.fmt || ((v) => pct(v, 1));
    const s = svg(el, w, h, o.label);
    rows.forEach((r, k) => {
      const y = 10 + k * rowH, bw = (w - labelW - valW) * (r.value / max);
      s.append(mk("text", { x: labelW - 16, y: y + rowH * .62, "text-anchor": "end", "font-size": 24, fill: "var(--ink)" }, r.label));
      s.append(mk("rect", { class: "bar " + (r.cls || ""), x: labelW, y: y + 8, width: Math.max(2, bw), height: rowH - 18, fill: r.cls === "red" ? "var(--red)" : "var(--ink)" }));
      s.append(mk("text", { class: "val", x: labelW + bw + 14, y: y + rowH * .62, "font-size": 24, "font-weight": 700, fill: "var(--ink)" }, fmt(r.value)));
    });
    return s;
  }

  /* rows: [{label, value, lo, hi, cls?}] (values are rates 0..1); opts: {w,h,min,max,refLines:[{value,label,cls}]} */
  function dotsCI(el, rows, o = {}) {
    const w = o.w || 1360, rowH = o.rowH || 64, top = 60, h = o.h || top + rows.length * rowH + 40, labelW = o.labelW || 430, right = 40;
    const min = o.min ?? 0, max = o.max ?? 1, X = (v) => labelW + (w - labelW - right) * ((v - min) / (max - min));
    const s = svg(el, w, h, o.label);
    const ticks = o.ticks || [0, .1, .2, .3, .4, .5];
    ticks.filter((t) => t >= min && t <= max).forEach((t) => {
      s.append(mk("line", { x1: X(t), x2: X(t), y1: top - 10, y2: h - 30, stroke: "var(--rule)", "stroke-width": 2 }));
      s.append(mk("text", { x: X(t), y: h - 4, "text-anchor": "middle", "font-size": 20, fill: "var(--ink-3)" }, pct(t, 0)));
    });
    (o.refLines || []).forEach((r) => {
      s.append(mk("line", { class: "ref " + (r.cls || ""), x1: X(r.value), x2: X(r.value), y1: top - 28, y2: h - 30, stroke: r.cls === "red" ? "var(--red)" : "var(--ink)", "stroke-width": 3, "stroke-dasharray": "10 8" }));
      s.append(mk("text", { class: "ref-label", x: X(r.value) + 8, y: top - 34, "font-size": 20, "font-weight": 700, fill: r.cls === "red" ? "var(--red)" : "var(--ink)" }, r.label));
    });
    rows.forEach((r, k) => {
      const y = top + k * rowH + rowH / 2;
      s.append(mk("text", { x: labelW - 18, y: y + 8, "text-anchor": "end", "font-size": 24, fill: "var(--ink)" }, r.label));
      s.append(mk("line", { class: "ci", x1: X(r.lo), x2: X(r.hi), y1: y, y2: y, stroke: r.cls === "red" ? "var(--red)" : "var(--ink)", "stroke-width": 5 }));
      s.append(mk("circle", { class: "dot " + (r.cls || ""), cx: X(r.value), cy: y, r: 13, fill: r.cls === "red" ? "var(--red)" : "var(--ink)" }));
    });
    return s;
  }

  /* pts: [{x, y}] already in 0..1 space; opts: {w,h,cls} */
  function line(el, pts, o = {}) {
    const w = o.w || 1000, h = o.h || 420, pad = 40;
    const s = svg(el, w, h, o.label);
    const P = pts.map((p) => [pad + p.x * (w - 2 * pad), h - pad - p.y * (h - 2 * pad)]);
    s.append(mk("line", { x1: pad, x2: w - pad, y1: h - pad, y2: h - pad, stroke: "var(--ink)", "stroke-width": 3 }));
    s.append(mk("path", { class: "ln " + (o.cls || ""), d: "M" + P.map((p) => p.join(",")).join(" L"), fill: "none", stroke: o.cls === "red" ? "var(--red)" : "var(--ink)", "stroke-width": 5, "stroke-linejoin": "miter" }));
    return s;
  }

  /* nodes: [{id,label,x,y,kind?}] (kind: "flag" draws red); edges: [{from,to,kind?}] (kind: "taint" draws red dashed) */
  function flow(el, nodes, edges, o = {}) {
    const w = o.w || 1360, h = o.h || 520, nw = o.nodeW || 220, nh = o.nodeH || 76;
    const s = svg(el, w, h, o.label);
    const defs = mk("defs"); const mkMarker = (id, col) => { const m = mk("marker", { id, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 9, markerHeight: 9, orient: "auto-start-reverse" }); m.append(mk("path", { d: "M0,0 L10,5 L0,10 z", fill: col })); return m; };
    defs.append(mkMarker("arr-ink", "var(--ink)"), mkMarker("arr-red", "var(--red)")); s.append(defs);
    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    edges.forEach((e) => {
      const a = byId[e.from], b = byId[e.to]; if (!a || !b) return;
      const red = e.kind === "taint";
      s.append(mk("line", { class: "edge " + (e.kind || ""), x1: a.x + nw / 2, y1: a.y + nh / 2, x2: b.x - (b.x > a.x ? nw / 2 : -nw / 2) + (b.x > a.x ? 0 : 0), y2: b.y + nh / 2,
        stroke: red ? "var(--red)" : "var(--ink)", "stroke-width": 4, "stroke-dasharray": red ? "10 8" : "none", "marker-end": `url(#arr-${red ? "red" : "ink"})` }));
    });
    nodes.forEach((n) => {
      const g = mk("g", { class: "node " + (n.kind || ""), transform: `translate(${n.x - nw / 2},${n.y})` });
      g.append(mk("rect", { width: nw, height: nh, fill: n.kind === "flag" ? "var(--red)" : "var(--paper)", stroke: n.kind === "flag" ? "var(--red)" : "var(--ink)", "stroke-width": 3 }));
      g.append(mk("text", { x: nw / 2, y: nh / 2 + 8, "text-anchor": "middle", "font-size": 22, "font-weight": 500, fill: n.kind === "flag" ? "#fff" : "var(--ink)" }, n.label));
      s.append(g);
    });
    return s;
  }

  window.Charts = { bars, dotsCI, line, flow };
})();
