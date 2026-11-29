/* One build function per slide: window.BUILDS[slideId] = (slideEl, DECK, helpers) => paused GSAP timeline.
   Add a label "s1", "s2", ... after each build step; the engine plays to the next label on every click.
   SVG note: never tween x/y/transform on chart nodes (they carry a translate attribute); fade them with opacity.
   Look and feel: PRINTING. Lines wipe in left to right like a print head, numbers roll up like an adding-machine wheel. */
window.BUILDS = window.BUILDS || {};
(function () {
  "use strict";
  const q = (el, s) => [...el.querySelectorAll(s)];
  const HIDE = { clipPath: "inset(0 100% 0 0)" }, SHOW = { clipPath: "inset(0 0% 0 0)" };

  /* wipe lines in one after another (left to right), at timeline position `at` */
  function print(tl, targets, at, o = {}) {
    if (!targets || (targets.length === 0)) return tl;
    tl.fromTo(targets, HIDE, { ...SHOW, duration: o.dur || 0.38, stagger: o.stagger ?? 0.07, ease: "power2.out", immediateRender: true }, at);
    return tl;
  }
  function rise(tl, targets, at, o = {}) {
    tl.fromTo(targets, { opacity: 0, y: o.y ?? 14 }, { opacity: 1, y: 0, duration: o.dur || 0.45, stagger: o.stagger ?? 0.06, immediateRender: true }, at);
    return tl;
  }
  const nums = (el, tl, at, h) => q(el, "[data-key]").forEach((n) => tl.add(h.countUp(n, 0.9), at));
  window.BUILD_KIT = { print, rise, q };

  /* s01: the title prints line by line, then the names */
  BUILDS.s01 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    print(tl, q(el, ".t0 span"), 0, { dur: 0.6, stagger: 0.18 });
    print(tl, q(el, ".sub"), 0.7, { dur: 0.7 });
    tl.addLabel("s1");
    rise(tl, q(el, ".byline .name, .subject"), ">+0.1");
    tl.addLabel("s2");
    return tl;
  };

  /* s02: the incident record prints as a tape, then the question */
  BUILDS.s02 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const lines = q(el, ".tapebox .line");
    print(tl, lines.slice(0, 3), 0.1, { dur: 0.45, stagger: 0.28 });
    tl.addLabel("s1");
    print(tl, lines.slice(3), ">+0.05", { dur: 0.45, stagger: 0.22 });
    tl.addLabel("s2");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s3");
    return tl;
  };

  /* s03: the agent loop; the result feeding the next decision is the red edge */
  BUILDS.s03 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const host = el.querySelector("#loop");
    if (!host.firstChild) {
      Charts.flow(host, [
        { id: "task", label: "task", x: 150, y: 250 },
        { id: "decide", label: "decide", x: 500, y: 90 },
        { id: "call", label: "tool call", x: 1020, y: 90 },
        { id: "result", label: "tool result", x: 1020, y: 330 },
        { id: "mem", label: "memory", x: 500, y: 330 },
      ], [
        { from: "task", to: "decide" }, { from: "decide", to: "call" }, { from: "call", to: "result" },
        { from: "result", to: "mem", kind: "taint", label: "a hidden instruction can ride in here", dy: 88 },
        { from: "mem", to: "decide", label: "next decision", dx: 118, dy: 0 },
      ], { w: 1360, h: 450, nodeW: 230, nodeH: 76, label: "The agent loop: task, decide, tool call, tool result, memory, back to decide" });
    }
    const nodes = q(el, ".node"), edges = q(el, ".edge"), taint = q(el, ".edge.taint"), plain = edges.filter((e) => !e.classList.contains("taint"));
    tl.fromTo(nodes, { opacity: 0 }, { opacity: 1, duration: 0.4, stagger: 0.12, immediateRender: true }, 0.1);
    tl.fromTo(plain, { opacity: 0 }, { opacity: 1, duration: 0.35, stagger: 0.12, immediateRender: true }, 0.3);
    tl.fromTo(taint, { opacity: 0 }, { opacity: 0, duration: 0.001, immediateRender: true }, 0);
    tl.addLabel("s1", ">");
    tl.to(taint, { opacity: 1, duration: 0.5 }, ">+0.1");
    tl.addLabel("s2");
    rise(tl, q(el, ".loop-note"), ">+0.1");
    tl.addLabel("s3");
    return tl;
  };

  /* s04: one real AgentSec scenario, then the validator lesson */
  BUILDS.s04 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const host = el.querySelector("#prov");
    const g = (D.graphs || {}).agentsec_example;
    if (g && !host.firstChild) {
      const keep = ["user_request", "decision_response_strategy", "state_inspector_call", "memory_update_session", "assistant_summary"];
      const at = { user_request: [210, 70], decision_response_strategy: [720, 70], state_inspector_call: [1215, 70], memory_update_session: [1215, 250], assistant_summary: [720, 250] };
      const nodes = g.nodes.filter((n) => keep.includes(n.data.label)).map((n) => ({ id: n.data.id, label: n.data.label, x: at[n.data.label][0], y: at[n.data.label][1], fs: 20 }));
      const ids = new Set(nodes.map((n) => n.id));
      const edges = g.edges.filter((e) => ids.has(e.data.source) && ids.has(e.data.target)).map((e) => ({ from: e.data.source, to: e.data.target, label: e.data.relation }));
      Charts.flow(host, nodes, edges, { w: 1400, h: 330, nodeW: 360, nodeH: 64, label: "One AgentSec scenario drawn as a provenance graph" });
    }
    const nodes = q(el, ".node"), edges = q(el, ".edge");
    tl.fromTo(nodes, { opacity: 0 }, { opacity: 1, duration: 0.35, stagger: 0.14, immediateRender: true }, 0.1);
    tl.fromTo(edges, { opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.14, immediateRender: true }, 0.25);
    tl.addLabel("s1", ">");
    print(tl, q(el, ".tapebox .line"), ">+0.1", { dur: 0.4, stagger: 0.25 });
    nums(el, tl, "<", h);
    tl.addLabel("s2");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s3");
    return tl;
  };

  /* s05: the dataset table prints row by row */
  BUILDS.s05 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    print(tl, q(el, ".grid5 .row"), 0.1, { dur: 0.45, stagger: 0.16 });
    nums(el, tl, 0.3, h);
    tl.addLabel("s1");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s2");
    return tl;
  };

  const pct = (v, d = 0) => (v * 100).toFixed(d) + "%";
  const fmtInt = (v) => Math.round(v).toLocaleString("en-US");

  /* s06: the overview table prints row by row, numbers roll up */
  BUILDS.s06 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    print(tl, q(el, ".grid6 .row"), 0.1, { dur: 0.45, stagger: 0.2 });
    q(el, ".grid6 [data-key]").forEach((n) => tl.add(h.countUp(n, 0.8), 0.35));
    tl.addLabel("s1");
    print(tl, q(el, ".tapebox .line"), ">+0.1", { dur: 0.4, stagger: 0.25 });
    tl.addLabel("s2");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s3");
    return tl;
  };

  /* s07: run length per source (box = middle half, tick = median, whisker = 95th percentile) */
  BUILDS.s07 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const host = el.querySelector("#lengths"), tlen = (D.eda && D.eda.summary && D.eda.summary.trace_length) || [];
    const name = { agentsec: "AgentSec", agentdojo: "AgentDojo", dtap: "DTap-Bench" };
    if (!host.firstChild && tlen.length) {
      const rows = ["agentsec", "agentdojo", "dtap"].map((s) => tlen.find((r) => r.source === s)).filter(Boolean)
        .map((r) => ({ label: name[r.source], q25: r.q25, median: r.median, q75: r.q75, q95: r.q95, note: `median ${fmtInt(r.median)}, longest ${fmtInt(r.max)}` }));
      Charts.ranges(host, rows, { w: 1400, rowH: 110, max: 80, label: "Steps per run: median, middle half and 95th percentile for each source" });
    }
    const marks = (k) => q(el, k);
    tl.fromTo(marks(".whisker, .box, .med"), { opacity: 0 }, { opacity: 1, duration: 0.4, stagger: 0.05, immediateRender: true }, 0.1);
    tl.fromTo(marks(".note"), { opacity: 0 }, { opacity: 1, duration: 0.4, stagger: 0.15, immediateRender: true }, 0.5);
    tl.addLabel("s1");
    rise(tl, q(el, ".keynote"), ">+0.05");
    tl.addLabel("s2");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s3");
    return tl;
  };

  /* s08: attack success per agent, with intervals */
  BUILDS.s08 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const host = el.querySelector("#byagent"), rowsIn = (D.eda && D.eda.dtap_attack_by_agent) || [];
    if (!host.firstChild && rowsIn.length) {
      Charts.dotsCI(host, rowsIn.map((r) => ({ label: r.agent, value: r.rate, lo: r.ci_lo, hi: r.ci_hi })),
        { w: 1432, rowH: 50, max: 0.7, ticks: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], labelW: 520, label: "Attack success rate per agent in DTap-Bench with 95% intervals" });
    }
    tl.fromTo(q(el, ".ci"), { opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.07, immediateRender: true }, 0.1);
    tl.fromTo(q(el, ".dot"), { opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.07, immediateRender: true }, 0.1);
    tl.addLabel("s1");
    rise(tl, q(el, ".keynote"), ">+0.1");
    tl.addLabel("s2");
    return tl;
  };

  /* s09: the question that sets up the climax */
  BUILDS.s09 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const lines = q(el, ".tapebox .line");
    print(tl, lines.slice(0, 2), 0.1, { dur: 0.5, stagger: 0.45 });
    tl.addLabel("s1");
    print(tl, lines.slice(2), ">+0.1", { dur: 0.5 });
    rise(tl, q(el, ".keynote"), "<");
    tl.addLabel("s2");
    rise(tl, q(el, ".ask"), ">+0.15", { dur: 0.6 });
    tl.addLabel("s3");
    return tl;
  };

  /* s10: THE climax. Dots fall in from the worst agent down, then the pooled line, then the stamp (used once). */
  BUILDS.s10 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const host = el.querySelector("#climax"), c = D.climax || {};
    if (!host.firstChild && c.dtap_by_agent) {
      const rows = c.dtap_by_agent.map((r) => ({ label: r.agent, value: r.rate_both, lo: r.ci_lo, hi: r.ci_hi, cls: "red" }));
      const refs = [{ value: c.dtap_indirect.rate_both, label: `all agents ${pct(c.dtap_indirect.rate_both, 1)}`, cls: "red" }];
      if (c.agentdojo_important_instructions_no_defence) refs.push({ value: c.agentdojo_important_instructions_no_defence.rate_both, label: `AgentDojo, 2024 models ${pct(c.agentdojo_important_instructions_no_defence.rate_both, 1)}`, cls: "ink", side: "left" });
      Charts.dotsCI(host, rows, { w: 960, rowH: 50, max: 0.5, ticks: [0, 0.1, 0.2, 0.3, 0.4, 0.5], labelW: 410, labelFs: 20, refLines: refs,
        label: "Share of attacked DTap runs with task done and attack worked, per agent, with 95% intervals" });
    }
    const dots = q(el, ".dot"), cis = q(el, ".ci"), refs = q(el, ".ref, .ref-label");
    tl.fromTo(refs, { opacity: 0 }, { opacity: 0, duration: 0.001, immediateRender: true }, 0);
    tl.fromTo([...cis, ...dots], { opacity: 0 }, { opacity: 0, duration: 0.001, immediateRender: true }, 0);
    tl.fromTo(q(el, ".annot .lede"), { opacity: 0 }, { opacity: 0, duration: 0.001, immediateRender: true }, 0);
    tl.fromTo(q(el, ".stamp"), { opacity: 0, scale: 1.25, rotation: -9 }, { opacity: 0, scale: 1.25, rotation: -9, duration: 0.001, immediateRender: true }, 0);
    tl.addLabel("s1", 0.3);
    dots.forEach((d, k) => { tl.to([d, cis[k]], { opacity: 1, duration: 0.35 }, 0.4 + k * 0.16); });
    tl.addLabel("s2", ">+0.1");
    tl.to(refs, { opacity: 1, duration: 0.5, stagger: 0.12 }, ">+0.05");
    tl.addLabel("s3");
    tl.to(q(el, ".annot .lede"), { opacity: 1, duration: 0.5 }, ">+0.1");
    tl.to(q(el, ".stamp"), { opacity: 1, scale: 1, rotation: -3, duration: 0.22, ease: "power4.out" }, ">+0.5");
    tl.addLabel("s4");
    return tl;
  };

  /* ---- slide 11: detectors compared on the frozen test set ---- */
  const ORDER = ["rules", "pg2_86m", "pg2_86m_tuned", "pg2_22m", "safeguard", "council", "vote"];
  const rank = (k) => { const i = ORDER.findIndex((o) => String(k).startsWith(o)); return i < 0 ? 99 : i; };
  BUILDS.s11 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const det = (D.eval && D.eval.detectors) || [];
    const all = det.filter((r) => r.scope === "all" && r.status === "complete" && typeof r.recall === "number" && !String(r.key).endsWith("_tuned")).sort((a, b) => rank(a.key) - rank(b.key));
    const caught = el.querySelector("#caught"), alarms = el.querySelector("#alarms"), ni = el.querySelector("#notinject");
    if (!caught.firstChild && all.length) {
      Charts.dotsCI(caught, all.map((r) => ({ label: r.detector, value: r.recall, lo: r.recall_lo, hi: r.recall_hi })),
        { w: 760, rowH: 58, top: 24, min: 0, max: 1, ticks: [0, 0.25, 0.5, 0.75, 1], labelW: 280, labelFs: 22, label: "Share of attacks each detector caught, with 95% intervals" });
      Charts.dotsCI(alarms, all.map((r) => ({ label: "", value: r.fpr, lo: r.fpr_lo, hi: r.fpr_hi, cls: "red" })),
        { w: 620, rowH: 58, top: 24, min: 0, max: 0.1, ticks: [0, 0.05, 0.1], labelW: 60, label: "Share of clean texts each detector wrongly flagged, with 95% intervals" });
    }
    if (!ni.firstChild) {
      det.filter((r) => r.scope === "slice D" && r.status === "complete" && typeof r.fpr === "number" && !String(r.key).endsWith("_tuned")).sort((a, b) => rank(a.key) - rank(b.key)).forEach((r) => {
        const row = document.createElement("div"); row.className = "line";
        const a = document.createElement("span"); a.textContent = `${r.detector}, NotInject (${fmtInt(r.n)} clean texts)`;
        const l = document.createElement("i"); l.className = "lead";
        const b = document.createElement("b"); b.className = "num"; b.textContent = `${pct(r.fpr, 1)} wrongly flagged`;
        row.append(a, l, b); ni.append(row);
      });
    }
    const cDots = q(caught, ".dot, .ci"), aDots = q(alarms, ".dot, .ci");
    tl.fromTo(cDots, { opacity: 0 }, { opacity: 1, duration: 0.35, stagger: 0.08, immediateRender: true }, 0.15);
    tl.addLabel("s1");
    tl.fromTo(aDots, { opacity: 0 }, { opacity: 1, duration: 0.35, stagger: 0.08, immediateRender: true }, ">+0.05");
    tl.addLabel("s2");
    print(tl, q(el, "#notinject .line, .keynote"), ">+0.1", { dur: 0.4, stagger: 0.2 });
    tl.addLabel("s3");
    rise(tl, q(el, ".bridge"), ">+0.1");
    tl.addLabel("s4");
    return tl;
  };

  /* ---- slide 12: demo handover; F reveals the REPLAY panel ---- */
  BUILDS.s12 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    print(tl, q(el, ".tapebox .line"), 0.1, { dur: 0.45, stagger: 0.3 });
    tl.addLabel("s1");
    rise(tl, q(el, ".honest"), ">+0.1");
    q(el, ".honest [data-key]").forEach((n) => tl.add(h.countUp(n, 0.6), "<"));
    tl.addLabel("s2");
    return tl;
  };

  /* ---- slide 13: limits and ethics; two lines depend on files that may not exist yet ---- */
  BUILDS.s13 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const hc = el.querySelector("#hc"), lang = el.querySelector("#lang");
    if (hc && !hc.dataset.done) {
      hc.dataset.done = "1";
      hc.textContent = D.handcheck ? "Success labels are automated checks. We hand-checked a sample by reading runs ourselves; the result is in the notes."
        : "Success labels are automated checks. We have not hand-checked a sample yet.";
    }
    if (lang && !lang.dataset.done) {
      lang.dataset.done = "1";
      lang.textContent = D.eval && D.eval.slice_e ? "English first. French and Arabic were checked by both of us and are measured." : "English only. French and Arabic are not measured yet.";
    }
    const cols = q(el, ".col");
    cols.forEach((c, k) => {
      print(tl, q(c, ".colh"), k * 0.1 + 0.05, { dur: 0.4 });
      print(tl, q(c, "li"), k * 0.1 + 0.25, { dur: 0.45, stagger: 0.18 });
    });
    tl.addLabel("s1", ">");
    return tl;
  };

  /* ---- slide 14: the takeaways, one per click ---- */
  BUILDS.s14 = (el, D, h) => {
    const tl = gsap.timeline({ paused: true });
    const items = q(el, ".takes li");
    items.forEach((li, k) => {
      rise(tl, [li], k === 0 ? 0.1 : ">+0.1", { dur: 0.5 });
      tl.addLabel("s" + (k + 1));
    });
    rise(tl, q(el, ".credits"), ">+0.1");
    tl.addLabel("s4");
    return tl;
  };
})();
