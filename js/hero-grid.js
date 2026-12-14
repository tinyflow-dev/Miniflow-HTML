/* Miniflow: interactive hero grid (home-new)
   - Hover (mouse and trackpad): squares of the hero's 30px background grid
     light up in brand colours as the pointer passes, hold, then fade out.
   - Click or tap: a ripple of squares spreads out from the spot.
   Skipped entirely for visitors who prefer reduced motion. */
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var canHover = matchMedia('(hover: hover) and (pointer: fine)').matches;

  var CELL = 30;          // must match the grid in .hero::before
  var HOLD = 1000;        // ms at full colour
  var FADE = 1500;        // ms to fade out
  var RIPPLE = 5;         // ripple radius, in squares
  var STEP = 70;          // ms between ripple rings
  var COLORS = [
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

  var dpr = 1, w = 0, h = 0;
  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = hero.offsetWidth; h = hero.offsetHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  size();
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(hero);
  else window.addEventListener('resize', size);

  var cells = {};          // "col,row" -> { col, row, t, c }
  var lastKey = '';
  var running = false;

  function set(col, row, start) {
    if (col < 0 || row < 0 || col * CELL > w || row * CELL > h) return;
    cells[col + ',' + row] = { col: col, row: row, t: start, c: COLORS[(Math.random() * COLORS.length) | 0] };
  }

  function start() {
    if (!running) { running = true; requestAnimationFrame(draw); }
  }

  function cellAt(e) {
    var r = hero.getBoundingClientRect();
    var x = e.clientX - r.left, y = e.clientY - r.top;
    if (x < 0 || y < 0 || x > w || y > h) return null;
    return [Math.floor(x / CELL), Math.floor(y / CELL)];
  }

  // Hover trail
  if (canHover) {
    hero.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
      var c = cellAt(e);
      if (!c) return;
      var key = c[0] + ',' + c[1];
      if (key === lastKey) return;
      lastKey = key;
      set(c[0], c[1], performance.now());
      start();
    });
    hero.addEventListener('pointerleave', function () { lastKey = ''; });
  }

  // Click or tap ripple: rings of squares light up outward from the spot.
  // Clicks on links, buttons and text selection are left alone.
  hero.addEventListener('click', function (e) {
    if (e.target.closest('a, button, input, label')) return;
    if (String(window.getSelection && window.getSelection()).length) return;
    var c = cellAt(e);
    if (!c) return;
    var now = performance.now();
    for (var dy = -RIPPLE; dy <= RIPPLE; dy++) {
      for (var dx = -RIPPLE; dx <= RIPPLE; dx++) {
        var d = Math.round(Math.sqrt(dx * dx + dy * dy));
        if (d > RIPPLE) continue;
        // outer rings are sparser, so the ripple feels organic
        if (d > 1 && Math.random() < d / (RIPPLE + 2)) continue;
        set(c[0] + dx, c[1] + dy, now + d * STEP);
      }
    }
    start();
  });

  function draw(now) {
    ctx.clearRect(0, 0, w, h);
    var alive = false;
    for (var k in cells) {
      var s = cells[k], age = now - s.t;
      if (age < 0) { alive = true; continue; } // ripple ring not reached yet
      var a = age < HOLD ? 1 : 1 - (age - HOLD) / FADE;
      if (a <= 0) { delete cells[k]; continue; }
      alive = true;
      a = a * a * (3 - 2 * a); // smooth ease-out
      ctx.fillStyle = 'rgba(' + s.c[0] + ',' + s.c[1] + ',' + s.c[2] + ',' + (s.c[3] * a).toFixed(3) + ')';
      ctx.fillRect(s.col * CELL + 1, s.row * CELL + 1, CELL - 1, CELL - 1);
    }
    if (alive) requestAnimationFrame(draw);
    else running = false;
  }
})();
