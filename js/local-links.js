/* Miniflow: make clean links work in a local preview
   The live site (GitHub Pages) serves /projects from projects.html. A file
   opened from disk or a simple local server doesn't, so there this points
   links at the real files. Never loaded on miniflow.agency: the snippet at
   the top of each page only adds it elsewhere. */
(function () {
  function fix() {
    [].forEach.call(document.querySelectorAll('a[href]'), function (a) {
      if (a.getAttribute('href').charAt(0) === '#') return;
      if (a.protocol !== location.protocol || a.host !== location.host) return;
      var name = a.pathname.split('/').pop();
      if (name.indexOf('.') > -1) return;
      a.pathname += name ? '.html' : 'index.html';
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fix);
  else fix();
})();
