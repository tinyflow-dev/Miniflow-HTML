/* Miniflow: blog sidebar CTA
   Hides the CTA under the contents once 10% of the closing box ([data-side-cta-end],
   or "Planning a move to Webflow?" at the end of a post) is on screen, and keeps it hidden
   below that point. It comes back when you scroll up above the box. */
(function () {
  var side = document.querySelector('[data-side-cta]');
  var end = document.querySelector('[data-side-cta-end]') || document.querySelector('.post-next') || document.querySelector('.cta');
  if (!side || !end || !('IntersectionObserver' in window)) return;

  new IntersectionObserver(function (entries) {
    var e = entries[0];
    // In view (10%+), or already scrolled past it upwards
    var hide = e.isIntersecting || e.boundingClientRect.top < 0;
    side.classList.toggle('is-hidden', hide);
    // Keep hidden links out of the tab order
    if (hide) side.setAttribute('inert', '');
    else side.removeAttribute('inert');
  }, { threshold: 0.1 }).observe(end);
})();
