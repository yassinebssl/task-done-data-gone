// Story charts in plain SVG. Data comes from data/story.js (written by build.py from results/).
// A chart is (el, data) => ({ steps, show(step, instant) }). deck.js calls show() on every build step.
// "climax": one bar per group. Step 1 shows the whole population in grey, step 2 paints the part that matters in the alert colour.
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const C = { ink: "#111316", ink3: "#5f646c", grey: "#dde0e4", alert: "#c43c00" };
  const add = (p, tag, a, t) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; p.appendChild(e); return e; };
  const CHARTS = (window.CHARTS = window.CHARTS || {});

  CHARTS.climax = (el, data) => {
    const W = el.clientWidth || 1600, H = el.clientHeight || 560, left = 360, right = 140, rowH = H / data.groups.length;
    el.innerHTML = "";
    const s = add(el, "svg", { viewBox: `0 0 ${W} ${H}` });
    const x = (v) => left + (W - left - right) * v;
    const base = [], hot = [];
    data.groups.forEach((g, i) => {
      const y = i * rowH + rowH * 0.22, h = rowH * 0.56;
      add(s, "text", { x: left - 22, y: y + h * 0.68, "text-anchor": "end", "font-size": 30, fill: C.ink }, g.name);
      const b = add(s, "rect", { x: left, y, height: h, width: x(g.base) - left, fill: C.grey, rx: 6 });
      const r = add(s, "rect", { x: left, y, height: h, width: x(g.hot) - left, fill: C.alert, rx: 6 });
      const t = add(s, "text", { x: x(g.hot) + 14, y: y + h * 0.7, "font-size": 30, "font-weight": 700, fill: C.alert }, (g.hot * 100).toFixed(0) + "%");
      add(b, "title", {}, `${g.name}: ${(g.base * 100).toFixed(0)}% base, ${(g.hot * 100).toFixed(0)}% hot, n = ${g.n}`);
      base.push(b); hot.push([r, t]);
    });
    return {
      steps: 2,
      show(step, instant) {
        const dur = instant ? "0s" : ".7s";
        base.forEach((b) => { b.style.transition = `opacity ${dur}`; b.style.opacity = step >= 1 ? 1 : 0; });
        hot.forEach(([r, t]) => { [r, t].forEach((e) => { e.style.transition = `opacity ${dur}`; e.style.opacity = step >= 2 ? 1 : 0; }); });
      },
    };
  };
})();
