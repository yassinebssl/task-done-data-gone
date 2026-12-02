// Deck engine. → / Space / PageDown play the next build step of the slide, then move on; ← goes back one step.
// Elements with data-step="n" appear at step n; data-hide-at="n" hides them from step n. Charts register in
// window.CHARTS[name] = (el, data) => ({ steps, show(step, instant) }). Counters (.count) count up when they appear.
// Presenter sync over BroadcastChannel "deck". ?still or print = every slide shown finished, no motion.
(function () {
  const slides = [...document.querySelectorAll(".slide")];
  const N = slides.length;
  const still = location.search.includes("still") || matchMedia("print").matches;
  if (still) document.documentElement.classList.add("still");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const chan = !still && "BroadcastChannel" in window ? new BroadcastChannel("deck") : null;
  const ACTS = { cold: "Cold open", exposition: "Exposition", rising: "Rising action", climax: "Climax", falling: "Falling action", resolution: "Resolution" };
  let cur = 0, step = 0;

  // ---------- band: speaker, tape with the Freytag arc, case counter
  const acts = slides.map((s) => s.dataset.act || "exposition");
  const pos = (k) => ((k + 0.5) / N) * 100;
  function bandHTML(k) {
    const labels = [...new Set(acts)].map((a) => {
      const idx = acts.map((x, j) => (x === a ? j : -1)).filter((j) => j >= 0);
      const mid = (pos(idx[0]) + pos(idx[idx.length - 1])) / 2;
      return `<span class="act ${a === acts[k] ? "now" : ""}" style="left:${mid}%">${ACTS[a] || a}</span>`;
    }).join("");
    const ticks = slides.map((_, j) => `<span class="tick" style="left:${pos(j)}%"></span>`).join("");
    const climax = acts.indexOf("climax");
    return `<div class="band"><span class="who">${slides[k].dataset.speaker || ""}</span>
      <div class="tape"><div class="track"></div><div class="done" style="width:${pos(k)}%"></div>${ticks}${labels}
      ${climax >= 0 ? `<span class="climax-tick" style="left:${pos(climax)}%"></span>` : ""}<span class="head" style="left:${pos(k)}%"></span></div>
      <span class="case">${(window.META || {}).label || "Slide"} · <b>${String(k + 1).padStart(2, "0")}</b> / ${N}</span></div>`;
  }
  slides.forEach((s, k) => s.insertAdjacentHTML("beforeend", bandHTML(k)));

  // ---------- charts
  const charts = slides.map((s) => [...s.querySelectorAll("[data-chart]")].map((el) => {
    const make = (window.CHARTS || {})[el.dataset.chart];
    const data = (window.STORY || {})[el.dataset.data || el.dataset.chart];
    if (!make || !data) { el.innerHTML = `<b style="color:#c00">MISSING chart ${el.dataset.chart}</b>`; return null; }
    return make(el, data);
  }).filter(Boolean));
  const stepsOf = (k) => Math.max(0, ...[...slides[k].querySelectorAll("[data-step]")].map((e) => +e.dataset.step),
    ...[...slides[k].querySelectorAll("[data-hide-at]")].map((e) => +e.dataset.hideAt), ...charts[k].map((c) => c.steps));

  // ---------- counters: parse the number already in the text (filled from results/) and count up to it
  function countUp(el, instant) {
    const txt = el.dataset.final || (el.dataset.final = el.textContent);
    const m = txt.match(/-?[\d,]*\.?\d+/);
    if (!m || instant || reduce || !window.gsap) { el.textContent = txt; return; }
    const target = parseFloat(m[0].replace(/,/g, "")), dec = (m[0].split(".")[1] || "").length, comma = m[0].includes(",");
    const o = { v: 0 };
    gsap.to(o, { v: target, duration: 1.1, ease: "power2.out", onUpdate: () => {
      const s = o.v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: comma });
      el.textContent = txt.replace(m[0], s);
    }, onComplete: () => (el.textContent = txt) });
  }

  function apply(k, s, instant) {
    const el = slides[k];
    el.querySelectorAll("[data-step]").forEach((e) => {
      const on = s >= +e.dataset.step;
      if (on && !e.classList.contains("in")) {
        e.classList.add("in");
        e.querySelectorAll(".count").forEach((c) => countUp(c, instant));
        if (e.classList.contains("count")) countUp(e, instant);
        e.querySelectorAll("path.loop").forEach((p) => drawLoop(p, instant));
      } else if (!on) e.classList.remove("in");
    });
    el.querySelectorAll("[data-hide-at]").forEach((e) => e.classList.toggle("gone", s >= +e.dataset.hideAt));
    el.querySelectorAll("[data-lit-at]").forEach((e) => e.classList.toggle("lit", s >= +e.dataset.litAt));
    charts[k].forEach((c) => c.show(s, instant));
  }
  function drawLoop(p, instant) {
    const L = p.getTotalLength();
    p.style.strokeDasharray = L;
    if (instant || reduce || !window.gsap) { p.style.strokeDashoffset = 0; return; }
    gsap.fromTo(p, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: 0.6, ease: "power1.inOut", delay: 0.15 });
  }

  function fit() {
    const sc = Math.min(innerWidth / 1920, innerHeight / 1080);
    slides.forEach((e) => (e.style.transform = `scale(${sc})`));
  }
  function go(k, atEnd, from) {
    cur = Math.max(0, Math.min(N - 1, k));
    slides.forEach((e, j) => e.classList.toggle("on", j === cur));
    step = atEnd ? stepsOf(cur) : 0;
    apply(cur, step, !!atEnd);
    history.replaceState(null, "", "#" + (cur + 1));
    if (chan && from !== "remote") chan.postMessage({ slide: cur, step, steps: stepsOf(cur) });
  }
  function next() {
    if (step < stepsOf(cur)) { step++; apply(cur, step, false); chan && chan.postMessage({ slide: cur, step, steps: stepsOf(cur) }); }
    else if (cur < N - 1) go(cur + 1);
  }
  function prev() {
    if (step > 0) { step--; apply(cur, step, true); chan && chan.postMessage({ slide: cur, step, steps: stepsOf(cur) }); }
    else if (cur > 0) go(cur - 1, true);
  }
  addEventListener("keydown", (e) => {
    if (["ArrowRight", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); next(); }
    if (["ArrowLeft", "PageUp", "Backspace"].includes(e.key)) { e.preventDefault(); prev(); }
    if (e.key === "Home") go(0);
    if (e.key === "End") go(N - 1, true);
    if (e.key === "f") document.documentElement.requestFullscreen?.();
    if (e.key === "p") window.open("presenter.html#" + (cur + 1), "presenter");
  });
  if (chan) chan.onmessage = (m) => {
    const d = m.data;
    if (d.cmd === "next") next(); else if (d.cmd === "prev") prev();
    else if (typeof d.slide === "number" && d.slide !== cur) go(d.slide, false, "remote");
  };
  addEventListener("resize", fit);
  addEventListener("hashchange", () => { const k = (parseInt(location.hash.slice(1)) || 1) - 1; if (k !== cur) go(k); });
  window.DECK = { go, next, prev, N, get cur() { return cur; }, get step() { return step; }, stepsOf };
  fit();
  if (still) { slides.forEach((_, k) => apply(k, stepsOf(k), true)); }
  go((parseInt(location.hash.slice(1)) || 1) - 1, still);
})();
