/* Miniflow: Services and Resources dropdowns in the navbar
   - Mouse: the menu opens on hover (CSS).
   - Click, tap or Enter on the button opens and closes it.
   - Escape closes it and returns focus to the button; so does clicking
     outside, tabbing out or moving the mouse away. */
(function () {
  var items = document.querySelectorAll('.nav__item--menu');
  [].forEach.call(items, function (item) {
    var btn = item.querySelector('button');
    if (!btn) return;
    var iconOnly = btn.hasAttribute('aria-label'); // home-new: chevron without text

    function setOpen(open) {
      item.classList.toggle('is-open', open);
      if (btn.hasAttribute('aria-expanded')) btn.setAttribute('aria-expanded', String(open));
      if (iconOnly) btn.setAttribute('aria-label', open ? 'Hide resources menu' : 'Show resources menu');
    }

    btn.addEventListener('click', function () {
      setOpen(!item.classList.contains('is-open'));
    });

    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && item.classList.contains('is-open')) {
        setOpen(false);
        btn.focus();
      }
    });

    item.addEventListener('focusout', function (e) {
      // no relatedTarget: a click or tap (Safari doesn't focus links), handled below
      if (e.relatedTarget && !item.contains(e.relatedTarget)) setOpen(false);
    });

    item.addEventListener('pointerleave', function (e) {
      if (e.pointerType === 'mouse') setOpen(false);
    });

    document.addEventListener('click', function (e) {
      if (!item.contains(e.target)) setOpen(false);
    });
  });
})();
