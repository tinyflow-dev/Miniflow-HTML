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
  /* Integrations logo wall. Each row gets copies before and after the real
     links, so a real link can always sit in the centre with logos on both
     sides. The copies are hidden from screen readers and skipped by Tab.
     Hover pauses (CSS). Keyboard focus stops the rows and slides the focused
     link to the centre. Reduced motion starts paused (a still grid). */
  $$("[data-ac-logos]").forEach(function (w) {
    var btn = $("[data-ac-logos-pause]", w);
    var wall = $(".ac-int__wall", w);
    var rows = $$(".ac-int__row", w);
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var ICON_PAUSE = '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="3" y="2" width="3.5" height="12" rx="1" fill="currentColor"/><rect x="9.5" y="2" width="3.5" height="12" rx="1" fill="currentColor"/></svg>';
    var ICON_PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11a.8.8 0 0 0 1.2.7l9-5.5a.8.8 0 0 0 0-1.4l-9-5.5A.8.8 0 0 0 4 2.5z" fill="currentColor"/></svg>';
    function set(paused) {
      w.classList.toggle("is-paused", paused);
      /* the icon shows what the button does next; the text says it too */
      btn.innerHTML = (paused ? ICON_PLAY : ICON_PAUSE) + (paused ? "Play animation" : "Pause animation");
    }
    btn.addEventListener("click", function () { set(!w.classList.contains("is-paused")); });
    if (reduce) { set(true); btn.hidden = true; return; }

    function copy(li) {
      var c = li.cloneNode(true);
      c.setAttribute("aria-hidden", "true");
      c.classList.add("is-clone");
      $$("a", c).forEach(function (a) { a.tabIndex = -1; });
      return c;
    }
    rows.forEach(function (row) {
      var items = $$("li", row), first = items[0];
      var setWidth = row.scrollWidth;
      var sets = Math.max(1, Math.ceil(wall.clientWidth / setWidth));
      for (var k = 0; k < sets; k++) items.forEach(function (li) { row.insertBefore(copy(li), first); });
      for (k = 0; k <= sets; k++) items.forEach(function (li) { row.appendChild(copy(li)); });
      var gap = first.offsetLeft - first.previousElementSibling.offsetLeft - first.previousElementSibling.offsetWidth;
      row.style.setProperty("--set", (setWidth + gap) + "px");
      row.style.setProperty("--start", -first.offsetLeft + "px");
    });

    /* Keyboard: hold the rows still and put the focused link in the centre */
    function centre(a) {
      var row = a.closest(".ac-int__row");
      /* use the tile's open width: the name may still be sliding open */
      var name = $(".ac-int__name", a);
      var margin = parseFloat(getComputedStyle(name).marginLeft) || 0;
      var open = a.offsetWidth - name.offsetWidth - margin + name.scrollWidth + 10;
      var x = wall.clientWidth / 2 - (a.parentNode.offsetLeft + open / 2);
      row.style.transform = "translateX(" + x + "px)";
    }
    wall.addEventListener("focusin", function (e) {
      var a = e.target.closest("a");
      if (!a || w.classList.contains("is-paused")) return;
      rows.forEach(function (r) {
        /* keep each row where the animation had it, so nothing jumps */
        r.style.transform = getComputedStyle(r).transform;
      });
      wall.classList.add("is-focus");
      requestAnimationFrame(function () { centre(a); });
    });
    wall.addEventListener("focusout", function (e) {
      if (wall.contains(e.relatedTarget)) return;
      wall.classList.remove("is-focus");
      rows.forEach(function (r) { r.style.transform = ""; });
    });
    w.classList.add("is-ready");
    set(false);
  });
  /* Customer stories slider: a row you can scroll, swipe or page with the arrows.
     It moves one card every 5 seconds; hover, focus or touch stop it, the button
     pauses it for good, and reduced motion starts it paused (WCAG 2.2.2). */
  $$("[data-ac-stories]").forEach(function (w) {
    var track = $(".ac-stories__track", w), cards = $$(".ac-story", w);
    var prev = $("[data-ac-stories-prev]", w), next = $("[data-ac-stories-next]", w);
    var status = $(".ac-stories__status", w), announce = false, t = null;
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    var toggle = $("[data-ac-stories-pause]", w), timer = null, userPaused = reduce.matches;
    function step() {
      var gap = parseFloat(getComputedStyle(track).columnGap) || 0;
      return cards[0].getBoundingClientRect().width + gap;
    }
    function visible() {
      var r = track.getBoundingClientRect(), first = -1, last = -1;
      cards.forEach(function (c, k) {
        var b = c.getBoundingClientRect();
        if (b.left >= r.left - 2 && b.right <= r.right + 2) { if (first < 0) first = k; last = k; }
      });
      if (first < 0) { first = last = Math.round(track.scrollLeft / step()); }
      return [first, last];
    }
    function set(btn, off) {
      /* aria-disabled, not disabled, so a focused button keeps focus at the end */
      btn.setAttribute("aria-disabled", String(off));
    }
    function update() {
      var max = track.scrollWidth - track.clientWidth - 2;
      set(prev, track.scrollLeft <= 2);
      set(next, track.scrollLeft >= max);
      if (announce) {
        var v = visible(), n = cards.length;
        status.textContent = v[0] === v[1] ? "Story " + (v[0] + 1) + " of " + n
          : "Stories " + (v[0] + 1) + " to " + (v[1] + 1) + " of " + n;
        announce = false;
      }
    }
    function go(dir, btn) {
      if (btn.getAttribute("aria-disabled") === "true") return;
      var v = visible(), per = Math.max(1, v[1] - v[0] + 1);
      announce = true;
      track.scrollBy({ left: dir * per * step(), behavior: reduce.matches ? "auto" : "smooth" });
      if (reduce.matches) update();
    }
    prev.addEventListener("click", function () { go(-1, prev); });
    next.addEventListener("click", function () { go(1, next); });
    track.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(update, 80); }, { passive: true });
    /* a card reached with Tab slides fully into view */
    track.addEventListener("focusin", function (e) {
      var c = e.target.closest(".ac-story");
      if (c) c.scrollIntoView({ block: "nearest", inline: "nearest", behavior: reduce.matches ? "auto" : "smooth" });
    });
    function max() { return track.scrollWidth - track.clientWidth - 2; }
    function advance() {
      if (track.scrollLeft >= max()) track.scrollTo({ left: 0, behavior: "smooth" });
      else track.scrollBy({ left: step(), behavior: "smooth" });
    }
    function play() {
      if (timer || userPaused || document.hidden) return;
      status.setAttribute("aria-live", "off");
      timer = setInterval(advance, 5000);
    }
    function stop() { clearInterval(timer); timer = null; status.setAttribute("aria-live", "polite"); }
    function label() {
      toggle.setAttribute("aria-label", userPaused ? "Play slides" : "Pause slides");
      $(".ac-stories__pause-text", toggle).textContent = userPaused ? "Play" : "Pause";
      toggle.classList.toggle("is-paused", userPaused);
    }
    toggle.addEventListener("click", function () { userPaused = !userPaused; label(); userPaused ? stop() : play(); });
    w.addEventListener("mouseenter", stop);
    w.addEventListener("mouseleave", play);
    w.addEventListener("focusin", stop);
    w.addEventListener("focusout", function (e) { if (!w.contains(e.relatedTarget)) play(); });
    track.addEventListener("touchstart", stop, { passive: true });
    track.addEventListener("touchend", function () { setTimeout(play, 3000); }, { passive: true });
    document.addEventListener("visibilitychange", function () { document.hidden ? stop() : play(); });
    reduce.addEventListener("change", function () { if (reduce.matches) { userPaused = true; label(); stop(); } });
    /* drag with the mouse (touch screens already swipe natively) */
    var down = null, moved = false;
    track.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      down = { x: e.clientX, left: track.scrollLeft }; moved = false;
    });
    window.addEventListener("pointermove", function (e) {
      if (!down) return;
      var dx = e.clientX - down.x;
      if (!moved && Math.abs(dx) > 5) { moved = true; stop(); track.classList.add("is-dragging"); }
      if (moved) { e.preventDefault(); track.scrollLeft = down.left - dx; }
    });
    window.addEventListener("pointerup", function () {
      if (!down) return;
      down = null;
      if (!moved) return;
      var start = track.scrollLeft;
      track.classList.remove("is-dragging");
      /* snap to the nearest card from where it was let go */
      var k = Math.round(start / step());
      track.scrollLeft = start;
      track.scrollTo({ left: k * step(), behavior: reduce.matches ? "auto" : "smooth" });
    });
    /* a drag is not a click: don't open the card that was dragged */
    track.addEventListener("click", function (e) {
      if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; }
    }, true);
    track.addEventListener("dragstart", function (e) { e.preventDefault(); });
    label();
    play();
    window.addEventListener("resize", update);
    update();
  });
})();
