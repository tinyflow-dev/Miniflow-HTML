/* Miniflow: Webflow launch checklist
   Saves ticked items in this browser (localStorage) and updates the
   progress bar and the per-group counts. */
(function () {
  var KEY = 'mf-launch-checklist';
  var boxes = [].slice.call(document.querySelectorAll('.lc-box'));
  if (!boxes.length) return;

  var saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}

  var doneEl = document.querySelector('[data-lc-done]');
  var bar = document.querySelector('[data-lc-bar]');

  function update() {
    var done = 0;
    boxes.forEach(function (b) { if (b.checked) done++; });
    doneEl.textContent = done;
    bar.style.width = (done / boxes.length * 100) + '%';

    [].forEach.call(document.querySelectorAll('.lc-list'), function (list) {
      var all = list.querySelectorAll('.lc-box');
      var on = list.querySelectorAll('.lc-box:checked').length;
      var count = document.querySelector('.lc-count[data-group="' + list.dataset.group + '"]');
      if (!count) return;
      count.textContent = on + '/' + all.length;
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
