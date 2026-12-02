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

  // ---------- band: who prepared the sheet, the Freytag arc as a tick-box column (one box per sheet), the sheet number
  const acts = slides.map((s) => s.dataset.act || "exposition");
  const pos = (k) => ((k + 0.5) / N) * 100;
  const climax = acts.indexOf("climax");
  function bandHTML(k) {
    const labels = [...new Set(acts)].map((a) => {
      const idx = acts.map((x, j) => (x === a ? j : -1)).filter((j) => j >= 0);
      const mid = (pos(idx[0]) + pos(idx[idx.length - 1])) / 2;
      return `<span class="act ${a === acts[k] ? "now" : ""}" style="left:${mid}%">${ACTS[a] || a}</span>`;
    }).join("");
    return `<div class="band"><span class="who"><span>Prepared by</span> ${slides[k].dataset.speaker || ""}</span>
      <span class="file">Working file · Task done, data gone</span>
      <span class="case">Sheet <b>${String(k + 1).padStart(2, "0")}</b> of ${N}</span></div>`;
  }
  slides.forEach((s, k) => s.insertAdjacentHTML("beforeend", bandHTML(k)));
  // working-paper references: one letter per act (A = cold open ... F = resolution), numbered within the act
  const ACT_LETTER = { cold: "A", exposition: "B", rising: "C", climax: "D", falling: "E", resolution: "F" };
  // a hand-drawn pencil ring: one loop that overshoots its start, with a slight tremble, as a path deck.js can draw
  function ring(w, h, seed) {
    const pts = [], n = 44, rx = w / 2 - 6, ry = h / 2 - 6, cx = w / 2, cy = h / 2;
    for (let i = 0; i <= n; i++) {
      const t = -0.55 + (i / n) * (Math.PI * 2 + 0.75), wob = 1 + 0.018 * Math.sin(i * 0.9 + seed) + i * 0.0009;
      pts.push([cx + Math.cos(t) * rx * wob, cy + Math.sin(t) * ry * wob * (1 - i * 0.0009)]);
    }
    return "M" + pts.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join(" L");
  }
  const initials = (name) => (name || "").split(/\s+/).map((w) => w[0]).join("");
  const SPEAKERS = [...new Set(slides.map((s) => s.dataset.speaker).filter(Boolean))];
  const actOrder = [...new Set(acts)];
  slides.forEach((s, k) => {
    const sheet = s.querySelector(".sheet");
    // W/P reference, one letter per act, numbered within it: written in the margin and ringed in pencil
    const wp = `${ACT_LETTER[acts[k]] || "X"}-${acts.slice(0, k + 1).filter((a) => a === acts[k]).length}`;
    const head = s.querySelector(".sheet > .kicker");
    if (head) {
      const prep = slides[k].dataset.speaker, rev = SPEAKERS.find((x) => x !== prep);
      head.dataset.sign = `Prep. ${initials(prep)} · Rev. ${initials(rev)}`;
    }
    if (sheet) sheet.insertAdjacentHTML("afterbegin", `<div class="wpmark" aria-hidden="true"><span>${wp}</span>
      <svg viewBox="0 0 120 70"><path class="ring-path" d="${ring(120, 70, k)}"/></svg></div>`);
    // index tabs: one per act on the sheet's edge, the current act's tab is the sheet's own paper
    s.insertAdjacentHTML("beforeend", `<div class="tabs" aria-hidden="true">${actOrder.map((a) =>
      `<span class="tab ${a === acts[k] ? "now" : ""} ${a === "climax" ? "climax" : ""}"><b>${ACT_LETTER[a]}</b>${ACTS[a] || a}</span>`).join("")}</div>`);
    // every pencil verdict gets its ring, drawn on the build step that reveals it
    s.querySelectorAll(".stamp").forEach((st, j) => {
      st.insertAdjacentHTML("afterbegin", `<svg class="ring" viewBox="0 0 300 150" preserveAspectRatio="none" aria-hidden="true">
        <path class="loop" d="${ring(300, 150, k + j)}" vector-effect="non-scaling-stroke"/></svg>`);
    });
  });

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
    let entering = 0;
    el.querySelectorAll("[data-step]").forEach((e) => {
      const on = s >= +e.dataset.step;
      if (on && !e.classList.contains("in")) {
        e.style.transitionDelay = instant ? "0ms" : `${(entering++) * 70}ms`;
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
