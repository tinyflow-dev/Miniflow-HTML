/* Miniflow: vertical project slider in homepage header option B
   The middle card is the active project. The cards above and below it are
   smaller and faded (css/home.css). Every few seconds the list moves up one
   card and loops, so one project is active at a time.
   - Up and down buttons, or a click on the card above or below, move it.
   - Only the active card opens its project and takes keyboard focus.
   - Stops while the mouse is over it, it has keyboard focus, it is off
     screen or the tab is in the background.
   - No autoplay for visitors who prefer reduced motion. */
(function () {
  var root = document.querySelector('.vslide');
  if (!root) return;

  var WAIT = 3000;        // ms between moves
  var SPEED = 800;        // ms a move takes, keep in step with css/home.css
  var items = [].slice.call(root.querySelectorAll('.vslide__item'));
  var count = root.querySelector('[data-count]');
  var live = root.querySelector('.vslide__count');
  var n = items.length;
  var active = 0;
  var motion = matchMedia('(prefers-reduced-motion: reduce)');
  var hovered = false, focused = false, visible = true, timer = 0;
  var pending = [];       // per card: timer that finishes a wrap-around

  // Offset from the active card: 0 is active, -1 above, 1 below, more is hidden
  function offset(i) {
    var o = ((i - active) % n + n) % n;
    return o > n / 2 ? o - n : o;
  }

  function place(item, o) {
    item.style.setProperty('--_o', o);
    item.setAttribute('data-state', o === 0 ? 'active' : Math.abs(o) === 1 ? 'near' : 'far');
  }

  // Moves a card with no transition, for the jump from one end to the other
  function snap(item, o) {
    item.classList.add('is-snap');
    place(item, o);
    void item.offsetWidth;
    item.classList.remove('is-snap');
  }

  function render(dir) {
    items.forEach(function (item, i) {
      if (pending[i]) { clearTimeout(pending[i]); pending[i] = 0; snap(item, +item.getAttribute('data-to')); }
      var from = +item.style.getPropertyValue('--_o');
      var to = offset(i);
      item.setAttribute('data-to', to);
      if (!dir || to === from - dir) place(item, to);
      else if (Math.abs(from) <= 1) {
        // leaving: slide out past the edge, then wait hidden at the other end
        place(item, from - dir);
        pending[i] = setTimeout(function () { pending[i] = 0; snap(item, to); }, SPEED);
      } else {
        // entering: start hidden just past the edge it comes in from
        snap(item, to + dir);
        place(item, to);
      }
      var card = item.querySelector('.vslide__card');
      card.tabIndex = to === 0 ? 0 : -1;
      if (to === 0) item.removeAttribute('aria-hidden'); else item.setAttribute('aria-hidden', 'true');
    });
    count.textContent = active + 1;
  }

  function go(dir) {
    active = (active + dir + n) % n;
    render(dir);
  }

  function update() {
    var run = visible && !hovered && !focused && !document.hidden && !motion.matches;
    if (run && !timer) timer = setInterval(function () { go(1); }, WAIT);
    else if (!run && timer) { clearInterval(timer); timer = 0; }
  }

  function restart() { if (timer) { clearInterval(timer); timer = 0; } update(); }

  root.addEventListener('click', function (e) {
    var btn = e.target.closest('.vslide__btn');
    if (btn) {
      live.setAttribute('aria-live', 'polite');
      go(+btn.getAttribute('data-dir'));
      restart();
      return;
    }
    // A click on the card above or below makes it active instead of opening it
    var item = e.target.closest('.vslide__item');
    if (item && item.getAttribute('data-state') !== 'active') {
      e.preventDefault();
      go(offset(items.indexOf(item)) < 0 ? -1 : 1);
      restart();
    }
  });

  root.addEventListener('pointerenter', function (e) {
    if (e.pointerType === 'mouse') { hovered = true; update(); }
  });
  root.addEventListener('pointerleave', function () { hovered = false; update(); });
  root.addEventListener('focusin', function (e) { focused = e.target.matches(':focus-visible'); update(); });
  root.addEventListener('focusout', function () { focused = false; update(); });
  document.addEventListener('visibilitychange', update);
  if (motion.addEventListener) motion.addEventListener('change', update);

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[entries.length - 1].isIntersecting;
      update();
    }).observe(root);
  }

  items.forEach(function (item, i) { snap(item, offset(i)); });
  render(0);
  update();
})();
