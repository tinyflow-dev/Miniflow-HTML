/* Miniflow: previews on components.html
   Each component sits in its own frame, so styles never clash. Frames load
   when they come near the screen, keep their real width (desktop, tablet or
   phone) and are scaled down to fit. */
(function () {
  var stages = [].slice.call(document.querySelectorAll('.cmp__stage'));
  var buttons = [].slice.call(document.querySelectorAll('[data-width]'));
  var local = !/(^|\.)miniflow\.agency$/.test(location.hostname);
  var width = 1440;

  function fit(stage) {
    var frame = stage.firstElementChild;
    var room = stage.clientWidth;
    var w = stage.dataset.kind === 'element' ? Math.min(room, width) : width;
    var scale = Math.min(1, room / w);
    frame.style.width = w + 'px';
    frame.style.left = Math.max(0, (room - w * scale) / 2) + 'px';
    frame.style.transform = scale < 1 ? 'scale(' + scale + ')' : 'none';
    var body = frame.contentDocument && frame.contentDocument.body;
    if (!stage.ready || !body) return;
    var h = Math.max(Math.ceil(body.getBoundingClientRect().height), +stage.dataset.min);
    frame.style.height = h + 'px';
    stage.style.height = Math.ceil(h * scale) + 2 + 'px';
  }

  function load(stage) {
    var frame = stage.firstElementChild;
    frame.addEventListener('load', function () {
      var doc = frame.contentDocument;
      if (!doc || !doc.body) return;
      stage.ready = true;
      [].forEach.call(doc.querySelectorAll('a[href]'), function (a) {
        var href = a.getAttribute('href');
        if (href.charAt(0) === '#') a.addEventListener('click', function (e) { e.preventDefault(); });
        else if (local && !/^[a-z]+:|\.\w+([?#]|$)/i.test(href)) {
          // local preview: link to the .html files, like js/local-links.js
          var m = href.match(/^([^?#]*)(.*)$/);
          a.setAttribute('href', (/(^|\/)$/.test(m[1]) ? m[1] + 'index' : m[1]) + '.html' + m[2]);
        }
      });
      fit(stage);
      new frame.contentWindow.ResizeObserver(function () { fit(stage); }).observe(doc.body);
    });
    frame.srcdoc = frame.dataset.doc;
    frame.removeAttribute('data-doc');
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { io.unobserve(e.target); load(e.target); }
    });
  }, { rootMargin: '600px 0px' });

  stages.forEach(function (stage) { fit(stage); io.observe(stage); });

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      width = +btn.dataset.width;
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
      stages.forEach(fit);
    });
  });

  window.addEventListener('resize', function () { stages.forEach(fit); });
})();
