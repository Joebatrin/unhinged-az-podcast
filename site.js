// THE Unhinged AZ Podcast. Shared behavior for every page.
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 10/1: measure the sticky menu on every page, so each desktop section fills the screen below it.
  (function () {
    var h = document.querySelector('header'); if (!h) return;
    function set() { document.documentElement.style.setProperty('--hdr', h.offsetHeight + 'px'); }
    set(); window.addEventListener('resize', set); window.addEventListener('load', set);
  })();

  // Mobile menu
  var burger = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      burger.textContent = open ? '✕' : '☰';
    });
    nav.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); burger.textContent = '☰'; });
    });
  }

  // The dusk sky sinks into night as the visitor scrolls
  var sky = document.querySelector('.sky');
  function dusk() {
    if (!sky) return;
    var o = Math.min(0.72, window.scrollY / (window.innerHeight * 1.6));
    sky.style.setProperty('--night-o', o.toFixed(3));
  }
  window.addEventListener('scroll', dusk, { passive: true }); dusk();

  // Reveal on scroll, and the neon tubes around each guest card
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in', 'lit'); io.unobserve(e.target); } });
  }, { threshold: 0.18 }) : null;
  document.querySelectorAll('.ep-quad,.ep-list').forEach(function (g) { Array.prototype.forEach.call(g.querySelectorAll('.ep'), function (c, i) { c.style.setProperty('--i', i); }); });
  document.querySelectorAll('.reveal,.g').forEach(function (el) { io ? io.observe(el) : el.classList.add('in', 'lit'); });

  function sizeTubes() {
    document.querySelectorAll('.g').forEach(function (g) {
      var svg = g.querySelector('svg.tube'); if (!svg) return;
      var r = svg.querySelector('rect'), w = g.clientWidth, h = g.clientHeight;
      svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
      r.setAttribute('width', w - 4); r.setAttribute('height', h - 4);
      g.style.setProperty('--len', (2 * (w + h)) + 'px');
    });
  }
  sizeTubes(); window.addEventListener('resize', sizeTubes);
  window.addEventListener('load', sizeTubes);

  // The why: each word energizes as it crosses into the screen, and the red words buzz on last,
  // once every other word is lit (10/2).
  var words = document.querySelectorAll('.why .w'), plain = [], hot = [];
  words.forEach(function (w) { (w.classList.contains('hot') ? hot : plain).push(w); });
  function lightWords() {
    var line = window.innerHeight * 0.78, all = true;
    plain.forEach(function (w) { var on = w.getBoundingClientRect().top < line; w.classList.toggle('on', on); if (!on) all = false; });
    hot.forEach(function (w, i) {
      if (!all) { clearTimeout(w._t); w._t = null; w.classList.remove('on'); }
      else if (!w.classList.contains('on') && !w._t) w._t = setTimeout(function () { w.classList.add('on'); w._t = null; }, 250 + i * 170);
    });
  }
  if (words.length) { if (reduce) words.forEach(function (w) { w.classList.add('on'); }); else { window.addEventListener('scroll', lightWords, { passive: true }); lightWords(); } }

  // Guest quotes rotate
  var qs = document.querySelectorAll('.q'), dots = document.querySelectorAll('.q-dots button'), qi = 0, qt;
  function showQ(i) {
    qi = (i + qs.length) % qs.length;
    qs.forEach(function (q, n) { q.classList.toggle('on', n === qi); q.setAttribute('aria-hidden', n === qi ? 'false' : 'true'); });
    dots.forEach(function (d, n) { d.setAttribute('aria-current', n === qi ? 'true' : 'false'); });
  }
  if (qs.length) {
    showQ(0);
    dots.forEach(function (d, n) { d.addEventListener('click', function () { showQ(n); clearInterval(qt); }); });
    if (!reduce) qt = setInterval(function () { showQ(qi + 1); }, 6500);
  }

  // Episode player. The iframe is built on open and torn down on close.
  var lb = document.querySelector('.lb');
  if (lb) {
    var frame = lb.querySelector('.frame'), cap = lb.querySelector('.cap'), last;
    // Watch tracking: plays, how far in, and minutes watched go to Analytics.
    // gtag only exists once a visitor accepts cookies, so nothing is sent without consent.
    var w = null;
    function track(name, extra) {
      if (!w || typeof window.gtag !== 'function') return;
      var p = { video_id: w.id, video_title: w.title };
      for (var k in extra) p[k] = extra[k];
      window.gtag('event', name, p);
    }
    function tick() {
      if (!w || !w.player || !w.player.getCurrentTime) return;
      if (w.since) { w.secs += (Date.now() - w.since) / 1000; w.since = Date.now(); }
      var d = w.player.getDuration(), pct = d ? w.player.getCurrentTime() / d * 100 : 0;
      [25, 50, 75].forEach(function (m) { if (pct >= m && !w.marks[m]) { w.marks[m] = 1; track('video_progress', { video_percent: m }); } });
    }
    function finish() {
      if (!w) return;
      if (w.since) { w.secs += (Date.now() - w.since) / 1000; w.since = 0; }
      if (w.secs >= 1) track('video_watch_time', { value: Math.round(w.secs), minutes_watched: Math.round(w.secs / 6) / 10 });
      clearInterval(w.timer); w = null;
    }
    function attach(id, title) {
      w = { id: id, title: title, secs: 0, since: 0, marks: {}, started: false, player: null };
      var cur = w;
      cur.timer = setInterval(tick, 5000);
      function make() {
        if (cur !== w) return;
        cur.player = new YT.Player('lb-player', { events: { onStateChange: function (e) {
          if (cur !== w) return;
          if (e.data === 1) { cur.since = Date.now(); if (!cur.started) { cur.started = true; track('video_start', {}); } }
          else { tick(); cur.since = 0; if (e.data === 0) track('video_complete', {}); }
        } } });
      }
      if (window.YT && YT.Player) make();
      else {
        var prev = window.onYouTubeIframeAPIReady;
        window.onYouTubeIframeAPIReady = function () { if (prev) prev(); make(); };
        if (!document.getElementById('yt-api')) {
          var s = document.createElement('script'); s.id = 'yt-api'; s.src = 'https://www.youtube.com/iframe_api';
          document.head.appendChild(s);
        }
      }
    }
    function open(id, title) {
      last = document.activeElement;
      frame.innerHTML = '<iframe id="lb-player" src="https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&modestbranding=1&enablejsapi=1&origin=' + encodeURIComponent(location.origin) + '" title="' + title.replace(/"/g, '&quot;') + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
      cap.textContent = title;
      lb.classList.add('open'); document.body.style.overflow = 'hidden';
      lb.querySelector('.x').focus();
      attach(id, title);
    }
    function close() {
      finish();
      lb.classList.remove('open'); frame.innerHTML = ''; document.body.style.overflow = '';
      if (last) last.focus();
    }
    window.addEventListener('pagehide', finish);
    document.addEventListener('click', function (e) {
      var t = e.target.closest('[data-play]');
      if (t) { e.preventDefault(); open(t.getAttribute('data-play'), t.getAttribute('data-title') || 'Episode'); }
    });
    lb.querySelector('.x').addEventListener('click', close);
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('open')) close(); });
  }

  // Dated blocks disappear on their own once the date passes (Arizona time)
  document.querySelectorAll('[data-until]').forEach(function (el) {
    var end = new Date(el.getAttribute('data-until'));
    if (Date.now() > end.getTime()) el.remove();
  });
  // Get Unhinged form. Demo: validates, names what is missing, and confirms.
  var form = document.querySelector('form.getu');
  if (form) {
    var kinds = form.querySelectorAll('input[name=kind]');
    function applyKind() {
      var k = (form.querySelector('input[name=kind]:checked') || {}).value || 'guest';
      form.querySelectorAll('[data-only]').forEach(function (el) {
        var on = el.getAttribute('data-only').split(' ').indexOf(k) > -1;
        el.classList.toggle('show', on);
        el.querySelectorAll('input,select,textarea').forEach(function (f) { f.disabled = !on; });
      });
      var sb = form.querySelector('button[type=submit]');
      sb.textContent = k === 'advertise' ? 'Request the advertising packages' : k === 'nominate' ? 'Send the nomination' : 'Pitch my story';
    }
    var want = (location.hash || '').replace('#', '');
    kinds.forEach(function (r) { if (r.value === want) r.checked = true; r.addEventListener('change', applyKind); });
    applyKind();
    window.addEventListener('hashchange', function () {
      var h = location.hash.replace('#', ''), r = form.querySelector('input[name=kind][value="' + h + '"]');
      if (r) { r.checked = true; applyKind(); form.hidden = false; document.querySelector('.done').classList.remove('show'); }
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var missing = [], err = form.querySelector('.err');
      form.querySelectorAll('[required]').forEach(function (f) {
        if (f.disabled) return;
        var bad = !f.value.trim() || (f.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value.trim()));
        f.classList.toggle('bad', bad);
        if (bad) missing.push(f.getAttribute('data-label') || f.name);
      });
      if (missing.length) {
        err.textContent = 'Almost there. Please add ' + (missing.length === 1 ? missing[0] : missing.slice(0, -1).join(', ') + ' and ' + missing[missing.length - 1]) + '.';
        err.classList.add('show'); err.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
        return;
      }
      err.classList.remove('show');
      var k = form.querySelector('input[name=kind]:checked').value;
      var fields = {};
      form.querySelectorAll('input,select,textarea').forEach(function (f) {
        if (f.disabled || !f.name) return;
        if ((f.type === 'radio' || f.type === 'checkbox') && !f.checked) return;
        var v = f.value.trim(); if (!v) return;
        fields[f.name] = fields[f.name] ? fields[f.name] + ', ' + v : v;
      });
      var sb = form.querySelector('button[type=submit]'); sb.disabled = true;
      // Saved to the CRM and emailed to the show and Chris right away (Joseph 11/10).
      fetch('/api/lead', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fields: fields }) })
        .then(function (r) { if (!r.ok) throw new Error('save'); })
        .then(function () {
          var done = document.querySelector('.done');
          done.querySelector('[data-msg]').textContent = k === 'advertise'
            ? 'Chris will send the current advertising packages and set up a time to talk.'
            : k === 'nominate' ? 'Chris reads every nomination. If they are a fit, he will reach out to them and mention you sent them.'
            : 'Chris reads every pitch himself. If your story fits the show, he will reach out to set a recording date.';
          form.hidden = true; done.classList.add('show'); done.focus();
        })
        .catch(function () {
          sb.disabled = false;
          err.textContent = 'That did not go through. Please try again, or email theunhingedaz@gmail.com.';
          err.classList.add('show');
        });
    });
  }

  // ===== 10/2: the cinematic sections (Joseph: "build all six") =====
  var fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches;

  // 1. Episode cards tilt toward the cursor, and a glow follows it
  if (fine && !reduce) document.querySelectorAll('.ep').forEach(function (c) {
    c.addEventListener('pointermove', function (ev) {
      var r = c.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
      c.style.setProperty('--mx', (x * 100) + '%'); c.style.setProperty('--my', (y * 100) + '%');
      c.style.transform = 'perspective(900px) rotateX(' + ((0.5 - y) * 7).toFixed(2) + 'deg) rotateY(' + ((x - 0.5) * 9).toFixed(2) + 'deg) translateY(-4px)';
    });
    c.addEventListener('pointerleave', function () { c.style.transform = ''; });
  });

  // 4. The countdown rolls like an odometer
  var odo = function (el, val) {
    var str = String(val).padStart(2, '0');
    if (!el._odo || el._odo.length !== str.length) {
      var cols = str.split('').map(function () {
        return '<span class="col"><span class="strip">' + '0123456789'.split('').map(function (d) { return '<span>' + d + '</span>'; }).join('') + '</span></span>';
      }).join('');
      el.innerHTML = '<span class="sr"></span><span class="odo" aria-hidden="true">' + cols + '</span>';
      el._odo = str; el._strips = el.querySelectorAll('.strip'); el._first = true;
    }
    el.querySelector('.sr').textContent = String(val);
    var go = function () { str.split('').forEach(function (d, i) { el._strips[i].style.transform = 'translateY(' + (-d) + 'em)'; }); };
    if (el._first && !reduce) { el._first = false; setTimeout(go, 80); } else go();
  };
  document.querySelectorAll('[data-countdown]').forEach(function (el) {
    var end = new Date(el.getAttribute('data-countdown')), started = false;
    var tick = function () {
      var s = Math.max(0, Math.floor((end - Date.now()) / 1000));
      odo(el.querySelector('[data-d]'), Math.floor(s / 86400));
      odo(el.querySelector('[data-h]'), Math.floor(s % 86400 / 3600));
      odo(el.querySelector('[data-m]'), Math.floor(s % 3600 / 60));
    };
    var start = function () { if (started) return; started = true; tick(); setInterval(tick, 30000); };
    if (io && !reduce) { var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { start(); o.disconnect(); } }, { threshold: 0.4 }); o.observe(el); }
    else start();
  });

  // 5. ON AIR: on touch screens each light clicks on as its door scrolls into view; the buttons throw sparks
  var doors = document.querySelectorAll('.door');
  if (!fine && io) {
    var od = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('live'); od.unobserve(e.target); } }); }, { threshold: 0.6 });
    doors.forEach(function (d) { od.observe(d); });
  }
  doors.forEach(function (d) {
    d.addEventListener('click', function (ev) {
      if (reduce || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button !== 0) return;
      ev.preventDefault();
      var r = d.getBoundingClientRect(), x = ev.clientX || (r.left + r.width / 2), y = ev.clientY || (r.top + r.height / 2);
      for (var i = 0; i < 18; i++) {
        var s = document.createElement('span'); s.className = 'spark'; s.style.left = (x - 3) + 'px'; s.style.top = (y - 3) + 'px';
        document.body.appendChild(s);
        var a = Math.random() * Math.PI * 2, rr = 50 + Math.random() * 90;
        var anim = s.animate([{ transform: 'translate(0,0) scale(1)', opacity: 1 }, { transform: 'translate(' + Math.cos(a) * rr + 'px,' + Math.sin(a) * rr + 'px) scale(.2)', opacity: 0 }],
          { duration: 520 + Math.random() * 240, easing: 'cubic-bezier(.2,.8,.3,1)' });
        anim.onfinish = (function (n) { return function () { n.remove(); }; })(s);
      }
      setTimeout(function () { location.href = d.href; }, 420);
    });
  });

  // 6. Section labels glitch once, like a broadcast signal, as they come in
  if (io && !reduce) {
    var ko = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('glitch'); ko.unobserve(e.target); } }); }, { threshold: 1 });
    document.querySelectorAll('.kicker').forEach(function (k) { ko.observe(k); });
  }
})();
