/* Miniflow: scroll-aware navbar
   Toggles .nav-cta-hidden on <html>; css/home.css does the animation.
   - Top of page (hero "Contact us" button on screen): links on the right.
   - Once that button has scrolled fully out of view: the right links roll
     out, a copy of them rolls in at the centre, and "Contact us" rolls in.
   - Back to the top state while the contact mail card is at least 60% visible.
   Nothing is removed: the real links and the button stay in the tab order and
   the accessibility tree, and CSS shows whichever one has keyboard focus. */
(function () {
  var root = document.documentElement;
  var cta = document.querySelector('.nav__cta');
  var heroBtn = document.querySelector('.hero__actions .btn');
  var mailCard = document.querySelector('.mail-card');

  if (!cta || !heroBtn || !('IntersectionObserver' in window)) {
    root.classList.remove('nav-cta-hidden');
    return;
  }

  var nav = document.querySelector('.nav');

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
