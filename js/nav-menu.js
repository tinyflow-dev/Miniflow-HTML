/* Miniflow: Services and Resources dropdowns in the navbar
   - Mouse: the menu opens on hover (CSS).
   - Click, tap or Enter on the button opens and closes it.
   - Services: the word is a link to the services page; the arrow next to it
     is its own button. Both get focus separately with Tab.
   - Arrow Down on the link or the button opens the menu and moves into it;
     Arrow Up / Down move between its links, Home / End jump to the ends.
   - Escape closes it and returns focus to where you came from; so does
     clicking outside, tabbing out or moving the mouse away. */
(function () {
  var items = document.querySelectorAll('.nav__item--menu');
  [].forEach.call(items, function (item) {
    var btn = item.querySelector('button');
    if (!btn) return;
    var link = item.querySelector(':scope > a.nav__link');
    var menu = item.querySelector('.nav__menu');
    var iconOnly = btn.hasAttribute('aria-label'); // a link plus an arrow button
    var opener = btn;

    function setOpen(open) {
      item.classList.toggle('is-open', open);
      if (btn.hasAttribute('aria-expanded')) btn.setAttribute('aria-expanded', String(open));
      if (iconOnly) btn.setAttribute('aria-label', btn.getAttribute('aria-label').replace(/^(Show|Hide)/, open ? 'Hide' : 'Show'));
    }

    function links() {
      return menu ? [].slice.call(menu.querySelectorAll('a[href]')) : [];
    }

    btn.addEventListener('click', function () {
      setOpen(!item.classList.contains('is-open'));
    });

    [btn, link].forEach(function (el) {
      if (!el) return;
      el.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowDown') return;
        var all = links();
        if (!all.length) return;
        e.preventDefault();
        opener = el;
        setOpen(true);
        all[0].focus();
      });
    });

    if (menu) {
      menu.addEventListener('keydown', function (e) {
        var all = links();
        var i = all.indexOf(document.activeElement);
        if (i < 0) return;
        var next = null;
        if (e.key === 'ArrowDown') next = all[(i + 1) % all.length];
        else if (e.key === 'ArrowUp') next = i === 0 ? opener : all[i - 1];
        else if (e.key === 'Home') next = all[0];
        else if (e.key === 'End') next = all[all.length - 1];
        if (!next) return;
        e.preventDefault();
        next.focus();
      });
    }

    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && item.classList.contains('is-open')) {
        setOpen(false);
        (opener || btn).focus();
      }
    });

    item.addEventListener('focusout', function (e) {
      // no relatedTarget: a click or tap (Safari doesn't focus links), handled below
      if (e.relatedTarget && !item.contains(e.relatedTarget)) { setOpen(false); opener = btn; }
    });

    item.addEventListener('pointerleave', function (e) {
      if (e.pointerType === 'mouse') setOpen(false);
    });

    document.addEventListener('click', function (e) {
      if (!item.contains(e.target)) setOpen(false);
    });
  });
})();
