/* Miniflow: footer pixel edge
   The stepped edge on top of the footer builds itself as it scrolls into view:
   squares pop up from left to right in light greens, then settle into the dark
   footer colour. It follows the scroll position, so scrolling back up takes it
   apart again. Without JavaScript, or with reduced motion, the finished edge
   shows as a plain background image (.foot__edge in the CSS). */
(function () {
  'use strict';

  var edge = document.querySelector('.foot__edge');
  if (!edge || !('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var CELL = 30;      // same square as the footer's grid lines
  var ROWS = 3;
  var POP = 0.25;     // part of the scroll distance one square needs to settle
  // Height of each column in squares, repeated from the middle (same as the CSS image)
  var STEPS = [0, 1, 2, 1, 0, 0, 1, 3, 2, 1, 0, 1, 0, 0, 2, 3, 1, 0, 1, 2, 1, 0, 0, 1, 0, 2, 1, 0];
  var DARK = [1, 39, 13];
  var TINTS = [[111, 183, 135], [198, 246, 214], [236, 254, 168], [88, 176, 117]];

  var foot = edge.parentNode;
  var canvas = document.createElement('canvas');
  var ctx = canvas.getContext('2d');
  if (!ctx) return;
  edge.appendChild(canvas);
  edge.classList.add('is-live');

  var width = 0;
  var cells = [];
  var shown = -1;     // progress on screen; glides towards the scroll position
  var last = 0;
  var frame = 0;
  var near = false;

  // Steady pseudo-random number (0 to 1) for a square, so the edge always builds the same way
  function noise(a, b) {
    var n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
    return n - Math.floor(n);
  }

  function clamp(n) { return n < 0 ? 0 : n > 1 ? 1 : n; }

  function build() {
    width = edge.clientWidth;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = CELL * ROWS * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    cells = [];
    var origin = width / 2 + CELL / 2 - STEPS.length / 2 * CELL; // lines up with the grid below
    var first = Math.floor(-origin / CELL);
    var end = Math.ceil((width - origin) / CELL);
    for (var c = first; c < end; c++) {
      var steps = STEPS[((c % STEPS.length) + STEPS.length) % STEPS.length];
      for (var r = 0; r < ROWS; r++) {
        var keep = r < steps;
        // Loose squares light up around the columns and fade out again
        if (!keep && noise(c, r + 9) > 0.4) continue;
        cells.push({
          x: origin + c * CELL,
          y: (ROWS - 1 - r) * CELL,
          keep: keep,
          start: 0.45 * clamp((c - first) / (end - first)) + 0.12 * r + 0.06 * noise(c, r),
          tint: TINTS[Math.floor(noise(r + 3, c) * TINTS.length)]
        });
      }
    }
  }

  function draw(p) {
    ctx.clearRect(0, 0, width, CELL * ROWS);
    cells.forEach(function (s) {
      var t = clamp((p - s.start) / POP);
      if (t <= 0 || (!s.keep && t >= 1)) return;
      var grow = 1 - Math.pow(1 - clamp(t / 0.6), 3);
      var mix = s.keep ? clamp((t - 0.35) / 0.65) : 0;
      ctx.globalAlpha = s.keep ? 1 : Math.sin(Math.PI * t) * 0.7;
      ctx.fillStyle = 'rgb(' + s.tint.map(function (v, i) {
        return Math.round(v + (DARK[i] - v) * mix);
      }).join(',') + ')';
      var size = CELL * grow;
      var bleed = s.keep && t >= 1 ? 0.5 : 0; // hides hairline gaps between settled squares
      ctx.fillRect(s.x + (CELL - size) / 2, s.y + (CELL - size) / 2, size + bleed, size + bleed);
    });
    ctx.globalAlpha = 1;
  }

  // 0 when the edge enters at the bottom of the window, 1 once it's well in view
  function target() {
    var view = window.innerHeight;
    var range = Math.min(view * 0.6, foot.offsetHeight * 0.8);
    return clamp((view - edge.getBoundingClientRect().top - CELL) / range);
  }

  function tick(now) {
    frame = 0;
    var goal = target();
    var dt = last ? Math.min(now - last, 50) : 16;
    last = now;
    shown = shown < 0 ? goal : shown + (goal - shown) * (1 - Math.exp(-dt / 90));
    if (Math.abs(goal - shown) < 0.001) shown = goal;
    draw(shown);
    if (shown !== goal) frame = requestAnimationFrame(tick);
    else last = 0;
  }

  function request() {
    if (near && !frame) frame = requestAnimationFrame(tick);
  }

  build();
  new IntersectionObserver(function (entries) {
    near = entries[entries.length - 1].isIntersecting;
    request();
  }, { rootMargin: '200px 0px' }).observe(edge);
  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', function () {
    if (edge.clientWidth !== width) { build(); if (shown >= 0) draw(shown); }
    request();
  });
})();
