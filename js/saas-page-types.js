/* SaaS page types: search the cards, mark the group link for the section in
   view, and add a line under the group bar once it sticks. */
(function () {
  var bar = document.querySelector(".spt-jump");
  if (!bar) return;
  var links = [].slice.call(bar.querySelectorAll("a[href^='#']"));
  var groups = links.map(function (a) { return document.getElementById(a.hash.slice(1)); });

  /* Search ---------------------------------------------------------------- */
  var input = document.getElementById("spt-q");
  var status = document.getElementById("spt-status");
  var empty = document.getElementById("spt-empty");
  var cards = [].slice.call(document.querySelectorAll(".spt-card"));
  var words = function (s) { return s.toLowerCase().replace(/[’']/g, "").split(/\s+/).filter(Boolean); };
  var index = cards.map(function (c) {
    var t = c.querySelector(".spt-card__title"), a = c.querySelector(".spt-card__also"), x = c.querySelector(".spt-card__text");
    var co = [].map.call(c.querySelectorAll(".spt-link__co"), function (n) { return n.textContent; }).join(" ");
    return [t, a, x].map(function (n) { return n ? n.textContent : ""; }).join(" ").toLowerCase().replace(/[’']/g, "") + " " + co.toLowerCase();
  });
  var timer;
  // what the search counts: set data-one and data-many on the bar to change it
  var one = bar.dataset.one || "page type", many = bar.dataset.many || "page types";

  function filter() {
    var q = words(input.value), shown = 0;
    cards.forEach(function (c, i) {
      var hit = q.every(function (w) { return index[i].indexOf(w) > -1; });
      c.hidden = !hit;
      if (hit) shown++;
    });
    groups.forEach(function (g, i) {
      var n = g.querySelectorAll(".spt-card:not([hidden])").length;
      g.hidden = n === 0;
      links[i].hidden = n === 0;
      links[i].querySelector("span").textContent = n;
    });
    empty.hidden = shown > 0;
    clearTimeout(timer);
    timer = setTimeout(function () {
      status.textContent = q.length ? shown + " " + (shown === 1 ? one : many) + " found" : "";
    }, 400);
    update();
  }
  if (input) input.addEventListener("input", filter);

  /* Current group --------------------------------------------------------- */
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)");

  // Glide the row so the active link sits in the middle (no jump)
  function centre(a) {
    var ul = a.closest("ul");
    if (ul.scrollWidth <= ul.clientWidth) return;
    var r = a.getBoundingClientRect(), u = ul.getBoundingClientRect();
    var left = ul.scrollLeft + (r.left - u.left) - (u.width - r.width) / 2;
    left = Math.max(0, Math.min(left, ul.scrollWidth - ul.clientWidth));
    if (Math.abs(left - ul.scrollLeft) < 2) return;
    ul.scrollTo({ left: left, behavior: calm.matches ? "auto" : "smooth" });
  }
  function update() {
    var line = bar.getBoundingClientRect().bottom + 64;
    var current = -1, last = -1;
    groups.forEach(function (g, i) {
      if (g.hidden) return;
      last = i;
      if (g.getBoundingClientRect().top <= line) current = i;
    });
    // the last group can be short: once it is fully in view, mark it
    if (last > -1 && current > -1 && groups[last].getBoundingClientRect().bottom <= window.innerHeight) current = last;
    links.forEach(function (a, i) {
      if (i === current) {
        if (a.getAttribute("aria-current") !== "true") {
          a.setAttribute("aria-current", "true");
          centre(a);
        }
      } else a.removeAttribute("aria-current");
    });
    bar.classList.toggle("is-stuck", bar.getBoundingClientRect().top <= parseFloat(getComputedStyle(bar).top) + 0.5 && window.scrollY > 0);
  }

  var ticking = false;
  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { ticking = false; update(); });
  }, { passive: true });
  window.addEventListener("resize", update);
  update();
})();
