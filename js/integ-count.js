/* Miniflow: integrations page. Puts each group's count right after the last
   word of the title's first line, however the title wraps (css/service-page.css) */
(function () {
  var GAP = 12;
  var titles = [].slice.call(document.querySelectorAll('.integ-group__title'));

  function place(title) {
    var count = title.querySelector('.integ-group__count');
    var text = title.firstChild;
    if (!count || !text || text.nodeType !== 3) return;
    // Keep room on the right so the count always fits beside the first line
    title.style.paddingRight = count.offsetWidth + GAP + 'px';
    var range = document.createRange();
    range.setStart(text, 0);
    range.setEnd(text, text.data.replace(/\s+$/, '').length);
    var rects = [].filter.call(range.getClientRects(), function (r) { return r.width > 0; });
    if (!rects.length) return;
    var first = rects[0];
    var right = first.right;
    rects.forEach(function (r) { if (Math.abs(r.top - first.top) < 2) right = Math.max(right, r.right); });
    var box = title.getBoundingClientRect();
    title.style.setProperty('--count-x', right - box.left + GAP + 'px');
    title.style.setProperty('--count-y', first.top - box.top + (first.height - count.offsetHeight) / 2 + 'px');
  }

  function all() { titles.forEach(place); }
  all();
  if (document.fonts) document.fonts.ready.then(all);
  if ('ResizeObserver' in window) {
    var ro = new ResizeObserver(all);
    titles.forEach(function (t) { ro.observe(t); });
  } else {
    window.addEventListener('resize', all);
  }
})();
