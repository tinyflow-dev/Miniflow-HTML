/* Miniflow: filter buttons and search on index-status.html and meta-status.html */
(function () {
  var buttons = [].slice.call(document.querySelectorAll('.ix-filter [data-filter]'));
  var rows = [].slice.call(document.querySelectorAll('.ix-table tbody tr'));
  var orphans = document.querySelector('.ix-orphans');
  var count = document.getElementById('ix-count');
  var search = document.getElementById('ix-search');
  var empty = document.getElementById('ix-empty');
  var filter = 'all', timer;
  var norm = function (t) { return t.toLowerCase().replace(/\s+/g, ' ').trim(); };
  /* search the visible text of each row (the hidden “Search Google for …” text is left out) */
  var texts = rows.map(function (r) {
    var c = r.cloneNode(true);
    [].slice.call(c.querySelectorAll('.u-sr, .ix-google')).forEach(function (n) { n.remove(); });
    return norm(c.textContent);
  });

  function show() {
    var words = search ? norm(search.value).split(' ').filter(Boolean) : [];
    var shown = 0;
    rows.forEach(function (r, i) {
      var ok = filter === 'all' || (filter === 'look' ? r.hasAttribute('data-look') : r.dataset.state === filter);
      if (ok) ok = words.every(function (w) { return texts[i].indexOf(w) > -1; });
      r.hidden = !ok;
      if (ok) shown++;
    });
    if (orphans) orphans.hidden = words.length > 0 || !(filter === 'all' || filter === 'look');
    if (empty) empty.hidden = shown > 0;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.filter === filter)); });
    count.textContent = 'Showing ' + shown + (shown === 1 ? ' page' : ' pages') +
      (words.length ? ' for “' + search.value.trim() + '”' : '');
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () { filter = b.dataset.filter; show(); });
  });
  if (search) {
    /* wait for a short pause in typing so the count isn't read out on every key */
    search.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(show, 250); });
    search.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && search.value) { e.preventDefault(); search.value = ''; show(); }
    });
    /* press / anywhere to jump to the search box */
    document.addEventListener('keydown', function (e) {
      var t = e.target.tagName;
      if (e.key === '/' && t !== 'INPUT' && t !== 'TEXTAREA' && !e.target.isContentEditable) { e.preventDefault(); search.focus(); }
    });
  }
})();

/* Copy buttons under each meta title and description on meta-status.html */
(function () {
  var texts = [].slice.call(document.querySelectorAll('.mx-text'));
  if (!texts.length) return;
  var said = document.createElement('p'); // tells screen readers the text was copied
  said.className = 'u-sr';
  said.setAttribute('aria-live', 'polite');
  document.body.appendChild(said);

  function copy(text, done) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function () { prompt('Copy this text:', text); });
    } else prompt('Copy this text:', text);
  }

  texts.forEach(function (el) {
    var cell = el.parentNode;
    var row = cell.parentNode;
    var page = row.querySelector('.ix-page').textContent;
    var what = cell.cellIndex === 1 ? 'meta title' : 'meta description';
    var line = document.createElement('span');
    line.className = 'mx-line';
    var count = cell.querySelector('.mx-count');
    cell.insertBefore(line, count);
    line.appendChild(count);
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'mx-copy';
    btn.setAttribute('aria-label', 'Copy ' + what + ' of ' + page);
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="1.500" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5 15V5a1 1 0 0 1 1-1h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span>Copy</span>';
    line.appendChild(btn);
    var label = btn.querySelector('span');
    var timer;
    btn.addEventListener('click', function () {
      copy(el.textContent, function () {
        label.textContent = 'Copied';
        said.textContent = '';
        setTimeout(function () { said.textContent = 'Copied the ' + what + ' of ' + page; }, 50);
        clearTimeout(timer);
        timer = setTimeout(function () { label.textContent = 'Copy'; }, 2000);
      });
    });
  });
})();
