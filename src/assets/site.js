/* Motion from the Juice direction, unchanged in behavior; plus working arrow controls. */
(function () {
  // ---- Arrow controls (work at any motion setting) ----
  function bindStepper(prevBtn, nextBtn, items, onChange) {
    if (!prevBtn || !nextBtn || !items.length) return;
    var i = 0;
    function go(n) {
      i = (n + items.length) % items.length;
      items.forEach(function (el, k) { el.classList.toggle('is-current', k === i); });
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      items[i].scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest', inline: 'nearest' });
      if (items[i].tagName === 'A') items[i].focus({ preventScroll: true });
      if (onChange) onChange(i);
    }
    prevBtn.addEventListener('click', function () { go(i - 1); });
    nextBtn.addEventListener('click', function () { go(i + 1); });
  }

  var workSection = document.getElementById('work');
  if (workSection) {
    var cells = Array.prototype.slice.call(workSection.querySelectorAll('.work-cell'));
    var count = workSection.querySelector('.section-count');
    bindStepper(workSection.querySelector('.ring-btn.prev'), workSection.querySelector('.ring-btn.next'), cells, function (i) {
      if (count) count.textContent = (i + 1) + ' / ' + cells.length;
    });
  }
  var expSection = document.getElementById('expertise');
  if (expSection) {
    bindStepper(expSection.querySelector('.ring-btn.prev'), expSection.querySelector('.ring-btn.next'),
      Array.prototype.slice.call(expSection.querySelectorAll('.expertise-row')));
  }

  // ---- Motion ----
  var reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reducedMotion) return;

  document.documentElement.classList.add('js-ready');

  window.requestAnimationFrame(function () {
    var header = document.querySelector('.site-header');
    var line1 = document.querySelector('[data-hero-line="1"]');
    var line2 = document.querySelector('[data-hero-line="2"]');
    var portrait = document.querySelector('.portrait-slot');
    var copyGroups = document.querySelectorAll('.hero-copy-group');

    if (header) header.classList.add('is-visible');
    setTimeout(function () { if (line1) line1.classList.add('is-visible'); }, 150);
    setTimeout(function () { if (line2) line2.classList.add('is-visible'); }, 290);
    setTimeout(function () {
      if (portrait) portrait.classList.add('is-visible');
      copyGroups.forEach(function (el) { el.classList.add('is-visible'); });
    }, 700);
  });

  // Scroll-linked frame reveal (opacity 0.45 -> 1, scale 1.04 -> 1)
  var storefrontInner = document.getElementById('storefront-scroll-target');
  var storefrontFrame = storefrontInner ? storefrontInner.closest('.storefront-frame') : null;

  function updateStorefrontScroll() {
    if (!storefrontInner || !storefrontFrame) return;
    var rect = storefrontFrame.getBoundingClientRect();
    var vh = window.innerHeight || 900;
    var progress = Math.min(1, Math.max(0, (vh - rect.top) / (vh + rect.height * 0.35)));
    storefrontInner.style.opacity = (0.75 + progress * 0.25).toFixed(3);
    storefrontInner.style.transform = 'scale(' + (1.04 - progress * 0.04).toFixed(4) + ')';
  }

  if (storefrontInner && storefrontFrame) {
    updateStorefrontScroll();
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (!ticking) {
        window.requestAnimationFrame(function () { updateStorefrontScroll(); ticking = false; });
        ticking = true;
      }
    }, { passive: true });
  }

  if ('IntersectionObserver' in window) {
    var workGrid = document.querySelector('.work-grid');
    if (workGrid) {
      var workObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            workGrid.querySelectorAll('.work-cell').forEach(function (cell, index) {
              setTimeout(function () { cell.classList.add('is-visible'); }, index * 90);
            });
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12 });
      workObserver.observe(workGrid);
    }

    var rows = document.querySelectorAll('.expertise-row');
    if (rows.length) {
      var rowObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15 });
      rows.forEach(function (row) { rowObserver.observe(row); });
    }

    var footerSig = document.getElementById('footer-signature-line');
    if (footerSig) {
      var sigObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            footerSig.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1 });
      sigObserver.observe(footerSig);
    }
  } else {
    document.documentElement.classList.remove('js-ready');
  }
})();

// Compact the sticky header once the page scrolls
(function () {
  var header = document.querySelector('.site-header');
  if (!header) return;
  var set = function () { header.classList.toggle('is-scrolled', window.scrollY > 12); };
  set();
  window.addEventListener('scroll', set, { passive: true });
})();

// Document viewers: arrows, keyboard and swipe page through each report
(function () {
  document.querySelectorAll('.doc-viewer').forEach(function (v) {
    var track = v.querySelector('.doc-track');
    var pages = track.children.length;
    var cur = v.querySelector('.doc-cur');
    var prev = v.querySelector('.doc-prev');
    var next = v.querySelector('.doc-next');
    var index = function () { return Math.round(track.scrollLeft / track.clientWidth); };
    var update = function () {
      var i = index();
      cur.textContent = i + 1;
      prev.disabled = i === 0;
      next.disabled = i === pages - 1;
    };
    var go = function (d) { track.scrollTo({ left: (index() + d) * track.clientWidth }); };
    prev.addEventListener('click', function () { go(-1); });
    next.addEventListener('click', function () { go(1); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    });
    var t;
    track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(update, 60); }, { passive: true });
    window.addEventListener('resize', update);
    update();
  });
})();

// Contact dialog: "Discuss a collaboration" opens a short form that is emailed to Jaime
(function () {
  var dlg = document.getElementById('contact-dialog');
  if (!dlg || typeof dlg.showModal !== 'function') return; // without <dialog> support the link falls back to the footer contact
  var form = dlg.querySelector('form');
  var send = form.querySelector('.contact-send');
  var summary = form.querySelector('.contact-error-summary');
  var toast = document.querySelector('.contact-toast');
  var ENDPOINT = 'https://formsubmit.co/ajax/jaime@storefrontmastery.com';
  var opener = null;
  var fields = {
    name: function (v) { return v.trim().length > 0; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.trim()); },
    message: function (v) { return v.trim().length > 0; }
  };
  function check(el) {
    var ok = fields[el.name](el.value);
    el.setAttribute('aria-invalid', ok ? 'false' : 'true');
    el.parentNode.querySelector('.field-error').hidden = ok;
    return ok;
  }
  Object.keys(fields).forEach(function (n) {
    var el = form.elements[n];
    el.addEventListener('blur', function () { if (el.value || el.getAttribute('aria-invalid')) check(el); });
    el.addEventListener('input', function () { if (el.getAttribute('aria-invalid') === 'true') check(el); });
  });
  document.querySelectorAll('[data-open-contact]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      opener = a;
      summary.hidden = true;
      dlg.showModal();
      form.elements.name.focus();
    });
  });
  dlg.querySelectorAll('[data-close-contact]').forEach(function (b) {
    b.addEventListener('click', function () { dlg.close(); });
  });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('close', function () { if (opener) opener.focus(); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bad = Object.keys(fields).filter(function (n) { return !check(form.elements[n]); });
    if (bad.length) {
      summary.innerHTML = 'Please fix ' + (bad.length === 1 ? 'one field' : bad.length + ' fields') + ': ' +
        bad.map(function (n) { return '<a href="#" data-field="' + n + '">' + n + '</a>'; }).join(', ') + '.';
      summary.hidden = false;
      summary.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('click', function (ev) { ev.preventDefault(); form.elements[a.dataset.field].focus(); });
      });
      summary.focus();
      return;
    }
    if (form.elements._honey.value) { dlg.close(); return; }
    send.disabled = true;
    send.textContent = 'Sending…';
    fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({
        name: form.elements.name.value.trim(),
        email: form.elements.email.value.trim(),
        message: form.elements.message.value.trim(),
        _subject: 'izurietavarea.com: collaboration note from ' + form.elements.name.value.trim(),
        _replyto: form.elements.email.value.trim(),
        _template: 'table',
        _captcha: 'false'
      })
    }).then(function (r) {
      if (!r.ok) throw new Error('send failed');
      return r.json();
    }).then(function (j) {
      if (j && (j.success === false || j.success === 'false')) throw new Error('send failed');
      form.reset();
      Object.keys(fields).forEach(function (n) { form.elements[n].removeAttribute('aria-invalid'); });
      dlg.close();
      toast.hidden = false;
      setTimeout(function () { toast.hidden = true; }, 4000);
    }).catch(function () {
      summary.innerHTML = 'The note could not be sent. Please try again, or email <a href="mailto:jaime@storefrontmastery.com">jaime@storefrontmastery.com</a>. What you wrote is still here.';
      summary.hidden = false;
      summary.focus();
    }).then(function () {
      send.disabled = false;
      send.textContent = 'Send';
    });
  });
})();
