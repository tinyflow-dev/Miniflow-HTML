/* Miniflow: design / live page comparison
   The range input covers the picture; its value sets --x, the share of the
   Figma side that shows. Arrow keys work too. Without JavaScript the picture
   stays split down the middle. */
(function () {
  'use strict';
  document.querySelectorAll('.handoff').forEach(function (box) {
    var range = box.querySelector('.handoff__range');
    function set() {
      box.style.setProperty('--x', range.value + '%');
      range.setAttribute('aria-valuetext', range.value + '% Figma, ' + (100 - range.value) + '% live page');
    }
    range.addEventListener('input', set);
    set();
  });
})();
