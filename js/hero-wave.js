/* Miniflow: continuous wave on the homepage hero grid
   Squares of the hero's 30px background grid light up in brand colours as
   curved bands roll across from left to right. It runs by itself and ignores
   the pointer: no hover or click effects.
   - Loaded by index.html after the page has finished loading, then fades in.
   - Skips squares hidden by the fade-out mask in css/home.css.
   - Pauses while the hero is scrolled out of view.
   - Visitors who prefer reduced motion get a still wave. */
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;

  var CELL = 30;          // must match the grid in .hero::before
  var LENGTH = 22;        // squares from one wave crest to the next
  var PERIOD = 7000;      // ms for a crest to travel one LENGTH
  var BEND = 2.6;         // how far the bands curve, in squares
  var FRAME = 1000 / 20;  // 20fps is plenty for soft fades
  var COLORS = [          // front of the wave to its tail
    [236, 254, 168, 0.95], // lime
    [198, 246, 214, 0.9],  // mint
    [195, 214, 122, 0.55], // lime dark
    [61, 137, 86, 0.22]    // primary green, kept light
  ];

  var canvas = document.createElement('canvas');
  canvas.className = 'hero__grid-fx';
  canvas.setAttribute('aria-hidden', 'true');
  hero.insertBefore(canvas, hero.firstChild);
  var ctx = canvas.getContext('2d');
  if (!ctx) return;

  var motion = matchMedia('(prefers-reduced-motion: reduce)');
  var w = 0, h = 0;
  var time = 0;           // ms of wave played so far
  var last = 0;           // timestamp of the last drawn frame
  var frame = 0;          // pending animation frame, 0 when stopped
  var visible = true;

  // Fixed pseudo-random value (0 to 1) per square, so edges look organic
  function noise(col, row) {
    var n = Math.sin(col * 127.1 + row * 311.7) * 43758.5453;
    return n - Math.floor(n);
  }

  function paint() {
    ctx.clearRect(0, 0, w, h);
    var t = time / PERIOD;
    for (var row = 0; row * CELL < h; row++) {
      var bend = Math.sin(row * 0.42 + t * 2.1) * BEND + row * 0.45;
      // half-width of the visible ellipse at this row (80% x 70%, from the top)
      var y = row * CELL / (h * 0.7);
      if (y >= 1) break;
      var half = w * 0.8 * Math.sqrt(1 - y * y);
      var end = Math.min(w, w / 2 + half);
      for (var col = Math.max(0, Math.floor((w / 2 - half) / CELL)); col * CELL < end; col++) {
        var n = noise(col, row);
        var p = (col + bend + (n - 0.5) * 2.4) / LENGTH - t;
        p -= Math.floor(p);                 // 0 to 1 within one wave
        var lit = Math.sin(p * Math.PI);    // 1 at the crest, 0 between waves
        lit = Math.max(0, (lit - 0.45) / 0.55);
        lit = lit * lit * (3 - 2 * lit) * (0.65 + 0.35 * n);
        if (lit < 0.01) continue;
        // the crest spans p 0.15 to 0.85; its front is the high end
        var i = Math.floor((0.85 - p) / 0.7 * COLORS.length);
        var c = COLORS[Math.max(0, Math.min(COLORS.length - 1, i))];
        ctx.fillStyle = 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (c[3] * lit).toFixed(3) + ')';
        ctx.fillRect(col * CELL + 1, row * CELL + 1, CELL - 1, CELL - 1);
      }
    }
  }

  function tick(now) {
    frame = requestAnimationFrame(tick);
    var gap = now - last;
    if (gap < FRAME - 2) return;
    last = now;
    time += Math.min(gap, 100);             // no jump after a pause
    paint();
  }

  function update() {
    var run = visible && !motion.matches;
    if (run && !frame) {
      last = performance.now();
      frame = requestAnimationFrame(tick);
    } else if (!run && frame) {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }

  function size() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = hero.offsetWidth; h = hero.offsetHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    paint();
  }

  size();
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(hero);
  else window.addEventListener('resize', size);

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[entries.length - 1].isIntersecting;
      update();
    }).observe(hero);
  }
  if (motion.addEventListener) motion.addEventListener('change', update);
  update();
})();
