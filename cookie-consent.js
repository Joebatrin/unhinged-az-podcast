/* cookies.js: the cookie notice, the cookie settings button and the saved choice.
   This site has no advertising cookies. Everything else it stores is strictly necessary for what a
   visitor asks it to do (accessibility settings, the call assistant greeting and this choice). Google
   Analytics (G-VT65F69L0S) loads only after a visitor chooses Accept, and sets _ga and _ga_VT65F69L0S to
   count visits and pages. With Decline or no choice it never loads and sets nothing. The choice is kept
   in localStorage under unhinged-cookie-consent. */
(function () {
  'use strict';
  var KEY = 'unhinged-cookie-consent';
  function get() { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, JSON.stringify({ choice: v, at: new Date().toISOString().slice(0, 10) })); } catch (e) {} if (v === 'accept') loadGA(); else stopGA(); }

  // Google Analytics, only after Accept: on the click itself (no reload) or on any later page load.
  var GA_ID = 'G-VT65F69L0S', gaLoaded = false;
  function loadGA() {
    window['ga-disable-' + GA_ID] = false;
    if (gaLoaded) return; gaLoaded = true;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date()); window.gtag('config', GA_ID);
  }
  function stopGA() { window['ga-disable-' + GA_ID] = true; }

  var box = document.createElement('section');
  box.className = 'ck'; box.id = 'cookieNotice'; box.hidden = true;
  box.setAttribute('role', 'dialog'); box.setAttribute('aria-labelledby', 'ckTitle'); box.setAttribute('aria-describedby', 'ckText');
  box.innerHTML = '<h2 id="ckTitle">Cookies on this site</h2>' +
    '<p id="ckText">This site only stores what it needs to work, like your accessibility settings and this choice. ' +
    'It has no advertising cookies. If you choose Accept, Google Analytics sets two cookies, _ga and _ga_VT65F69L0S, to count visits and pages. Decline means none are set. You can change your choice any time with the cookie button. <a href="cookies.html">Read the Cookie Policy</a> for the details.</p>' +
    '<p class="ck-now" aria-live="polite"></p>' +
    '<div class="ck-act"><button type="button" class="btn ck-btn" data-ck="accept">Accept</button><button type="button" class="btn ck-btn" data-ck="decline">Decline</button></div>';
  document.body.appendChild(box);

  // The settings button sits in the header beside Menu when the menu collapses, and bottom left on a laptop.
  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'ck-icon'; btn.setAttribute('aria-label', 'Cookie settings'); btn.setAttribute('aria-controls', 'cookieNotice');
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M21 12.6A9 9 0 1 1 11.4 3a3 3 0 0 0 3.6 3.6 3 3 0 0 0 3.6 3.6 3 3 0 0 0 2.4 2.4Z"/><circle cx="8.5" cy="10" r="1.3"/><circle cx="14.5" cy="15.5" r="1.3"/><circle cx="9" cy="15.8" r="1.1"/><circle cx="12.5" cy="11.6" r="0.9"/></svg>';
  var slot = document.querySelector('.ck-slot'), mq = matchMedia('(max-width:1100px)');
  function place() { (slot && mq.matches ? slot : document.body).appendChild(btn); }
  place(); if (mq.addEventListener) mq.addEventListener('change', place);

  var last = null;
  function open(fromButton) {
    var c = get();
    box.querySelector('.ck-now').textContent = c ? 'Your current choice: ' + (c.choice === 'accept' ? 'Accepted' : 'Declined') + '.' : '';
    box.hidden = false; document.body.classList.add('ck-open');
    if (fromButton) { last = document.activeElement; box.querySelector('[data-ck="accept"]').focus(); }
  }
  function close() {
    box.hidden = true; document.body.classList.remove('ck-open');
    if (last && last.focus) { last.focus(); last = null; }
  }
  box.addEventListener('click', function (e) {
    var b = e.target.closest('[data-ck]'); if (!b) return;
    set(b.getAttribute('data-ck')); close();
  });
  box.addEventListener('keydown', function (e) { if (e.key === 'Escape' && get()) close(); });
  btn.addEventListener('click', function () { if (box.hidden) open(true); else if (get()) close(); });
  document.addEventListener('click', function (e) { if (e.target.closest('[data-cookie-settings]')) { e.preventDefault(); open(true); } });
  var saved = get(); if (saved && saved.choice === 'accept') loadGA();
  if (!saved) open(false);
  window.ML = window.ML || {}; window.ML.cookieChoice = function () { var c = get(); return c && c.choice; };
})();
