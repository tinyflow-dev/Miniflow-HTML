/* Miniflow: video reviews (reviews.html and the homepage)
   Each .vreview has data-youtube set to the client's YouTube link (any form:
   watch?v=, youtu.be/, /shorts/ or /embed/). The card shows the video's
   thumbnail with a play button. Pressing play opens the video in a modal
   (a <dialog>): Esc, the close button or a click outside closes it, the video
   stops, and focus goes back to the play button. The YouTube player only loads
   when the modal opens, from youtube-nocookie.com.
   YouTube only plays embeds that say which site they are on (error 153
   otherwise), so on a page opened as a file or in an editor preview the modal
   shows a link to the video on YouTube instead. With no link yet, pressing
   play shows a short note. */
(function () {
  var boxes = document.querySelectorAll('.vreview');
  if (!boxes.length) return;

  function idOf(url) {
    var m = String(url || '').match(/(?:youtu\.be\/|[?&]v=|\/(?:embed|shorts|live)\/)([\w-]{11})/);
    return m ? m[1] : '';
  }

  var onSite = /^https?:$/.test(location.protocol);
  var modal, stage, heading;

  function build() {
    modal = document.createElement('dialog');
    modal.className = 'vmodal';
    modal.setAttribute('aria-labelledby', 'vmodal-title');
    modal.innerHTML =
      '<div class="vmodal__panel">' +
        '<div class="vmodal__bar">' +
          '<h2 class="vmodal__title" id="vmodal-title"></h2>' +
          '<button class="vmodal__close" type="button" aria-label="Close video">' +
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>' +
          '</button>' +
        '</div>' +
        '<div class="vmodal__stage"></div>' +
      '</div>';
    document.body.appendChild(modal);
    stage = modal.querySelector('.vmodal__stage');
    heading = modal.querySelector('.vmodal__title');

    modal.querySelector('.vmodal__close').addEventListener('click', function () { modal.close(); });
    // a click on the dark backdrop (outside the panel) closes it
    modal.addEventListener('click', function (e) { if (e.target === modal) modal.close(); });
    // removing the player stops the video
    modal.addEventListener('close', function () {
      stage.innerHTML = '';
      document.documentElement.classList.remove('vmodal-open');
    });
  }

  function open(id, title) {
    if (!modal) build();
    heading.textContent = title;
    stage.innerHTML = '';
    if (onSite) {
      var frame = document.createElement('iframe');
      frame.src = 'https://www.youtube-nocookie.com/embed/' + id +
        '?autoplay=1&rel=0&playsinline=1&origin=' + encodeURIComponent(location.origin);
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.title = title;
      frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      frame.allowFullscreen = true;
      stage.appendChild(frame);
    } else {
      stage.innerHTML =
        '<p class="vmodal__offline">The video plays here on the live site. ' +
        '<a href="https://www.youtube.com/watch?v=' + id + '" target="_blank" rel="noopener">Watch it on YouTube<span class="u-sr"> (opens in a new tab)</span></a></p>';
    }
    document.documentElement.classList.add('vmodal-open');
    modal.showModal();
  }

  boxes.forEach(function (box) {
    var id = idOf(box.getAttribute('data-youtube'));
    var btn = box.querySelector('.vreview__play');
    var story = box.closest('.story');
    var link = story && story.querySelector('[data-vreview-link]');
    var title = box.getAttribute('data-title') || 'Video review';

    if (id) {
      box.querySelector('.vreview__poster').style.setProperty('--thumb', 'url(https://i.ytimg.com/vi/' + id + '/hqdefault.jpg)');
      btn.setAttribute('aria-haspopup', 'dialog');
      if (link) link.href = 'https://www.youtube.com/watch?v=' + id;
    }

    btn.addEventListener('click', function () {
      if (id) { open(id, title); return; }
      if (!box.querySelector('.vreview__note')) {
        var note = document.createElement('p');
        note.className = 'vreview__note';
        note.setAttribute('role', 'status');
        note.textContent = 'Demo: add the client’s YouTube link and the video plays here.';
        box.appendChild(note);
      }
    });
  });
})();
