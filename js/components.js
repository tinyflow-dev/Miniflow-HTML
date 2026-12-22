/* Miniflow: previews on components.html and accessible-components.html
   Each component sits in its own frame, so it reacts to its real width. Every
   block has its own Desktop / Tablet / Phone buttons and a focus view button;
   the "Device mockup" switch in the bar shows every preview inside a device. */
(function () {
  var stages = [].slice.call(document.querySelectorAll('.cmp__stage'));
  var local = !/(^|\.)miniflow\.agency$/.test(location.hostname);
  var toggle = document.querySelector('[data-device]');
  var mockup = false;

  // Sizes in px before scaling. top: status bar, edge: bezel, side and foot:
  // the laptop base, which is wider than the screen and sits under it.
  var devices = {
    1440: { name: 'laptop', label: 'Desktop', height: 900, top: 34, edge: 14, side: 104, foot: 24 },
    768: { name: 'tablet', label: 'Tablet', height: 1024, top: 34, edge: 22, side: 0, foot: 0 },
    375: { name: 'phone', label: 'Phone', height: 812, top: 54, edge: 11, side: 0, foot: 0 }
  };

  // What every device is drawn from; css/components.css shows the parts it needs
  var parts = '<div class="device__bar"><span>9:41</span><i class="device__camera"></i>' +
    '<svg viewBox="0 0 66 14" fill="currentColor"><path d="M0 9h3v4H0zM5 7h3v6H5zM10 4h3v9h-3zM15 1h3v12h-3z"/>' +
    '<path d="M31 2.2c2.7 0 5.100 1 6.900 2.800l-1.500 1.600a7.700 7.700 0 0 0-10.800 0L24.100 5A9.800 9.800 0 0 1 31 2.200zm0 4.100c1.600 0 3 .6 4 1.600l-1.500 1.600a3.600 3.600 0 0 0-5 0L27 7.900c1-1 2.400-1.600 4-1.600zm0 4c.6 0 1.100.2 1.500.6L31 12.600l-1.500-1.700c.4-.4.9-.6 1.500-.6z"/>' +
    '<rect x="43.500" y="1.500" width="19" height="11" rx="3.500" fill="none" stroke="currentColor" opacity=".45"/><rect x="45" y="3" width="16" height="8" rx="2"/><path d="M64 5c1 .4 1.500 1.100 1.500 2S65 8.600 64 9z" opacity=".5"/></svg></div>' +
    '<i class="device__home"></i><i class="device__key"></i><i class="device__key"></i><i class="device__key"></i><i class="device__key"></i><i class="device__base"></i>';

  // Black or white status bar text, whichever reads better on the colour
  function isDark(color) {
    var c = (color.match(/[\d.]+/g) || [255, 255, 255]).map(Number);
    return c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114 < 140;
  }

  // Colour at the top of the component, so the status bar blends in with it
  function topColor(doc) {
    for (var el = doc.elementFromPoint(2, 2); el; el = el.parentElement) {
      var c = doc.defaultView.getComputedStyle(el).backgroundColor;
      if (!/^rgba|^transparent$/.test(c)) return c;
    }
    return '';
  }

  function fitDevice(stage, frame) {
    var width = +stage.dataset.width;
    var d = devices[width];
    var shell = stage.querySelector('.cmp__device');
    if (!shell) {
      shell = document.createElement('div');
      shell.setAttribute('aria-hidden', 'true');
      shell.innerHTML = parts;
      stage.appendChild(shell);
      var tag = document.createElement('p');
      tag.className = 'cmp__size';
      tag.appendChild(document.createElement('strong'));
      tag.appendChild(document.createElement('span'));
      stage.appendChild(tag);
    }
    var size = stage.querySelector('.cmp__size');
    size.firstChild.textContent = d.label;
    size.lastChild.textContent = width + ' \u00d7 ' + d.height + ' px';
    shell.className = 'cmp__device cmp__device--' + d.name;
    var gap = stage.clientWidth < 600 ? 16 : 40;
    var w = width + d.edge * 2;
    var h = d.height + d.edge * 2;
    // Tablet and phone show at their exact size when the width allows it, even if
    // you have to scroll. The laptop is shrunk to fit the height of the window.
    var room = d.name === 'laptop' ? Math.max(420, Math.min(860, window.innerHeight - 300)) : Infinity;
    var scale = Math.min(1, (stage.clientWidth - gap * 2) / (w + d.side * 2), room / (h + d.foot));
    var left = (stage.clientWidth - w * scale) / 2;
    var top = 64; // room for the name and size above the device
    shell.style.borderWidth = d.edge + 'px';
    shell.firstChild.style.height = d.top + 'px';
    shell.style.width = w + 'px';
    shell.style.height = h + 'px';
    shell.style.left = left + 'px';
    shell.style.top = top + 'px';
    shell.style.transform = frame.style.transform = 'scale(' + scale + ')';
    frame.style.width = width + 'px';
    frame.style.height = d.height - d.top + 'px';
    frame.style.left = left + d.edge * scale + 'px';
    frame.style.top = top + (d.edge + d.top) * scale + 'px';
    var bar = shell.firstChild;
    var color = stage.ready ? topColor(frame.contentDocument) : '';
    bar.style.backgroundColor = color;
    bar.style.color = isDark(color) ? '#fff' : '#111';
    stage.style.height = Math.ceil((h + d.foot) * scale) + top + gap + 2 + 'px';
  }

  function fit(stage) {
    var frame = stage.firstElementChild;
    var doc = frame.contentDocument;
    if (stage.ready && doc) doc.documentElement.classList.toggle('on-device', mockup);
    stage.classList.toggle('cmp__stage--device', mockup);
    if (mockup) { fitDevice(stage, frame); return; }
    frame.style.top = 0;
    var room = stage.clientWidth;
    var width = +stage.dataset.width;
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
    if (stage.started) return;
    stage.started = true;
    var frame = stage.firstElementChild;
    frame.addEventListener('load', function () {
      var doc = frame.contentDocument;
      if (!doc || !doc.body) return;
      stage.ready = true;
      var style = doc.createElement('style');
      style.textContent = '.on-device{scrollbar-width:none}' + (stage.dataset.kind === 'element'
        ? '.on-device body>div:first-child{box-sizing:border-box;min-height:100vh;align-content:center}' : '');
      doc.head.appendChild(style);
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
      if (stage.onready) stage.onready();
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

  // Changing the view changes every height: keep the same component in sight
  function refresh() {
    var top = offset() - 24;
    var current = stages.map(function (s) { return s.parentNode; }).filter(function (c) {
      return c.getBoundingClientRect().bottom > top + 40;
    })[0];
    var before = current && current.getBoundingClientRect().top;
    stages.forEach(fit);
    if (current && before < window.innerHeight) {
      var shift = current.getBoundingClientRect().top - Math.max(before, top + 16);
      window.scrollBy({ top: shift, behavior: 'instant' });
    }
  }

  toggle.addEventListener('click', function () {
    mockup = !mockup;
    toggle.setAttribute('aria-checked', String(mockup));
    refresh();
  });

  // Screen size beside "Preview" for Tablet and Phone, so you know what you see
  function note(el, width) {
    var d = devices[width];
    el.hidden = d.name === 'laptop';
    el.textContent = d.label + ' screen: ' + width + ' \u00d7 ' + d.height + ' px';
  }
  function makeNote(parent) {
    var el = document.createElement('span');
    el.className = 'ac-size-note';
    el.setAttribute('aria-live', 'polite');
    el.hidden = true;
    parent.appendChild(el);
    return el;
  }

  // Size buttons: each block changes only its own preview
  [].forEach.call(document.querySelectorAll('.ac-preview'), function (p) {
    var stage = p.querySelector('.cmp__stage');
    var btns = [].slice.call(p.querySelectorAll('[data-width]'));
    var text = makeNote(p.querySelector('.ac-toolbar__start'));
    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        stage.dataset.width = btn.dataset.width;
        btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        note(text, +btn.dataset.width);
        fit(stage);
      });
    });
  });

  // Keep the bar just under the sticky site menu (components.html has none)
  var nav = document.querySelector('body > .nav');
  var bar = document.querySelector('.ac-bar, .cmp-bar');
  function offset() { return (nav ? nav.offsetHeight : 0) + (bar ? bar.offsetHeight : 0) + 24; }
  function place() {
    if (nav && bar) bar.style.top = nav.offsetHeight + 'px';
    document.documentElement.style.setProperty('--ac-offset', offset() + 'px');
  }
  place();
  // The site menu changes height as you scroll: keep the bar right under it
  if (nav && 'ResizeObserver' in window) new ResizeObserver(place).observe(nav);

  // Jump links: first load the previews above the target (their height
  // changes once loaded), then scroll there once, so nothing moves under you
  function ready(stage) {
    return new Promise(function (done) {
      if (stage.ready) return done();
      stage.onready = done;
      io.unobserve(stage);
      load(stage);
    });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a || a.closest('.ac-modal')) return;
    var target = document.getElementById(a.getAttribute('href').slice(1));
    if (!target || !target.closest('main') || !target.closest('.ac-list, .cmp-part')) return;
    e.preventDefault();
    history.pushState(null, '', '#' + target.id);
    var above = stages.filter(function (st) {
      return !st.ready && (st.compareDocumentPosition(target) & Node.DOCUMENT_POSITION_FOLLOWING);
    });
    var wait = new Promise(function (done) { setTimeout(done, 1500); }); // never wait longer than this
    Promise.race([Promise.all(above.map(ready)), wait]).then(function () {
      requestAnimationFrame(function () {
        var top = target.getBoundingClientRect().top + window.scrollY - offset();
        var smooth = !matchMedia('(prefers-reduced-motion: reduce)').matches;
        window.scrollTo({ top: top, behavior: smooth ? 'smooth' : 'instant' });
        if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
        target.focus({ preventScroll: true });
      });
    });
  });

  window.addEventListener('resize', function () { place(); stages.forEach(fit); });

  // Size buttons: Tab stops on each one, and the arrow keys also move to the
  // next or previous size and choose it (Home and End go to the first and last)
  document.addEventListener('keydown', function (e) {
    var btn = e.target.closest && e.target.closest('.ac-sizes button[data-width]');
    if (!btn) return;
    var all = [].slice.call(btn.parentNode.querySelectorAll('button[data-width]'));
    var i = all.indexOf(btn);
    var n = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: all.length - 1 }[e.key];
    if (n === undefined) return;
    e.preventDefault();
    var next = all[(n + all.length) % all.length];
    next.focus();
    next.click();
  });

  // Full view: the button beside "Preview" opens the component on its own,
  // full size, in a modal dialog. Close, or Escape, returns to the button.
  var modal = document.createElement('dialog');
  modal.className = 'ac-modal';
  modal.setAttribute('aria-labelledby', 'ac-modal-title');
  modal.innerHTML =
    '<div class="ac-modal__bar">' +
      '<h2 class="ac-modal__title" id="ac-modal-title"></h2>' +
      '<div class="ac-sizes" role="group" aria-label="Focus view size">' +
        document.querySelector('.ac-sizes').innerHTML +
      '</div>' +
      '<button class="ac-modal__close" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>Close</button>' +
    '</div>' +
    '<div class="ac-modal__stage"><iframe class="ac-modal__frame" allow="clipboard-write"></iframe></div>';
  document.body.appendChild(modal);
  var mTitle = modal.querySelector('.ac-modal__title');
  var mStage = modal.querySelector('.ac-modal__stage');
  var mFrame = modal.querySelector('.ac-modal__frame');
  var mSizes = [].slice.call(modal.querySelectorAll('[data-width]'));
  var opener = null;
  var mNote = makeNote(mTitle.parentNode);
  mTitle.parentNode.insertBefore(mNote, mTitle.nextSibling);

  function setSize(w) {
    mStage.dataset.width = w;
    note(mNote, +w);
    mSizes.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.width === String(w))); });
  }
  mSizes.forEach(function (b) { b.addEventListener('click', function () { setSize(b.dataset.width); }); });
  modal.querySelector('.ac-modal__close').addEventListener('click', function () { modal.close(); });
  modal.addEventListener('close', function () {
    mFrame.removeAttribute('srcdoc');
    mFrame.src = 'about:blank';
    if (opener) opener.focus();
  });
  // Escape inside the component closes the full view too, unless the
  // component used it (to close its own menu or dialog)
  mFrame.addEventListener('load', function () {
    var doc = mFrame.contentDocument;
    if (!doc || !mFrame.srcdoc) return;
    doc.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      var busy = doc.querySelector('.is-open, [aria-expanded="true"], dialog[open], .is-menu-open');
      if (!busy && !e.defaultPrevented) modal.close();
    }, true);
  });

  [].forEach.call(document.querySelectorAll('.ac-expand'), function (btn) {
    // Escape hides the tooltip until the pointer or focus leaves
    btn.addEventListener('keydown', function (e) { if (e.key === 'Escape') btn.classList.add('is-tip-hidden'); });
    btn.addEventListener('mouseleave', function () { btn.classList.remove('is-tip-hidden'); });
    btn.addEventListener('blur', function () { btn.classList.remove('is-tip-hidden'); });
    btn.addEventListener('click', function () {
      var card = btn.closest('.ac-card, .cmp');
      var stage = card.querySelector('.cmp__stage');
      var frame = stage.querySelector('iframe');
      opener = btn;
      mTitle.textContent = card.querySelector('.ac-card__title, .cmp__name').textContent;
      mFrame.title = 'Focus view: ' + mTitle.textContent;
      setSize(stage.dataset.width);
      mFrame.srcdoc = frame.srcdoc || frame.dataset.doc;
      modal.showModal();
      modal.querySelector('.ac-modal__close').focus();
    });
  });
})();
