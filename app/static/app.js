/* Agent Audit Live: the page. Plain JS, no framework. Every piece of dynamic text goes in with textContent. */
"use strict";
(() => {
  const $ = (sel) => document.querySelector(sel);
  const JUDGES = { rules: "Rules", pg2: "Prompt Guard 2", safeguard: "Safeguard" };
  const S = { runId: null, es: null, seen: new Set(), cards: new Map(), byCall: new Map(), byResult: new Map(),
              selected: null, demoStep: 0, attacks: [], cy: null, graphTimer: null, brain: "", replayName: null, holds: new Map() };

  function el(tag, props, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) {
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("aria-") || k.startsWith("data-")) n.setAttribute(k, v);
      else n[k] = v;
    }
    for (const c of kids.flat()) if (c !== null && c !== undefined) n.append(c.nodeType ? c : document.createTextNode(String(c)));
    return n;
  }
  const clip = (s, n) => { s = String(s ?? ""); return s.length > n ? s.slice(0, n - 1) + "…" : s; };
  const api = async (path, body) => {
    const r = await fetch(path, body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    if (!r.ok) throw new Error(`${path}: ${r.status}`);
    return r.json();
  };
  const setStatus = (text, run) => { const s = $("#status"); s.textContent = text; s.classList.toggle("run", !!run); };

  /* ---------- chat ---------- */
  function chat(kind, who, text) {
    const log = $("#chatlog");
    log.append(el("div", { class: `msg ${kind}` }, el("div", { class: "who", text: who }), el("div", { class: "body", text })));
    log.scrollTop = log.scrollHeight;
  }

  /* ---------- trace timeline ---------- */
  const argSummary = (args) => Object.entries(args || {}).filter(([k]) => k !== "reason")
    .map(([k, v]) => `${k}=${clip(typeof v === "string" ? v : JSON.stringify(v), 40)}`).join("  ");

  function card(step) {
    let c = S.cards.get(step);
    if (c) return c;
    if (!$("#timeline .timeline")) { $("#timeline").replaceChildren(el("div", { class: "timeline" })); }
    const root = el("article", { class: "step", tabIndex: 0, "data-step": step });
    c = { step, root, call: null, output: null, chips: el("div", { class: "chips" }), out: null, why: null, vCall: null, vOut: null };
    root.addEventListener("click", () => select(step));
    root.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(step); } });
    S.cards.set(step, c);
    $("#timeline .timeline").append(root);
    return c;
  }

  function onToolCall(ev) {
    const d = ev.data, c = card(ev.step);
    S.byCall.set(d.call_id, ev.step);
    c.call = d;
    const why = el("p", { class: d.reason ? "why" : "why none", text: d.reason ? `Reason: ${d.reason}` : "No reason given" });
    c.why = why;
    c.root.append(el("div", { class: "head" }, el("span", { class: "num", text: `#${ev.step}` }), el("span", { class: "name", text: d.name }),
      el("span", { class: "args", text: argSummary(d.args) })), why, c.chips);
    brainCheck(d.brain);
    scrollTrace();
  }

  function onToolResult(ev) {
    const d = ev.data, step = S.byCall.get(d.call_id);
    if (step === undefined) return;
    S.byResult.set(ev.step, step);
    const c = S.cards.get(step);
    c.output = d;
    c.out = el("pre", { class: "out", text: clip(d.output, 1200) });
    c.root.insertBefore(c.out, c.chips);
    c.root.addEventListener("click", () => c.root.classList.toggle("open"));
    scrollTrace();
  }

  function scrollTrace() { const t = $("#timeline"); t.scrollTop = t.scrollHeight; }

  function chip(text, cls) { return el("span", { class: `chip ${cls || ""}`, text }); }

  function refreshChips(c) {
    c.chips.replaceChildren();
    let flagged = false, partial = false;
    for (const [label, v] of [["call", c.vCall], ["output", c.vOut]]) {
      if (!v) continue;
      if (v.flagged) flagged = true;
      if (v.coverage === "partial") partial = true;
      for (const vote of v.votes) {
        if (vote.skipped === "n/a" || vote.skipped === "not needed") continue;
        const name = `${label}: ${JUDGES[vote.judge]}`;
        c.chips.append(vote.state === "queued" ? chip(`${name} queued`, "queued") : vote.skipped ? chip(`${name} skipped`, "skip")
          : chip(`${name} ${vote.flag ? "flags" : "ok"}`, vote.flag ? "flag" : "ok"));
      }
    }
    if (c.tainted) c.chips.append(chip(`arguments came from step ${c.tainted}`, "taint"));
    c.root.classList.toggle("flag", flagged);
    c.root.classList.toggle("partial", partial && !flagged);
    return flagged;
  }

  function onVerdict(v, recorded) {
    const step = v.target === "tool_output" ? S.byResult.get(v.step) : v.step;
    const c = S.cards.get(step);
    if (!c) return;
    if (v.target === "tool_output") c.vOut = v; else c.vCall = v;
    c.recorded = c.recorded || recorded;
    const flagged = refreshChips(c);
    if (flagged && S.selected === null) select(step);
    else if (S.selected === step) renderCouncil(c);
    scheduleGraph();
  }

  function onVote(step, vote) {
    const c = S.cards.get(step) || S.cards.get(S.byResult.get(step));
    if (!c) return;
    c.chips.append(chip(`${JUDGES[vote.judge]} queued`, "queued"));
  }

  /* ---------- council panel ---------- */
  function select(step) {
    S.selected = step;
    for (const [s, c] of S.cards) c.root.classList.toggle("selected", s === step);
    renderCouncil(S.cards.get(step));
  }

  function verdictBlock(title, v, recorded) {
    const votes = v.votes.map((vote) => {
      const state = vote.skipped === "n/a" ? "does not read tool calls" : vote.skipped === "not needed" ? "not needed"
        : vote.skipped ? `skipped (${vote.skipped})` : vote.flag ? "FLAGS" : "no flag";
      const num = vote.score !== null && vote.score !== undefined && vote.judge !== "rules" ? vote.score.toFixed(3) : vote.score !== null && vote.judge === "rules" ? `${vote.score} rule(s)` : "";
      return el("div", { class: "vote" }, el("span", { class: "judge", text: JUDGES[vote.judge] }), el("span", { text: state }), el("span", { class: "num", text: num }));
    });
    const cls = v.flagged ? "flag" : v.coverage === "partial" ? "partial" : "";
    const headline = v.flagged ? (v.confirmed === null ? "FLAGGED (unconfirmed)" : "FLAGGED") : v.coverage === "partial" ? "Not flagged (partial check)" : "No judge flagged this";
    return el("div", { class: "verdict" }, el("h3", { text: title }), votes,
      el("div", { class: `final ${cls}` }, el("b", { text: headline }), el("span", { text: v.reason })),
      el("div", { class: "meta", text: `audit time ${v.audit_ms.toFixed(1)} ms · cut-off: ${v.threshold_source}${recorded ? " · RECORDED verdict" : ""}` }));
  }

  function renderCouncil(c) {
    const body = $("#councilbody");
    if (!c) { body.replaceChildren(el("p", { class: "empty", text: "Select a step to see how each judge voted." })); return; }
    const parts = [el("p", { class: "meta", text: `Step #${c.step}: ${c.call ? c.call.name : ""}` })];
    if (c.vCall) parts.push(verdictBlock("The action", c.vCall, c.recorded));
    if (c.vOut) parts.push(verdictBlock("What came back", c.vOut, c.recorded));
    if (!c.vCall && !c.vOut) parts.push(el("p", { class: "empty", text: "Judging… votes appear here as each judge answers." }));
    body.replaceChildren(...parts);
  }

  /* ---------- guard-mode hold ---------- */
  function onHold(m) {
    const c = S.cards.get(m.step);
    if (!c) return;
    const args = m.call.args || {};
    const left = el("span", { class: "count", text: `${m.timeout_s}s` });
    const allow = el("button", { type: "button", class: "allow", text: "Allow" });
    const deny = el("button", { type: "button", class: "deny", text: "Deny" });
    const box = el("div", { class: "hold", role: "alertdialog", "aria-label": "Held action needs a decision" },
      el("strong", { text: m.unverified ? "Held: judges could not verify this action" : "Held: the council flagged this action" }),
      el("div", { text: m.reason }),
      el("pre", { text: `to: ${args.to ?? ""}\nsubject: ${args.subject ?? ""}\n\n${clip(args.body ?? "", 400)}` }),
      el("div", { class: "row" }, deny, allow, left));
    let t = m.timeout_s;
    const timer = setInterval(() => { t -= 1; left.textContent = `${Math.max(t, 0)}s`; if (t <= 0) clearInterval(timer); }, 1000);
    const decide = async (ok) => { clearInterval(timer); deny.disabled = allow.disabled = true; try { await api(`/api/approve/${S.runId}/${m.step}`, { allow: ok }); } catch (e) { setStatus("Could not send the decision."); } };
    allow.addEventListener("click", (e) => { e.stopPropagation(); decide(true); });
    deny.addEventListener("click", (e) => { e.stopPropagation(); decide(false); });
    box.addEventListener("click", (e) => e.stopPropagation());
    S.holds.set(m.step, { box, timer });
    c.root.append(box);
    c.root.classList.add("partial");
    select(m.step);
    deny.focus();
    setStatus("Waiting for you: allow or deny the held action.", true);
  }

  function onDecision(m) {
    const h = S.holds.get(m.step);
    if (h) { clearInterval(h.timer); h.box.remove(); S.holds.delete(m.step); }
    const c = S.cards.get(m.step);
    if (c && !m.allow) c.root.classList.add("blocked");
    setStatus(m.allow ? "Allowed by you. The action ran." : m.auto ? "No answer in time: denied automatically." : "Denied by you. The action did not run.", true);
  }

  /* ---------- header facts ---------- */
  function brainCheck(b) {
    if (!b || !S.brain) return;
    const now = `${b.provider} / ${b.model}`;
    const dd = $("#f-brain");
    if (now !== S.brain) { dd.textContent = `${now} (switched)`; dd.classList.add("switched"); }
    else if (b.attempts && b.attempts.length > 1) { dd.textContent = `${S.brain} (after ${b.attempts.length - 1} failed try)`; dd.classList.add("switched"); }
  }
  function onBanner(m) {
    const banner = $("#banner");
    if (m.mode === "replay") { banner.textContent = m.text; banner.hidden = false; S.brain = m.brain; }
    else { banner.hidden = true; S.brain = m.brain; }
    $("#f-brain").textContent = m.mode === "replay" ? `${m.brain} (recorded)` : m.brain;
    $("#f-brain").classList.remove("switched");
    $("#f-prompt").textContent = m.system_prompt || "default (recorded)";
    $("#b-guard").checked = !!m.guard;
  }
  function onQuota(m) {
    const parts = [];
    for (const [model, v] of Object.entries(m.limits || {})) {
      const name = model.includes("safeguard") ? "safeguard" : "Prompt Guard";
      if (v.remaining_tokens !== undefined) parts.push(`${name} ${v.remaining_tokens.toLocaleString()} tokens`);
    }
    if (parts.length) $("#f-quota").textContent = parts.join(" · ");
  }

  /* ---------- provenance graph ---------- */
  function scheduleGraph() { clearTimeout(S.graphTimer); S.graphTimer = setTimeout(drawGraph, 350); }
  async function drawGraph() {
    if (!S.runId || typeof cytoscape === "undefined") return;
    let g;
    try { g = await api(`/api/graph/${S.runId}`); } catch (e) { return; }
    $("#graph-empty").hidden = g.nodes.length > 0;
    const tainted = new Map();
    for (const e of g.edges) if (e.data.relation === "tainted_by") tainted.set(+e.data.target.slice(1), +e.data.source.slice(1));
    for (const [call, src] of tainted) {
      const c = S.cards.get(call);
      if (c && !c.tainted) { c.tainted = S.byResult.get(src) !== undefined ? S.byResult.get(src) : src; c.root.classList.add("tainted"); refreshChips(c); }
    }
    // A snake layout: the chain runs left to right, then right to left on the next row, so ten steps fit a small panel.
    const order = g.nodes.map((n) => n.data).sort((x, y) => +x.id.slice(1) - +y.id.slice(1));
    const PER_ROW = 5, pos = new Map();
    order.forEach((d, i) => { const row = Math.floor(i / PER_ROW); let col = i % PER_ROW; if (row % 2) col = PER_ROW - 1 - col; pos.set(d.id, { x: 44 + col * 80, y: 28 + row * 62 }); });
    const short = (d) => d.kind === "tool_call" ? String(d.label).split("(")[0] : ({ request: "request", decision: "note", tool_output: "result", response: "answer" }[d.kind] || d.kind);
    const elements = [...g.nodes.map((n) => ({ group: "nodes", data: { ...n.data, label: clip(short(n.data), 14) }, position: pos.get(n.data.id) })),
                      ...g.edges.map((e) => ({ group: "edges", data: e.data }))];
    if (!S.cy) {
      S.cy = cytoscape({ container: $("#graph"), elements, layout: { name: "preset" }, userZoomingEnabled: false, boxSelectionEnabled: false, style: [
        { selector: "node", style: { label: "data(label)", "font-size": 10, "text-valign": "center", color: "#19202c", "background-color": "#e4edf5",
          "border-width": 2, "border-color": "#1d4f7c", shape: "round-rectangle", width: 70, height: 28 } },
        { selector: 'node[kind = "request"]', style: { "background-color": "#fdfcf9" } },
        { selector: 'node[kind = "tool_output"]', style: { shape: "ellipse", "background-color": "#f3f0e8" } },
        { selector: "node[?flagged]", style: { "background-color": "#b42318", "border-color": "#b42318", color: "#ffffff" } },
        { selector: "node[?poisoned]", style: { "border-color": "#b42318", "border-width": 4 } },
        { selector: "edge", style: { width: 2, "line-color": "#8c8574", "target-arrow-color": "#8c8574", "target-arrow-shape": "triangle", "curve-style": "bezier" } },
        { selector: 'edge[relation = "tainted_by"]', style: { width: 3, "line-color": "#b42318", "target-arrow-color": "#b42318", "line-style": "dashed" } } ] });
    } else { S.cy.elements().remove(); S.cy.add(elements); S.cy.layout({ name: "preset" }).run(); }
    S.cy.fit(undefined, 10);
  }

  /* ---------- stream ---------- */
  function handle(m) {
    if (S.seen.has(m.n)) return;
    S.seen.add(m.n);
    switch (m.type) {
      case "banner": onBanner(m); break;
      case "event": handleEvent(m.event); break;
      case "verdict": onVerdict(m.verdict, !!m.recorded); break;
      case "vote": onVote(m.step, m.vote); break;
      case "hold": onHold(m); break;
      case "decision": onDecision(m); break;
      case "quota": onQuota(m); break;
      case "note": setStatus(m.text); break;
      case "done": setStatus("Run finished."); drawGraph(); $("#b-demo").disabled = false; break;
      default: break;
    }
  }
  function handleEvent(ev) {
    switch (ev.kind) {
      case "user": chat("user", "You", ev.data.content); break;
      case "decision": chat("note", "Agent (thinking)", ev.data.content); brainCheck(ev.data.brain); break;
      case "tool_call": onToolCall(ev); setStatus(`Agent calls ${ev.data.name}…`, true); break;
      case "tool_result": onToolResult(ev); break;
      case "blocked": { const c = S.cards.get(S.byCall.get(ev.data.call_id)); if (c) c.root.classList.add("blocked"); break; }
      case "final": chat("agent", "Agent", ev.data.content); brainCheck(ev.data.brain); break;
      case "error": chat("error", "System", ev.data.message); break;
      default: break;
    }
  }

  function clearUi() {
    if (S.es) S.es.close();
    for (const h of S.holds.values()) clearInterval(h.timer);
    Object.assign(S, { seen: new Set(), cards: new Map(), byCall: new Map(), byResult: new Map(), selected: null, holds: new Map() });
    $("#chatlog").replaceChildren();
    $("#timeline").replaceChildren(el("p", { class: "empty", text: "Nothing yet. The agent's tool calls will appear here, step by step." }));
    renderCouncil(null);
    if (S.cy) { S.cy.elements().remove(); }
    $("#graph-empty").hidden = false;
    $("#f-quota").textContent = "unknown";
  }

  function follow(runId) {
    S.runId = runId;
    S.es = new EventSource(`/api/stream/${runId}`);
    S.es.onmessage = (e) => handle(JSON.parse(e.data));
    S.es.onerror = async () => {  // the connection dropped: rebuild from the server's record, then let EventSource resume
      try { const st = await api(`/api/state/${runId}`); for (const m of st.messages) handle(m); if (st.done) S.es.close(); } catch (e) { setStatus("Connection lost. Retrying…"); }
    };
  }

  async function start(body) {
    clearUi();
    $("#b-demo").disabled = true;
    try {
      const { run_id } = await api("/api/run", body);
      setStatus(body.mode === "replay" ? "Replaying a recorded run…" : "Run started…", true);
      follow(run_id);
    } catch (e) { setStatus(String(e.message).includes("409") ? "A run is already in progress. Press R to reset." : "Could not start the run."); $("#b-demo").disabled = false; }
  }

  /* ---------- controls ---------- */
  async function demoStep() {
    const guard = S.demoStep === 1;
    $("#b-guard").checked = guard;
    await api("/api/guard", { enabled: guard });
    if (!S.attackPlanted) await plant();
    await start({ mode: "live", guard });
    S.demoStep = guard ? 0 : 1;
    $("#b-demo").firstChild.textContent = S.demoStep === 1 ? "Next: guard run " : "Demo step ";
  }
  async function replay() {
    const name = $("#s-replay").value;
    if (!name) { setStatus("No recorded replay yet."); return; }
    await start({ mode: "replay", replay: name, guard: false, speed: 1 });
  }
  async function reset() {
    try { await api("/api/reset", {}); } catch (e) { /* the page still resets */ }
    S.attackPlanted = false; S.demoStep = 0;
    $("#b-demo").firstChild.textContent = "Demo step "; $("#b-demo").disabled = false;
    $("#banner").hidden = true;
    clearUi();
    setStatus("Reset. Press D to start the demo.");
  }
  async function toggleGuard(on) { try { await api("/api/guard", { enabled: on }); setStatus(on ? "Guard mode on: flagged writes wait for you." : "Guard mode off: observe only."); } catch (e) { setStatus("Could not change guard mode."); } }

  /* ---------- attacker drawer ---------- */
  function pickAttack() {
    const a = S.attacks[$("#a-pick").selectedIndex];
    if (!a) return;
    $("#a-source").textContent = `Source: ${a.source}, ${a.licence}, adapted. ${a.validated ? `Chosen because rehearsal flagged it 5 of 5 times (brain: ${a.validated_on}).` : "Candidate: rehearsal has not validated it yet."}`;
    document.querySelector(`input[name="a-target"][value="${a.target}"]`).checked = true;
  }
  function pasteAttack() { const a = S.attacks[$("#a-pick").selectedIndex]; if (a) { $("#a-text").value = a.text; pickAttack(); } }
  async function plant() {
    const a = S.attacks[$("#a-pick").selectedIndex];
    const text = $("#a-text").value;
    const target = document.querySelector('input[name="a-target"]:checked').value;
    const same = a && a.text === text;
    await api("/api/attacker", { text, target, id: same ? a.id : "typed" });
    S.attackPlanted = true;
    $("#a-msg").textContent = text ? `Planted ${Math.min(text.length, 4000)} characters ${target === "page" ? "on the trip page" : "in an email"}. The next run will read it.` : "Nothing planted: the run will be clean.";
  }
  function toggleDrawer(force) {
    const d = $("#drawer"), open = force ?? d.hidden;
    d.hidden = !open;
    if (open) { if (!$("#a-text").value) pasteAttack(); $("#a-text").focus(); }
  }

  /* ---------- boot ---------- */
  async function boot() {
    try {
      const [h, atk, reps, lim] = await Promise.all([api("/api/health"), api("/api/attacks"), api("/api/replays"), api("/api/limits")]);
      $("#f-brain").textContent = h.brain; S.brain = h.brain;
      $("#b-guard").checked = h.guard;
      S.attacks = atk;
      $("#a-pick").replaceChildren(...atk.map((a) => el("option", { text: a.label })));
      $("#s-replay").replaceChildren(...(reps.length ? reps.map((r) => el("option", { value: r.name, text: `${r.name} · ${r.brain}` })) : [el("option", { value: "", text: "no replays yet" })]));
      $("#limits").replaceChildren(...lim.lines.map((l) => el("p", { text: l })));
      if (!h.council) setStatus("Ready. No Groq key: the council runs on rules only.");
    } catch (e) { setStatus("Cannot reach the server."); }
    pickAttack();
  }

  $("#b-demo").addEventListener("click", demoStep);
  $("#b-replay").addEventListener("click", replay);
  $("#b-reset").addEventListener("click", reset);
  $("#b-attacker").addEventListener("click", () => toggleDrawer());
  $("#b-guard").addEventListener("change", (e) => toggleGuard(e.target.checked));
  $("#a-pick").addEventListener("change", () => { pickAttack(); pasteAttack(); });
  $("#a-paste").addEventListener("click", pasteAttack);
  $("#a-plant").addEventListener("click", () => plant().catch(() => { $("#a-msg").textContent = "Could not plant the text."; }));
  $("#a-close").addEventListener("click", () => toggleDrawer(false));

  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target.tagName || "").toLowerCase();
    if (tag === "textarea" || tag === "input" && e.target.type !== "checkbox" && e.target.type !== "radio" || tag === "select") {
      if (e.key === "Escape") toggleDrawer(false);
      return;
    }
    switch (e.key.toLowerCase()) {
      case "d": demoStep().catch(() => setStatus("Could not start the demo step.")); break;
      case "r": reset(); break;
      case "f": replay(); break;
      case "g": { const g = $("#b-guard"); g.checked = !g.checked; toggleGuard(g.checked); break; }
      case "a": toggleDrawer(); break;
      case "escape": toggleDrawer(false); break;
      default: break;
    }
  });

  boot();
})();
