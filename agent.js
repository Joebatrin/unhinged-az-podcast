// Bear, the show's assistant: the GHL voice widget plus our own greeting bubble.
// GHL's own chat prompt is switched OFF in the builder on purpose. Its prompt and its launcher share
// one state machine, so forcing the prompt open leaves the launcher dead. This bubble is ours instead,
// and it removes itself rather than fading, because an invisible element over the launcher eats clicks.
(function () {
  var WIDGET = '6abc53d203da7099e0cdeeb5';
  var NAME = 'Bear';
  var TEXT = "Hello, I'm Bear with THE Unhinged AZ Podcast. Want to be on the show or advertise? Tap the phone to talk.";
  var COLOR = '#D9151D', INK = '#1A0C10';
  var KEY = 'ua:bear-greeted';

  var s = document.createElement('script');
  s.src = 'https://widgets.leadconnectorhq.com/loader.js';
  s.setAttribute('data-resources-url', 'https://widgets.leadconnectorhq.com/chat-widget/loader.js');
  s.setAttribute('data-widget-id', WIDGET);
  s.async = true;
  document.body.appendChild(s);

  // Keep the widget at the top level of the page so no stacking context can trap it behind content.
  var t0 = Date.now();
  var lift = setInterval(function () {
    var host = document.querySelector('chat-widget');
    if (host && host.parentElement !== document.body) document.body.appendChild(host);
    if (host || Date.now() - t0 > 30000) clearInterval(lift);
    if (host) greet();
  }, 400);

  // On a phone the neon sign fills the first screen, so Bear waits until the visitor scrolls into the page.
  var hero = document.querySelector('.hero');
  var pastHero = function () { return !hero || window.scrollY > Math.min(hero.offsetHeight * 0.5, 300); };
  if (window.matchMedia('(max-width: 767px)').matches && hero) {
    var sync = function () { document.documentElement.classList.toggle('bear-wait', !pastHero()); };
    sync(); window.addEventListener('scroll', sync, { passive: true });
  }

  function greet() {
    try { if (sessionStorage.getItem(KEY)) return; sessionStorage.setItem(KEY, '1'); } catch (e) {}
    var phone = window.matchMedia('(max-width: 767px)').matches;
    if (phone && !pastHero()) {
      var later = function () { if (pastHero()) { window.removeEventListener('scroll', later); show(); } };
      window.addEventListener('scroll', later, { passive: true }); return;
    }
    show();
  }

  function show() {
    var phone = window.matchMedia('(max-width: 767px)').matches;
    setTimeout(function () {
      var b = document.createElement('div');
      b.setAttribute('role', 'status');
      b.style.cssText = 'position:fixed;right:18px;bottom:' + (phone ? '86px' : '96px') + ';z-index:2147483000;background:#fff;color:' + INK +
        ';border:2px solid ' + COLOR + ';border-radius:16px;box-shadow:0 14px 34px rgba(0,0,0,.35),0 0 18px rgba(217,21,29,.35);font:600 ' + (phone ? '13px' : '15px') +
        '/1.4 Barlow,system-ui,sans-serif;padding:' + (phone ? '8px 12px' : '14px 16px') + ';max-width:' + (phone ? '170px' : '290px') + ';pointer-events:none';
      b.textContent = phone ? 'Talk with ' + NAME : TEXT;
      document.body.appendChild(b);
      setTimeout(function () { b.remove(); }, phone ? 20000 : 6500);
    }, 2500);
  }
})();
