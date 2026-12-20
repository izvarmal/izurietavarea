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

  // Selected work carousel: center card large, neighbors smaller; loops forever
  document.querySelectorAll('.cv-stage').forEach(function (stage) {
    var section = stage.closest('[data-carousel]') || document.getElementById('work');
    var cards = Array.prototype.slice.call(stage.querySelectorAll('.cv-card'));
    var dots = Array.prototype.slice.call(section.querySelectorAll('.cv-dot'));
    var count = section.querySelector('.section-count');
    var n = cards.length, cur = 0;
    stage.classList.add('cv-on');
    var rel = function (k) { var d = k - cur; if (d > n / 2) d -= n; if (d < -n / 2) d += n; return d; };
    var render = function () {
      var narrow = window.innerWidth < 760;
      cards.forEach(function (c, k) {
        var d = rel(k), a = Math.abs(d), sx = narrow ? 70 : 62;
        var scale = a === 0 ? 1 : a === 1 ? 0.72 : 0.52;
        var x = d === 0 ? 0 : (d > 0 ? 1 : -1) * (a === 1 ? sx : sx * 1.75);
        c.style.transform = 'translateX(' + x + '%) scale(' + scale + ')';
        c.style.transformOrigin = d < 0 ? 'right top' : d > 0 ? 'left top' : 'center top';
        c.style.opacity = a === 0 ? 1 : a === 1 ? 0.55 : a === 2 ? 0.22 : 0;
        c.style.zIndex = 10 - a;
        c.style.pointerEvents = a > 2 ? 'none' : 'auto';
        c.classList.toggle('is-center', d === 0);
        c.tabIndex = d === 0 ? 0 : -1;
        c.setAttribute('aria-hidden', d === 0 ? 'false' : 'true');
      });
      dots.forEach(function (t, k) { t.classList.toggle('on', k === cur); });
      if (count) count.textContent = (cur + 1) + ' / ' + n;
      stage.style.height = (cards[cur].offsetHeight + 16) + 'px';
    };
    var go = function (k) { cur = (k + n) % n; render(); };
    section.querySelector('.ring-btn.prev').addEventListener('click', function () { go(cur - 1); });
    section.querySelector('.ring-btn.next').addEventListener('click', function () { go(cur + 1); });
    dots.forEach(function (t) { t.addEventListener('click', function () { go(+t.dataset.i); }); });
    cards.forEach(function (c, k) { c.addEventListener('click', function (e) { if (k !== cur) { e.preventDefault(); go(k); } }); });
    stage.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(cur + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(cur - 1); }
    });
    var x0 = null;
    stage.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1));
      x0 = null;
    });
    window.addEventListener('resize', render);
    render();
  });

  // ---- First screen: size the portrait so name, portrait, role and tagline fit the window ----
  var fold = document.querySelector('.hero-fold');
  function fitFold() {
    if (!fold) return;
    var bar = document.querySelector('.footer-bar');
    var barH = bar ? bar.getBoundingClientRect().height : 0;
    var top = fold.getBoundingClientRect().top + window.scrollY;
    var target = window.innerHeight - top - barH - 8;
    fold.style.height = 'auto';
    fold.style.setProperty('--ph', '300px');
    var natural = fold.getBoundingClientRect().height;
    var ph = Math.max(110, Math.min(620, 300 - (natural - target)));
    fold.style.setProperty('--ph', ph + 'px');
    fold.style.height = Math.max(target, fold.scrollHeight) + 'px';
  }
  if (fold) {
    fitFold();
    window.addEventListener('resize', fitFold);
    window.addEventListener('load', fitFold);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitFold);
  }

  // ---- Hero quote: appears once it scrolls into view ----
  var quote = document.querySelector('.hero-quote');
  if (quote) {
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries, o) {
        entries.forEach(function (e) { if (e.isIntersecting) { quote.classList.add('is-in'); o.disconnect(); } });
      }, { threshold: 0.35 }).observe(quote);
    } else {
      quote.classList.add('is-in');
    }
  }

  // ---- Work map: a note per place, and an enlarged New Jersey ----
  var mapFig = document.getElementById('work-map-figure');
  if (mapFig) (function () {
    var SRL = '<a href="https://storefrontleague.com" target="_blank" rel="noopener">Storefront Renaissance League</a>';
    var NOTES = {
      'Merced': 'Designed the Downtown Storefront Upgrade Program',
      'Santa Ana': 'Ran an Experience Strategy Lab',
      'Kansas City': 'Charrette and Idea Factory',
      'Corsicana': 'Storefront strategy with the ' + SRL,
      'Rochester': 'Experience strategy and storefront upgrades',
      'Grand Rapids': 'Experience Design Lab',
      'Jamestown': 'Experience strategy and Idea Factory',
      'Panama City': 'Design guidelines',
      'Arcadia': 'Idea Factory',
      'New Brunswick': 'Idea Factory and storefront upgrades',
      'Montclair': 'Marketing plan. My home base.',
      'East Orange': 'Storefront upgrades',
      'Trenton': 'Storefront upgrades',
      'Perth Amboy': 'Sign and storefront code refresh; capacity-building workshops',
      'Belvidere': 'Idea Factory',
      'Bound Brook': 'Idea Factory and marketing workshops',
      'Plainfield': 'Idea Factory and storefront upgrades',
      'Fair Lawn': 'Storefront upgrade program',
      'Kearny': 'Retail component of the five-year plan; designed the UEZ Storefront Upgrade Program',
      'Flemington': 'Storefront upgrade consultations',
      'South Orange': 'Idea Factory for Seton Village',
      'Metuchen': 'Experience Strategy Workshop and storefront upgrades',
      'Atlantic City': 'Experience Strategy Workshops and storefront upgrades',
      'Highland Park': 'Storefront upgrades',
      'Runnemede': 'Experience Design Workshop'
    };
    var NS = 'http://www.w3.org/2000/svg';
    var us = mapFig.querySelector('.work-map');
    var njBox = mapFig.querySelector('.work-map-nj');
    var tip = mapFig.querySelector('.map-tip');
    var closeBtn = mapFig.querySelector('.nj-close');
    var hint = mapFig.querySelector('.map-hint-text');
    if (!us || !njBox || !tip) return;
    var el = function (name, attrs) { var n = document.createElementNS(NS, name); for (var k in attrs) n.setAttribute(k, attrs[k]); return n; };

    var nj = el('svg', { viewBox: '821 199 30 51', 'class': 'nj-svg', role: 'img', 'aria-label': 'Enlarged map of New Jersey with the 16 places I have worked' });
    us.querySelectorAll('.map-nation, .map-states').forEach(function (p) { nj.appendChild(p.cloneNode(true)); });
    njBox.appendChild(nj);

    var pinned = null;
    function hide() { tip.classList.remove('show', 'pinned'); mapFig.querySelectorAll('.is-on').forEach(function (e) { e.classList.remove('is-on'); }); pinned = null; }
    function show(g, label, text) {
      mapFig.querySelectorAll('.is-on').forEach(function (e) { e.classList.remove('is-on'); });
      g.classList.add('is-on');
      tip.innerHTML = '<span class="map-tip-city">' + label + '</span>' + text;
      var r = g.querySelector('circle').getBoundingClientRect(), f = mapFig.getBoundingClientRect();
      var x = Math.max(125, Math.min(f.width - 125, r.left + r.width / 2 - f.left));
      tip.style.left = x + 'px';
      tip.style.top = (r.top - f.top) + 'px';
      tip.classList.add('show');
    }
    function bind(g, label, text) {
      g.setAttribute('tabindex', '0');
      g.setAttribute('role', 'button');
      g.setAttribute('aria-label', label + ': ' + text.replace(/<[^>]+>/g, ''));
      g.addEventListener('mouseenter', function () { if (!pinned) show(g, label, text); });
      g.addEventListener('mouseleave', function () { if (!pinned) hide(); });
      g.addEventListener('focus', function () { show(g, label, text); });
      g.addEventListener('blur', function () { if (!pinned) hide(); });
      g.addEventListener('click', function (e) { e.stopPropagation(); if (pinned === g) { hide(); return; } show(g, label, text); pinned = g; tip.classList.add('pinned'); });
      g.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); g.dispatchEvent(new MouseEvent('click')); }
        if (e.key === 'Escape') hide();
      });
    }

    // National dots get notes; New Jersey's go to the inset, spread just enough to tell apart
    var pts = [];
    us.querySelectorAll('.map-dot').forEach(function (g) {
      var c = g.querySelector('circle');
      var t = c.querySelector('title').textContent;
      var name = t.split(',')[0], label = t.replace(' (home base)', '');
      if (t.indexOf('New Jersey') > -1) {
        g.classList.add('nj-mini');
        pts.push({ x: +c.getAttribute('cx'), y: +c.getAttribute('cy'), name: name, label: label, home: g.classList.contains('home') });
        return;
      }
      g.appendChild(el('circle', { cx: c.getAttribute('cx'), cy: c.getAttribute('cy'), r: 13, 'class': 'map-hit' }));
      bind(g, label, NOTES[name] || '');
    });
    for (var k = 0; k < 300; k++) for (var i = 0; i < pts.length; i++) for (var j = i + 1; j < pts.length; j++) {
      var a = pts[i], b = pts[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01;
      if (d < 2.1) { var m = (2.1 - d) / 2; dx /= d; dy /= d; a.x -= dx * m; a.y -= dy * m; b.x += dx * m; b.y += dy * m; }
    }
    pts.sort(function (a, b) { return a.home - b.home; }).forEach(function (p) {
      var g = el('g', { 'class': 'nj-dot' + (p.home ? ' home' : '') });
      g.appendChild(el('circle', { cx: p.x, cy: p.y, r: p.home ? 0.75 : 0.62, 'class': 'v' }));
      g.appendChild(el('circle', { cx: p.x, cy: p.y, r: 1.1, 'class': 'map-hit' }));
      nj.appendChild(g);
      bind(g, p.label, NOTES[p.name] || '');
    });

    // Phones: the New Jersey cluster opens the inset as a popup
    var hot = el('g', { 'class': 'nj-hot', tabindex: '0', role: 'button', 'aria-label': 'New Jersey: 16 places. Open the enlarged map.' });
    hot.appendChild(el('circle', { cx: 841, cy: 224, r: 30 }));
    us.appendChild(hot);
    function openNJ() { mapFig.classList.add('nj-open'); if (closeBtn) closeBtn.focus(); }
    function closeNJ() { mapFig.classList.remove('nj-open'); hide(); }
    hot.addEventListener('click', function (e) { e.stopPropagation(); mapFig.classList.contains('nj-open') ? closeNJ() : openNJ(); });
    hot.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openNJ(); } });
    if (closeBtn) closeBtn.addEventListener('click', function (e) { e.stopPropagation(); closeNJ(); hot.focus(); });
    njBox.addEventListener('click', function (e) { e.stopPropagation(); });

    document.addEventListener('click', function (e) {
      if (pinned && !tip.contains(e.target)) hide();
      if (mapFig.classList.contains('nj-open') && !njBox.contains(e.target) && !tip.contains(e.target)) closeNJ();
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && mapFig.classList.contains('nj-open')) { closeNJ(); hot.focus(); } });
    window.addEventListener('scroll', function () { if (tip.classList.contains('show') && !pinned) hide(); }, { passive: true });
    function setHint() { if (hint) hint.textContent = window.innerWidth < 760 ? 'Tap a dot. Tap New Jersey to enlarge it.' : 'Hover or tap a dot'; }
    setHint();
    window.addEventListener('resize', setHint);
  })();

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

// Contact form at the end of every page: emailed to Jaime through FormSubmit
(function () {
  var section = document.getElementById('contact');
  if (!section) return;
  var form = section.querySelector('.contact-form');
  var send = form.querySelector('.contact-send');
  var summary = form.querySelector('.contact-error-summary');
  var thanks = section.querySelector('.contact-thanks');
  var ENDPOINT = 'https://api.web3forms.com/submit';
  // Web3Forms public access key: it only lets visitors send notes to Jaime's inbox
  var ACCESS_KEY = '67f7a0c8-1e5a-4d6f-9d92-e2e913b09ae7';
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
  // "Discuss a collaboration" and the menu's Contact land on the form, ready to type
  document.querySelectorAll('a[href="#contact"]').forEach(function (a) {
    a.addEventListener('click', function () {
      setTimeout(function () { form.elements.name.focus({ preventScroll: true }); }, 450);
    });
  });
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
    if (form.elements._honey.value) { form.hidden = true; thanks.hidden = false; return; }
    send.disabled = true;
    send.textContent = 'Sending\u2026';
    fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({
        access_key: ACCESS_KEY,
        name: form.elements.name.value.trim(),
        email: form.elements.email.value.trim(),
        message: form.elements.message.value.trim(),
        subject: 'izurietavarea.com: collaboration note from ' + form.elements.name.value.trim(),
        from_name: 'izurietavarea.com',
        botcheck: false
      })
    }).then(function (r) {
      if (!r.ok) throw new Error('send failed');
      return r.json();
    }).then(function (res) {
      if (res && (res.success === false || res.success === 'false')) throw new Error('send failed');
      send.classList.add('is-sent');
      send.textContent = 'Sent \u2713';
      setTimeout(function () {
        form.reset();
        form.hidden = true;
        thanks.hidden = false;
        thanks.focus();
      }, 900);
      return 'sent';
    }).catch(function () {
      summary.innerHTML = 'The note could not be sent. Please try again, or email <a href="mailto:jaime@storefrontmastery.com">jaime@storefrontmastery.com</a>. What you wrote is still here.';
      summary.hidden = false;
      summary.focus();
    }).then(function (state) {
      if (state === 'sent') return;
      send.disabled = false;
      send.textContent = 'Send';
    });
  });
})();

// Latest essay from The Vertical Sidewalk, read live from the Substack feed through the izv-relay Worker
(function () {
  var box = document.querySelector('[data-latest-feed]');
  if (!box || !window.fetch || !window.DOMParser) return;
  var RELAY = 'https://izv-relay.still-brook-5e5b.workers.dev/?';
  var FEED = 'https://storefrontmastery.substack.com/feed';
  var via = function (u) { return RELAY + encodeURIComponent(u); };
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }
  fetch(via(FEED)).then(function (r) {
    if (!r.ok) throw new Error('feed ' + r.status);
    return r.text();
  }).then(function (xml) {
    var doc = new DOMParser().parseFromString(xml, 'application/xml');
    var item = doc.querySelector('channel > item');
    if (!item) return;
    var get = function (t) { var n = item.getElementsByTagName(t)[0]; return n ? n.textContent.trim() : ''; };
    var plain = function (s) { return new DOMParser().parseFromString(s, 'text/html').documentElement.textContent.trim(); };
    var title = plain(get('title')), link = get('link'), sub = plain(get('description'));
    if (!title || link.indexOf('https://') !== 0) return;
    var date = '';
    var d = new Date(get('pubDate'));
    if (!isNaN(d)) date = d.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
    var excerpt = '';
    var encoded = item.getElementsByTagNameNS('http://purl.org/rss/1.0/modules/content/', 'encoded')[0];
    if (encoded) {
      var body = new DOMParser().parseFromString(encoded.textContent, 'text/html');
      var paras = Array.prototype.map.call(body.querySelectorAll('p'), function (p) { return p.textContent.trim(); })
        .filter(function (t) { return t.length > 60; });
      if (paras.length) {
        excerpt = paras[0];
        if (excerpt.length > 320) excerpt = excerpt.slice(0, 320).replace(/\s+\S*$/, '').replace(/[,;:]$/, '') + '…';
      }
    }
    var a = el('a', 'latest-post');
    a.href = link;
    a.rel = 'noopener';
    var bodyEl = el('div', 'latest-body');
    bodyEl.appendChild(el('span', 'micro-label', 'Latest essay'));
    if (date) bodyEl.appendChild(el('span', 'latest-date', date));
    bodyEl.appendChild(el('p', 'latest-title', title));
    if (sub) bodyEl.appendChild(el('p', 'latest-sub', sub));
    if (excerpt) bodyEl.appendChild(el('p', 'latest-excerpt', excerpt));
    var cta = el('span', 'latest-cta', 'Read on The Vertical Sidewalk ');
    var arrow = el('span', '', '→'); arrow.setAttribute('aria-hidden', 'true'); cta.appendChild(arrow);
    bodyEl.appendChild(cta);
    a.appendChild(bodyEl);
    box.appendChild(a);
    box.hidden = false;
    // Cover image, also through the relay, so visitors' browsers only talk to this site and its relay
    var enc = item.getElementsByTagName('enclosure')[0];
    var src = enc && /^image\//.test(enc.getAttribute('type') || '') ? enc.getAttribute('url') : '';
    if (src) {
      fetch(via(src)).then(function (r) { if (!r.ok) throw new Error('img'); return r.blob(); }).then(function (b) {
        var img = el('img', 'latest-img');
        img.alt = '';
        img.decoding = 'async';
        img.src = URL.createObjectURL(b);
        a.insertBefore(img, bodyEl);
      }).catch(function () {});
    }
  }).catch(function () { /* feed unavailable: the section simply shows no card */ });
})();

// Home page: the browser tab names the section you are in, like the menu does
(function () {
  if (!document.getElementById('work') || !('IntersectionObserver' in window)) return;
  var base = document.title;
  var names = { work: 'Selected work', expertise: 'Expertise', fit: 'Where I fit', about: 'About', contact: 'Contact' };
  var seen = {};
  var obs = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { seen[e.target.id] = e.isIntersecting ? e.intersectionRatio : 0; });
    var best = null, top = 0;
    Object.keys(seen).forEach(function (id) { if (seen[id] > top) { top = seen[id]; best = id; } });
    document.title = best && window.scrollY > 200 ? names[best] + ' | Jaime Izurieta' : base;
  }, { threshold: [0, 0.15, 0.35, 0.6] });
  Object.keys(names).forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
})();

// Storyfront sample cards: tap to turn over
document.querySelectorAll('.flip').forEach(function (b) {
  b.addEventListener('click', function () {
    var on = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', b.getAttribute('aria-label').replace(on ? 'Turn over' : 'Turn back', on ? 'Turn back' : 'Turn over'));
  });
});

// Experience Equity illustrations: arrows scroll the strip one slide at a time
document.querySelectorAll('.ee-slider').forEach(function (s) {
  var track = s.querySelector('.ee-track'), slides = track.querySelectorAll('.ee-slide'), count = s.querySelector('.ee-count');
  var at = function () {
    var x = track.scrollLeft, best = 0;
    slides.forEach(function (el, i) { if (Math.abs(el.offsetLeft - track.offsetLeft - x) < Math.abs(slides[best].offsetLeft - track.offsetLeft - x)) best = i; });
    return best;
  };
  var go = function (i) {
    i = (i + slides.length) % slides.length;
    track.scrollTo({ left: slides[i].offsetLeft - track.offsetLeft });
  };
  s.querySelector('.ee-prev').addEventListener('click', function () { go(at() - 1); });
  s.querySelector('.ee-next').addEventListener('click', function () { go(at() + 1); });
  track.addEventListener('scroll', function () { count.textContent = (at() + 1) + ' / ' + slides.length; }, { passive: true });
  track.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') { e.preventDefault(); go(at() + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(at() - 1); }
  });
});
