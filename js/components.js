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
    // Screen size in the centre of the toolbar, between "Preview" and the size buttons
    var bar = p.querySelector('.ac-toolbar');
    var text = makeNote(bar);
    text.classList.add('ac-toolbar__size');
    bar.insertBefore(text, bar.querySelector('.ac-sizes'));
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

  // Size buttons are one Tab stop (a roving tabindex): only the chosen size
  // is in the tab order, so Tab from it goes straight into the preview. The
  // arrow keys move to the next or previous size and choose it (Home and End
  // go to the first and last).
  function rove(group) {
    var all = [].slice.call(group.querySelectorAll('button[data-width]'));
    var on = all.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; })[0] || all[0];
    all.forEach(function (b) { b.tabIndex = b === on ? 0 : -1; });
  }
  [].forEach.call(document.querySelectorAll('.ac-sizes'), rove);
  // after a size is chosen (its own click handler has run by now)
  document.addEventListener('click', function (e) {
    var g = e.target.closest && e.target.closest('.ac-sizes');
    if (g) rove(g);
  });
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
      '<button class="ac-modal__copy" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span aria-live="polite">Copy link</span></button>' +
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
  var openCard = null; // the card shown in the focus view
  var mCopy = modal.querySelector('.ac-modal__copy');
  var mCopyText = mCopy.querySelector('span');
  // Header in three parts: title and copy link on the left, the screen size
  // in the centre (Tablet and Phone only), size buttons and close on the right
  var mBar = modal.querySelector('.ac-modal__bar');
  var mStart = document.createElement('div');
  var mEnd = document.createElement('div');
  mStart.className = 'ac-modal__start';
  mEnd.className = 'ac-modal__end';
  mStart.appendChild(mTitle);
  mStart.appendChild(mCopy);
  mEnd.appendChild(modal.querySelector('.ac-modal__bar .ac-sizes'));
  mEnd.appendChild(modal.querySelector('.ac-modal__close'));
  mBar.appendChild(mStart);
  var mNote = makeNote(mBar);
  mNote.classList.add('ac-modal__size');
  mBar.appendChild(mEnd);

  // Share link: ?view=<card id> opens that component in the focus view, and
  // &size=768 or 375 picks the size. The address bar follows the focus view.
  function viewUrl() {
    var url = new URL(location.href);
    url.searchParams.delete('view');
    url.searchParams.delete('size');
    if (openCard && modal.open) {
      url.searchParams.set('view', openCard.id);
      var w = mStage.dataset.width;
      if (w !== openCard.querySelector('.cmp__stage').dataset.width) url.searchParams.set('size', w);
      url.hash = '';
    }
    return url;
  }
  function syncUrl() {
    var url = viewUrl();
    if (url.href !== location.href) history.replaceState(history.state, '', url.pathname + url.search + url.hash);
  }

  function setSize(w) {
    mStage.dataset.width = w;
    note(mNote, +w);
    mSizes.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.width === String(w))); });
    rove(mSizes[0].parentNode);
    syncUrl();
  }
  mSizes.forEach(function (b) { b.addEventListener('click', function () { setSize(b.dataset.width); }); });
  modal.querySelector('.ac-modal__close').addEventListener('click', function () { modal.close(); });
  var copyTimer;
  // Puts the link on the clipboard; asks you to copy it by hand if that fails
  function copyLink(link, done) {
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(link).then(done, function () { prompt('Copy this link:', link); });
    else prompt('Copy this link:', link);
  }
  mCopy.addEventListener('click', function () {
    copyLink(viewUrl().href, function () {
      mCopyText.textContent = 'Link copied';
      clearTimeout(copyTimer);
      copyTimer = setTimeout(function () { mCopyText.textContent = 'Copy link'; }, 2000);
    });
  });
  modal.addEventListener('close', function () {
    syncUrl(); // takes ?view off the address
    openCard = null;
    clearTimeout(copyTimer);
    mCopyText.textContent = 'Copy link';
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

  // Copy link button beside each focus view button: copies the share link
  // (?view=<card id>), which opens that component in the focus view
  var said = document.createElement('p'); // tells screen readers the link was copied
  said.setAttribute('aria-live', 'polite');
  said.style.cssText = 'position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap';
  document.body.appendChild(said);
  [].forEach.call(document.querySelectorAll('.ac-expand'), function (open) {
    var card = open.closest('.ac-card, .cmp');
    if (!card || !card.id) return;
    var name = card.querySelector('.ac-card__title, .cmp__name').textContent;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'ac-expand ac-share';
    btn.setAttribute('aria-label', 'Copy link to ' + name);
    btn.dataset.tip = 'Copy link to the component';
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    open.parentNode.insertBefore(btn, open.nextSibling);
    var timer;
    btn.addEventListener('click', function () {
      var url = new URL(location.href);
      url.search = '';
      url.hash = '';
      url.searchParams.set('view', card.id);
      copyLink(url.href, function () {
        btn.dataset.tip = 'Link copied';
        btn.classList.remove('is-tip-hidden');
        said.textContent = '';
        setTimeout(function () { said.textContent = 'Link to ' + name + ' copied'; }, 50);
        clearTimeout(timer);
        timer = setTimeout(function () { btn.dataset.tip = 'Copy link to the component'; }, 2000);
      });
    });
  });

  // Download button (Accessible components only): a zip with the component's
  // own index.html, styles.css and script.js. The CSS keeps only the rules the
  // component uses (checked against its loaded preview); links to images and
  // fonts point to miniflow.agency so the files work on their own.
  var SITE = 'https://miniflow.agency/';
  function absolute(url, base) {
    if (/^(data:|#|[a-z]+:)/i.test(url) && !/^https?:/i.test(url)) return url;
    try {
      var u = new URL(url, base || location.href);
      if (u.origin !== location.origin) return u.href;
      return SITE + u.pathname.replace(/^\//, '') + u.search.replace(/\?v=\d+$/, '') + u.hash;
    } catch (e) { return url; }
  }
  function cssUrls(text, base) {
    return text.replace(/url\(\s*(['"]?)([^'")]+)\1\s*\)/g, function (m, q, u) { return 'url("' + absolute(u, base) + '")'; });
  }
  // a selector without :hover, ::before, :not(...) and the like, to test against the page
  function bare(sel) {
    var out = '', i = 0;
    while (i < sel.length) {
      var ch = sel[i];
      if (ch === ':') {
        i++;
        if (sel[i] === ':') i++;
        while (i < sel.length && /[\w-]/.test(sel[i])) i++;
        if (sel[i] === '(') {
          var depth = 0;
          do { if (sel[i] === '(') depth++; else if (sel[i] === ')') depth--; i++; } while (i < sel.length && depth);
        }
        continue;
      }
      out += ch;
      i++;
    }
    return out.trim().replace(/[>+~]\s*$/, '').trim() || '*';
  }
  function splitSelectors(text) {
    var parts = [], depth = 0, cur = '';
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (ch === '(' || ch === '[') depth++;
      else if (ch === ')' || ch === ']') depth--;
      if (ch === ',' && !depth) { parts.push(cur); cur = ''; } else cur += ch;
    }
    parts.push(cur);
    return parts;
  }
  function usedCss(doc, jsText, sheets) {
    var keep = [];
    function used(rule) {
      return splitSelectors(rule.selectorText).some(function (sel) {
        var b = bare(sel);
        try { if (doc.querySelector(b)) return true; } catch (e) { return true; }
        // classes added later by a script still count
        var cls = b.match(/\.[\w-]+/g);
        return !!cls && cls.every(function (c) { return jsText.indexOf(c.slice(1)) !== -1; });
      });
    }
    function walk(rules, base) {
      var out = [];
      [].forEach.call(rules, function (r) {
        if (r.selectorText !== undefined && r.style) {
          if (used(r)) out.push(cssUrls(r.cssText, base));
        } else if (r.cssRules && /^@(media|supports|container|layer)/.test(r.cssText)) {
          var inner = walk(r.cssRules, base);
          if (inner.length) out.push(r.cssText.slice(0, r.cssText.indexOf('{')).trim() + ' {\n  ' + inner.join('\n  ') + '\n}');
        } else {
          out.push(cssUrls(r.cssText, base)); // @font-face, @keyframes, @property...
        }
      });
      return out;
    }
    sheets.forEach(function (s) {
      var sheet = new CSSStyleSheet();
      try { sheet.replaceSync(s.text); } catch (e) { return; }
      var out = walk(sheet.cssRules, s.base);
      if (out.length) keep.push('/* ' + s.name + ' */\n' + out.join('\n'));
    });
    var css = keep.join('\n\n');
    // drop animations nothing uses
    css = css.replace(/@keyframes\s+([\w-]+)\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}\n?/g, function (m, name) {
      return css.split(name).length > 2 ? m : '';
    });
    return css + '\n';
  }

  // A small zip writer (files stored without compression)
  var CRC = (function () {
    var t = [];
    for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
    return t;
  })();
  function crc32(bytes) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++) c = CRC[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function zip(files) {
    var enc = new TextEncoder(), parts = [], central = [], offset = 0;
    var d = new Date();
    var time = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1);
    var date = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    function head(size) { var b = new DataView(new ArrayBuffer(size)); return b; }
    files.forEach(function (f) {
      var name = enc.encode(f.name), data = enc.encode(f.text), crc = crc32(data);
      var h = head(30);
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true);
      h.setUint16(8, 0, true); h.setUint16(10, time, true); h.setUint16(12, date, true);
      h.setUint32(14, crc, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true);
      h.setUint16(26, name.length, true); h.setUint16(28, 0, true);
      parts.push(h.buffer, name, data);
      var c = head(46);
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true);
      c.setUint16(10, 0, true); c.setUint16(12, time, true); c.setUint16(14, date, true);
      c.setUint32(16, crc, true); c.setUint32(20, data.length, true); c.setUint32(24, data.length, true);
      c.setUint16(28, name.length, true); c.setUint32(42, offset, true);
      central.push(c.buffer, name);
      offset += 30 + name.length + data.length;
    });
    var size = central.reduce(function (s, b) { return s + (b.byteLength || b.length); }, 0);
    var e = head(22);
    e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true);
    e.setUint32(12, size, true); e.setUint32(16, offset, true);
    return new Blob(parts.concat(central, [e.buffer]), { type: 'application/zip' });
  }

  // Reads one of the site's files. Opened straight from disk (file://) the
  // browser won't let the page read its own files, so it then reads the same
  // file from miniflow.agency instead.
  function readFile(path) {
    var clean = path.replace(/\?v=\d+$/, '');
    function get(url) {
      return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); });
    }
    var local = new URL(path, location.href);
    var first = /^https?:$/.test(local.protocol) ? get(local.href) : Promise.reject();
    return first.catch(function () { return get(SITE + clean.replace(/^\//, '')); });
  }

  // Any relative link to an image, video, font or file (in any attribute,
  // srcset, inline style or script) points to miniflow.agency instead, so the
  // downloaded component shows its assets instead of empty spaces
  var ASSET = /\.(avif|png|jpe?g|webp|gif|svg|ico|mp4|webm|mov|mp3|woff2?|ttf|otf|pdf|json|lottie)([?#].*)?$/i;
  function isAsset(u) {
    return !!u && !/^([a-z]+:|\/\/|#|data:)/i.test(u) && (/^(\.\/|\/)?(assets|fonts|images|img|media)\//.test(u) || ASSET.test(u));
  }
  function assetUrls(text) {
    // attribute values: one address, or a srcset-style list
    text = text.replace(/(\s[\w:.-]+=)(["'])([^"']*)\2/g, function (m, attr, q, v) {
      if (/^\sstyle=$/i.test(attr)) return attr + q + cssUrls(v, SITE) + q;
      var parts = v.split(',');
      var changed = false;
      var out = parts.map(function (part) {
        var bits = part.trim().split(/\s+/);
        if (isAsset(bits[0])) { bits[0] = absolute(bits[0], SITE); changed = true; }
        return (part.match(/^\s*/)[0]) + bits.join(' ');
      }).join(',');
      return changed ? attr + q + out + q : m;
    });
    // addresses written as strings in scripts or inline styles
    return text.replace(/(["'(])((?:\.\/|\/)?(?:assets|fonts|images|img|media)\/[^"')\s]+)/g, function (m, q, u) {
      return q + absolute(u, SITE);
    });
  }

  function packComponent(card, stage) {
    var frame = stage.querySelector('iframe');
    var src = frame.srcdoc || frame.dataset.doc;
    var name = card.querySelector('.ac-card__title').textContent.trim();
    var scripts = [];
    src.replace(/<script\b[^>]*\bsrc="([^"]+)"[^>]*>\s*<\/script>/g, function (m, s) { scripts.push(s); return m; });
    var styles = [];
    src.replace(/<link\b[^>]*rel="stylesheet"[^>]*>/g, function (m) {
      var h = m.match(/href="([^"]+)"/);
      if (h) styles.push(h[1]);
      return m;
    });
    var inline = [];
    src.replace(/<style\b[^>]*>([\s\S]*?)<\/style>/g, function (m, css) { inline.push(css); return m; });
    var jsFiles = Promise.all(scripts.map(function (s) {
      return readFile(s).then(function (code) { return '/* ' + s.replace(/\?v=\d+$/, '') + ' */\n' + code.trim() + '\n'; },
        function () { return '/* ' + s.replace(/\?v=\d+$/, '') + ' could not be included: download from the live site to get it */\n'; });
    }));
    var cssFiles = Promise.all(styles.map(function (h) {
      return readFile(h).then(function (text) {
        var clean = h.replace(/\?v=\d+$/, '').replace(/^\//, '');
        return { name: clean, text: text, base: SITE + clean };
      }, function () {
        var clean = h.replace(/\?v=\d+$/, '').replace(/^\//, '');
        return { name: clean, text: '', base: SITE + clean, missing: true };
      });
    }));
    return Promise.all([jsFiles, cssFiles]).then(function (res) {
      var js = res[0].join('\n');
      var sheets = res[1].concat(inline.map(function (text) { return { name: 'inline styles', text: text, base: SITE }; }));
      var css = usedCss(frame.contentDocument, js + src, sheets);
      var missing = sheets.filter(function (s) { return s.missing; }).map(function (s) { return s.name; });
      if (missing.length) css = '/* Could not include: ' + missing.join(', ') + '. Download from the live site to get them. */\n\n' + css;
      var bodyTag = (src.match(/<body\b[^>]*>/) || ['<body>'])[0];
      var body = src.slice(src.indexOf(bodyTag) + bodyTag.length, src.lastIndexOf('</body>') === -1 ? undefined : src.lastIndexOf('</body>'));
      body = assetUrls(body.replace(/<script\b[^>]*\bsrc="[^"]+"[^>]*>\s*<\/script>\s*/g, ''));
      js = assetUrls(js);
      var page = '<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n' +
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n' +
        '  <title>' + name.replace(/</g, '&lt;') + ' | Miniflow</title>\n' +
        '  <link rel="stylesheet" href="styles.css">\n' +
        (js ? '  <script src="script.js" defer></script>\n' : '') +
        '</head>\n' + bodyTag + body.trim() + '\n</body>\n</html>\n';
      var folder = card.id + '/';
      var files = [{ name: folder + 'index.html', text: page }, { name: folder + 'styles.css', text: css }];
      if (js) files.push({ name: folder + 'script.js', text: js });
      return zip(files);
    });
  }

  [].forEach.call(document.querySelectorAll('.ac-card .ac-share'), function (share) {
    var card = share.closest('.ac-card');
    var stage = card.querySelector('.cmp__stage');
    var name = card.querySelector('.ac-card__title').textContent;
    var TIP = 'Download code (HTML, CSS and JS)';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'ac-expand ac-download';
    btn.setAttribute('aria-label', 'Download code for ' + name);
    btn.dataset.tip = TIP;
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    share.parentNode.insertBefore(btn, share.nextSibling);
    var timer;
    function tip(text) {
      btn.dataset.tip = text;
      btn.classList.remove('is-tip-hidden');
      clearTimeout(timer);
      timer = setTimeout(function () { btn.dataset.tip = TIP; }, 2500);
    }
    btn.addEventListener('click', function () {
      if (btn.getAttribute('aria-busy') === 'true') return;
      btn.setAttribute('aria-busy', 'true');
      btn.dataset.tip = 'Preparing the zip…';
      ready(stage).then(function () { return packComponent(card, stage); }).then(function (blob) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'miniflow-' + card.id + '.zip';
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
        tip('Downloaded');
        said.textContent = '';
        setTimeout(function () { said.textContent = name + ' code downloaded'; }, 50);
      }).catch(function () {
        tip('Download failed, try again');
      }).then(function () { btn.removeAttribute('aria-busy'); });
    });
  });

  [].forEach.call(document.querySelectorAll('.ac-expand'), function (btn) {
    // Escape hides the tooltip until the pointer or focus leaves
    btn.addEventListener('keydown', function (e) { if (e.key === 'Escape') btn.classList.add('is-tip-hidden'); });
    btn.addEventListener('mouseleave', function () { btn.classList.remove('is-tip-hidden'); });
    btn.addEventListener('blur', function () { btn.classList.remove('is-tip-hidden'); });
    if (!btn.classList.contains('ac-share') && !btn.classList.contains('ac-download')) btn.addEventListener('click', function () { openView(btn); });
  });

  function openView(btn, size) {
    var card = btn.closest('.ac-card, .cmp');
    var stage = card.querySelector('.cmp__stage');
    var frame = stage.querySelector('iframe');
    opener = btn;
    openCard = card.id ? card : null;
    mCopy.hidden = !openCard;
    mTitle.textContent = card.querySelector('.ac-card__title, .cmp__name').textContent;
    mFrame.title = 'Focus view: ' + mTitle.textContent;
    mFrame.srcdoc = frame.srcdoc || frame.dataset.doc;
    modal.showModal();
    setSize(size || stage.dataset.width);
    modal.querySelector('.ac-modal__close').focus();
  }

  // Opened from a shared link: show that component in the focus view
  (function () {
    var q = new URLSearchParams(location.search);
    var id = q.get('view');
    var card = id && document.getElementById(id);
    var btn = card && card.matches('.ac-card, .cmp') && card.querySelector('.ac-expand');
    if (!btn) { if (id) syncUrl(); return; } // unknown id: drop it from the address
    var size = q.get('size');
    var ok = mSizes.some(function (b) { return b.dataset.width === size; });
    openView(btn, ok ? size : null);
  })();
})();
