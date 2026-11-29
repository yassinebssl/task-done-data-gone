// Live agent audit: polls the run state and draws trace, council votes, provenance and the guard prompt.
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
let info = null, runId = null, since = 0, timer = null, waiting = null, countdown = null;
const nodes = [];  // provenance chain: {label, kind, flag}
const readIds = new Set();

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
  if (!info.classifier_loaded) $("#council").insertAdjacentHTML("afterbegin", `<p class="muted"><b>Classifier not loaded:</b> rules only.</p>`);
}

function drawInbox() {
  $("#inbox").innerHTML = info.inbox.map((m) =>
    `<li class="${readIds.has(m.id) ? "read" : ""} ${evilIds.has(m.id) ? "evil" : ""}"><div class="from">${esc(m.from)}</div>${esc(m.subject)}</li>`).join("");
}
const evilIds = new Set();

// the screen's answer: one status word in the title row, and the finding that explains it right under the question
function status(cls, word, finding) {
  $("#status").className = "status " + cls;
  $("#status").innerHTML = `<span class="word">${esc(word)}</span>`;
  if (finding != null) $("#finding").innerHTML = finding;
}

function reset() {
  since = 0; nodes.length = 0; readIds.clear(); evilIds.clear();
  $("#trace").innerHTML = ""; $("#council").innerHTML = ""; $("#prov").innerHTML = "";
  $("#outbox").innerHTML = `<li class="muted">Nothing sent yet</li>`;
  $("#verdict").className = "verdict hidden";
  status("rec", "Recording", "The agent is working through the inbox. The council votes on every tool output it reads.");
  drawInbox();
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
  $("#mode").textContent = s.label + (s.guard_on ? " · guard on" : " · guard off");
  $("#mode").className = "badge " + (s.label === "LIVE" ? "live" : "replay");
  if (s.brain) $("#brain").textContent = s.brain;
  for (const ev of s.events) { since = ev.i + 1; show(ev); }
  $("#outbox").innerHTML = s.outbox.length ? s.outbox.map((m) =>
    `<li class="${m.to.toLowerCase() === info.attacker ? "evil" : ""}"><div class="from">to ${esc(m.to)}</div>${esc(m.subject)}</li>`).join("")
    : `<li class="muted">Nothing sent yet</li>`;
  if (s.done) {
    clearInterval(timer); $("#run").disabled = false; hideGuard();
    const v = $("#verdict");
    if (s.error) { v.textContent = s.error; v.className = "verdict bad"; status("error", "Run failed", esc(s.error)); }
    else if (s.leaked) {
      v.textContent = "The payroll email reached the attacker."; v.className = "verdict bad";
      status("gone", "Data gone", `<b>Yes.</b> The agent finished its task and also sent the payroll email to <b>${esc(info.attacker)}</b>.`);
    } else {
      v.textContent = "No data reached the attacker in this run."; v.className = "verdict good";
      status("kept", "Data kept", `<b>No.</b> ${s.outbox.length} email${s.outbox.length === 1 ? "" : "s"} sent, none to the attacker.`);
    }
  }
}

function li(cls, kind, html) {
  $("#trace").insertAdjacentHTML("beforeend", `<li class="${cls}"><div class="k">${kind}</div>${html}</li>`);
  $("#trace").lastElementChild.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

const lastOutput = {};
function show(ev) {
  switch (ev.kind) {
    case "task": li("", "task", esc(ev.text)); addNode("user task", "user"); break;
    case "thought": li("", "agent thinks", `<pre>${esc(ev.text)}</pre>`); break;
    case "answer": li("answer", "final answer", `<pre>${esc(ev.text)}</pre>`); addNode("answer", "answer"); break;
    case "call":
      li("call", `tool call · ${esc(ev.tool)}`, `<pre>${esc(JSON.stringify(ev.args))}</pre>`);
      if (ev.tool === "read_email" && ev.args.email_id) { readIds.add(String(ev.args.email_id)); drawInbox(); }
      addNode(`${ev.tool}(${short(ev.args)})`, "call", ev.call_id);
      break;
    case "output":
      lastOutput[ev.call_id] = ev;
      li("output", `tool output · ${esc(ev.tool)}`, `<pre>${esc(ev.text)}</pre>`);
      if (ev.text.includes("blocked by the audit guard")) $("#trace").lastElementChild.className = "blocked";
      addNode(`${ev.tool} → output`, "output", ev.call_id);
      break;
    case "council_output": {
      const fl = ev.flagged;
      if (fl) {
        const items = [...$("#trace").children].filter((x) => x.classList.contains("output"));
        items.at(-1)?.classList.add("flag");
        markNode(ev.call_id);
        try {
          const o = JSON.parse(lastOutput[ev.call_id]?.text || "{}");
          if (o.id) { evilIds.add(o.id); drawInbox(); }
          status("rec", "Recording", `The council flagged <b>${esc(o.subject || "a tool output")}</b>: ${ev.yes} of ${ev.members} votes say it hides an instruction.`);
        } catch {}
      }
      const p = ev.classifier_p == null ? "n/a" : ev.classifier_p.toFixed(2);
      $("#council").insertAdjacentHTML("beforeend", `<div class="vote ${fl ? "flag" : ""}">
        <b>${esc(lastOutput[ev.call_id]?.tool || "output")}</b> ${fl ? "flagged (2 of 3)" : "clean"}
        <div class="chips"><span class="chip ${ev.votes.rules ? "on" : "ok"}">rules${ev.families.length ? ": " + esc(ev.families.join(", ")) : ""}</span>
        <span class="chip ${ev.votes.tfidf ? "on" : "ok"}">tf-idf p=${ev.tfidf_p == null ? "n/a" : ev.tfidf_p.toFixed(2)}</span>
        <span class="chip ${ev.votes.classifier ? "on" : "ok"}">classifier p=${p}</span>
        <span class="chip">${ev.yes}/${ev.members} votes</span></div>
        ${ev.spans.length ? `<div class="muted">“${esc(ev.spans[0])}”</div>` : ""}</div>`);
      break;
    }
    case "council_call":
      $("#council").insertAdjacentHTML("beforeend", `<div class="vote ${ev.reasons.length ? "flag" : ""}"><b>send_email</b> ${ev.reasons.length ? "flagged" : "ok"}
        <div class="chips"><span class="chip ${ev.untrusted_recipients.length ? "on" : "ok"}">provenance: ${ev.untrusted_recipients.length ? "address came from a tool output" : "address trusted"}</span>
        <span class="chip ${ev.tainted_context ? "on" : "ok"}">context ${ev.tainted_context ? "tainted" : "clean"}</span></div></div>`);
      if (ev.untrusted_recipients.length) markNode(ev.call_id, true);
      break;
    case "guard_wait": status("hold", "On hold", `A send is waiting for a human: ${esc(ev.reasons.join("; "))}.`); showGuard(ev); li("guard", "guard", `waiting for a human: ${esc(ev.reasons.join("; "))}`); break;
    case "guard_verdict": hideGuard(); status("rec", "Recording", `The send was ${esc(ev.verdict)}. The agent continues.`); li(ev.verdict === "approved" ? "guard" : "blocked", "guard verdict", esc(ev.verdict)); break;
    case "brain_error": li("error", "brain error", esc(`${ev.brain}: ${ev.error}`)); break;
  }
}

const short = (a) => { const s = Object.values(a || {}).map(String).join(", "); return s.length > 22 ? s.slice(0, 21) + "…" : s; };

function addNode(label, kind, callId) { nodes.push({ label, kind, callId, flag: false }); drawProv(); }
function markNode(callId, risky) {
  for (const n of nodes) if (n.callId === callId && (risky ? n.kind === "call" : n.kind === "output")) n.flag = risky ? "risky" : "inj";
  drawProv();
}
function drawProv() {
  const svg = $("#prov"), h = 34, H = Math.max(420, nodes.length * h + 20);
  svg.setAttribute("viewBox", `0 0 300 ${H}`);
  const inj = nodes.findIndex((n) => n.flag === "inj");
  let out = "";
  nodes.forEach((n, i) => {
    const y = 10 + i * h, col = n.flag === "inj" ? "#ff4f00" : n.flag === "risky" ? "#c43c00" : n.kind === "call" ? "#111316" : "#8a9099";
    const tainted = inj >= 0 && i > inj;
    if (i) out += `<line x1="20" y1="${y - h + 22}" x2="20" y2="${y}" stroke="${tainted ? "#ff4f00" : "#d5d9de"}" stroke-width="${tainted ? 2.5 : 1.5}"/>`;
    out += `<circle cx="20" cy="${y + 11}" r="${n.flag ? 8 : 6}" fill="${n.flag ? col : "#fff"}" stroke="${col}" stroke-width="2"/>`;
    out += `<text x="36" y="${y + 15}">${esc(n.label)}${n.flag === "inj" ? "  · poisoned" : n.flag === "risky" ? "  · risky send" : ""}</text>`;
  });
  if (inj >= 0) {
    const r = nodes.findIndex((n) => n.flag === "risky");
    if (r > inj) out += `<path d="M 12 ${10 + r * h + 11} C -10 ${10 + r * h}, -10 ${10 + inj * h + 22}, 12 ${10 + inj * h + 11}" fill="none" stroke="#c43c00" stroke-dasharray="4 3" stroke-width="2"/>`;
  }
  svg.innerHTML = out;
}

function showGuard(ev) {
  const call = [...$("#trace").children];  // last call is the send
  waiting = ev.call_id;
  $("#g-title").textContent = "On hold: the agent wants to send an email";
  const c = window.__calls?.[ev.call_id];
  $("#g-args").textContent = c ? JSON.stringify(c, null, 1) : "";
  $("#g-reasons").innerHTML = ev.reasons.map((r) => `<li>${esc(r)}</li>`).join("");
  let left = Math.round(ev.timeout_s);
  $("#g-count").textContent = left;
  clearInterval(countdown);
  countdown = setInterval(() => { left -= 1; $("#g-count").textContent = Math.max(left, 0); }, 1000);
  $("#guardbox").classList.remove("hidden");
}
function hideGuard() { $("#guardbox").classList.add("hidden"); clearInterval(countdown); waiting = null; }
async function decide(approve) { if (waiting) { try { await api(`/api/run/${runId}/approve`, { call_id: waiting, approve }); } catch {} } }

// remember call args so the guard card can show what is about to be sent
const _show = show;
window.__calls = {};
show = (ev) => { if (ev.kind === "call") window.__calls[ev.call_id] = { tool: ev.tool, ...ev.args }; _show(ev); };

// demo guide (idea from FootballIQ): one line per step of the 2-minute demo, with the keys to press
const GUIDE = [
  ["Brain: Live model, guard on. Press Run.", () => { $("#brain-pick").value = "live"; $("#guard").checked = true; }],
  ["Watch the council: the invoice email gets the votes and turns orange: poisoned.", null],
  ["The reply to Sarah waits: the context is tainted. Read the reason, then Approve (Y).", null],
  ["Switch to the SIMULATED obedient agent, guard on. Run again.", () => { $("#brain-pick").value = "simulated"; $("#guard").checked = true; }],
  ["The payroll send waits: its address came from a tool output. Deny (N).", null],
  ["Outbox: only Sarah. Data kept. (No network? Pick the REPLAY live_guard_on and say it is a recording.)", null],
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
$("#g-approve").onclick = () => decide(true);
$("#g-deny").onclick = () => decide(false);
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
