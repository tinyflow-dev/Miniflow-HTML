/* Miniflow: Accessible components (R&D). Small, dependency-free demos. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Dropdown menu: a button that shows and hides a list of links */
  $$("[data-ac-menu]").forEach(function (m) {
    var btn = $("button", m), list = $(".ac-menu__list", m);
    function set(open, focusFirst) {
      btn.setAttribute("aria-expanded", String(open));
      list.hidden = !open;
      if (open && focusFirst) $("a", list).focus();
    }
    btn.addEventListener("click", function () { set(btn.getAttribute("aria-expanded") !== "true"); });
    btn.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); e.stopPropagation(); set(true, true); }
    });
    m.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !list.hidden) { set(false); btn.focus(); }
      var links = $$("a", list), i = links.indexOf(document.activeElement);
      if (i < 0) return;
      if (e.key === "ArrowDown") { e.preventDefault(); links[(i + 1) % links.length].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); links[(i - 1 + links.length) % links.length].focus(); }
    });
    m.addEventListener("focusout", function (e) { if (!m.contains(e.relatedTarget)) set(false); });
    $$("a", list).forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); }); });
  });

  /* Copy button with a status message */
  $$("[data-ac-copy]").forEach(function (b) {
    var status = $("#" + b.getAttribute("aria-describedby").split(" ").pop());
    b.addEventListener("click", function () {
      var done = function () { status.textContent = "Copied to clipboard"; setTimeout(function () { status.textContent = ""; }, 3000); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.getAttribute("data-ac-copy")).then(done, function () { status.textContent = "Copy failed. Select the text and copy it."; });
      else done();
    });
  });

  /* Tabs: arrow keys move between tabs, Tab moves into the panel */
  $$("[data-ac-tabs]").forEach(function (t) {
    var tabs = $$('[role="tab"]', t);
    function select(tab) {
      tabs.forEach(function (x) {
        var on = x === tab;
        x.setAttribute("aria-selected", String(on));
        x.tabIndex = on ? 0 : -1;
        $("#" + x.getAttribute("aria-controls")).hidden = !on;
      });
      tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { select(tab); });
      tab.addEventListener("keydown", function (e) {
        var n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
        if (n === undefined) return;
        e.preventDefault();
        select(tabs[(n + tabs.length) % tabs.length]);
      });
    });
  });

  /* Dialog: native <dialog> traps focus; we return focus to the opener */
  $$("[data-ac-open]").forEach(function (b) {
    var d = $("#" + b.getAttribute("data-ac-open"));
    if (!d || !d.showModal) return;
    b.addEventListener("click", function () { d.showModal(); });
    $$("[data-ac-close]", d).forEach(function (c) { c.addEventListener("click", function () { d.close(); }); });
    d.addEventListener("close", function () { b.focus(); });
    d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
  });

  /* Switch */
  $$('[role="switch"].ac-switch').forEach(function (s) {
    var state = $(".ac-switch__state", s);
    s.addEventListener("click", function () {
      var on = s.getAttribute("aria-checked") !== "true";
      s.setAttribute("aria-checked", String(on));
      if (state) state.textContent = on ? "On" : "Off";
    });
  });

  /* Tooltip: shows on hover and focus, Escape hides it */
  $$("[data-ac-tip]").forEach(function (w) {
    var b = $("button", w), tip = $('[role="tooltip"]', w), timer;
    function show() { clearTimeout(timer); tip.hidden = false; }
    function hide() { timer = setTimeout(function () { tip.hidden = true; }, 100); }
    ["mouseenter", "focusin"].forEach(function (ev) { w.addEventListener(ev, show); });
    ["mouseleave", "focusout"].forEach(function (ev) { w.addEventListener(ev, hide); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") tip.hidden = true; });
    b.addEventListener("click", function () { tip.hidden = !tip.hidden; });
  });

  /* Carousel: stops on hover, focus and the pause button; off for reduced motion */
  $$("[data-ac-carousel]").forEach(function (c) {
    var slides = $$(".ac-car__slide", c), live = $(".ac-car__slides", c), pause = $("[data-ac-pause]", c);
    var i = 0, timer = null, userPaused = false;
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function show(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.hidden = k !== i; });
    }
    function play() {
      if (timer || userPaused) return;
      live.setAttribute("aria-live", "off");
      timer = setInterval(function () { show(i + 1); }, 4000);
    }
    function stop() { clearInterval(timer); timer = null; live.setAttribute("aria-live", "polite"); }
    function label() {
      pause.setAttribute("aria-label", userPaused ? "Play slides" : "Pause slides");
      pause.textContent = userPaused ? "▶" : "❚❚";
    }
    $("[data-ac-prev]", c).addEventListener("click", function () { show(i - 1); });
    $("[data-ac-next]", c).addEventListener("click", function () { show(i + 1); });
    pause.addEventListener("click", function () { userPaused = !userPaused; label(); userPaused ? stop() : play(); });
    c.addEventListener("mouseenter", stop);
    c.addEventListener("mouseleave", play);
    c.addEventListener("focusin", stop);
    c.addEventListener("focusout", function (e) { if (!c.contains(e.relatedTarget)) play(); });
    if (reduce) userPaused = true;
    label();
    show(0);
    play();
  });

  /* Form: errors linked to fields, summary gets focus */
  $$("[data-ac-form]").forEach(function (f) {
    var summary = $(".ac-summary", f), ok = $(".ac-ok", f);
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var errors = [];
      $$("input", f).forEach(function (input) {
        var err = $("#" + input.id + "-error"), msg = "";
        if (!input.value.trim()) msg = "Enter your " + input.getAttribute("data-name") + ".";
        else if (input.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value)) msg = "Enter an email address like name@company.com.";
        err.textContent = msg;
        input.setAttribute("aria-invalid", msg ? "true" : "false");
        if (msg) errors.push('<li><a href="#' + input.id + '">' + msg + "</a></li>");
      });
      ok.hidden = errors.length > 0;
      summary.hidden = !errors.length;
      if (errors.length) {
        $("ul", summary).innerHTML = errors.join("");
        $$("a", summary).forEach(function (a) {
          a.addEventListener("click", function (ev) { ev.preventDefault(); $(a.getAttribute("href")).focus(); });
        });
        summary.focus();
      } else {
        ok.focus();
      }
    });
  });

  /* Live search: the result count is announced politely */
  $$("[data-ac-search]").forEach(function (s) {
    var input = $("input", s), items = $$("li", s), count = $("[data-ac-count]", s), t;
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase(), n = 0;
      items.forEach(function (li) { var on = li.textContent.toLowerCase().indexOf(q) > -1; li.hidden = !on; if (on) n++; });
      clearTimeout(t);
      t = setTimeout(function () { count.textContent = n + (n === 1 ? " result" : " results"); }, 400);
    });
  });
})();
