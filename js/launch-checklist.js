/* Miniflow: Webflow launch checklist
   Saves ticked items in this browser (localStorage) and updates the
   progress bar and the per-group counts. A number that changes rolls: up
   when a box is ticked, down when it is unticked. */
(function () {
  var KEY = 'mf-launch-checklist';
  var boxes = [].slice.call(document.querySelectorAll('.lc-box'));
  if (!boxes.length) return;

  var saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}

  var doneEl = document.querySelector('[data-lc-done]');
  var bar = document.querySelector('[data-lc-bar]');

  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');

  // Show `value` in `el`. If it replaces another number, the old one slides
  // out while the new one slides in (the old copy is hidden from screen readers).
  function setNumber(el, value) {
    var old = el._value;
    if (old === value) return;
    el._value = value;
    el.classList.add('lc-num');
    el.textContent = '';
    var now = document.createElement('span');
    now.textContent = value;
    el.appendChild(now);
    if (old === undefined || calm.matches || !now.animate) return;

    var dir = value > old ? 1 : -1;
    var was = document.createElement('span');
    was.className = 'lc-num__old';
    was.setAttribute('aria-hidden', 'true');
    was.textContent = old;
    el.appendChild(was);
    var timing = { duration: 450, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'backwards' };
    now.animate([{ transform: 'translateY(' + dir * 100 + '%)' }, { transform: 'none' }], timing);
    was.animate([{ transform: 'none' }, { transform: 'translateY(' + dir * -100 + '%)' }], timing)
      .onfinish = function () { was.remove(); };
  }

  function update() {
    var done = 0;
    boxes.forEach(function (b) { if (b.checked) done++; });
    setNumber(doneEl, done);
    bar.style.width = (done / boxes.length * 100) + '%';

    [].forEach.call(document.querySelectorAll('.lc-list'), function (list) {
      var all = list.querySelectorAll('.lc-box');
      var on = list.querySelectorAll('.lc-box:checked').length;
      var count = document.querySelector('.lc-count[data-group="' + list.dataset.group + '"]');
      if (!count) return;
      var num = count.querySelector('span');
      if (!num) {
        num = count.appendChild(document.createElement('span'));
        count.appendChild(document.createTextNode('/' + all.length));
      }
      setNumber(num, on);
      count.classList.toggle('is-complete', on === all.length);
    });
  }

  function save() {
    var state = {};
    boxes.forEach(function (b) { if (b.checked) state[b.dataset.key] = 1; });
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }

  boxes.forEach(function (b) {
    b.checked = !!saved[b.dataset.key];
    b.addEventListener('change', function () { save(); update(); });
  });

  var reset = document.querySelector('[data-lc-reset]');
  if (reset) reset.addEventListener('click', function () {
    if (!window.confirm('Clear all ticked items?')) return;
    boxes.forEach(function (b) { b.checked = false; });
    save();
    update();
  });

  update();
})();
