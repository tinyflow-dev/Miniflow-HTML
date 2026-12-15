/* ==========================================================================
   Miniflow: hover animations (letter roll + icon swap).

   [data-roll] on a link or button:
     - its label is split into one span per letter (--i = index, --n = count),
       so each letter rolls up on hover and a copy rolls in from below;
     - any icon directly inside it is doubled, so the current icon slides out
       while the copy slides in ([data-swap="diagonal"] moves it up-right,
       [data-swap="up"] straight up).
   The label is the first non-empty text node, or an element marked
   [data-roll-label]. The logo wordmark (.logo__word) is split the same way.

   All motion lives in CSS. Screen readers get the plain text through a
   visually hidden copy. Without JavaScript everything shows as normal text.
   ========================================================================== */
(function () {
  'use strict';

  /** True when the element already gets its accessible name from aria-label(ledby). */
  function hasOwnName(el) {
    var owner = el.closest('[data-roll]');
    return !!owner && (owner.hasAttribute('aria-label') || owner.hasAttribute('aria-labelledby'));
  }

  /**
   * Fill `target` with letter spans for `text`. The letters are aria-hidden so
   * screen readers never spell the word out; they read a visually hidden copy
   * of the text instead (skipped when the element has its own aria-label).
   */
  function render(target, text) {
    var chars = Array.from(text);

    var roll = document.createElement('span');
    roll.className = 'roll';
    roll.setAttribute('aria-hidden', 'true');
    roll.style.setProperty('--n', chars.length);

    chars.forEach(function (ch, i) {
      var span = document.createElement('span');
      span.className = 'roll__char';
      span.style.setProperty('--i', i);
      span.textContent = ch;
      roll.appendChild(span);
    });

    target.textContent = '';
    if (!hasOwnName(target)) {
      var srText = document.createElement('span');
      srText.className = 'u-sr';
      srText.textContent = text;
      target.appendChild(srText);
    }
    target.appendChild(roll);
  }

  /** Double an icon so one copy can slide out while the other slides in. */
  function swapIcon(svg, direction) {
    var box = svg.getBoundingClientRect();
    var swap = document.createElement('span');
    swap.className = 'swap' + (direction ? ' swap--' + direction : '');
    swap.setAttribute('aria-hidden', 'true');
    swap.style.width = box.width + 'px';
    swap.style.height = box.height + 'px';

    var next = svg.cloneNode(true);
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    next.setAttribute('aria-hidden', 'true');
    next.setAttribute('focusable', 'false');
    next.removeAttribute('id');
    svg.parentNode.insertBefore(swap, svg);
    svg.classList.add('swap__icon', 'swap__icon--current');
    next.classList.add('swap__icon', 'swap__icon--next');
    swap.appendChild(svg);
    swap.appendChild(next);
  }

  document.querySelectorAll('[data-roll]').forEach(function (el) {
    // Label
    var label = el.querySelector('[data-roll-label]');
    if (!label) {
      var node = Array.from(el.childNodes).find(function (n) {
        return n.nodeType === Node.TEXT_NODE && n.textContent.trim();
      });
      if (node) {
        label = document.createElement('span');
        el.replaceChild(label, node);
        label.textContent = node.textContent.trim();
      }
    }
    if (label) {
      label.classList.add('roll-label');
      render(label, label.textContent.trim());
    }

    // Icons (not the logo mark, which has its own animation)
    Array.from(el.children).forEach(function (child) {
      if (child.tagName.toLowerCase() === 'svg' && !child.classList.contains('logo__mark')) {
        swapIcon(child, el.dataset.swap);
      }
    });
  });

  // Logo wordmark: "mini" and "flow" keep their colours but share one letter count
  document.querySelectorAll('.logo__word').forEach(function (word) {
    var n = 0;
    Array.from(word.children).forEach(function (part) {
      var chars = Array.from(part.textContent);
      part.textContent = '';
      chars.forEach(function (ch) {
        var span = document.createElement('span');
        span.className = 'roll__char';
        span.style.setProperty('--i', n++);
        span.textContent = ch;
        part.appendChild(span);
      });
    });
    word.classList.add('roll');
    word.style.setProperty('--n', n);
  });

  // Let other scripts change a rolled label, e.g. "Copy email" → "Copied!"
  window.mfRoll = { setText: render };
})();
