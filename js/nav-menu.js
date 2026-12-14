/* Miniflow: Resources dropdown in the navbar
   - Mouse: the menu opens on hover (CSS).
   - Keyboard and touch: the chevron button opens and closes it.
   - Escape closes it and returns focus to the button; so does clicking
     outside or tabbing out of the menu. */
(function () {
  var items = document.querySelectorAll('.nav__links .nav__item--menu');
  [].forEach.call(items, function (item) {
    var btn = item.querySelector('.nav__menu-btn');
    if (!btn) return;

    function setOpen(open) {
      item.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', String(open));
      btn.setAttribute('aria-label', open ? 'Hide resources menu' : 'Show resources menu');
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
      if (!item.contains(e.relatedTarget)) setOpen(false);
    });

    document.addEventListener('click', function (e) {
      if (!item.contains(e.target)) setOpen(false);
    });
  });
})();
