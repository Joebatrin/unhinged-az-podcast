/* The site translator, the same one as Mad Fresh Kitchen, Barro's Pizza and expandaisolutions.com, ported to
   THE Unhinged AZ Podcast 12/16/2026, copied from The Drip Factory (Joseph, 11/23: "make them all have translators"). Google's free page translation: a
   Translate menu with 100+ languages, English and Spanish featured, a search box, and the choice kept in the
   googtrans cookie so every page opens in that language. The show name stays in English. */
(function () {
  var FEATURED = [
    { code: "en", label: "English", native: "English" },
    { code: "es", label: "Spanish", native: "Español" },
  ];
  var ALL = [
  { code: "af", label: "Afrikaans" },
  { code: "sq", label: "Albanian", native: "Shqip" },
  { code: "am", label: "Amharic", native: "አማርኛ" },
  { code: "ar", label: "Arabic", native: "العربية" },
  { code: "hy", label: "Armenian", native: "Հայերեն" },
  { code: "az", label: "Azerbaijani" },
  { code: "eu", label: "Basque", native: "Euskara" },
  { code: "be", label: "Belarusian" },
  { code: "bn", label: "Bengali", native: "বাংলা" },
  { code: "bs", label: "Bosnian" },
  { code: "bg", label: "Bulgarian", native: "Български" },
  { code: "ca", label: "Catalan", native: "Català" },
  { code: "ceb", label: "Cebuano" },
  { code: "ny", label: "Chichewa" },
  { code: "zh-CN", label: "Chinese (Simplified)", native: "简体中文" },
  { code: "zh-TW", label: "Chinese (Traditional)", native: "繁體中文" },
  { code: "co", label: "Corsican" },
  { code: "hr", label: "Croatian", native: "Hrvatski" },
  { code: "cs", label: "Czech", native: "Čeština" },
  { code: "da", label: "Danish", native: "Dansk" },
  { code: "nl", label: "Dutch", native: "Nederlands" },
  { code: "eo", label: "Esperanto" },
  { code: "et", label: "Estonian", native: "Eesti" },
  { code: "tl", label: "Filipino" },
  { code: "fi", label: "Finnish", native: "Suomi" },
  { code: "fy", label: "Frisian" },
  { code: "gl", label: "Galician" },
  { code: "ka", label: "Georgian" },
  { code: "de", label: "German", native: "Deutsch" },
  { code: "el", label: "Greek", native: "Ελληνικά" },
  { code: "gu", label: "Gujarati" },
  { code: "ht", label: "Haitian Creole" },
  { code: "ha", label: "Hausa" },
  { code: "haw", label: "Hawaiian" },
  { code: "iw", label: "Hebrew", native: "עברית" },
  { code: "hi", label: "Hindi", native: "हिन्दी" },
  { code: "hmn", label: "Hmong" },
  { code: "hu", label: "Hungarian", native: "Magyar" },
  { code: "is", label: "Icelandic" },
  { code: "ig", label: "Igbo" },
  { code: "id", label: "Indonesian", native: "Bahasa Indonesia" },
  { code: "ga", label: "Irish", native: "Gaeilge" },
  { code: "it", label: "Italian", native: "Italiano" },
  { code: "ja", label: "Japanese", native: "日本語" },
  { code: "jw", label: "Javanese" },
  { code: "kn", label: "Kannada" },
  { code: "kk", label: "Kazakh" },
  { code: "km", label: "Khmer" },
  { code: "ko", label: "Korean", native: "한국어" },
  { code: "ku", label: "Kurdish (Kurmanji)" },
  { code: "ky", label: "Kyrgyz" },
  { code: "lo", label: "Lao" },
  { code: "la", label: "Latin" },
  { code: "lv", label: "Latvian" },
  { code: "lt", label: "Lithuanian" },
  { code: "lb", label: "Luxembourgish" },
  { code: "mk", label: "Macedonian" },
  { code: "mg", label: "Malagasy" },
  { code: "ms", label: "Malay", native: "Bahasa Melayu" },
  { code: "ml", label: "Malayalam" },
  { code: "mt", label: "Maltese" },
  { code: "mi", label: "Maori" },
  { code: "mr", label: "Marathi" },
  { code: "mn", label: "Mongolian" },
  { code: "my", label: "Myanmar (Burmese)" },
  { code: "ne", label: "Nepali" },
  { code: "no", label: "Norwegian", native: "Norsk" },
  { code: "ps", label: "Pashto" },
  { code: "fa", label: "Persian", native: "فارسی" },
  { code: "pl", label: "Polish", native: "Polski" },
  { code: "pt", label: "Portuguese", native: "Português" },
  { code: "pa", label: "Punjabi" },
  { code: "ro", label: "Romanian", native: "Română" },
  { code: "ru", label: "Russian", native: "Русский" },
  { code: "sm", label: "Samoan" },
  { code: "gd", label: "Scottish Gaelic" },
  { code: "sr", label: "Serbian", native: "Српски" },
  { code: "st", label: "Sesotho" },
  { code: "sn", label: "Shona" },
  { code: "sd", label: "Sindhi" },
  { code: "si", label: "Sinhala" },
  { code: "sk", label: "Slovak", native: "Slovenčina" },
  { code: "sl", label: "Slovenian" },
  { code: "so", label: "Somali" },
  { code: "su", label: "Sundanese" },
  { code: "sw", label: "Swahili" },
  { code: "sv", label: "Swedish", native: "Svenska" },
  { code: "tg", label: "Tajik" },
  { code: "ta", label: "Tamil", native: "தமிழ்" },
  { code: "te", label: "Telugu" },
  { code: "th", label: "Thai", native: "ไทย" },
  { code: "tr", label: "Turkish", native: "Türkçe" },
  { code: "uk", label: "Ukrainian", native: "Українська" },
  { code: "ur", label: "Urdu", native: "اردو" },
  { code: "uz", label: "Uzbek" },
  { code: "vi", label: "Vietnamese", native: "Tiếng Việt" },
  { code: "cy", label: "Welsh" },
  { code: "xh", label: "Xhosa" },
  { code: "yi", label: "Yiddish" },
  { code: "yo", label: "Yoruba" },
  { code: "zu", label: "Zulu" },
];
  var FEAT = {}; FEATURED.forEach(function (l) { FEAT[l.code] = 1; });
  var REST = ALL.filter(function (l) { return !FEAT[l.code]; });
  // <site-lang:head> (shared block, kept in step across sites by projects/site-lang/port.mjs)
  // Languages this site carries its own translations for (lang/<code>.json): they switch instantly.
  var BUILT = {};
  var LANG_BASE = (document.currentScript && document.currentScript.src) ? new URL("lang/", document.currentScript.src).href : "lang/";
  var m = document.cookie.match(/googtrans=\/en\/([a-zA-Z-]+)/), current = m ? m[1] : "en", googleOn = !!m;
  var sl = document.cookie.match(/(?:^|; )sitelang=([a-zA-Z-]+)/);
  if (sl && BUILT[sl[1]] && !googleOn) current = sl[1];
  // </site-lang:head>
  var GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>';
  var CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>';
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  // <site-lang:switch>
  function setNamed(name, v, clear) {
    var host = location.hostname.replace(/^www\./, ""), tail = clear ? "; Max-Age=0" : "; Max-Age=31536000";
    document.cookie = name + "=" + v + tail + "; path=/";
    if (host.indexOf(".") > 0) {
      document.cookie = name + "=" + v + tail + "; path=/; domain=" + host;
      document.cookie = name + "=" + v + tail + "; path=/; domain=." + host;
    }
  }
  function setCookie(v, clear) { setNamed("googtrans", v, clear); }
  // Built-in languages switch in place from the site's own translations. Leaving one reloads (about a second,
  // no Google wait). Every other language still goes through Google: googtrans cookie and reload.
  function switchTo(code) {
    if (code === current) { closeAll(); return; }
    [].forEach.call(document.querySelectorAll(".lang-code"), function (c) { c.textContent = code.split("-")[0].toUpperCase(); });
    var wasBuilt = !!BUILT[current];
    if (BUILT[code]) {
      setCookie("", true); setNamed("sitelang", code);
      if (googleOn || wasBuilt) { location.reload(); return; }
      current = code; closeAll(); startBuilt(code); return;
    }
    setNamed("sitelang", "", true);
    if (code === "en") setCookie("", true); else setCookie("/en/" + code);
    location.reload();
  }
  // </site-lang:switch>
  function item(l) {
    var on = l.code === current;
    return '<button type="button" role="menuitem" class="lang-it' + (on ? ' on' : '') + '" data-code="' + l.code + '"><span><b>' + esc(l.label) + '</b>' +
      (l.native && l.native !== l.label ? '<small>' + esc(l.native) + '</small>' : '') + '</span>' + (on ? CHECK : '<i>' + esc(l.code) + '</i>') + '</button>';
  }
  var boxes = [];
  function closeAll() { boxes.forEach(function (b) { b.classList.remove("open"); b.querySelector(".lang-btn").setAttribute("aria-expanded", "false"); }); }
  function build(box) {
    box.classList.add("notranslate"); box.setAttribute("translate", "no");
    if (current !== "en") box.classList.add("is-set");
    box.innerHTML = '<button type="button" class="lang-btn" aria-label="Translate this site" aria-haspopup="true" aria-expanded="false">' + GLOBE + '<span class="lang-word">Translate</span><span class="lang-code">' + esc(current.split("-")[0].toUpperCase()) + '</span><svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>' +
      '<div class="lang-menu" role="menu"><div class="lang-sec"><p>Featured</p><div class="lang-feat"></div></div>' +
      '<div class="lang-sec"><label><span class="sr-only">Search languages</span><input class="lang-q" type="text" placeholder="Search 100+ languages..." autocomplete="off"></label></div>' +
      '<div class="lang-list"></div></div>';
    var btn = box.querySelector(".lang-btn"), q = box.querySelector(".lang-q"), list = box.querySelector(".lang-list");
    function render() {
      box.querySelector(".lang-feat").innerHTML = FEATURED.map(item).join("");
      var t = q.value.trim().toLowerCase();
      var f = !t ? REST : REST.filter(function (l) { return l.label.toLowerCase().indexOf(t) > -1 || l.code.toLowerCase().indexOf(t) > -1 || (l.native || "").toLowerCase().indexOf(t) > -1; });
      list.innerHTML = f.length ? (t ? "" : "<p>All languages</p>") + f.map(item).join("") : '<p class="none">No language matches “' + esc(q.value) + '”.</p>';
    }
    btn.onclick = function () {
      var o = !box.classList.contains("open"); closeAll();
      if (o) { box.classList.add("open"); btn.setAttribute("aria-expanded", "true"); q.value = ""; render(); setTimeout(function () { if (matchMedia("(min-width: 980px)").matches) q.focus(); }, 50); }
    };
    q.oninput = render;
    box.addEventListener("click", function (e) { var b = e.target.closest(".lang-it"); if (b) switchTo(b.getAttribute("data-code")); });
    boxes.push(box);
  }
  [].forEach.call(document.querySelectorAll("[data-lang]"), build);
  document.addEventListener("mousedown", function (e) { if (!e.target.closest("[data-lang]")) closeAll(); });
  // Escape returns focus to the language button that was open.
  document.addEventListener("keydown", function (e) { if (e.key !== "Escape") return; var o = boxes.filter(function (b) { return b.classList.contains("open"); })[0]; closeAll(); if (o) o.querySelector(".lang-btn").focus(); });

  // Names stay in English in any language: the brand, the brand and tagline are names.
  var NAME = /(THE Unhinged AZ Podcast|Unhinged AZ Podcast|Unhinged AZ|Expand AI Business Solutions)\.?/g, SKIP = /^(SCRIPT|STYLE|TEXTAREA|INPUT|OPTION|SELECT)$/;
  function keepNames(root) {
    if (!root || (root.nodeType !== 1 && root.nodeType !== 3)) return;
    var nodes = [], w, n;
    if (root.nodeType === 3) nodes.push(root);
    else { w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); while ((n = w.nextNode())) nodes.push(n); }
    nodes.forEach(function (t) {
      var p = t.parentNode;
      if (!p || SKIP.test(p.nodeName) || p.closest(".notranslate,[data-lang]") || !NAME.test(t.data)) return;
      NAME.lastIndex = 0;
      var f = document.createDocumentFragment(), d = t.data, last = 0, mm;
      while ((mm = NAME.exec(d))) {
        if (mm.index > last) f.appendChild(document.createTextNode(d.slice(last, mm.index)));
        var s = document.createElement("span"); s.className = "notranslate bp-name"; s.setAttribute("translate", "no"); s.textContent = mm[0]; f.appendChild(s);
        last = mm.index + mm[0].length;
      }
      if (last < d.length) f.appendChild(document.createTextNode(d.slice(last)));
      // Inside a flex button the pieces would each become their own flex item, so keep them in one span.
      if (/flex|grid/.test(getComputedStyle(p).display)) { var one = document.createElement("span"); one.appendChild(f); f = one; }
      p.replaceChild(f, t);
    });
    NAME.lastIndex = 0;
  }
  keepNames(document.body);
  new MutationObserver(function (ms) { ms.forEach(function (x) { x.addedNodes.forEach(keepNames); }); }).observe(document.body, { childList: true, subtree: true });

  // Google trims the spaces beside a protected name ("paraMad Fresh KitchenNo se"), so put them back as margins.
  function respace() {
    [].forEach.call(document.querySelectorAll(".bp-name"), function (el) {
      var box = el;
      while (box.parentNode && box.parentNode.childNodes.length === 1 && /^(B|STRONG|EM|I|SPAN|SMALL)$/.test(box.parentNode.nodeName)) box = box.parentNode;
      var a = box.previousSibling, b = box.nextSibling, at = a ? a.textContent : "", bt = b ? b.textContent : "";
      box.style.marginLeft = at && /[^\s(¿¡]$/.test(at) ? ".25em" : "";
      box.style.marginRight = bt && /^[^\s.,;:!?)]/.test(bt) ? ".25em" : "";
    });
  }
  new MutationObserver(function () { if (/translated/.test(document.documentElement.className)) { setTimeout(respace, 800); setTimeout(respace, 2500); } }).observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  // A slow translation finishes after those two passes ("nelBarro'sCucina" on 11/3), so also run once Google stops rewriting.
  var rt;
  new MutationObserver(function () { if (/translated/.test(document.documentElement.className)) { clearTimeout(rt); rt = setTimeout(respace, 400); } }).observe(document.body, { childList: true, subtree: true, characterData: true });

  // <site-lang:engine>
  /* ---------- Built-in languages ----------
     The site's own translations (lang/es.json etc., written from tools-lang-strings.json) are applied to every
     text node and label, and to anything the page adds later (menu cards, the cart, Etta). A line is matched by
     its words with numbers and prices as {0} slots (the same rule the extractor in projects/site-lang uses). */
  function langNorm(s) { return String(s).replace(/[   ]/g, " ").replace(/\s+/g, " ").trim(); }
  var LANG_NUM = /\$\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?/g;
  function langKey(s) { var nums = [], i = 0; var key = langNorm(s).replace(LANG_NUM, function (x) { nums.push(x); return "{" + (i++) + "}"; }); return { key: key, nums: nums }; }
  function langFill(t, nums) { return t.replace(/\{(\d+)\}/g, function (x, k) { return nums[+k] != null ? nums[+k] : x; }); }
  function langWorth(key) { return /[A-Za-z]{2}/.test(key.replace(/\{\d+\}/g, "")); }
  var dict = null, outs = new WeakMap(), miss = window.__langMissing = new Set();
  var TSKIP = /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|CODE|PRE)$/, OFF = '.notranslate,[translate="no"],[data-lang],.lang-busy';
  var ATTRS = ["placeholder", "aria-label", "alt", "title"];
  /* Lines the page builds from parts (the drink lab's "Bayou Mango & Peach Lemonade") come from __patterns:
     [regex, template]. In a template $1 is the group as written, %1 the group translated (whole line from the
     dictionary, else word by word from __words, joining "&" and "and" with the language's own word), and %c1 the
     same in sentence case. */
  var vals = null, made = new Set(), pats = [];
  function prepare() {
    vals = new Set(); made = new Set();
    Object.keys(dict).forEach(function (k) { if (typeof dict[k] === "string") vals.add(langKey(dict[k]).key); });
    pats = (dict.__patterns || []).map(function (p) { return [new RegExp(p[0]), p[1]]; });
  }
  function words(g) {
    var W = dict.__words || {};
    return g.split(/( & | and |, )/).map(function (part) {
      var s = part.trim();
      if (part !== s || !s) return s ? " " + (W[s] != null ? W[s] : s) + " " : part;
      if (W[s] != null) return W[s];
      if (dict[s] != null) return dict[s];
      var lo = s.toLowerCase(); return W[lo] != null ? W[lo] : s;
    }).join("").replace(/ +/g, " ").replace(/ ,/g, ",");
  }
  function byPattern(text) {
    for (var i = 0; i < pats.length; i++) {
      var mm = text.match(pats[i][0]); if (!mm) continue;
      return pats[i][1].replace(/%c(\d)|%(\d)|\$(\d)/g, function (x, c, t, r) {
        if (r) return mm[+r] || "";
        var v = words(mm[+(c || t)] || "");
        return c ? v.charAt(0).toUpperCase() + v.slice(1).toLowerCase() : v;
      });
    }
    return null;
  }
  // The translation for one line, or null. Text already in the target language is left alone quietly.
  function look(raw) {
    var k = langKey(raw); if (!langWorth(k.key)) return null;
    if (dict[k.key] != null) return langFill(dict[k.key], k.nums);
    var p = byPattern(langNorm(raw)); if (p != null) { made.add(langNorm(p)); return p; }
    if (!vals.has(k.key) && !made.has(langNorm(raw))) miss.add(k.key);
    return null;
  }
  function trText(t) {
    var p = t.parentElement; if (!p || TSKIP.test(p.nodeName) || p.closest(OFF)) return;
    if (outs.get(t) === t.data) return; // our own translation
    var tr = look(t.data); if (tr == null) return;
    var out = t.data.match(/^\s*/)[0] + tr + t.data.match(/\s*$/)[0];
    outs.set(t, out); if (t.data !== out) t.data = out;
  }
  var aouts = new WeakMap();
  function trAttrs(el) {
    if (el.closest(OFF)) return;
    var mine = aouts.get(el) || {};
    ATTRS.concat(/^(button|submit)$/.test(el.type) ? ["value"] : []).forEach(function (a) {
      var v = el.getAttribute(a); if (!v || mine[a] === v) return;
      var out = look(v); if (out == null) return;
      mine[a] = out; if (v !== out) el.setAttribute(a, out);
    });
    aouts.set(el, mine);
  }
  function trTree(root) {
    if (!dict || !root) return;
    if (root.nodeType === 3) return trText(root);
    if (root.nodeType !== 1) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())) trText(n);
    if (root.matches && root.matches("[" + ATTRS.join("],[") + "],input")) trAttrs(root);
    [].forEach.call(root.querySelectorAll("[" + ATTRS.join("],[") + "],input[type=button],input[type=submit]"), trAttrs);
  }
  var refit = 0;
  // Sites that size text to fit (bb.js bbFit, the hero headline) re-fit once the translated words are in.
  function afterPass() { clearTimeout(refit); refit = setTimeout(function () { if (window.bbFit) window.bbFit(); if (typeof fitHero === "function") fitHero(); }, 120); }
  function applyAll() {
    trTree(document.body);
    var tk = langKey(document.title); if (dict[tk.key]) document.title = langFill(dict[tk.key], tk.nums);
    var de = document.documentElement; de.lang = current; de.classList.add("site-lang", "translated-ltr");
    if (!window.__langReadyAt) window.__langReadyAt = Math.round(performance.now()); // read by the checker
    afterPass();
  }
  var watching = false;
  function watch() {
    if (watching) return; watching = true;
    new MutationObserver(function (ms) {
      ms.forEach(function (x) {
        if (x.type === "characterData") trText(x.target);
        else if (x.type === "attributes") trAttrs(x.target);
        else x.addedNodes.forEach(trTree);
      });
      afterPass();
    }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    // Apps that change pages without a reload (Next.js) set a new tab title; translate it too.
    var tEl = document.querySelector("title");
    if (tEl) new MutationObserver(function () {
      var tk = langKey(document.title); if (dict && dict[tk.key] != null) { var nt = langFill(dict[tk.key], tk.nums); if (document.title !== nt) document.title = nt; }
    }).observe(tEl, { childList: true, characterData: true, subtree: true });
  }
  function cacheGet(code) { try { return JSON.parse(localStorage.getItem("sitelang:" + code) || "null"); } catch (e) { return null; } }
  function cachePut(code, txt) { try { localStorage.setItem("sitelang:" + code, txt); } catch (e) {} }
  // A copy kept in the browser translates the next page before it is seen; the file is still fetched each time
  // and replaces the copy, so an updated translation shows on the following page.
  function startBuilt(code) {
    var have = cacheGet(code);
    if (have) { dict = have; prepare(); applyAll(); watch(); }
    fetch(LANG_BASE + code + ".json", { cache: "no-cache" }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (txt) {
      var fresh = JSON.parse(txt); cachePut(code, txt);
      if (current !== code) return;
      dict = fresh; prepare(); applyAll(); watch();
    }).catch(function () { if (!dict) { setNamed("sitelang", "", true); setCookie("/en/" + code); location.reload(); } }); // no file: fall back to Google
  }
  // The language files start downloading when a guest reaches for the Translate button, so the first switch
  // does not wait on the network (about a second on a slow connection).
  var fetched = {};
  function prefetch() {
    Object.keys(BUILT).forEach(function (code) {
      if (fetched[code]) return; fetched[code] = 1;
      fetch(LANG_BASE + code + ".json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.text() : null; }).then(function (txt) { if (txt) { JSON.parse(txt); cachePut(code, txt); } }).catch(function () {});
    });
  }
  ["pointerdown", "pointerover", "focusin"].forEach(function (ev) {
    document.addEventListener(ev, function (e) { if (e.target.closest && e.target.closest('.lang-btn,[aria-label="Translate this site"]')) prefetch(); }, true);
  });
  if (BUILT[current]) { startBuilt(current); return; }
  // </site-lang:engine>
  // Google's engine, loaded after the page so it never slows the first screen.
  var host = document.createElement("div"); host.id = "google_translate_element"; host.className = "sr-only"; host.setAttribute("aria-hidden", "true"); document.body.appendChild(host);
  window.googleTranslateElementInit = function () { new google.translate.TranslateElement({ pageLanguage: "en", autoDisplay: false }, "google_translate_element"); };
  function load() { var s = document.createElement("script"); s.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit"; s.async = true; document.body.appendChild(s); }
  load();
})();
