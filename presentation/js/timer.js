/* Talk timer logic and the note placeholder filler. Pure functions on window.TalkTimer / window.TalkText, so tests can call them.
   Blocks come from window.NOTES (each slide has a block id and minutes), in slide order. */
(function () {
  "use strict";
  const AMBER_BEFORE = 30, RED_AFTER = 15, HARD_LIMIT = 15 * 60;

  function blocks(notes) {
    const out = [];
    Object.keys(notes).sort().forEach((id) => {
      const n = notes[id];
      let b = out.find((x) => x.id === n.block);
      if (!b) { b = { id: n.block, minutes: 0, slides: [] }; out.push(b); }
      b.minutes += n.minutes; b.slides.push(id);
    });
    let t = 0;
    out.forEach((b) => { b.start = t; t += b.minutes * 60; b.end = t; });
    return out;
  }
  /* state of the clock for the block the speaker is in: ok | amber (30 s before its end) | red (15 s past it) */
  function phaseAt(seconds, blockId, notes) {
    const bs = blocks(notes || window.NOTES), b = bs.find((x) => x.id === blockId);
    const total = bs.length ? bs[bs.length - 1].end : 0;
    const overall = seconds >= HARD_LIMIT ? "red" : seconds >= total ? "amber" : "ok";
    if (!b) return { state: overall, remaining: null, block: null, total, overall };
    const remaining = b.end - seconds;
    const state = remaining < -RED_AFTER ? "red" : remaining <= AMBER_BEFORE ? "amber" : "ok";
    return { state: state === "ok" ? overall : state, remaining, block: b.id, total, overall };
  }
  function mmss(s) { const a = Math.abs(Math.round(s)); return (s < 0 ? "-" : "") + String(Math.floor(a / 60)).padStart(2, "0") + ":" + String(a % 60).padStart(2, "0"); }

  /* {{a.b.c|fmt}} -> value from DECK (formats as in deck.js). An unresolved key stays visible as MISSING(key). */
  function fillText(text, deck) {
    return String(text).replace(/\{\{\s*([\w.\-]+)\s*(?:\|\s*([\w:]+))?\s*\}\}/g, (_, key, fmt) => {
      let cur = deck;
      for (const part of key.split(".")) { if (cur === null || cur === undefined) break; cur = Array.isArray(cur) ? cur[Number(part)] : cur[part]; }
      if (cur === null || cur === undefined || (typeof cur === "number" && !isFinite(cur))) return `MISSING(${key})`;
      const [kind, arg] = String(fmt || "raw").split(":");
      if (kind === "pct") return (cur * 100).toFixed(Number(arg ?? 1)) + "%";
      if (kind === "int") return Math.round(cur).toLocaleString("en-US");
      if (kind === "num") return Number(cur).toFixed(Number(arg ?? 2));
      return String(cur);
    });
  }
  window.TalkTimer = { blocks, phaseAt, mmss, HARD_LIMIT };
  window.TalkText = { fill: fillText };
})();
