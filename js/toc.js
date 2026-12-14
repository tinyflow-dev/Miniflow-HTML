/* Miniflow: "On this page" contents for the guide pages
   - Desktop: the sidebar list highlights the section you're reading.
   - Tablet and mobile: the list becomes a sticky dropdown. The button shows
     the current section; choosing a section closes it. Escape or a click
     outside also closes it, and Escape returns focus to the button. */
(function () {
  var toc = document.querySelector('.req__toc');
  var btn = toc && toc.querySelector('.req__toc-toggle');
  var list = toc && toc.querySelector('.req__toc-list');
  if (!toc || !btn || !list) return;

  var current = toc.querySelector('[data-toc-current]');
  var links = [].slice.call(list.querySelectorAll('a[href^="#"]'));
  var nav = document.querySelector('.nav');

  // Keep the sticky bar just under the sticky site navbar
  function setTop() {
    document.documentElement.style.setProperty('--toc-top', (nav ? nav.offsetHeight : 0) + 'px');
  }
  setTop();
  window.addEventListener('resize', setTop);

  function setOpen(open) {
    // Open the panel right under the button, covering anything below it
    // (such as the launch checklist's progress line)
    if (open) toc.style.setProperty('--toc-list-top', (btn.offsetTop + btn.offsetHeight + 6) + 'px');
    btn.setAttribute('aria-expanded', String(open));
    toc.classList.toggle('is-open', open);
  }

  btn.addEventListener('click', function () {
    setOpen(btn.getAttribute('aria-expanded') !== 'true');
  });

  links.forEach(function (a) {
    a.addEventListener('click', function () { setOpen(false); });
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && toc.classList.contains('is-open')) {
      setOpen(false);
      btn.focus();
    }
  });

  document.addEventListener('click', function (e) {
    if (toc.classList.contains('is-open') && !toc.contains(e.target)) setOpen(false);
  });

  // Highlight the section in view
  var sections = links.map(function (a) {
    return document.getElementById(a.getAttribute('href').slice(1));
  });
  if (!('IntersectionObserver' in window)) return;

  var visible = {};
  function mark() {
    var active = -1;
    for (var i = 0; i < sections.length; i++) if (visible[i]) { active = i; break; }
    if (active < 0) return;
    links.forEach(function (a, i) {
      if (i === active) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    // Read the section's own heading (link text is doubled by the letter roll effect)
    var title = sections[active].querySelector('.req-group__title, h2');
    if (current && title) current.textContent = title.firstChild.textContent.trim();
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      visible[sections.indexOf(e.target)] = e.isIntersecting;
    });
    mark();
  }, { rootMargin: '-35% 0px -55% 0px' });

  sections.forEach(function (s) { if (s) io.observe(s); });
})();
