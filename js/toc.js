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
  var defaultLabel = current ? current.textContent : '';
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

  // Short screens: when the sidebar list is cut short and scrolls, fade its
  // edges and show a "More sections" button, so it's clear there's more
  var more = document.createElement('button');
  more.type = 'button';
  more.className = 'req__toc-more';
  more.hidden = true;
  more.innerHTML = 'More sections<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  list.parentNode.insertBefore(more, list.nextSibling);

  function updateMore() {
    var scrolls = matchMedia('(min-width: 992px)').matches &&
      getComputedStyle(list).overflowY === 'auto' &&
      list.scrollHeight > list.clientHeight + 1;
    var below = scrolls && list.scrollTop + list.clientHeight < list.scrollHeight - 2;
    var above = scrolls && list.scrollTop > 2;
    list.classList.toggle('has-more-below', below);
    list.classList.toggle('has-more-above', above);
    more.hidden = !below;
  }

  more.addEventListener('click', function () {
    list.scrollBy({ top: list.clientHeight * 0.8, behavior: 'smooth' });
  });
  list.addEventListener('scroll', updateMore, { passive: true });
  window.addEventListener('resize', updateMore);
  window.addEventListener('load', updateMore);
  updateMore();

  // Highlight the section in view
  var sections = links.map(function (a) {
    return document.getElementById(a.getAttribute('href').slice(1));
  });
  if (!('IntersectionObserver' in window)) return;

  var visible = {};
  function mark() {
    var active = -1;
    for (var i = 0; i < sections.length; i++) if (visible[i]) { active = i; break; }
    if (active < 0) {
      // Back above the first section: clear the highlight and reset the label
      if (sections[0] && sections[0].getBoundingClientRect().top > innerHeight * 0.35) {
        links.forEach(function (a) { a.removeAttribute('aria-current'); });
        if (current) current.textContent = defaultLabel;
      }
      return;
    }
    links.forEach(function (a, i) {
      if (i === active) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    // Read the section's own heading (link text is doubled by the letter roll effect)
    var title = sections[active].querySelector('.req-group__title, h2');
    if (current && title) current.textContent = title.firstChild.textContent.trim();

    // When the list is cut short and scrolls (short screens), keep the
    // current section in view inside it without moving the page
    if (!toc.classList.contains('is-open') && list.scrollHeight > list.clientHeight + 1 &&
        getComputedStyle(list).overflowY === 'auto') {
      var a = links[active];
      var top = a.offsetTop - list.offsetTop;
      if (top < list.scrollTop || top + a.offsetHeight > list.scrollTop + list.clientHeight) {
        list.scrollTop = top - (list.clientHeight - a.offsetHeight) / 2;
      }
    }
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      visible[sections.indexOf(e.target)] = e.isIntersecting;
    });
    mark();
  }, { rootMargin: '-35% 0px -55% 0px' });

  sections.forEach(function (s) { if (s) io.observe(s); });

  // A jump straight back to the top can skip the observer, so recheck on scroll
  // while no section is in view
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      for (var k in visible) if (visible[k]) return;
      mark();
    });
  }, { passive: true });
})();
