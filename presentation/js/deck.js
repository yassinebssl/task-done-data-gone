/* Deck engine. Plain script (no modules), so the deck opens from file:// with no server.

   Each slide's build (js/slides.js, window.BUILDS[id]) returns ONE paused GSAP timeline with a label after every build
   step: "s1", "s2", ... Arriving on a slide plays to "s1" (the entrance); -> / Space / PageDown plays to the next label; at
   the last label it moves on. <- / PageUp jumps back one label instantly; going back onto a slide shows it finished.
   Under prefers-reduced-motion every step jumps to its end state.

   Keys: -> <- Space PageUp PageDown Home End, G index, P presenter window, N notes strip, F demo fallback, B black.
   URL: #/7 opens slide 7; ?print renders every slide finished, one per page (PDF).
   Numbers: any element with data-key="a.b.c" is filled from window.DECK; data-fmt = pct:1 | int | num:2 | raw.
   A key that cannot be resolved renders a red MISSING marker. */
(function () {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const params = new URLSearchParams(location.search);
  const PRINT = params.has("print");
  const EMBED = params.has("embed");   // presenter previews: slide only, shown finished, silent
  const reduced = PRINT || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const HAS_GSAP = typeof window.gsap !== "undefined";
  if (HAS_GSAP) {
    if (window.DrawSVGPlugin) gsap.registerPlugin(DrawSVGPlugin);
    gsap.defaults({ ease: "expo.out", duration: 0.5 });
  }
  const MAX_STEP = 1.2;
  const ACTS = [["exposition", "Exposition"], ["rising", "Rising action"], ["climax", "Climax"], ["falling", "Falling action"], ["resolution", "Resolution"]];
  const SPEAKERS = { Anes: "Anes Aissaoui", Yassine: "Yassine Boussoualim", Both: "Anes Aissaoui · Yassine Boussoualim" };
  const COURSE = "5th-year AI Engineering · Data Visualization";
  const pad = (n) => String(n).padStart(2, "0");

  const stage = $("#stage");
  const slides = $$(".slide");
  const N = slides.length;
  const tls = new Map();
  let i = -1, step = 0, playing = false;
  const chan = !EMBED && "BroadcastChannel" in window ? new BroadcastChannel("deck") : null;
  let presenterWin = null;

  /* ---------- numbers from deck_data ---------- */
  function resolve(key) {
    let cur = window.DECK;
    for (const part of String(key).split(".")) {
      if (cur === null || cur === undefined) return undefined;
      cur = Array.isArray(cur) ? cur[Number(part)] : cur[part];
    }
    return cur;
  }
  function format(v, fmt) {
    const [kind, arg] = String(fmt || "raw").split(":");
    if (kind === "pct") return (v * 100).toFixed(Number(arg ?? 1)) + "%";
    if (kind === "int") return Math.round(v).toLocaleString("en-US");
    if (kind === "num") return Number(v).toFixed(Number(arg ?? 2));
    return String(v);
  }
  function fill(root = document) {
    $$("[data-key]", root).forEach((el) => {
      const v = resolve(el.dataset.key);
      if (v === undefined || v === null || (typeof v === "number" && !isFinite(v))) {
        el.classList.add("missing"); el.textContent = "MISSING"; el.dataset.final = ""; return;
      }
      el.dataset.raw = String(v);
      el.dataset.final = format(v, el.dataset.fmt);
      el.textContent = el.dataset.final;
    });
  }
  /* roll a filled number up from 0 inside a timeline: tl.add(deck.countUp(el, 1.2), "<") */
  function countUp(el, dur = 1) {
    const raw = Number(el.dataset.raw), fmt = el.dataset.fmt;
    if (!HAS_GSAP || reduced || !isFinite(raw)) return gsap.timeline();
    const o = { v: 0 };
    return gsap.timeline().to(o, { v: raw, duration: dur, ease: "power2.out", onUpdate() { el.textContent = format(o.v, fmt); },
      onComplete() { el.textContent = el.dataset.final; } }, 0);
  }

  /* ---------- the rail: the story so far, one row per act ---------- */
  function buildRails() {
    slides.forEach((el) => {
      if (el.dataset.rail === "off") return;
      const rail = document.createElement("nav");
      rail.className = "rail"; rail.setAttribute("aria-label", "Story so far");
      const ol = document.createElement("ol");
      ACTS.forEach(([id, label]) => {
        const li = document.createElement("li");
        li.dataset.act = id; li.textContent = label;
        const used = slides.some((s) => s.dataset.act === id);
        if (!used) li.hidden = true;
        ol.append(li);
      });
      rail.append(ol);
      const ticks = document.createElement("div"); ticks.className = "ticks"; ticks.setAttribute("aria-hidden", "true");
      slides.forEach((s, k) => { const t = document.createElement("i"); t.dataset.k = k; t.dataset.act = s.dataset.act || ""; ticks.append(t); });
      rail.append(ticks);
      el.append(rail);
    });
  }
  function paintRails(k) {
    const act = slides[k].dataset.act;
    const order = ACTS.map((a) => a[0]);
    $$(".rail").forEach((r) => {
      $$("li", r).forEach((li) => {
        const d = order.indexOf(li.dataset.act) - order.indexOf(act);
        li.dataset.state = d < 0 ? "done" : d === 0 ? "now" : "next";
      });
      $$(".ticks i", r).forEach((t) => { const n = Number(t.dataset.k); t.dataset.state = n < k ? "done" : n === k ? "now" : "next"; });
    });
  }
  function buildBands() {
    slides.forEach((el, k) => {
      if (el.dataset.band === "none") return;
      const band = document.createElement("div");
      band.className = "band";
      band.innerHTML = `<span class="who"></span><span class="course"></span><span class="count"></span>`;
      $(".who", band).textContent = SPEAKERS[el.dataset.speaker] || el.dataset.speaker || "";
      $(".course", band).textContent = COURSE;
      $(".count", band).textContent = `${pad(k + 1)} / ${pad(N)}`;
      el.append(band);
    });
  }

  /* ---------- fit the 1920 x 1080 stage to the window ---------- */
  function fit() {
    if (PRINT) return;
    const s = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(${(innerWidth - 1920 * s) / 2}px, ${(innerHeight - 1080 * s) / 2}px) scale(${s})`;
    window.__stageScale = s;
  }

  /* ---------- timelines ---------- */
  function labelsOf(tl) {
    return Object.entries(tl.labels).filter(([k]) => /^s\d+$/.test(k)).sort((a, b) => a[1] - b[1]).map(([k]) => k);
  }
  function timeline(k) {
    if (tls.has(k)) return tls.get(k);
    const el = slides[k];
    const b = window.BUILDS && window.BUILDS[el.id];
    let tl = b && HAS_GSAP ? b(el, window.DECK || {}, { countUp, fill }) : null;
    if (!tl) tl = HAS_GSAP ? gsap.timeline({ paused: true }) : null;
    if (tl && !labelsOf(tl).length) tl.addLabel("s1", 0);
    tl && tl.pause(0);
    const rec = { tl, labels: tl ? labelsOf(tl) : ["s1"] };
    tls.set(k, rec);
    return rec;
  }

  function titles() { const t = {}; slides.forEach((s) => { t[s.id] = ($(".t", s) || {}).textContent || s.id; }); return t; }
  /* one message goes two ways: BroadcastChannel (any presenter window) and postMessage (the popup we opened; both work from file://) */
  function emit(msg) {
    if (chan) chan.postMessage(msg);
    if (presenterWin && !presenterWin.closed) presenterWin.postMessage({ deck: true, ...msg }, "*");
  }
  function broadcast() {
    if (EMBED) return;
    const rec = timeline(i);
    emit({ type: "titles", titles: titles() });
    emit({ type: "state", i, step, steps: rec.labels.length, n: N, id: slides[i].id });
  }

  function show(k, finished) {
    slides.forEach((s, n) => s.classList.toggle("on", n === k));
    i = k; playing = false;
    const rec = timeline(k);
    paintRails(k);
    $$("#grid button").forEach((b, n) => b.setAttribute("aria-current", n === k ? "true" : "false"));
    document.title = ($(".t", slides[k]) || {}).textContent ? `${$(".t", slides[k]).textContent} · Task done, data gone` : "Task done, data gone";
    if (!rec.tl) { step = rec.labels.length; broadcast(); return; }
    if (PRINT || finished) { rec.tl.progress(1); step = rec.labels.length; }
    else if (reduced) { step = 1; rec.tl.pause(rec.labels[0]); }          // reduced motion: same steps, no travel
    else { step = 1; rec.tl.pause(0); playTo(rec, rec.labels[0]); }
    if (location.hash !== `#/${k + 1}`) history.replaceState(null, "", `#/${k + 1}`);
    broadcast();
  }
  function playTo(rec, label) {
    if (reduced) { rec.tl.pause(label); return; }
    const t = rec.tl.labels[label];
    const dur = Math.min(MAX_STEP, Math.max(0.01, t - rec.tl.time()));
    playing = true;
    rec.tl.tweenTo(label, { duration: dur, ease: "none", onComplete: () => { playing = false; } });
  }
  function next() {
    if (i < 0) return;
    const rec = timeline(i);
    if (playing && rec.tl) { rec.tl.progress(rec.tl.labels[rec.labels[step - 1]] / rec.tl.duration()); playing = false; return; }
    if (step < rec.labels.length) { step++; rec.tl ? playTo(rec, rec.labels[step - 1]) : null; broadcast(); }
    else if (i < N - 1) show(i + 1, false);
  }
  function prev() {
    if (i < 0) return;
    const rec = timeline(i);
    playing = false;
    if (step > 1) { step--; rec.tl && rec.tl.pause(rec.labels[step - 1]); broadcast(); }
    else if (i > 0) show(i - 1, true);
  }
  function go(k, finished = false) { if (k >= 0 && k < N) show(k, finished); }

  /* ---------- index, notes, black, fallback ---------- */
  function buildGrid() {
    const g = document.createElement("div"); g.id = "grid"; g.setAttribute("role", "dialog"); g.setAttribute("aria-label", "Slide index");
    const h = document.createElement("h1"); h.textContent = "Slides"; g.append(h);
    const ol = document.createElement("ol");
    slides.forEach((s, k) => {
      const li = document.createElement("li"), b = document.createElement("button");
      b.type = "button";
      const n = document.createElement("span"); n.className = "n"; n.textContent = pad(k + 1);
      const t = document.createElement("span"); t.className = "tt"; t.textContent = ($(".t", s) || {}).textContent || s.id;
      const sp = document.createElement("span"); sp.className = "sp"; sp.textContent = SPEAKERS[s.dataset.speaker] || "";
      const wrap = document.createElement("span"); wrap.append(t, sp);
      b.append(n, wrap); b.addEventListener("click", () => { document.body.classList.remove("grid"); go(k); });
      li.append(b); ol.append(li);
    });
    g.append(ol); document.body.append(g);
    const bl = document.createElement("div"); bl.id = "black"; document.body.append(bl);
    const nt = document.createElement("div"); nt.id = "notes"; nt.setAttribute("aria-live", "polite"); document.body.append(nt);
  }
  function paintNotes() {
    const nt = $("#notes"); if (!nt) return;
    const n = (window.NOTES || {})[slides[i].id];
    nt.textContent = "";
    const meta = document.createElement("div"); meta.className = "meta";
    meta.textContent = n ? `${SPEAKERS[n.speaker] || n.speaker} · ${n.minutes} min` : slides[i].id;
    const say = document.createElement("div"); say.textContent = n ? (window.TalkText ? TalkText.fill(n.say, window.DECK) : n.say) : "No notes for this slide yet.";
    nt.append(meta, say);
  }
  const toggle = (c) => { document.body.classList.toggle(c); if (c === "notes") paintNotes(); };

  function openPresenter() {
    const w = window.open("presenter.html", "deck-presenter", "width=1280,height=800");
    if (!w) document.body.classList.add("notes"), paintNotes();   // popup blocked: the notes strip is the fallback
    else presenterWin = w;
  }

  /* ---------- keys ---------- */
  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key;
    if (document.body.classList.contains("grid")) { if (k === "Escape" || k === "g" || k === "G") document.body.classList.remove("grid"); return; }
    if (["ArrowRight", "PageDown", " "].includes(k)) { e.preventDefault(); next(); }
    else if (["ArrowLeft", "PageUp"].includes(k)) { e.preventDefault(); prev(); }
    else if (k === "Home") go(0);
    else if (k === "End") go(N - 1, true);
    else if (k === "g" || k === "G") toggle("grid");
    else if (k === "b" || k === "B") toggle("black");
    else if (k === "n" || k === "N") toggle("notes");
    else if (k === "f" || k === "F") toggle("fallback");
    else if (k === "p" || k === "P") openPresenter();
    else if (k === "t" || k === "T") emit({ type: "timer", action: "reset" });
    else if (k === "Escape") document.body.classList.remove("black", "grid", "notes");
  });
  function onMessage(m) {
    if (EMBED || !m) return;
    if (m.type === "hello") broadcast();
    else if (m.type === "next") next();
    else if (m.type === "prev") prev();
    else if (m.type === "go") go(m.i, !!m.finished);
  }
  if (chan) chan.onmessage = (ev) => onMessage(ev.data);
  addEventListener("message", (e) => { if (e.data && e.data.deck && e.source && e.source === presenterWin) onMessage(e.data); });
  addEventListener("resize", fit);
  addEventListener("hashchange", () => { const k = parseInt((location.hash.match(/#\/(\d+)/) || [])[1], 10) - 1; if (k >= 0 && k < N && k !== i) show(k, EMBED); });

  /* ---------- start ---------- */
  function start() {
    if (PRINT) { document.body.classList.add("print"); document.documentElement.classList.add("print"); }
    if (EMBED) document.body.classList.add("embed");
    fill(); buildBands(); buildRails(); buildGrid(); fit();
    window.deck = { fill, countUp, go, next, prev, resolve, format, get state() { return { i, step, n: N }; }, ready: true };
    if (PRINT) { slides.forEach((s, k) => { s.classList.add("on"); const rec = timeline(k); rec.tl && rec.tl.progress(1); }); paintRails(0); return; }
    const k0 = parseInt((location.hash.match(/#\/(\d+)/) || [])[1], 10) - 1;
    show(k0 >= 0 && k0 < N ? k0 : 0, EMBED);
  }
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(start);
})();
