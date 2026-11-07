/* === EAI ACCESSIBILITY WIDGET v2 ===
 * 12-tool visual toolkit + keyboard shortcuts + WCAG 2.1 AA conformance posture.
 * Self-contained: injects own CSS + HTML + behavior on DOMContentLoaded.
 * Persists user choices in localStorage. Honors prefers-reduced-motion.
 * Reusable across all EAI client builds.
 */
(function () {
  'use strict';
  if (window.__eaiA11yLoaded) return;
  window.__eaiA11yLoaded = true;

  /* ---------- STYLES ---------- */
  var css = `
    :root { --eai-a-yellow: var(--a11y-brand, #FFD700);
            --eai-a-on-brand: var(--a11y-brand-ink, #0a0a0a);
            --eai-a-bg: #181818; --eai-a-bg-alt: #0a0a0a; --eai-a-text: #fff; --eai-a-muted: #BFBFBF; --eai-a-border: #2a2a2a; }
    #eai-a-toggle { position: fixed; bottom: 22px; left: 22px; z-index: 999998; width: 56px; height: 56px; background: var(--eai-a-yellow); color: var(--eai-a-on-brand); border: 2px solid #000; border-radius: 50%; cursor: pointer; box-shadow: 0 4px 16px rgba(0,0,0,.45); display: flex; align-items: center; justify-content: center; transition: transform .2s; padding: 0; }
    #eai-a-toggle:hover, #eai-a-toggle:focus-visible { transform: scale(1.08); outline: 3px solid #000; outline-offset: 3px; }
    #eai-a-toggle svg { width: 30px; height: 30px; }
    #eai-a-panel { position: fixed; bottom: 92px; left: 22px; z-index: 999999; width: 340px; max-width: calc(100vw - 44px); max-height: 80vh; overflow-y: auto; background: var(--eai-a-bg); color: var(--eai-a-text); border: 2px solid var(--eai-a-yellow); border-radius: 14px; box-shadow: 0 12px 40px rgba(0,0,0,.7); padding: 16px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 14px; line-height: 1.4; display: none; }
    #eai-a-panel.eai-a-open { display: block; }
    #eai-a-panel header { display: flex; align-items: center; justify-content: space-between; padding-bottom: 10px; border-bottom: 1px solid var(--eai-a-border); margin-bottom: 12px; }
    #eai-a-panel header h2 { font-size: 13px; font-weight: 700; color: var(--eai-a-yellow); letter-spacing: 1px; text-transform: uppercase; margin: 0; }
    #eai-a-close { background: transparent; border: none; color: #999; font-size: 20px; cursor: pointer; padding: 4px 8px; line-height: 1; }
    #eai-a-close:hover, #eai-a-close:focus-visible { color: var(--eai-a-yellow); outline: 2px solid var(--eai-a-yellow); outline-offset: 2px; border-radius: 4px; }
    #eai-a-panel h3 { font-size: 10px; font-weight: 700; color: var(--eai-a-muted); letter-spacing: 1.2px; text-transform: uppercase; margin: 14px 0 8px 0; }
    .eai-a-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; margin-bottom: 4px; }
    .eai-a-btn { background: transparent; border: 1px solid var(--eai-a-border); color: var(--eai-a-text); padding: 10px 4px; border-radius: 8px; cursor: pointer; font-family: inherit; font-size: 11px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 5px; transition: border-color .2s, background .2s, color .2s; min-height: 64px; }
    .eai-a-btn:hover, .eai-a-btn:focus-visible { border-color: var(--eai-a-yellow); background: rgba(255,215,0,.08); outline: none; }
    .eai-a-btn[aria-pressed="true"], .eai-a-btn.eai-a-active { border-color: var(--eai-a-yellow); background: rgba(255,215,0,.16); color: var(--eai-a-yellow); }
    .eai-a-btn svg { width: 22px; height: 22px; stroke: currentColor; fill: none; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
    .eai-a-btn-label { font-weight: 600; line-height: 1.2; }
    .eai-a-btn-level { font-size: 9px; opacity: .7; margin-top: 1px; }
    .eai-a-utility { background: transparent; border: 1px solid var(--eai-a-border); color: var(--eai-a-text); padding: 10px 12px; border-radius: 8px; cursor: pointer; font-family: inherit; font-size: 12px; text-align: left; width: 100%; margin-bottom: 6px; transition: border-color .2s; display: flex; align-items: center; gap: 8px; }
    .eai-a-utility:hover, .eai-a-utility:focus-visible { border-color: var(--eai-a-yellow); outline: none; }
    .eai-a-reset { width: 100%; background: transparent; border: 1px solid #555; color: #999; padding: 10px; border-radius: 8px; cursor: pointer; font-family: inherit; font-size: 12px; margin-top: 10px; transition: border-color .2s, color .2s; }
    .eai-a-reset:hover, .eai-a-reset:focus-visible { border-color: #e8365d; color: #e8365d; outline: none; }
    .eai-a-trust { margin-top: 14px; padding: 12px; background: rgba(255,215,0,.06); border: 1px solid rgba(255,215,0,.25); border-radius: 8px; font-size: 11px; line-height: 1.5; color: var(--eai-a-text); }
    .eai-a-trust strong { color: var(--eai-a-yellow); display: block; margin-bottom: 4px; }
    .eai-a-trust a { color: var(--eai-a-yellow); }
    .eai-a-shortcuts { font-size: 11px; color: var(--eai-a-muted); margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--eai-a-border); }
    .eai-a-shortcuts kbd { display: inline-block; padding: 1px 6px; background: var(--eai-a-bg-alt); border: 1px solid var(--eai-a-border); border-radius: 3px; font-family: monospace; font-size: 10px; margin: 0 2px; }

    /* === MODE STYLES === */
    .eai-a-focus *:focus, .eai-a-focus a:hover, .eai-a-focus button:hover, .eai-a-focus input:hover, .eai-a-focus select:hover, .eai-a-focus textarea:hover { outline: 4px solid var(--eai-a-yellow) !important; outline-offset: 3px !important; }
    body.eai-a-cursor, body.eai-a-cursor * { cursor: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 44 44'><polygon points='3,3 3,32 12,24 19,38 26,35 19,21 30,21' fill='%23FFD700' stroke='%23000' stroke-width='2.5'/></svg>") 0 0, auto !important; }
    .eai-a-highlight a, .eai-a-highlight button, .eai-a-highlight [role="button"] { outline: 2px solid var(--eai-a-yellow) !important; outline-offset: 2px !important; background-color: rgba(255,215,0,.12) !important; }
    .eai-a-highlight h1, .eai-a-highlight h2, .eai-a-highlight h3 { outline: 1px dashed var(--eai-a-yellow) !important; outline-offset: 4px !important; }
    html.eai-a-contrast-1 { filter: invert(1) hue-rotate(180deg); background: #fff; }
    html.eai-a-contrast-1 img, html.eai-a-contrast-1 video, html.eai-a-contrast-1 iframe, html.eai-a-contrast-1 #eai-a-toggle, html.eai-a-contrast-1 #eai-a-panel { filter: invert(1) hue-rotate(180deg); }
    body.eai-a-contrast-2, body.eai-a-contrast-2 * { background: #000 !important; color: #fff !important; border-color: #fff !important; }
    body.eai-a-contrast-2 #eai-a-toggle { background: #FFD700 !important; color: #000 !important; }
    body.eai-a-contrast-3, body.eai-a-contrast-3 * { background: #000 !important; color: #FFD700 !important; border-color: #FFD700 !important; }
    body.eai-a-contrast-3 #eai-a-toggle { background: #FFD700 !important; color: #000 !important; }
    html.eai-a-color-1 { filter: saturate(2.2); }
    html.eai-a-color-2 { filter: saturate(.5); }
    html.eai-a-color-3 { filter: grayscale(1); }
    body.eai-a-no-anim *, body.eai-a-no-anim *::before, body.eai-a-no-anim *::after { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
    body.eai-a-text-1 { font-size: 112% !important; }
    body.eai-a-text-2 { font-size: 128% !important; }
    body.eai-a-text-3 { font-size: 148% !important; }
    body.eai-a-spacing, body.eai-a-spacing * { letter-spacing: .12em !important; word-spacing: .22em !important; line-height: 1.9 !important; }
    body.eai-a-font, body.eai-a-font *:not(svg):not(svg *) { font-family: Verdana, Tahoma, "Trebuchet MS", sans-serif !important; }
    body.eai-a-images img:not(#eai-a-panel img):not(#eai-a-toggle img) { opacity: 0 !important; }
    body.eai-a-images img:not(#eai-a-panel img):not(#eai-a-toggle img)::after { content: attr(alt) " [image]"; display: block; opacity: 1; padding: 6px 10px; background: rgba(255,215,0,.18); color: var(--eai-a-text); border: 1px dashed var(--eai-a-yellow); }

    /* GUIDE & WINDOW */
    #eai-a-guide { display: none; position: fixed; left: 0; right: 0; height: 36px; background: rgba(255,215,0,.16); border-top: 2px solid var(--eai-a-yellow); border-bottom: 2px solid var(--eai-a-yellow); pointer-events: none; z-index: 999997; }
    body.eai-a-guide #eai-a-guide { display: block; }
    #eai-a-window { display: none; position: fixed; inset: 0; pointer-events: none; z-index: 999997; background: radial-gradient(circle 180px at var(--eai-a-mx, 50%) var(--eai-a-my, 50%), transparent 60%, rgba(0,0,0,.78) 100%); }
    body.eai-a-window #eai-a-window { display: block; }

    /* prefers-reduced-motion default */
    @media (prefers-reduced-motion: reduce) {
      #eai-a-toggle { transition: none !important; }
    }
  `;

  /* ---------- ICONS (inline SVG paths) ---------- */
  function svg(d) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + '</svg>'; }
  var ICONS = {
    a11y: svg('<circle cx="13" cy="4" r="1.7"/><rect x="11.8" y="6.2" width="2.4" height="6" rx="0.4"/><path d="M14 7.4l3.6 3.6-1.1 1.1-3.6-3.6z"/><rect x="11.8" y="11.6" width="6.4" height="1.8" rx="0.4"/><path d="M16.8 12.8l1.5 3.4-1.7.7-1.5-3.4z"/><path fill-rule="evenodd" d="M11 13.8a4.7 4.7 0 100 9.4 4.7 4.7 0 000-9.4zm0 1.6a3.1 3.1 0 110 6.2 3.1 3.1 0 010-6.2z"/>'),
    focus: svg('<rect x="4" y="4" width="16" height="16" rx="1.5"/><circle cx="12" cy="12" r="2"/>'),
    cursor: svg('<path d="M4 4l8 18 2-8 8-2z"/>'),
    highlight: svg('<path d="M4 18l9-9 3 3-9 9H4zM13 9l3-3 3 3-3 3"/>'),
    contrast: svg('<circle cx="12" cy="12" r="9"/><path d="M12 3v18"/>'),
    color: svg('<circle cx="12" cy="12" r="9"/><path d="M12 3a4 9 0 010 18"/>'),
    anim: svg('<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>'),
    text: svg('<path d="M4 6h16M4 12h12M4 18h8"/>'),
    spacing: svg('<path d="M3 6v12M21 6v12M7 9h10M7 15h10"/>'),
    font: svg('<path d="M5 19l7-15 7 15M8 14h8"/>'),
    guide: svg('<path d="M3 12h18M3 6h18M3 18h18"/>'),
    window: svg('<rect x="4" y="5" width="16" height="14" rx="1.5"/><circle cx="12" cy="12" r="3"/>'),
    images: svg('<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5L5 20"/>'),
    nav: svg('<path d="M4 6h16M4 12h16M4 18h10"/>'),
    reset: svg('<path d="M4 4v6h6M20 20v-6h-6"/><path d="M20 8a8 8 0 00-14-2M4 16a8 8 0 0014 2"/>'),
  };

  /* ---------- CONFIG ---------- */
  var TOOLS = [
    { id: 'focus',     label: 'Focus',     mode: 'class',  target: 'body', className: 'eai-a-focus',    levels: 1 },
    { id: 'cursor',    label: 'Cursor',    mode: 'class',  target: 'body', className: 'eai-a-cursor',   levels: 1 },
    { id: 'highlight', label: 'Highlight', mode: 'class',  target: 'body', className: 'eai-a-highlight',levels: 1 },
    { id: 'contrast',  label: 'Contrast',  mode: 'cycle',  target: 'body', prefix: 'eai-a-contrast-',   levels: 3, levelLabels: ['Invert','Dark','Yellow'] },
    { id: 'color',     label: 'Color Shift', mode: 'cycle',target: 'html', prefix: 'eai-a-color-',      levels: 3, levelLabels: ['Saturate','Desat','Mono'] },
    { id: 'anim',      label: 'Animation', mode: 'class',  target: 'body', className: 'eai-a-no-anim',  levels: 1, activeLabel: 'Paused' },
    { id: 'text',      label: 'Text Size', mode: 'cycle',  target: 'body', prefix: 'eai-a-text-',       levels: 3, levelLabels: ['+12%','+28%','+48%'] },
    { id: 'spacing',   label: 'Spacing',   mode: 'class',  target: 'body', className: 'eai-a-spacing',  levels: 1 },
    { id: 'font',      label: 'Font',      mode: 'class',  target: 'body', className: 'eai-a-font',     levels: 1, activeLabel: 'Verdana' },
    { id: 'guide',     label: 'Guide',     mode: 'class',  target: 'body', className: 'eai-a-guide',    levels: 1, special: 'guide' },
    { id: 'window',    label: 'Window',    mode: 'class',  target: 'body', className: 'eai-a-window',   levels: 1, special: 'window' },
    { id: 'images',    label: 'Images',    mode: 'class',  target: 'body', className: 'eai-a-images',   levels: 1, activeLabel: 'Hidden' },
  ];

  /* ---------- STATE ---------- */
  var STORAGE_KEY = 'eai-a-state';
  var state = {};
  try { state = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch (e) { state = {}; }
  function saveState() { try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) {} }

  /* ---------- DOM HELPERS ---------- */
  function el(tag, props, children) {
    var e = document.createElement(tag);
    if (props) Object.keys(props).forEach(function (k) {
      if (k === 'className') e.className = props[k];
      else if (k === 'innerHTML') e.innerHTML = props[k];
      else if (k.indexOf('on') === 0) e.addEventListener(k.slice(2).toLowerCase(), props[k]);
      else if (k === 'data') Object.keys(props.data).forEach(function (dk) { e.dataset[dk] = props.data[dk]; });
      else e.setAttribute(k, props[k]);
    });
    if (children) (Array.isArray(children) ? children : [children]).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }

  /* ---------- TOOL APPLY/REMOVE ---------- */
  function targetEl(t) { return t === 'html' ? document.documentElement : document.body; }
  function applyTool(tool, level) {
    var t = targetEl(tool.target);
    if (tool.mode === 'class') {
      if (level > 0) t.classList.add(tool.className);
      else t.classList.remove(tool.className);
    } else if (tool.mode === 'cycle') {
      for (var i = 1; i <= tool.levels; i++) t.classList.remove(tool.prefix + i);
      if (level > 0) t.classList.add(tool.prefix + level);
    }
  }
  function setTool(toolId, level) {
    var tool = TOOLS.find(function (t) { return t.id === toolId; });
    if (!tool) return;
    state[toolId] = level;
    applyTool(tool, level);
    saveState();
    refreshButton(toolId);
  }
  function cycleTool(toolId) {
    var tool = TOOLS.find(function (t) { return t.id === toolId; });
    if (!tool) return;
    var cur = state[toolId] || 0;
    var next = (cur + 1) % (tool.levels + 1);
    setTool(toolId, next);
  }

  function refreshButton(toolId) {
    var btn = document.querySelector('[data-eai-tool="' + toolId + '"]');
    if (!btn) return;
    var tool = TOOLS.find(function (t) { return t.id === toolId; });
    var level = state[toolId] || 0;
    btn.setAttribute('aria-pressed', level > 0 ? 'true' : 'false');
    btn.classList.toggle('eai-a-active', level > 0);
    var levelEl = btn.querySelector('.eai-a-btn-level');
    if (levelEl) {
      if (level > 0 && tool.levels > 1 && tool.levelLabels) levelEl.textContent = tool.levelLabels[level - 1];
      else if (level > 0 && tool.activeLabel) levelEl.textContent = tool.activeLabel;
      else if (level > 0) levelEl.textContent = 'On';
      else levelEl.textContent = '';
    }
  }

  function reset() {
    TOOLS.forEach(function (tool) { applyTool(tool, 0); });
    state = {};
    saveState();
    TOOLS.forEach(function (tool) { refreshButton(tool.id); });
  }

  /* ---------- PANEL UI ---------- */
  function buildPanel() {
    var panel = el('div', { id: 'eai-a-panel', role: 'dialog', 'aria-modal': 'false', 'aria-labelledby': 'eai-a-title' });

    var header = el('header');
    header.appendChild(el('h2', { id: 'eai-a-title' }, 'Accessibility'));
    var closeBtn = el('button', { id: 'eai-a-close', type: 'button', 'aria-label': 'Close accessibility menu', innerHTML: '&times;', onClick: closePanel });
    header.appendChild(closeBtn);
    panel.appendChild(header);

    panel.appendChild(el('h3', null, 'Visual Tools'));
    var grid = el('div', { className: 'eai-a-grid' });
    TOOLS.forEach(function (tool) {
      var btn = el('button', {
        className: 'eai-a-btn', type: 'button', 'data-eai-tool': tool.id,
        'aria-pressed': 'false', 'aria-label': tool.label,
        innerHTML: ICONS[tool.id] + '<span class="eai-a-btn-label">' + tool.label + '</span><span class="eai-a-btn-level"></span>',
        onClick: function () { cycleTool(tool.id); }
      });
      grid.appendChild(btn);
    });
    panel.appendChild(grid);

    panel.appendChild(el('h3', null, 'Navigation'));
    var navBtn = el('button', { className: 'eai-a-utility', type: 'button', innerHTML: ICONS.nav + ' Navigate by page structure', onClick: openPageNav });
    panel.appendChild(navBtn);

    var resetBtn = el('button', { className: 'eai-a-reset', type: 'button', innerHTML: ICONS.reset + ' Reset all', onClick: reset });
    panel.appendChild(resetBtn);

    var trust = el('div', { className: 'eai-a-trust' });
    trust.innerHTML = '<strong>WCAG 2.1 Level AA</strong>This site is built and maintained to meet the federal benchmark for ADA web accessibility. Trusted Certification badge available on production sites.';
    panel.appendChild(trust);

    var sc = el('div', { className: 'eai-a-shortcuts' });
    sc.innerHTML = 'Shortcuts: <kbd>Shift</kbd>+<kbd>=</kbd> open · <kbd>Esc</kbd> close · <kbd>Shift</kbd>+<kbd>R</kbd> reset · <kbd>n</kbd> page nav';
    panel.appendChild(sc);

    return panel;
  }

  /* ---------- PAGE-STRUCTURE NAV ---------- */
  function openPageNav() {
    var existing = document.getElementById('eai-a-nav-modal');
    if (existing) { existing.remove(); return; }
    var headings = Array.prototype.slice.call(document.querySelectorAll('h1, h2, h3, [role="main"], main, nav, footer'));
    var modal = el('div', { id: 'eai-a-nav-modal', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Page structure', style: 'position:fixed; inset:0; background:rgba(0,0,0,.85); z-index:1000000; display:flex; align-items:center; justify-content:center; padding:20px;' });
    var inner = el('div', { style: 'background:#181818; border:2px solid #FFD700; border-radius:14px; max-width:520px; width:100%; max-height:80vh; overflow-y:auto; padding:20px; color:#fff; font-family:-apple-system,BlinkMacSystemFont,sans-serif;' });
    inner.appendChild(el('h2', { style: 'color:#FFD700; font-size:14px; letter-spacing:1px; text-transform:uppercase; margin:0 0 12px 0;' }, 'Page Structure'));
    var list = el('ul', { style: 'list-style:none; padding:0; margin:0;' });
    headings.forEach(function (h, i) {
      var label = (h.tagName.toLowerCase()) + ' · ' + (h.textContent || h.getAttribute('aria-label') || '').trim().slice(0, 80);
      if (!label.trim()) return;
      var li = el('li', { style: 'border-bottom:1px solid #2a2a2a;' });
      var btn = el('button', { type: 'button', style: 'width:100%; text-align:left; background:transparent; color:#fff; border:none; padding:10px 4px; font:inherit; font-size:13px; cursor:pointer;',
        onClick: function () { h.scrollIntoView({ behavior: 'smooth', block: 'center' }); h.setAttribute('tabindex', '-1'); h.focus(); modal.remove(); } }, label);
      li.appendChild(btn);
      list.appendChild(li);
    });
    inner.appendChild(list);
    var close = el('button', { type: 'button', style: 'margin-top:14px; width:100%; background:transparent; border:1px solid #555; color:#999; padding:10px; border-radius:8px; cursor:pointer; font:inherit; font-size:12px;', onClick: function () { modal.remove(); } }, 'Close');
    inner.appendChild(close);
    modal.appendChild(inner);
    modal.addEventListener('click', function (e) { if (e.target === modal) modal.remove(); });
    document.body.appendChild(modal);
    setTimeout(function () { close.focus(); }, 0);
  }

  /* ---------- OPEN/CLOSE ---------- */
  var panelEl;
  function openPanel() { if (panelEl) { panelEl.classList.add('eai-a-open'); var t = document.getElementById('eai-a-toggle'); if (t) t.setAttribute('aria-expanded', 'true'); var c = document.getElementById('eai-a-close'); if (c) c.focus(); } }
  function closePanel() { if (panelEl) { panelEl.classList.remove('eai-a-open'); var t = document.getElementById('eai-a-toggle'); if (t) { t.setAttribute('aria-expanded', 'false'); t.focus(); } } }
  function togglePanel() { if (panelEl && panelEl.classList.contains('eai-a-open')) closePanel(); else openPanel(); }

  /* ---------- KEYBOARD ---------- */
  function onKey(e) {
    if (e.key === '=' && e.shiftKey) { e.preventDefault(); togglePanel(); }
    else if (e.key === 'Escape' && panelEl && panelEl.classList.contains('eai-a-open')) { closePanel(); }
    else if ((e.key === 'R' || e.key === 'r') && e.shiftKey) { e.preventDefault(); reset(); }
    else if (e.key === 'n' && !e.target.matches('input, textarea, [contenteditable]')) { e.preventDefault(); openPageNav(); }
  }

  /* ---------- INIT ---------- */
  function init() {
    if (document.getElementById('eai-a-toggle')) return;

    var styleEl = document.createElement('style');
    styleEl.id = 'eai-a-styles';
    styleEl.textContent = css;
    document.head.appendChild(styleEl);

    var toggle = el('button', {
      id: 'eai-a-toggle', type: 'button',
      'aria-label': 'Open accessibility menu',
      'aria-expanded': 'false', 'aria-controls': 'eai-a-panel',
      innerHTML: ICONS.a11y, onClick: togglePanel
    });
    document.body.appendChild(toggle);

    panelEl = buildPanel();
    document.body.appendChild(panelEl);

    var guide = el('div', { id: 'eai-a-guide' });
    var win = el('div', { id: 'eai-a-window' });
    document.body.appendChild(guide);
    document.body.appendChild(win);

    document.addEventListener('mousemove', function (e) {
      if (document.body.classList.contains('eai-a-guide')) {
        guide.style.top = (e.clientY - 18) + 'px';
      }
      if (document.body.classList.contains('eai-a-window')) {
        win.style.setProperty('--eai-a-mx', e.clientX + 'px');
        win.style.setProperty('--eai-a-my', e.clientY + 'px');
      }
    });

    /* Restore state */
    TOOLS.forEach(function (tool) {
      var lvl = Number(state[tool.id] || 0);
      if (lvl > 0) applyTool(tool, lvl);
      refreshButton(tool.id);
    });

    document.addEventListener('keydown', onKey);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
