/* Miniflow: staggered title reveal
   - [data-reveal="load"]: the hero title, animates in as soon as the page loads.
   - [data-reveal]: section titles, animate in once when scrolled into view.
   Each word fades and rises in turn. Screen readers get one plain copy of the
   title (.u-sr); the word-by-word copy is aria-hidden, matching js/roll.js.
   Skipped entirely when the user prefers reduced motion. */
(function () {
  var root = document.documentElement;
  window.mfReveal = true;

  var titles = document.querySelectorAll('[data-reveal]');
  if (!titles.length || !root.classList.contains('reveal-ready')) return;

  function split(el) {
    var text = el.textContent.replace(/\s+/g, ' ').trim();
    var visual = document.createElement('span');
    visual.className = 'reveal__words';
    visual.setAttribute('aria-hidden', 'true');
    while (el.firstChild) visual.appendChild(el.firstChild);

    // Wrap every word in a span, keeping inline elements such as <em> intact.
    var i = 0;
    var walker = document.createTreeWalker(visual, NodeFilter.SHOW_TEXT);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      var frag = document.createDocumentFragment();
      // Split on ordinary spaces only: a non-breaking space keeps two words
      // together (used so a line never ends with one word on its own).
      node.nodeValue.split(/([ \t\n\r\f]+)/).forEach(function (part) {
        if (!part) return;
        if (/^[ \t\n\r\f]+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
        var w = document.createElement('span');
        w.className = 'reveal__word';
        w.style.setProperty('--i', i++);
        w.textContent = part;
        frag.appendChild(w);
      });
      node.parentNode.replaceChild(frag, node);
    });

    var sr = document.createElement('span');
    sr.className = 'u-sr';
    sr.textContent = text;
    el.appendChild(sr);
    el.appendChild(visual);
    el.classList.add('reveal');
  }

  Array.prototype.forEach.call(titles, split);

  function show(el) { el.classList.add('is-in'); }

  // Hero title: start on the next frame so the hidden state paints first.
  var onLoad = document.querySelectorAll('[data-reveal="load"]');
  requestAnimationFrame(function () {
    requestAnimationFrame(function () { Array.prototype.forEach.call(onLoad, show); });
  });

  // Section titles: reveal once, when they come a little way into view.
  var onScroll = document.querySelectorAll('[data-reveal]:not([data-reveal="load"])');
  if (!('IntersectionObserver' in window)) {
    Array.prototype.forEach.call(onScroll, show);
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -12% 0px', threshold: 0 });
  Array.prototype.forEach.call(onScroll, function (el) { io.observe(el); });
})();
