/* Presenter window. It mirrors the deck over window.opener (works from file://) and BroadcastChannel (fallback when the
   window was opened by hand). It never decides anything: it shows notes, runs the timer and sends Back / Next. */
(function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const NOTES = window.NOTES || {}, DECK = window.DECK || {};
  const ids = Object.keys(NOTES).sort(), blocks = TalkTimer.blocks(NOTES);
  const chan = "BroadcastChannel" in window ? new BroadcastChannel("deck") : null;
  let seconds = 0, running = false, last = null, tick = null, titles = {};

  function send(msg) {
    /* one path only, or the deck would move twice: the opener when it is alive, the channel otherwise */
    if (window.opener && !window.opener.closed) window.opener.postMessage({ deck: true, ...msg }, "*");
    else if (chan) chan.postMessage(msg);
  }
  const fit = () => document.querySelectorAll(".view").forEach((v) => { const f = v.querySelector("iframe"); f.style.transform = `scale(${v.clientWidth / 1920})`; });
  addEventListener("resize", fit);

  function buildTrack() {
    const tr = $("#track"); tr.textContent = "";
    blocks.forEach((b) => { const s = document.createElement("div"); s.className = "seg"; s.dataset.block = b.id; s.style.flex = String(b.minutes); s.title = b.id; s.append(document.createElement("i")); tr.append(s); });
  }
  function paintClock() {
    const id = last ? ids[last.i] : null, block = id ? NOTES[id].block : null;
    const ph = block ? TalkTimer.phaseAt(seconds, block, NOTES) : { state: "ok", remaining: null };
    $("#clock").textContent = TalkTimer.mmss(seconds);
    $("#clock").dataset.state = ph.state;
    $("#blockname").textContent = block ? block : "Not started";
    $("#blockleft").textContent = ph.remaining === null ? "" : (ph.remaining >= 0 ? `${TalkTimer.mmss(ph.remaining)} left in this block` : `${TalkTimer.mmss(-ph.remaining)} over this block`);
    document.querySelectorAll("#track .seg").forEach((s) => {
      const b = blocks.find((x) => x.id === s.dataset.block);
      s.classList.toggle("done", seconds >= b.end); s.classList.toggle("now", s.dataset.block === block);
      const i = s.querySelector("i"); if (i) i.style.left = Math.max(0, Math.min(100, ((seconds - b.start) / (b.end - b.start)) * 100)) + "%";
    });
  }
  function start() { if (running) return; running = true; $("#b-start").textContent = "Pause"; tick = setInterval(() => { seconds += 1; paintClock(); }, 1000); }
  function pause() { running = false; $("#b-start").textContent = "Start"; clearInterval(tick); }
  function reset() { pause(); seconds = 0; paintClock(); }

  function paint(st) {
    if (last && last.i === st.i && last.step === st.step && last.steps === st.steps) return;   // the same state arrives on both paths
    const first = !last; last = st;
    const id = ids[st.i] || st.id, n = NOTES[id];
    $("#meta").textContent = `Slide ${String(st.i + 1).padStart(2, "0")} of ${String(st.n).padStart(2, "0")} · step ${st.step} of ${st.steps}` + (n ? ` · ${n.speaker} · ${n.minutes} min` : "");
    $("#now-title").textContent = titles[id] || id;
    $("#say").textContent = n ? TalkText.fill(n.say, DECK) : "No notes for this slide.";
    $("#src").textContent = n ? n.sources : "";
    const a = $("#f-now"), b = $("#f-next");
    const nowSrc = `index.html?embed#/${st.i + 1}`, nextSrc = st.i + 1 < st.n ? `index.html?embed#/${st.i + 2}` : "about:blank";
    if (a.dataset.src !== nowSrc) { a.dataset.src = nowSrc; a.src = nowSrc; }
    if (b.dataset.src !== nextSrc) { b.dataset.src = nextSrc; b.src = nextSrc; }
    fit();
    if (!first && !running && seconds === 0) start();        // the first move of the deck starts the clock
    paintClock();
  }
  function onMessage(m) {
    if (!m) return;
    if (m.type === "state") paint(m);
    else if (m.type === "titles") { titles = m.titles || {}; if (last) paint(last); }
    else if (m.type === "timer" && m.action === "reset") reset();
  }
  addEventListener("message", (e) => { if (e.data && e.data.deck) onMessage(e.data); });
  if (chan) chan.onmessage = (e) => onMessage(e.data);

  $("#b-next").addEventListener("click", () => send({ type: "next" }));
  $("#b-prev").addEventListener("click", () => send({ type: "prev" }));
  $("#b-start").addEventListener("click", () => (running ? pause() : start()));
  $("#b-reset").addEventListener("click", reset);
  document.addEventListener("keydown", (e) => {
    if (["ArrowRight", "PageDown", " "].includes(e.key)) { e.preventDefault(); send({ type: "next" }); }
    else if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); send({ type: "prev" }); }
    else if (e.key === "t" || e.key === "T") reset();
  });
  buildTrack(); fit(); paintClock();
  send({ type: "hello" });
  window.__presenter = { get seconds() { return seconds; }, get running() { return running; }, paint, onMessage };
})();
