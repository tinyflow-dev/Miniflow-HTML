/* Miniflow: navbar Contact button
   - Hidden while the hero "Contact us" button is on screen.
   - Slides in once that button has scrolled fully out of view.
   - Slides out again while the contact mail card is at least 60% visible.
   - It is only hidden visually: it stays in the tab order and the
     accessibility tree, and CSS shows it whenever it has keyboard focus. */
(function () {
  var root = document.documentElement;
  var cta = document.querySelector('.nav__link--cta');
  var heroBtn = document.querySelector('.hero__actions .btn');
  var mailCard = document.querySelector('.mail-card');

  if (!cta || !heroBtn || !('IntersectionObserver' in window)) {
    root.classList.remove('nav-cta-hidden');
    return;
  }

  var links = cta.closest('.nav__links');
  var item = cta.closest('li');
  var nav = document.querySelector('.nav');

  // How far the other links slide right to close the gap the hidden button leaves.
  function measure() {
    var gap = parseFloat(getComputedStyle(links).columnGap) || 0;
    links.style.setProperty('--cta-shift', (item.offsetWidth + gap) + 'px');
  }
  measure();
  if ('ResizeObserver' in window) new ResizeObserver(measure).observe(item);

  var heroOut = false;
  var mailIn = false;

  function update() {
    root.classList.toggle('nav-cta-hidden', !heroOut || mailIn);
  }

  // Hero button: "out" only once it has gone above the sticky navbar.
  var navH = nav ? nav.offsetHeight : 0;
  new IntersectionObserver(function (entries) {
    var e = entries[entries.length - 1];
    var top = e.rootBounds ? e.rootBounds.top : navH;
    heroOut = !e.isIntersecting && e.boundingClientRect.bottom <= top;
    update();
  }, { rootMargin: '-' + navH + 'px 0px 0px 0px', threshold: 0 }).observe(heroBtn);

  // Mail card: hide while at least 60% of it (or 60% of the screen) is visible.
  if (mailCard) {
    var steps = [];
    for (var i = 0; i <= 20; i++) steps.push(i / 20);
    new IntersectionObserver(function (entries) {
      var e = entries[entries.length - 1];
      var vh = e.rootBounds ? e.rootBounds.height : window.innerHeight;
      mailIn = e.intersectionRatio >= 0.6 || e.intersectionRect.height >= vh * 0.6;
      update();
    }, { threshold: steps }).observe(mailCard);
  }

  // Turn transitions on after the first state is applied, so nothing animates on load.
  requestAnimationFrame(function () {
    requestAnimationFrame(function () { root.classList.add('nav-cta-ready'); });
  });
})();
