/* Miniflow: project stairs in the homepage hero
   Starts 4 seconds after the page has loaded. Every few seconds all four cards change places at once: the front card goes
   to the back and the others each move one step forward. css/home.css does the
   movement; this only changes data-step.
   - Drag or swipe sideways to send the front card to the back yourself.
     A plain click or tap still opens the project.
   - Tab goes to the front card first; each Tab after that brings the next
     project to the front and focuses it. After the fourth, Tab moves on to
     the rest of the page. Shift+Tab does the same in reverse.
   - Stops while the mouse is over a card or a card has keyboard focus.
   - Also stops while off screen or in a background tab.
   - Doesn't run for visitors who prefer reduced motion. */
(function () {
  var list = document.querySelector('.stairs');
  if (!list) return;

  var DELAY = 4000;       // ms after the page has loaded before the first move
  var WAIT = 2800;        // ms between moves
  var items = [].slice.call(list.querySelectorAll('.stairs__item'));
  var motion = matchMedia('(prefers-reduced-motion: reduce)');
  var loaded = false, hovered = false, focused = false, visible = true, dragging = false;
  var touched = false;    // visitor has already used the stairs
  var timer = 0;
  var settle = 0;

  function front() { return list.querySelector('.stairs__item[data-step="0"]'); }

  // Only the front card is a Tab stop; the Tab handler below brings the others
  function setTabStop() {
    items.forEach(function (item) {
      item.querySelector('.stairs__card').tabIndex = item.getAttribute('data-step') === '0' ? 0 : -1;
    });
  }
  setTabStop();

  // Moves use a shorter transition after a drag or a key press
  function quick() {
    touched = true;
    clearTimeout(settle);
    list.classList.add('is-settling');
    settle = setTimeout(function () { list.classList.remove('is-settling'); }, 450);
  }

  // The reverse of move(): the back card returns to the front
  function moveBack() {
    var last = items.length - 1;
    items.forEach(function (item) {
      var step = +item.getAttribute('data-step');
      item.classList.remove('is-leaving', 'is-swiped');
      item.classList.toggle('is-returning', step === last && !motion.matches);
      item.setAttribute('data-step', step === last ? 0 : step + 1);
    });
    setTabStop();
  }

  function move(swiped) {
    items.forEach(function (item) {
      var step = +item.getAttribute('data-step');
      // reduced motion: cards change places with no animation
      item.classList.remove('is-returning');
      item.classList.toggle('is-leaving', step === 0 && !motion.matches);
      item.classList.toggle('is-swiped', step === 0 && swiped === true && !motion.matches);
      item.setAttribute('data-step', step === 0 ? items.length - 1 : step - 1);
    });
    setTabStop();
  }

  function update() {
    var run = loaded && visible && !hovered && !focused && !dragging && !document.hidden && !motion.matches;
    if (run && !timer) timer = setInterval(function () { move(); }, WAIT);
    else if (!run && timer) { clearInterval(timer); timer = 0; }
  }

  list.addEventListener('animationend', function (e) {
    e.target.classList.remove('is-leaving', 'is-swiped', 'is-returning');
    e.target.style.removeProperty('--_dx');
  });

  // Drag -------------------------------------------------------------------
  var START = 6;          // px before a press counts as a drag
  var SWIPE = 70;         // px that sends the card to the back...
  var FLICK = 0.4;        // ...or a quicker, shorter flick (px per ms)
  var press = null;       // { id, x, y, card, dx, lastX, lastT, speed }
  var blockClick = false;

  list.addEventListener('dragstart', function (e) { e.preventDefault(); });

  list.addEventListener('pointerdown', function (e) {
    if (!e.isPrimary || e.button !== 0) return;
    blockClick = false;
    press = { id: e.pointerId, x: e.clientX, y: e.clientY, card: null, dx: 0, lastX: e.clientX, lastT: e.timeStamp, speed: 0 };
  });

  window.addEventListener('pointermove', function (e) {
    if (!press || e.pointerId !== press.id) return;
    if (!press.card) {
      var mx = Math.abs(e.clientX - press.x), my = Math.abs(e.clientY - press.y);
      if (mx < START || mx < my) return;
      blockClick = true;
      if (list.querySelector('.is-leaving, .is-returning')) { press.x = e.clientX; return; } // let the last move finish
      press.x = e.clientX;
      press.card = front();
      dragging = true;
      clearTimeout(settle);
      list.classList.remove('is-settling');
      list.classList.add('is-dragging');
      try { list.setPointerCapture(press.id); } catch (err) {}
      update();
    }
    var dt = e.timeStamp - press.lastT;
    if (dt > 0) press.speed = (e.clientX - press.lastX) / dt;
    press.lastX = e.clientX;
    press.lastT = e.timeStamp;
    press.dx = e.clientX - press.x;
    press.card.style.setProperty('--_dx', press.dx + 'px');
    list.style.setProperty('--_p', Math.min(Math.abs(press.dx) / 240, 0.5).toFixed(3));
  });

  function release(e) {
    if (!press || e.pointerId !== press.id) return;
    var p = press;
    press = null;
    if (!p.card) return;
    var held = e.timeStamp - p.lastT > 100; // stopped before letting go: not a flick
    var flick = !held && Math.abs(p.dx) > 20 && Math.abs(p.speed) > FLICK && p.speed * p.dx > 0;
    var next = e.type === 'pointerup' && (Math.abs(p.dx) > SWIPE || flick);

    list.classList.remove('is-dragging');
    quick();
    list.style.removeProperty('--_p');
    if (next) move(true);
    if (!next || motion.matches) p.card.style.removeProperty('--_dx');
    dragging = false;
    update();
  }
  window.addEventListener('pointerup', release);
  window.addEventListener('pointercancel', release);

  // The click that ends a drag must not open the project
  list.addEventListener('click', function (e) {
    if (blockClick && e.detail) e.preventDefault();
    blockClick = false;
  }, true);

  list.addEventListener('pointerenter', function (e) {
    if (e.pointerType === 'mouse') { hovered = touched = true; update(); }
  });
  list.addEventListener('pointerleave', function () { hovered = false; update(); });

  // Keyboard ---------------------------------------------------------------
  var tabDir = 0;         // 1: last key was Tab, -1: Shift+Tab, 0: something else
  var place = 0;          // which of the four projects this pass is on

  document.addEventListener('keydown', function (e) {
    tabDir = e.key === 'Tab' ? (e.shiftKey ? -1 : 1) : 0;
  }, true);

  list.addEventListener('focusin', function (e) {
    if (list.contains(e.relatedTarget)) return;
    if (tabDir) place = tabDir > 0 ? 0 : items.length - 1; // came in from above or below
  });

  list.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab' || e.altKey || e.ctrlKey || e.metaKey) return;
    var next = place + (e.shiftKey ? -1 : 1);
    if (next < 0 || next >= items.length) return;          // done: let Tab leave the stairs
    e.preventDefault();
    place = next;
    quick();
    if (e.shiftKey) moveBack(); else move();
    front().querySelector('.stairs__card').focus({ preventScroll: true });
  });

  list.addEventListener('pointerdown', function () { place = 0; tabDir = 0; });

  // Keyboard focus only: a mouse click shouldn't leave the loop stopped
  list.addEventListener('focusin', function (e) {
    focused = e.target.matches(':focus-visible');
    update();
  });
  list.addEventListener('focusout', function () { focused = false; update(); });

  document.addEventListener('visibilitychange', update);
  if (motion.addEventListener) motion.addEventListener('change', update);

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[entries.length - 1].isIntersecting;
      update();
    }).observe(list);
  }

  // Autoplay: the first move comes DELAY after loading, unless the visitor got
  // there first; then the loop waits its normal time before moving.
  function ready() {
    setTimeout(function () {
      loaded = true;
      update();
      if (timer && !touched) move();
    }, DELAY);
  }
  if (document.readyState === 'complete') ready();
  else window.addEventListener('load', ready, { once: true });
})();
