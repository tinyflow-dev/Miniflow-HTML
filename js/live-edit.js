/* Miniflow: small CMS demo on the Sanity page
   What visitors type or pick on the left shows on the sample page on the right.
   Nothing is saved or sent. Without JavaScript the sample text stays as it is. */
(function () {
  'use strict';
  document.querySelectorAll('.studio').forEach(function (box) {
    var field = box.querySelector('.studio__input');
    var title = box.querySelector('.studio__headline');
    var tag = box.querySelector('.studio__tag');
    if (!field || !title || !tag) return;
    function update() {
      title.textContent = field.value.trim() || 'Your headline goes here';
      var picked = box.querySelector('input[type="radio"]:checked');
      if (picked) {
        tag.textContent = picked.value;
        box.setAttribute('data-tag', picked.value.toLowerCase());
      }
    }
    box.addEventListener('input', update);
    box.addEventListener('change', update);
    update();
  });
})();
