/* Case study gallery: clicking a screenshot opens it in a slider.
   Arrow keys or the buttons move between images, Escape or the close button
   closes it, and swiping works on touch screens. Without JavaScript the links
   open the full-size image instead. */
(function () {
  var links = [].slice.call(document.querySelectorAll(".cs-gallery__item a"));
  if (!links.length || typeof HTMLDialogElement !== "function") return;

  var items = links.map(function (a) {
    var img = a.querySelector("img");
    var cap = a.closest("figure").querySelector("figcaption");
    return { src: a.getAttribute("href"), alt: img.alt, caption: cap ? cap.textContent : "" };
  });

  var arrow = function (d) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"/></svg>';
  };
  var box = document.createElement("dialog");
  box.className = "cs-slider";
  box.setAttribute("aria-labelledby", "cs-slider-title");
  box.innerHTML =
    '<div class="cs-slider__bar">' +
      '<h2 class="cs-slider__title" id="cs-slider-title"></h2>' +
      '<span class="cs-slider__count" aria-hidden="true"></span>' +
      '<button class="cs-slider__close" type="button" aria-label="Close">' + arrow("M6 6l12 12M18 6L6 18") + '</button>' +
    '</div>' +
    '<div class="cs-slider__stage">' +
      '<button class="cs-slider__nav cs-slider__nav--prev" type="button" aria-label="Previous image">' + arrow("M15 5l-7 7 7 7") + '</button>' +
      '<img class="cs-slider__img" alt="">' +
      '<button class="cs-slider__nav cs-slider__nav--next" type="button" aria-label="Next image">' + arrow("M9 5l7 7-7 7") + '</button>' +
    '</div>' +
    '<p class="u-sr" role="status" aria-live="polite"></p>';
  document.body.appendChild(box);

  var img = box.querySelector(".cs-slider__img");
  var title = box.querySelector(".cs-slider__title");
  var count = box.querySelector(".cs-slider__count");
  var status = box.querySelector('[role="status"]');
  var current = 0, opener = null;

  function show(i, announce) {
    current = (i + items.length) % items.length;
    var it = items[current];
    img.src = it.src;
    img.alt = it.alt;
    title.textContent = it.caption;
    count.textContent = (current + 1) + " / " + items.length;
    if (announce) status.textContent = "Image " + (current + 1) + " of " + items.length + ": " + it.caption;
    // load the neighbours so moving on is instant
    [current + 1, current - 1].forEach(function (n) {
      new Image().src = items[(n + items.length) % items.length].src;
    });
  }

  links.forEach(function (a, i) {
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; // let new-tab clicks through
      e.preventDefault();
      opener = a;
      status.textContent = "";
      show(i, false);
      box.showModal();
      document.documentElement.classList.add("cs-slider-open");
    });
  });

  box.querySelector(".cs-slider__nav--prev").addEventListener("click", function () { show(current - 1, true); });
  box.querySelector(".cs-slider__nav--next").addEventListener("click", function () { show(current + 1, true); });
  box.querySelector(".cs-slider__close").addEventListener("click", function () { box.close(); });

  box.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") { e.preventDefault(); show(current - 1, true); }
    else if (e.key === "ArrowRight") { e.preventDefault(); show(current + 1, true); }
  });
  // clicking the dark backdrop (outside the image and buttons) closes it
  box.addEventListener("click", function (e) {
    if (e.target === box || e.target.classList.contains("cs-slider__stage")) box.close();
  });
  box.addEventListener("close", function () {
    document.documentElement.classList.remove("cs-slider-open");
    if (opener) opener.focus();
  });

  // swipe left or right on touch screens
  var startX = null;
  img.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
  img.addEventListener("touchend", function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    startX = null;
    if (Math.abs(dx) > 40) show(current + (dx < 0 ? 1 : -1), true);
  });
})();
