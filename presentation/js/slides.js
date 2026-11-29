/* One build function per slide: window.BUILDS[slideId] = (slideEl, DECK, helpers) => paused GSAP timeline.
   Add a label "s1", "s2", ... after each build step; the engine plays to the next label on every click. */
window.BUILDS = window.BUILDS || {};
