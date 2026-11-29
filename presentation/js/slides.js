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
      const at = { user_request: [210, 70], decision_response_strategy: [720, 70], state_inspector_call: [1180, 70], memory_update_session: [1180, 250], assistant_summary: [720, 250] };
      const nodes = g.nodes.filter((n) => keep.includes(n.data.label)).map((n) => ({ id: n.data.id, label: n.data.label, x: at[n.data.label][0], y: at[n.data.label][1], fs: 20 }));
      const ids = new Set(nodes.map((n) => n.id));
      const edges = g.edges.filter((e) => ids.has(e.data.source) && ids.has(e.data.target)).map((e) => ({ from: e.data.source, to: e.data.target, label: e.data.relation, dy: -12 }));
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
})();
