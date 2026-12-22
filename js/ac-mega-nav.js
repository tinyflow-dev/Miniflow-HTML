/* Miniflow: mega menu navbar (R&D, accessible-components.html)
   Desktop (992px and up)
   - Mouse: hovering Services or Resources opens its panel; it closes a moment
     after the mouse leaves both the link and the panel.
   - Keyboard: Tab reaches the link (Enter goes to its page). Tab again reaches
     the arrow button, which shows only while focused. Enter, Space or Down
     arrow opens the panel; Tab moves through its links. Escape closes it and
     returns focus to the arrow. Tabbing out or clicking outside closes it.
   Phones and tablets
   - The menu button opens one full-screen menu; the page behind is inert.
   - Services and Resources become full-width buttons that open their links.
   - Escape closes the menu and returns focus to the menu button.
   In the demo, links show where they go instead of leaving the preview. */
(function () {
  var nav = document.querySelector('.mnav');
  if (!nav) return;
  var wide = window.matchMedia('(min-width: 992px)');
  var hover = window.matchMedia('(hover: hover)');
  var items = [].slice.call(nav.querySelectorAll('.mnav__item--has-panel'));
  var burger = nav.querySelector('.mnav__burger');
  var menu = nav.querySelector('.mnav__menu');
  var page = document.querySelector('main');

  function buttons(item) { return [].slice.call(item.querySelectorAll('.mnav__toggle, .mnav__chev')); }
  function setOpen(item, open) {
    item.classList.toggle('is-open', open);
    buttons(item).forEach(function (b) { b.setAttribute('aria-expanded', String(open)); });
  }
  function closeAll(except) { items.forEach(function (i) { if (i !== except) setOpen(i, false); }); }
  function isOpen(item) { return item.classList.contains('is-open'); }

  items.forEach(function (item) {
    var panel = item.querySelector('.mnav__panel');
    var toggle = item.querySelector('.mnav__toggle');
    var timer;

    buttons(item).forEach(function (b) {
      b.addEventListener('click', function () {
        var open = !isOpen(item);
        closeAll(item);
        setOpen(item, open);
      });
    });

    toggle.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowDown') return;
      e.preventDefault();
      e.stopPropagation();
      closeAll(item);
      setOpen(item, true);
      panel.querySelector('a').focus();
    });

    // Hover opens on desktop with a mouse only
    item.addEventListener('mouseenter', function () {
      if (!wide.matches || !hover.matches) return;
      clearTimeout(timer);
      closeAll(item);
      setOpen(item, true);
    });
    item.addEventListener('mouseleave', function () {
      if (!wide.matches || !hover.matches) return;
      if (item.contains(document.activeElement) && document.activeElement.matches(':focus-visible')) return;
      timer = setTimeout(function () { setOpen(item, false); }, 150);
    });

    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen(item)) {
        e.stopPropagation();
        setOpen(item, false);
        (wide.matches ? toggle : item.querySelector('.mnav__chev')).focus();
        return;
      }
      var links = [].slice.call(panel.querySelectorAll('a'));
      var i = links.indexOf(document.activeElement);
      if (i < 0) return;
      if (e.key === 'ArrowDown') { e.preventDefault(); links[(i + 1) % links.length].focus(); }
      if (e.key === 'ArrowUp') { e.preventDefault(); links[(i - 1 + links.length) % links.length].focus(); }
    });

    // On desktop, leaving the item by keyboard closes its panel
    item.addEventListener('focusout', function (e) {
      if (wide.matches && !item.contains(e.relatedTarget)) setOpen(item, false);
    });
  });

  document.addEventListener('click', function (e) {
    if (wide.matches && !e.target.closest('.mnav__item--has-panel')) closeAll();
  });

  // Every panel lines up with the start of the menu, whichever item opened it
  var list = nav.querySelector('.mnav__list');
  function align() {
    items.forEach(function (item) {
      item.style.setProperty('--mnav-shift', (list.getBoundingClientRect().left - item.getBoundingClientRect().left) + 'px');
    });
  }
  align();
  window.addEventListener('resize', align);

  // Phone and tablet menu
  function setMenu(open) {
    nav.classList.toggle('is-menu-open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.querySelector('.mnav__sr').textContent = open ? 'Close menu' : 'Open menu';
    if (page) page.inert = open;
    document.documentElement.style.overflow = open ? 'hidden' : '';
    if (!open) closeAll();
  }
  function measure() { nav.style.setProperty('--mnav-h', nav.querySelector('.mnav__bar').getBoundingClientRect().bottom + 'px'); }
  burger.addEventListener('click', function () { measure(); setMenu(!nav.classList.contains('is-menu-open')); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav.classList.contains('is-menu-open')) { setMenu(false); burger.focus(); }
  });
  // Keep focus inside the open menu: Tab past the end goes back to the menu button
  menu.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab' || wide.matches || !nav.classList.contains('is-menu-open')) return;
    var f = [].slice.call(menu.querySelectorAll('a, button')).filter(function (x) { return x.offsetParent !== null; });
    if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); burger.focus(); }
  });
  wide.addEventListener('change', function () { setMenu(false); closeAll(); });

  // Demo only: say where a link would go instead of leaving the preview
  if (document.documentElement.hasAttribute('data-ac-demo')) {
    var note = document.createElement('p');
    note.className = 'mnav-note';
    note.setAttribute('role', 'status');
    document.body.appendChild(note);
    var t;
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href]');
      if (!a) return;
      e.preventDefault();
      note.textContent = 'Link: goes to ' + a.getAttribute('data-path');
      clearTimeout(t);
      t = setTimeout(function () { note.textContent = ''; }, 4000);
    });
  }
})();
