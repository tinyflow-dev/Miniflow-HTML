/* Miniflow: load below-the-fold images after the page has loaded.
   Images marked <img src="placeholder.svg" data-defer-src="real.avif"> show a
   tiny placeholder first. The real image is swapped in once the page has
   finished loading and the browser is idle, or sooner if the visitor scrolls
   close to it. Without JavaScript, a <noscript> copy shows the real image. */
(function (w, d) {
  var imgs = [].slice.call(d.querySelectorAll('img[data-defer-src]'));
  if (!imgs.length) return;

  function show(img) {
    var src = img.getAttribute('data-defer-src');
    if (!src) return;
    img.removeAttribute('data-defer-src');
    var pre = new Image();
    pre.onload = function () {
      img.src = src;
      img.classList.add('is-loaded');
    };
    pre.src = src;
  }

  // Images in hidden blocks (e.g. a project hidden for now) are never fetched.
  function showAll() {
    imgs.forEach(function (img) { if (!img.closest('[hidden]')) show(img); });
  }

  // Scrolled close to an image before the page finished loading: load it now.
  if ('IntersectionObserver' in w) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { io.unobserve(e.target); show(e.target); }
      });
    }, { rootMargin: '300px 0px' });
    imgs.forEach(function (img) { io.observe(img); });
  }

  function whenIdle() {
    w.setTimeout(function () {
      if ('requestIdleCallback' in w) w.requestIdleCallback(showAll, { timeout: 3000 });
      else w.setTimeout(showAll, 1500);
    }, 0);
  }
  if (d.readyState === 'complete') whenIdle();
  else w.addEventListener('load', whenIdle, { once: true });
})(window, document);
