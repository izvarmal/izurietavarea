// Motion layer: page transitions, scroll-tied motion, cursor, lightbox, small feedback.
// Everything here is optional: without it, or with reduced motion, the site works the same.
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  // ---- Page transitions: the clicked project image grows into the case page's lead image ----
  document.addEventListener('click', function (e) {
    var card = e.target.closest && e.target.closest('.cv-card.is-center');
    if (!card) return;
    var img = card.querySelector('img');
    if (img) img.style.viewTransitionName = 'case-hero';
  }, true);
  window.addEventListener('pageshow', function () {
    document.querySelectorAll('.cv-card img').forEach(function (i) { i.style.viewTransitionName = ''; });
  });

  // ---- Lightbox: case-page images open full screen ----
  var shots = Array.prototype.slice.call(document.querySelectorAll('.case-main .frame-figure img, .case-main .row-figure img, .ee-slide img'));
  if (shots.length) {
    var box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', 'Image viewer');
    box.hidden = true;
    box.innerHTML = '<button class="lb-close" aria-label="Close">&times;</button>' +
      '<button class="lb-prev" aria-label="Previous image">&#8592;</button>' +
      '<figure class="lb-figure"><img alt=""><figcaption class="frame-label"></figcaption></figure>' +
      '<button class="lb-next" aria-label="Next image">&#8594;</button>';
    document.body.appendChild(box);
    var bImg = box.querySelector('img'), bCap = box.querySelector('figcaption');
    var at = 0, opener = null;
    var biggest = function (img) {
      var set = (img.getAttribute('srcset') || '').split(',').map(function (s) { return s.trim().split(' ')[0]; }).filter(Boolean);
      return set.length ? set[set.length - 1] : img.currentSrc || img.src;
    };
    var show = function (k) {
      at = (k + shots.length) % shots.length;
      var src = shots[at];
      bImg.src = biggest(src);
      bImg.alt = src.alt;
      var cap = src.closest('figure').querySelector('figcaption');
      bCap.textContent = cap ? cap.textContent : '';
      box.querySelector('.lb-prev').hidden = box.querySelector('.lb-next').hidden = shots.length < 2;
    };
    var open = function (k) {
      opener = document.activeElement;
      var ct = document.querySelector('.cursor-tag'); if (ct) ct.classList.remove('on');
      show(k);
      box.hidden = false;
      document.documentElement.classList.add('lb-open');
      requestAnimationFrame(function () { box.classList.add('is-open'); });
      box.querySelector('.lb-close').focus();
    };
    var close = function () {
      box.classList.remove('is-open');
      document.documentElement.classList.remove('lb-open');
      setTimeout(function () { box.hidden = true; }, reduce ? 0 : 250);
      if (opener) opener.focus();
    };
    shots.forEach(function (img, k) {
      img.classList.add('zoomable');
      img.tabIndex = 0;
      img.setAttribute('role', 'button');
      img.setAttribute('aria-label', 'Enlarge: ' + (img.alt || 'image'));
      img.addEventListener('click', function () { open(k); });
      img.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(k); } });
    });
    box.querySelector('.lb-close').addEventListener('click', close);
    box.querySelector('.lb-prev').addEventListener('click', function () { show(at - 1); });
    box.querySelector('.lb-next').addEventListener('click', function () { show(at + 1); });
    box.addEventListener('click', function (e) { if (e.target === box) close(); });
    document.addEventListener('keydown', function (e) {
      if (box.hidden) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowRight') show(at + 1);
      if (e.key === 'ArrowLeft') show(at - 1);
      if (e.key === 'Tab') {
        var f = Array.prototype.slice.call(box.querySelectorAll('button:not([hidden])'));
        var i = f.indexOf(document.activeElement);
        e.preventDefault();
        f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
      }
    });
  }

  // ---- Cursor tag: a small label that follows the pointer over things you can open ----
  if (fine && !reduce) {
    var tag = document.createElement('div');
    tag.className = 'cursor-tag';
    tag.setAttribute('aria-hidden', 'true');
    document.body.appendChild(tag);
    var tx = 0, ty = 0, cx = 0, cy = 0, live = false;
    var loop = function () {
      cx += (tx - cx) * 0.22; cy += (ty - cy) * 0.22;
      tag.style.transform = 'translate(' + cx + 'px,' + cy + 'px)';
      if (live) requestAnimationFrame(loop);
    };
    document.addEventListener('mousemove', function (e) {
      tx = e.clientX + 16; ty = e.clientY + 16;
      var t = e.target.closest && e.target.closest('.cv-card, .zoomable');
      var label = '';
      if (t && t.classList.contains('zoomable')) label = 'Enlarge';
      else if (t && t.classList.contains('is-center')) label = t.dataset.cursor || 'View case';
      else if (t) label = 'Bring forward';
      if (label) {
        tag.textContent = label;
        if (!tag.classList.contains('on')) { cx = tx; cy = ty; }
        tag.classList.add('on');
        if (!live) { live = true; loop(); }
      } else {
        tag.classList.remove('on');
        live = false;
      }
    });

    // Magnetic ring arrows
    document.querySelectorAll('.ring-btn').forEach(function (b) {
      b.addEventListener('mousemove', function (e) {
        var r = b.getBoundingClientRect();
        var dx = (e.clientX - r.left - r.width / 2) / r.width, dy = (e.clientY - r.top - r.height / 2) / r.height;
        b.style.transform = 'translate(' + (dx * 10) + 'px,' + (dy * 10) + 'px)';
      });
      b.addEventListener('mouseleave', function () { b.style.transform = ''; });
    });
  }

  // ---- Carousel counter rolls instead of jumping ----
  var count = document.querySelector('#work .section-count');
  if (count && !reduce && 'MutationObserver' in window) {
    var last = count.textContent;
    new MutationObserver(function () {
      if (count.textContent === last) return;
      last = count.textContent;
      count.classList.remove('roll'); void count.offsetWidth; count.classList.add('roll');
    }).observe(count, { childList: true, characterData: true, subtree: true });
  }

  if (reduce || !window.gsap || !window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);

  // ---- Section hand-offs and parallax on the full-width photos ----
  document.querySelectorAll('.photo-bleed').forEach(function (f) {
    var img = f.querySelector('.bleed-img');
    gsap.fromTo(f, { clipPath: 'inset(6% 5% 6% 5%)' }, {
      clipPath: 'inset(0% 0% 0% 0%)', ease: 'none',
      scrollTrigger: { trigger: f, start: 'top 92%', end: 'top 30%', scrub: 0.6 }
    });
    if (img) {
      gsap.fromTo(img, { yPercent: -5, scale: 1.1 }, {
        yPercent: 5, scale: 1.1, ease: 'none',
        scrollTrigger: { trigger: f, start: 'top bottom', end: 'bottom top', scrub: true }
      });
    }
    var cap = f.querySelector('.bleed-bottom');
    if (cap) {
      gsap.fromTo(cap, { y: 40, opacity: 0 }, {
        y: 0, opacity: 1, ease: 'none',
        scrollTrigger: { trigger: f, start: 'top 70%', end: 'top 25%', scrub: 0.6 }
      });
    }
  });

  // Case-page lead image settles in as the page arrives
  document.querySelectorAll('.case-main .storefront-frame .frame-figure img').forEach(function (img) {
    gsap.fromTo(img, { scale: 1.06 }, {
      scale: 1, ease: 'none',
      scrollTrigger: { trigger: img, start: 'top bottom', end: 'bottom top', scrub: true }
    });
  });

  // ---- Headings move with the scroll as their section arrives ----
  gsap.utils.toArray('.fit-heading, .about-heading, .contact-heading, .collaboration-statement').forEach(function (h) {
    gsap.fromTo(h, { y: 48, opacity: 0.15 }, {
      y: 0, opacity: 1, ease: 'none',
      scrollTrigger: { trigger: h, start: 'top 92%', end: 'top 55%', scrub: 0.5 }
    });
  });

  // Where I fit: each row's rule draws across, then its text follows
  gsap.utils.toArray('.fit-row').forEach(function (row) {
    gsap.fromTo(row, { '--draw': 0 }, {
      '--draw': 1, ease: 'none',
      scrollTrigger: { trigger: row, start: 'top 90%', end: 'top 60%', scrub: 0.5 }
    });
    gsap.fromTo(row.children, { y: 24, opacity: 0 }, {
      y: 0, opacity: 1, stagger: 0.08, ease: 'none',
      scrollTrigger: { trigger: row, start: 'top 85%', end: 'top 55%', scrub: 0.5 }
    });
  });

  // About gallery: photos rise at slightly different speeds
  gsap.utils.toArray('.about-gallery .stage-card').forEach(function (c, k) {
    gsap.fromTo(c, { y: 30 + (k % 3) * 18 }, {
      y: 0, ease: 'none',
      scrollTrigger: { trigger: c, start: 'top bottom', end: 'top 45%', scrub: 0.6 }
    });
  });

  // Map: the places light up one after another
  var dots = document.querySelectorAll('.work-map .map-dot circle:first-of-type');
  if (dots.length) {
    gsap.from(dots, {
      scale: 0, transformOrigin: '50% 50%', duration: 0.5, ease: 'back.out(3)', stagger: 0.035,
      scrollTrigger: { trigger: dots[0].ownerSVGElement, start: 'top 80%' }
    });
  }
})();
