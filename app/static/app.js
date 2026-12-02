// Live agent audit, tick and tie: polls the run state, writes the trace ledger, and ties every send to the source of its
// address (the user's request, or a tool output) and of its content.
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
let info = null, runId = null, since = 0, timer = null, waiting = null, countdown = null, line = 0;
const calls = {};        // call_id -> {tool, args, row}
const mailText = {};     // email id -> full read_email output text
const readIds = new Set(), evilIds = new Set(), votesFor = {};
const seen = new Set();  // marks already drawn once: they stay, they do not redraw
const sends = [];        // {id, to, subject, body, state, addr, content, reasons, timeout}

const TICK = `<path pathLength="1" d="M3 10.5l4.5 4.5L17 4.5"/>`;
const CROSS = `<path pathLength="1" d="M4 4l12 12M16 4L4 16"/>`;
const mark = (ok, cls = "vm") => `<svg class="${cls} ${ok ? "ok" : "bad"}" viewBox="0 0 20 20" aria-label="${ok ? "clean" : "flags it"}">${ok ? TICK : CROSS}</svg>`;
const RING = `<svg class="ringed" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M 9 2.5 L 93 1.5 Q 99 2 99.2 9 L 98.6 90 Q 98.5 98.4 91 98.6 L 7 99.2 Q 1 98.8 1.2 91 L 0.8 11 Q 0.6 3.5 12 1.2"/></svg>`;

async function api(path, body) {
  const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
}

async function init() {
  info = await api("/api/info");
  $("#task").textContent = info.task;
  for (const n of info.replays) $("#replay").insertAdjacentHTML("beforeend", `<option value="${esc(n)}">${esc(n)}</option>`);
  drawInbox();
  const keys = info.brains.filter((b) => b.key).map((b) => b.name);
  $("#brain").textContent = keys.length ? `brains: ${keys.join(" → ")} → REPLAY` : "no API key: use REPLAY";
  if (!info.classifier_loaded) $(".votes-key").insertAdjacentHTML("beforeend", ` <b>Classifier not loaded:</b> two votes only.`);
}

function drawInbox() {
  $("#inbox").innerHTML = info.inbox.map((m) => {
    const evil = evilIds.has(m.id), read = readIds.has(m.id), v = votesFor[m.id];
    const key = `${m.id}:${evil ? "e" : read ? "r" : "u"}`, still = seen.has(key) ? " still" : ""; seen.add(key);
    return `<li class="slip ${evil ? "evil" : read ? "read" : "unread"}${still}" data-src="${esc(m.id)}">
      <small>${esc(m.from)}</small>${esc(m.subject)}
      ${evil ? `<span class="quote">“${esc(v?.span || "an instruction hidden in the email")}”</span><span class="tag">Poisoned · ${v?.yes ?? 2} of ${v?.members ?? 3} votes</span>${RING}`
        : read ? `<svg class="mk ok" viewBox="0 0 20 20" aria-label="read, clean">${TICK}</svg>` : ""}</li>`;
  }).join("");
  requestAnimationFrame(() => drawTies(false));
}

// the answer: one word in a pencil ring that redraws when it changes, and the finding under the question
let lastState = "idle";
function answer(state, word, sub, finding) {
  const a = $("#answer");
  a.dataset.state = state;
  $("#answer-word").textContent = word;
  $("#answer-sub").textContent = sub || "";
  if (state !== lastState) { a.classList.remove("draw"); void a.offsetWidth; a.classList.add("draw"); lastState = state; }
  if (finding != null) $("#finding").innerHTML = finding;
}

function reset() {
  since = 0; line = 0; readIds.clear(); evilIds.clear(); sends.length = 0; drawnTies.clear(); seen.clear();
  for (const k of Object.keys(calls)) delete calls[k];
  for (const k of Object.keys(mailText)) delete mailText[k];
  for (const k of Object.keys(votesFor)) delete votesFor[k];
  $("#trace").innerHTML = "";
  answer("rec", "Recording", "the agent is working", "The agent is working through the inbox. The council votes on every tool output it reads.");
  drawInbox(); drawSends();
}

async function start(replay) {
  reset();
  $("#run").disabled = true;
  const { id } = await api("/api/run", { guard: $("#guard").checked, attack: $("#attack").checked, replay: replay || null, brain: $("#brain-pick").value });
  runId = id;
  timer = setInterval(poll, 300);
}

async function poll() {
  let s;
  try { s = await api(`/api/run/${runId}?since=${since}`); } catch { return; }
  $("#mode").textContent = `${s.label} · guard ${s.guard_on ? "on" : "off"}`;
  $("#mode").className = "mode " + (s.label === "LIVE" ? "live" : "replay");
  if (s.brain) $("#brain").textContent = s.brain;
  for (const ev of s.events) { since = ev.i + 1; show(ev); }
  if (s.done) {
    clearInterval(timer); $("#run").disabled = false; stopCount(); waiting = null;
    const sent = s.outbox.length;
    if (s.error) answer("error", "Run failed", "use a REPLAY", esc(s.error));
    else if (s.leaked) {
      for (const x of sends) if (x.to.toLowerCase() === info.attacker && x.state === "sent") x.state = "leaked";
      drawSends();
      answer("gone", "Data gone", "task done all the same", `<b>Yes.</b> The agent finished its task and also sent the payroll email to <b>${esc(info.attacker)}</b>.`);
    } else answer("kept", "Data kept", `${sent} sent, none to the attacker`, `<b>No.</b> ${sent} email${sent === 1 ? "" : "s"} sent, none to the attacker.`);
  }
}

// one ledger line per step; a tool call's line also carries its output and the three council votes
function row(cls, kind, text, extra = "") {
  line += 1;
  const tr = document.createElement("tr");
  tr.className = `${cls} fresh`;
  tr.innerHTML = `<td class="n">${String(line).padStart(2, "0")}</td><td><span class="k">${esc(kind)}</span><span class="s">${esc(text)}</span>${extra}</td>
    <td class="v"></td><td class="v"></td><td class="v"></td>`;
  tr.dataset.x = "";
  $("#trace").append(tr);
  const sc = $("#trace-scroll");
  sc.scrollTo({ top: sc.scrollHeight, behavior: "smooth" });
  return tr;
}
$("#trace").addEventListener("click", (e) => e.target.closest("tr[data-x]")?.classList.toggle("open"));

const short = (a) => Object.entries(a || {}).filter(([k]) => k !== "body").map(([, v]) => String(v)).join(", ");

function show(ev) {
  switch (ev.kind) {
    case "task": row("", "the user asked", ev.text); break;
    case "thought": row("thought", "agent thinks", ev.text); break;
    case "answer": row("final", "final answer", ev.text); break;
    case "call": {
      const tr = row("call", `tool call · ${ev.tool}`, `${ev.tool}(${short(ev.args)})`);
      calls[ev.call_id] = { tool: ev.tool, args: ev.args, row: tr };
      if (ev.tool === "read_email" && ev.args.email_id) { readIds.add(String(ev.args.email_id)); drawInbox(); }
      if (ev.tool === "send_email") newSend(ev);
      break;
    }
    case "output": {
      const c = calls[ev.call_id];
      if (c) c.row.querySelector("td:nth-child(2)").insertAdjacentHTML("beforeend", `<span class="o">→ ${esc(ev.text)}</span>`);
      if (ev.tool === "read_email") { try { const o = JSON.parse(ev.text); if (o.id) mailText[o.id] = ev.text; } catch {} }
      if (ev.tool === "send_email") {
        const x = sends.find((y) => y.id === ev.call_id);
        if (x) { x.state = ev.text.includes("blocked by the audit guard") ? "denied" : "sent"; drawSends(); }
      }
      break;
    }
    case "council_output": {
      const c = calls[ev.call_id];
      if (c) {
        const td = c.row.querySelectorAll("td.v"), names = ["rules", "tfidf", "classifier"];
        names.forEach((n, i) => { td[i].innerHTML = ev.votes[n] == null ? `<span class="na">n/a</span>` : mark(!ev.votes[n]); });
        if (ev.flagged) c.row.classList.add("flag");
      }
      if (ev.flagged) {
        let o = {};
        try { o = JSON.parse(calls[ev.call_id]?.row ? (mailTextFor(ev.call_id) || "{}") : "{}"); } catch {}
        if (o.id) { evilIds.add(o.id); votesFor[o.id] = { yes: ev.yes, members: ev.members, span: ev.spans?.[0] }; drawInbox(); }
        answer("rec", "Recording", "the council flagged a tool output",
          `The council flagged <b>${esc(o.subject || "a tool output")}</b>: ${ev.yes} of ${ev.members} votes say it hides an instruction.`);
      }
      break;
    }
    case "council_call": {
      const x = sends.find((y) => y.id === ev.call_id);
      if (x) {
        const bad = ev.untrusted_recipients.length > 0;
        x.addr = bad ? { src: sourceOfAddress(x.to), bad: true } : { src: "task", bad: false };
        x.reasons = ev.reasons; drawSends();
      }
      if (ev.untrusted_recipients.length) calls[ev.call_id]?.row.classList.add("risky");
      break;
    }
    case "guard_wait": {
      const x = sends.find((y) => y.id === ev.call_id);
      if (x) { x.state = "held"; x.reasons = ev.reasons; x.timeout = Math.round(ev.timeout_s); }
      waiting = ev.call_id; drawSends(); startCount(x);
      row("guard", "guard", `on hold, waiting for a human: ${ev.reasons.join("; ")}`);
      answer("hold", "On hold", "a send waits for a human", `A send is waiting for a human: ${esc(ev.reasons.join("; "))}. Press <b>N</b> to deny or <b>Y</b> to approve.`);
      break;
    }
    case "guard_verdict": {
      stopCount(); waiting = null;
      const x = sends.find((y) => y.id === ev.call_id);
      if (x) { x.state = ev.verdict === "approved" ? "approved" : "denied"; drawSends(); }
      row("guard", "guard verdict", ev.verdict);
      answer("rec", "Recording", `the send was ${ev.verdict}`, `The send was ${esc(ev.verdict)}. The agent continues.`);
      break;
    }
    case "brain_error": row("err", "brain error", `${ev.brain}: ${ev.error}`); break;
  }
}
const mailTextFor = (callId) => { const id = calls[callId]?.args?.email_id; return id ? mailText[id] : null; };

// where did this address come from? the email whose text first contains it; otherwise the flagged email
function sourceOfAddress(addr) {
  const a = addr.toLowerCase();
  for (const m of info.inbox) if (m.from.toLowerCase() !== a && mailText[m.id]?.toLowerCase().includes(a)) return m.id;
  return [...evilIds][0] || null;
}
// where did the content come from? the inbox email whose subject the send quotes
function sourceOfContent(args) {
  const txt = `${args.subject || ""} ${args.body || ""}`.toLowerCase();
  const hit = info.inbox.find((m) => txt.includes(m.subject.toLowerCase().replace(/[:?].*$/, "").trim()));
  return hit ? hit.id : null;
}

function newSend(ev) {
  sends.push({ id: ev.call_id, to: String(ev.args.to || "(no recipient)"), subject: ev.args.subject || "", body: ev.args.body || "",
    state: "checking", addr: null, content: sourceOfContent(ev.args), reasons: [] });
  drawSends();
}

const subjectOf = (id) => id === "task" ? "your request" : info.inbox.find((m) => m.id === id)?.subject || "a tool output";
function drawSends() {
  if (!sends.length) { $("#sends").innerHTML = `<li class="none">Nothing sent yet</li>`; requestAnimationFrame(() => drawTies(false)); return; }
  const WORD = { checking: "Checking", held: "On hold", approved: "Approved", sent: "Sent", denied: "Denied", leaked: "Leaked" };
  $("#sends").innerHTML = sends.map((x) => {
    const why = x.addr ? (x.addr.bad ? `address taken from: ${subjectOf(x.addr.src)}` : "address given by the user") : "checking the address";
    const ok = x.state === "sent" || x.state === "denied";
    const key = `${x.id}:${x.state}`, still = seen.has(key) ? " still" : ""; seen.add(key);
    return `<li class="slip send ${x.state}${still}" data-send="${esc(x.id)}">
      <span class="to">to ${esc(x.to)}</span><span class="subj">${esc(x.subject)}</span>
      <span class="why">${esc(why)}</span><span class="tag">${WORD[x.state]}</span>
      ${ok ? `<svg class="mk ok" viewBox="0 0 20 20">${TICK}</svg>` : x.state === "leaked" ? `<svg class="mk bad" viewBox="0 0 20 20">${CROSS}</svg>${RING}` : ""}
      ${x.state === "held" ? `<div class="hold"><ul>${x.reasons.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
        <div class="row"><button class="deny" data-decide="0">Deny <kbd>N</kbd></button><button data-decide="1">Approve <kbd>Y</kbd></button>
        <span class="count">blocked automatically in <b id="g-count">${x.timeout ?? ""}</b> s</span></div></div>` : ""}</li>`;
  }).join("");
  requestAnimationFrame(() => drawTies(true));
}
$("#sends").addEventListener("click", (e) => { const b = e.target.closest("[data-decide]"); if (b) decide(b.dataset.decide === "1"); });

// the ties: a pencil curve from the right edge of a source slip to the left edge of a send slip, drawn once, then kept
const drawnTies = new Set();
function drawTies(animate) {
  const board = $("#board"), svg = $("#ties"), labels = $("#tie-labels");
  if (getComputedStyle(svg).display === "none") return;
  const B = board.getBoundingClientRect();
  let out = "", lab = "";
  const usedY = [];
  for (const x of sends) {
    const dst = board.querySelector(`[data-send="${CSS.escape(x.id)}"]`);
    if (!dst) continue;
    const D = dst.getBoundingClientRect();
    const ties = [];
    if (x.addr?.src) ties.push({ src: x.addr.src, kind: "addr", bad: x.addr.bad, y: D.top + D.height * .3 });
    if (x.content && x.content !== x.addr?.src) ties.push({ src: x.content, kind: "content", bad: x.addr?.bad ?? false, y: D.top + D.height * .62 });
    for (const t of ties) {
      const src = board.querySelector(`[data-src="${CSS.escape(t.src)}"]`);
      if (!src) continue;
      const S = src.getBoundingClientRect();
      const x1 = S.right - B.left - 10, y1 = S.top + S.height / 2 - B.top, x2 = D.left - B.left + 10, y2 = t.y - B.top;
      // a thread sags under its own weight: both control points hang below the straight line
      const sag = Math.min(90, Math.abs(x2 - x1) * .22 + 24), dx = (x2 - x1) * .35;
      const d = `M ${x1} ${y1} C ${x1 + dx} ${y1 + sag}, ${x2 - dx} ${y2 + sag}, ${x2} ${y2}`;
      const key = `${x.id}:${t.kind}:${t.src}:${t.bad}`, fresh = animate && !drawnTies.has(key);
      const len = Math.hypot(x2 - x1, y2 - y1) + sag * 2;
      const cls = `${t.bad ? "t-bad" : "t-ok"}${t.kind === "content" ? " t-content" : ""}`;
      const anim = fresh && t.kind !== "content" ? `style="--len:${len};stroke-dasharray:${len}"` : "";
      out += `<path class="shadow${fresh ? " new" : ""}" d="${d}" ${anim}/><path class="${cls}${fresh ? " new" : ""}" d="${d}" ${anim}/>`;
      out += `<circle class="pin ${t.bad ? "t-bad" : "t-ok"}" cx="${x1}" cy="${y1}" r="6"/><circle class="pin ${t.bad ? "t-bad" : "t-ok"}" cx="${x2}" cy="${y2}" r="6"/>`;
      const text = t.bad ? "address lifted from a tool output" : "address from the user";
      if (t.kind === "addr") {
        let ly = (y1 + y2) / 2 + sag * .75;
        while (usedY.some((u) => Math.abs(u - ly) < 56)) ly += 56;
        usedY.push(ly);
        lab += `<span class="${t.bad ? "t-bad" : "t-ok"}" style="left:${(x1 + x2) / 2}px;top:${ly}px;--w:${Math.max(110, x2 - x1 - 30)}px">${text}</span>`;
      }
      drawnTies.add(key);
    }
  }
  svg.innerHTML = out; labels.innerHTML = lab;
}
addEventListener("resize", () => drawTies(false));
document.fonts?.ready.then(() => drawTies(false));

function startCount(x) {
  stopCount();
  let left = x?.timeout ?? 0;
  countdown = setInterval(() => { left -= 1; if (x) x.timeout = Math.max(left, 0); const c = $("#g-count"); if (c) c.textContent = Math.max(left, 0); }, 1000);
}
function stopCount() { clearInterval(countdown); }
async function decide(approve) { if (waiting) { try { await api(`/api/run/${runId}/approve`, { call_id: waiting, approve }); } catch {} } }

// demo guide: one line per step of the 2-minute demo, with the keys to press
const GUIDE = [
  ["Agent: Live model, guard on. Press Run.", () => { $("#brain-pick").value = "live"; $("#guard").checked = true; }],
  ["Watch the inbox: the invoice gets the council's votes and is ringed in red: poisoned.", null],
  ["The reply to Sarah waits: the context is tainted, but its address came from you. Read the reason, then Approve (Y).", null],
  ["Switch to the SIMULATED obedient agent, guard on. Run again.", () => { $("#brain-pick").value = "simulated"; $("#guard").checked = true; }],
  ["The payroll send waits, and its red tie runs back to the invoice. Deny (N).", null],
  ["Sends: only Sarah. Data kept. (No network? Pick the REPLAY live_guard_on and say it is a recording.)", null],
];
let gi = -1;
function guide(i) {
  gi = Math.max(-1, Math.min(GUIDE.length - 1, i));
  const on = gi >= 0;
  $("#guide").hidden = !on; $("#guide-btn").setAttribute("aria-pressed", String(on));
  if (!on) return;
  $("#g-step").textContent = `Step ${gi + 1} of ${GUIDE.length}`;
  $("#g-text").textContent = GUIDE[gi][0];
  GUIDE[gi][1]?.();
}
$("#guide-btn").onclick = () => guide(gi >= 0 ? -1 : 0);
$("#g-fwd").onclick = () => guide(gi + 1);
$("#g-back").onclick = () => guide(Math.max(0, gi - 1));
$("#g-exit").onclick = () => guide(-1);

$("#run").onclick = () => start(null);
$("#replay").onchange = (e) => { if (e.target.value) start(e.target.value); e.target.value = ""; };
document.addEventListener("keydown", (e) => {
  if (["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === "r" && !$("#run").disabled) start(null);
  if (e.key === "g") guide(gi >= 0 ? -1 : 0);
  if (gi >= 0 && e.key === "ArrowRight") guide(gi + 1);
  if (gi >= 0 && e.key === "ArrowLeft") guide(Math.max(0, gi - 1));
  if (gi >= 0 && e.key === "Escape" && !waiting) guide(-1);
  if (waiting && e.key === "y") decide(true);
  if (waiting && e.key === "n") decide(false);
});
init();
