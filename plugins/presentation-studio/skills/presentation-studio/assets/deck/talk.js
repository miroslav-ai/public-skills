/* presentation-studio deck runtime.
   Starts reveal.js from window.TALK and adds: QR codes, polls, workshop timers, "AI-generated"
   labels, placeholders, unit grids, statement fitting (data-fit), ink or white type over photos,
   page numbers where allowed, motion (staged arrivals, count-ups, continuity, the lively emphasis),
   interactive elements (hotspots, quiz reveal, calculator, chart views, details layer), the rehearsal
   log (L), the check overlay (C) and ?check, which writes the checks as JSON into
   <pre id="talk-check-results">. window.talkReady turns true once fitted. */
(function () {
  'use strict';
  const T = window.TALK || {};
  const query = location.search;
  const has = (p) => new RegExp('[?&]' + p + '(=|&|$)', 'i').test(query);
  const receiver = has('receiver');               // the speaker view's slide iframes
  const printing = /print-pdf/i.test(query) || (T.reveal && T.reveal.view === 'print');
  const checking = has('check');
  const still = printing || checking || has('still');   // only end states: the PDF, ?check, renders (?still), the style preview
  let reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const $$ = (root, sel) => Array.from(root.querySelectorAll(sel));
  const slides = $$(document, '.reveal .slides > section');
  const [W, H] = T.canvas || [1920, 1080];
  const lang = (T.lang || document.documentElement.lang || 'en').toLowerCase();
  window.talkReady = false;

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  const beforeNotes = (sec, node) => sec.insertBefore(node, sec.querySelector(':scope > aside.notes'));

  /* ---------- Markup added before reveal starts (so print and checks see it) ---------- */

  // [DATA: …], [STORY: …], [NAME: …], [QUOTE: …], [PHOTO: …], [CHECK: …], [TBC: …] (or bare: [DATA]) in slide
  // text get the to-do underline.
  const PH = /(\[(?:DATA|STORY|NAME|QUOTE|PHOTO|CHECK|TBC)(?:\s*:[^\]]*)?\])/;
  slides.forEach((sec) => {
    const walker = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
    const hits = [];
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (PH.test(n.data) && !n.parentElement.closest('aside.notes, svg, mark, script, style')) hits.push(n);
    }
    hits.forEach((n) => {
      const frag = document.createDocumentFragment();
      n.data.split(PH).forEach((part, i) => frag.appendChild(i % 2 ? el('mark', 'placeholder-text', part) : document.createTextNode(part)));
      n.replaceWith(frag);
    });
  });

  // <figure class="placeholder" data-need="PHOTO: …" data-from="Sofia" data-by="10 Dec" data-aspect="3:2">:
  // the final slot at the final size, saying what is needed, from whom, by when.
  $$(document, '.reveal .slides .placeholder').forEach((p) => {
    if (p.textContent.trim() || p.children.length) return;   // authored content stays
    const need = p.getAttribute('data-need') || 'Material to come';
    p.appendChild(el('span', 'ph-need', need));
    const who = [p.getAttribute('data-from'), p.getAttribute('data-by')].filter(Boolean).join(' · ');
    if (who) p.appendChild(el('span', 'ph-who', who));
    const a = (p.getAttribute('data-aspect') || '').match(/^\s*(\d+(?:\.\d+)?)\s*[:/x]\s*(\d+(?:\.\d+)?)\s*$/);
    if (a) p.style.aspectRatio = a[1] + ' / ' + a[2];
    p.setAttribute('role', 'img');
    p.setAttribute('aria-label', 'Placeholder: ' + need);
  });

  // Charts and diagrams sit on the grid's top-left corner (C1 under the headline) instead of floating centred.
  $$(document, '.reveal .slides svg:is(.chart, .diagram):not([preserveAspectRatio])').forEach((s) => s.setAttribute('preserveAspectRatio', 'xMinYMin meet'));

  // <div class="units" data-value="58" data-of="100">: the denominator as a 10-wide grid, the share in the highlight.
  $$(document, '.reveal .slides .units[data-value]').forEach((u) => {
    const v = Math.round(parseFloat(u.getAttribute('data-value')) || 0), n = Math.round(parseFloat(u.getAttribute('data-of')) || 100);
    const s = 48, g = 12, cols = 10, rows = Math.ceil(n / cols);
    let cells = '';
    for (let i = 0; i < n; i++) {
      cells += '<rect class="' + (i < v ? 'on' : 'off') + '" style="--i:' + i + ';--n:' + Math.max(1, v) + '" x="' + ((i % cols) * (s + g) + 1) + '" y="' + (Math.floor(i / cols) * (s + g) + 1) +
        '" width="' + (s - 2) + '" height="' + (s - 2) + '"/>';
    }
    u.insertAdjacentHTML('afterbegin', '<svg viewBox="0 0 ' + (cols * (s + g) - g) + ' ' + (rows * (s + g) - g) +
      '" preserveAspectRatio="xMinYMax meet" aria-hidden="true">' + cells + '</svg>');
    if (!u.getAttribute('aria-label')) { u.setAttribute('role', 'img'); u.setAttribute('aria-label', v + ' of ' + n); }
  });

  // Tables: cells holding only a figure are right-aligned (.num), and so is their column's header.
  $$(document, '.reveal .slides table').forEach((t) => {
    const rows = $$(t, 'tr');
    const figure = (t) => /^[\s\d.,:%+\-−–$€£¥()×/]*\d[\s\d.,:%+\-−–$€£¥()×/]*$/u.test(
      t.trim().replace(/^\p{L}{1,3}\.?\s+/u, '').replace(/\s*[\p{L}°]{1,4}\.?$/u, ''));
    rows.forEach((r) => Array.from(r.cells).forEach((c) => {
      if (c.tagName !== 'TD' || c.cellIndex === 0 || !figure(c.textContent)) return;
      c.classList.add('num');
      // Tabular digits, proportional separators: some faces (Schibsted) widen . and , under tnum.
      const walker = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), nodes = [];
      for (let x = walker.nextNode(); x; x = walker.nextNode()) nodes.push(x);
      nodes.forEach((x) => {
        const frag = document.createDocumentFragment();
        x.data.split(/([.,])/).forEach((bit, i) => frag.appendChild(i % 2 ? el('span', 'sep', bit) : document.createTextNode(bit)));
        x.replaceWith(frag);
      });
    }));
    const n = Math.max(0, ...rows.map((r) => r.cells.length));
    for (let i = 0; i < n; i++) {
      const tds = rows.map((r) => r.cells[i]).filter((c) => c && c.tagName === 'TD');
      if (tds.length && tds.every((c) => c.classList.contains('num'))) rows.forEach((r) => r.cells[i] && r.cells[i].classList.add('num'));
    }
  });

  $$(document, '.reveal .slides img[data-generated]').forEach((img) => {
    const tool = img.getAttribute('data-generated');
    const label = el('span', 'gen-label', 'AI-generated' + (tool && tool !== 'true' ? ' · ' + tool : ''));
    if (img.parentElement.matches('section[data-kind="image"], section.full-bleed')) { img.after(label); return; }   // sits over the image
    const fig = el('figure', 'gen-figure');   // keeps image and label in one grid slot
    img.replaceWith(fig);
    fig.append(img, label);
  });

  if (window.qrcode) qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
  function qrInto(box, url) {
    box.textContent = '';
    if (!url) { box.appendChild(el('div', 'qr-pending', 'QR: link to come')); return; }
    try {
      const q = qrcode(0, 'M');
      q.addData(url);
      q.make();
      box.insertAdjacentHTML('afterbegin', q.createSvgTag({ cellSize: 1, margin: 0, scalable: true }));
      box.firstElementChild.setAttribute('aria-hidden', 'true');
    } catch (e) {
      box.appendChild(el('div', 'qr-pending', 'QR: link too long'));
    }
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', 'QR code: ' + url);
    const shown = box.appendChild(el('p', 'qr-url'));
    url.replace(/^https?:\/\//, '').replace(/\/$/, '').split('/').forEach((bit, i) => {
      if (i) shown.append('/', el('wbr'));   // long URLs wrap after a slash
      shown.append(bit);
    });
  }
  // Generic QR boxes first: poll QR boxes below get their own join URL.
  $$(document, '.reveal .slides .qr').forEach((box) => qrInto(box, box.getAttribute('data-url') || T.qr_url || ''));

  const onShow = [];   // (section) => void, run whenever a slide becomes current

  $$(document, '.reveal .slides > section[data-poll]').forEach((sec) => {
    let p;
    try { p = JSON.parse(sec.getAttribute('data-poll')); } catch (e) { return; }
    const hands = p.service === 'hands', options = p.options || [];
    const quiz = Number.isInteger(p.answer) && p.answer >= 1 && p.answer <= options.length;   // a quiz reveal
    if (p.question && !sec.querySelector('h1, h2')) sec.insertBefore(el('h2', null, p.question), sec.firstChild);
    const wrap = el('div', 'poll poll-' + (p.service || 'other') + (quiz ? ' quiz' : ''));
    const main = wrap.appendChild(el('div', 'poll-main'));
    const list = main.appendChild(el('ol', 'poll-options' + (hands ? ' hands' : '')));
    options.forEach((o, i) => {
      const opt = list.appendChild(el('li', quiz && i === p.answer - 1 ? 'answer' : null)).appendChild(el(quiz ? 'button' : 'span', 'poll-option', o));
      if (quiz) opt.type = 'button';
    });
    if (quiz) {   // the explanation is the build step; showing it marks the answer (template.html)
      const explain = main.appendChild(el('p', 'poll-explain fragment ps-step', p.explain || ''));
      $$(list, 'button').forEach((b) => b.addEventListener('click', () => stepTo(explain, true)));
      sec.choose = () => stepTo(explain, true);
    }
    if (!hands) {
      const join = wrap.appendChild(el('div', 'poll-join'));
      qrInto(join.appendChild(el('div', 'qr')), p.join_url || '');
      if (p.code) join.appendChild(el('p', 'poll-code', 'Code')).appendChild(el('strong', null, p.code));
    }
    if (p.notice) wrap.appendChild(el('p', 'poll-notice source', p.notice));
    beforeNotes(sec, wrap);
    if (p.service === 'own' && p.results_url) ownResults(sec, list, main.appendChild(el('p', 'poll-status')), p.results_url);
  });

  // Own poll: GET results_url -> {question, options, counts|null, total, open}; counts stay null
  // until enough votes are in. Plain GET (no custom headers, so no CORS preflight).
  function ownResults(sec, list, status, url) {
    const tick = () => {
      if (!sec.classList.contains('present') || document.hidden) return;
      fetch(url).then((r) => (r.ok ? r.json() : null)).then((d) => {
        if (!d) return;
        if (!Array.isArray(d.counts)) { status.textContent = 'Waiting for more votes (' + (d.total || 0) + ' so far)'; return; }
        const max = Math.max(1, ...d.counts);
        $$(list, ':scope > li').forEach((li, i) => {
          const n = d.counts[i] || 0;
          const count = li.querySelector('.poll-count') || li.firstElementChild.insertAdjacentElement('afterend', el('span', 'poll-count'));
          const bar = li.querySelector('.poll-bar') || li.appendChild(el('span', 'poll-bar'));
          count.textContent = n;
          bar.style.setProperty('--v', n / max);
        });
        status.textContent = (d.total || 0) + ' votes' + (d.open === false ? ' · poll closed' : '');
      }).catch(() => {});   // offline: keep the last state, say nothing
    };
    setInterval(tick, 3000);
    onShow.push((s) => { if (s === sec) tick(); });
  }

  // Workshop timer: counts down from the first time its slide is shown; click restarts it.
  const fmt = (s) => Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  $$(document, '.reveal .slides .timer').forEach((t) => {
    const total = Math.round(parseFloat(t.getAttribute('data-minutes') || '0') * 60);
    t.setAttribute('role', 'timer');
    t.textContent = fmt(total);
    t.start = () => {
      clearInterval(t.iv);
      const end = Date.now() + total * 1000;
      t.classList.remove('done');
      t.iv = setInterval(() => {
        const left = Math.max(0, Math.round((end - Date.now()) / 1000));
        t.textContent = fmt(left);
        if (!left) { clearInterval(t.iv); t.classList.add('done'); }
      }, 250);
    };
    t.addEventListener('click', t.start);
  });
  onShow.push((sec) => $$(sec, '.timer').forEach((t) => { if (!t.iv && !printing && !checking) t.start(); }));

  // Furniture: none in present mode. Page numbers when people refer to slides (slide_numbers), in read
  // mode and in print; the footer line (talk.json "footer") only in read mode.
  const readMode = T.mode === 'read';
  if (!T.preview && (readMode || printing || T.slide_numbers)) {   // the style preview shows none
    slides.forEach((sec, i) => {
      if (/^(title|image)$/.test(sec.getAttribute('data-kind')) || sec.classList.contains('full-bleed')) return;
      const f = el('div', 'talk-footer' + (readMode || printing ? '' : ' big'));
      f.setAttribute('aria-hidden', 'true');
      f.append(el('span', null, readMode ? T.footer || '' : ''), el('span', 'talk-num', String(i + 1)));
      beforeNotes(sec, f);
    });
  }

  /* ---------- Motion: the level per slide, continuity, staging order, count-ups and the lively emphasis ---------- */

  const html = document.documentElement;
  const levelOf = (sec) => sec.getAttribute('data-motion') || T.motion || 'calm';
  slides.forEach((sec) => sec.setAttribute('data-motion', levelOf(sec)));
  const moving = () => !still && !receiver && !reduce;
  html.classList.toggle('ps-still', still);
  html.classList.toggle('ps-moving', moving());

  // Continuity: consecutive slides of one data-series that share a data-id auto-animate (reveal moves the matched parts).
  slides.forEach((sec, i) => {
    const prev = slides[i - 1], name = sec.getAttribute('data-series');
    if (!prev || !name || prev.getAttribute('data-series') !== name || levelOf(sec) === 'calm' || levelOf(prev) === 'calm') return;
    const ids = new Set($$(prev, '[data-id]').map((e) => e.getAttribute('data-id')));
    if (!$$(sec, '[data-id]').some((e) => ids.has(e.getAttribute('data-id')))) return;
    [prev, sec].forEach((s) => { s.setAttribute('data-auto-animate', ''); if (!s.hasAttribute('data-auto-animate-id')) s.setAttribute('data-auto-animate-id', name); });
  });

  // Staging order (--i, read by template.html) and drawable strokes (pathLength 1: one dash covers any length).
  const DRAW = ':is(line, path, polyline):is(.line, .line-2, .hi-line, .ghost, .leader, .l1, .l2, .l3, .l4, .l5, .l6)';
  [[':scope > :is(ul, ol)', ':scope > li'], [':scope > table', 'tr'], ['.poll-options', ':scope > li'], ['.compare', ':scope > *'],
    ['figure.hotspots', '.hotspot'], ['svg.chart', 'rect:is(.highlight, .context, .s1, .s2, .s3, .s4, .s5, .s6)'], ['svg.chart', ':is(.dot, .dot-ink, .dot-hi)'],
    ['svg.diagram', ':is(rect, circle, ellipse, polygon, text, path:not(.line, .line-2, .hi-line, .ghost, .leader))'], ['svg.diagram', DRAW]]
    .forEach(([box, item]) => slides.forEach((sec) => $$(sec, box).forEach((b) => $$(b, item).forEach((e, i) => e.style.setProperty('--i', i)))));
  $$(document, '.reveal .slides svg ' + DRAW).forEach((e) => e.setAttribute('pathLength', '1'));
  $$(document, '.reveal .slides svg.chart[data-chart]:not([data-grow])').forEach((s) => {   // horizontal bars and timelines grow from the left
    try { if (['bar', 'timeline'].includes(JSON.parse(s.getAttribute('data-chart')).type)) s.setAttribute('data-grow', 'x'); } catch (e) { /* build_deck.py reports bad JSON */ }
  });

  // data-count: the figure counts up from zero (or from data-count-from, so 31 -> 12 counts down) to the value written
  // in the element. Screen readers and print get the written value; the moving digits are hidden from screen readers.
  const DEC = (() => { try { return new Intl.NumberFormat(lang).formatToParts(1.5).find((x) => x.type === 'decimal').value; } catch (e) { return '.'; } })();
  function parseCount(text) {
    const m = text.match(/^(\D*)(\d(?:[\d.,'   ]*\d)?)([\s\S]*)$/);
    if (!m) return null;
    const at = m[2].lastIndexOf(DEC), frac = at < 0 ? '' : m[2].slice(at + 1), dec = frac && !/\D/.test(frac);
    const whole = dec ? m[2].slice(0, at) : m[2];
    return { pre: m[1], post: m[3], text, digits: dec ? frac.length : 0, group: (whole.match(/\D/) || [''])[0],
      value: parseFloat(whole.replace(/\D/g, '') + '.' + (dec ? frac : '0')), from: 0 };
  }
  function countText(n, p) {
    if (p >= 1) return n.text;
    const [i, f] = (n.from + (n.value - n.from) * p).toFixed(n.digits).split('.');
    return n.pre + (n.group ? i.replace(/\B(?=(\d{3})+(?!\d))/g, n.group) : i) + (f ? DEC + f : '') + n.post;
  }
  $$(document, '.reveal .slides [data-count-from]').forEach((e) => e.setAttribute('data-count', ''));
  $$(document, '.reveal .slides [data-count]').forEach((e) => {
    const n = parseCount(e.textContent);
    if (!n) return;
    n.from = parseFloat(e.getAttribute('data-count-from')) || 0;   // a plain number: data-count-from="31"
    let shown = e;
    if (!(e instanceof SVGElement)) {   // SVG text sits in a role="img" figure whose aria-label states the value
      shown = el('span', null, n.text);
      shown.setAttribute('aria-hidden', 'true');
      e.textContent = '';
      e.append(el('span', 'vh', n.text), shown);
    }
    e.count = { n, shown };
  });
  function countUp(e) {
    const { n, shown } = e.count;
    if (e.counting) e.counting.cancel();
    const a = e.counting = e.animate(null, { duration: 850, delay: 150, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'both', id: 'ps-count' });
    const tick = () => {   // follows the animation's clock, so pausing or seeking it (render.py --filmstrip) moves the digits too
      const p = a.playState === 'idle' ? 1 : a.effect.getComputedTiming().progress;
      shown.textContent = countText(n, p == null ? 1 : p);
      if (a.playState === 'paused' || (p != null && p < 1 && a.playState !== 'idle')) requestAnimationFrame(tick); else if (a.playState !== 'idle') a.cancel();
    };
    shown.textContent = countText(n, 0);
    requestAnimationFrame(tick);
  }
  const countIn = (els) => { if (moving()) els.forEach((f) => [f].concat($$(f, '[data-count]')).forEach((x) => x.count && levelOf(x.closest('section')) !== 'calm' && countUp(x))); };

  // Lively: one gentle emphasis on the element the headline names, after the slide has settled.
  const PULSE = ['[data-pulse]', 'svg.chart :is(.highlight, .s1, .dot-hi)', 'svg.diagram :is(.hi-box, .fill-hi)', ':scope > .number'];
  function pulse(sec) {
    const hit = PULSE.map((q) => $$(sec, q).filter((e) => !e.closest('.fragment:not(.visible)'))).find((l) => l.length) || [];
    hit.forEach((e) => e.animate([{ scale: 1 }, { scale: 1.06 }, { scale: 1 }], { duration: 700, delay: 1000, easing: 'ease-in-out', id: 'ps-pulse' }));
  }
  function play(sec) {   // the arrival: template.html stages it on .arrive
    sec.classList.remove('arrive');
    void sec.offsetWidth;   // restart the CSS animations
    sec.classList.add('arrive');
    $$(sec, '[data-count]').forEach((e) => { if (e.count && !e.closest('.fragment:not(.visible)')) countUp(e); });
    if (levelOf(sec) === 'lively') pulse(sec);
  }
  // reveal's own condition: then the matched parts move and the new ones fade in, with no staged arrival on top
  const autoAnimated = (from, to) => !!(Reveal.getConfig().autoAnimate && from && to && from.hasAttribute('data-auto-animate') &&
    to.hasAttribute('data-auto-animate') && from.getAttribute('data-auto-animate-id') === to.getAttribute('data-auto-animate-id') &&
    !(slides.indexOf(to) > slides.indexOf(from) ? to : from).hasAttribute('data-auto-animate-restart'));
  function arrive(sec, from) {
    if (moving() && levelOf(sec) !== 'calm' && !autoAnimated(from, sec)) play(sec);
    else sec.classList.remove('arrive');
  }

  /* ---------- Interactive elements: each is a build step, so the clicker's "next" works it; a click or a digit
     key (1–9) works it directly by moving reveal to that step. No author string is ever run as code. ---------- */

  const parts = [];   // { sec, sync }: brings an element in line with the build steps shown
  const isShown = (f) => f.classList.contains('visible');
  function stepTo(f, on) {   // show (or hide) build step f, with every step before it
    if (Reveal.getCurrentSlide() !== f.closest('.slides > section')) return;
    const i = parseInt(f.getAttribute('data-fragment-index'), 10), at = Reveal.getIndices();
    Reveal.slide(at.h, at.v, on ? i : i - 1);
  }
  const stepAfter = (node) => { const s = el('span', 'fragment ps-step'); s.hidden = true; node.after(s); return s; };
  const controls = (sec) => sec.querySelector(':scope > .talk-controls') || beforeNotes(sec, el('div', 'talk-controls'));
  const button = (parent, cls, text, onClick) => { const b = parent.appendChild(el('button', cls, text)); b.type = 'button'; b.addEventListener('click', onClick); return b; };
  const WORDS = { cs: ['Podrobnosti', 'Zpět'], sk: ['Podrobnosti', 'Späť'], de: ['Details', 'Zurück'], pl: ['Szczegóły', 'Wróć'],
    fr: ['Détails', 'Retour'] }[lang.slice(0, 2)] || ['Details', 'Back'];

  // Hotspots: <figure class="hotspots"> with <button class="hotspot" data-at="x y" data-label="…" [data-goto="s14"]>.
  let back = null;   // { h, v, f, to }: where a hotspot's detail slide returns
  $$(document, '.reveal .slides figure.hotspots').forEach((fig) => {
    const sec = fig.closest('.slides > section'), spots = $$(fig, 'button.hotspot');
    spots.forEach((b, i) => {
      const at = (b.getAttribute('data-at') || '').trim().split(/[\s,]+/).map(parseFloat), text = b.getAttribute('data-label'), to = b.getAttribute('data-goto');
      b.type = 'button';
      Object.assign(b.style, { left: at[0] + '%', top: at[1] + '%' });
      if (!b.textContent.trim()) b.textContent = i + 1;
      if (text) b.setAttribute('aria-label', text);   // a hotspot with data-goto has no label step: it opens its slide
      if (text && !to) {
        b.label = el('span', 'hotspot-label fragment ps-step' + (at[0] > 60 ? ' left' : ''), text);
        b.label.id = (sec.id || 'slide') + '-spot-' + (i + 1);
        Object.assign(b.label.style, { left: b.style.left, top: b.style.top });
        b.after(b.label);
        b.setAttribute('aria-controls', b.label.id);
      }
      b.addEventListener('click', () => (to ? detour(to) : b.label && stepTo(b.label, !isShown(b.label))));
    });
    sec.choose = (k) => spots[k - 1] && spots[k - 1].click();
    parts.push({ sec, sync: () => spots.forEach((b) => b.label && b.setAttribute('aria-expanded', String(isShown(b.label)))) });
  });
  function detour(id) {
    const to = slides.findIndex((s) => s.id === id);
    if (to < 0) return;
    back = Object.assign(Reveal.getIndices(), { to: id });
    Reveal.slide(to, 0);
  }
  function goBack() { const b = back; back = null; if (b) Reveal.slide(b.h, b.v, b.f); }
  function backControl(sec) {
    $$(document, '.talk-back').forEach((b) => b.remove());
    if (back && sec.id !== back.to) back = null;
    if (back) button(controls(sec), 'talk-back', WORDS[1], goBack);
  }

  // Chart views: <svg class="chart" data-states="Before|After">; marks carry the second view in data-alt (geometry) and
  // data-alt-text. Only these properties, with numbers or path data, ever reach the style.
  const ALT = /^(x|y|width|height|cx|cy|r|rx|ry|opacity|translate|d)$/;
  const altOf = (s) => (s || '').split(';').map((d) => d.split(':').map((x) => x.trim()))
    .filter(([k, v]) => ALT.test(k) && v && (k === 'd' ? /^[MLHVCSQTAZ\d\s.,-]+$/i.test(v) : /^-?[\d.]+%?(\s+-?[\d.]+%?)?$/.test(v)))
    .map(([k, v]) => [k, k === 'd' ? 'path("' + v + '")' : k === 'opacity' ? v : v.replace(/(-?[\d.]+)(?=\s|$)/g, '$1px')]);
  $$(document, '.reveal .slides svg[data-states]').forEach((svg) => {
    const sec = svg.closest('.slides > section'), step = stepAfter(svg);
    const marks = $$(svg, '[data-alt], [data-alt-text]').map((e) => ({ e, alt: altOf(e.getAttribute('data-alt')), text: [e.textContent, e.getAttribute('data-alt-text')] }));
    const labels = [svg.getAttribute('aria-label'), svg.getAttribute('data-alt-label') || svg.getAttribute('aria-label')];
    const group = controls(sec).appendChild(el('div', 'talk-views'));
    group.setAttribute('role', 'group');
    const views = svg.getAttribute('data-states').split('|').slice(0, 2).map((name, n) => button(group, null, name.trim(), () => stepTo(step, n === 1)));
    svg.addEventListener('click', () => stepTo(step, !isShown(step)));
    sec.choose = (k) => k <= 2 && stepTo(step, k === 2);
    let view = 0;
    parts.push({ sec, sync: () => {
      const n = isShown(step) ? 1 : 0;
      views.forEach((b, i) => b.setAttribute('aria-pressed', String(i === n)));
      if (n === view) return;
      view = n;
      marks.forEach(({ e, alt, text }) => {
        alt.forEach(([k, v]) => (n ? e.style.setProperty(k, v) : e.style.removeProperty(k)));
        if (text[1] != null) e.textContent = text[n];
      });
      if (labels[n]) svg.setAttribute('aria-label', labels[n]);
    } });
  });

  // Mini calculator: <form class="calc" data-formula="product" data-a="1/60" data-b="0" data-decimals="0"
  // data-cases="40, 15, 220 | 80, 20, 250"> with labelled range or number inputs and <output data-unit="…">.
  // Result = a × formula(inputs) + b; each prepared case after the authored values is one build step.
  const FORMULA = { linear: (x) => x[0], sum: (x) => x.reduce((p, q) => p + q, 0), product: (x) => x.reduce((p, q) => p * q, 1),
    ratio: (x) => x[0] / x[1], percent: (x) => x[0] * x[1] / 100 };
  const numOf = (s, d) => { const m = String(s || '').match(/^\s*(-?[\d.]+)\s*(?:\/\s*(-?[\d.]+)\s*)?$/); return m ? (m[2] ? m[1] / m[2] : +m[1]) : d; };
  $$(document, '.reveal .slides form.calc').forEach((form) => {
    const sec = form.closest('.slides > section'), f = FORMULA[form.getAttribute('data-formula')] || FORMULA.sum, inputs = $$(form, 'input');
    const a = numOf(form.getAttribute('data-a'), 1), b = numOf(form.getAttribute('data-b'), 0), d = parseInt(form.getAttribute('data-decimals'), 10) || 0;
    const nf = new Intl.NumberFormat(lang, { minimumFractionDigits: d, maximumFractionDigits: d }), plain = new Intl.NumberFormat(lang);
    const out = form.querySelector('output') || form.appendChild(el('output'));
    const value = el('span', 'calc-value');
    out.replaceChildren(value);
    if (out.getAttribute('data-unit')) out.append(el('span', 'calc-unit', out.getAttribute('data-unit')));
    const echo = inputs.map((i) => (i.type === 'range' ? i.insertAdjacentElement('afterend', el('span', 'calc-in')) : null));
    const update = () => {
      const r = a * f(inputs.map((i) => parseFloat(i.value) || 0)) + b;
      value.textContent = isFinite(r) ? nf.format(r) : '–';
      echo.forEach((e, k) => { if (e) e.textContent = plain.format(+inputs[k].value); });
    };
    form.addEventListener('input', update);
    form.addEventListener('submit', (e) => e.preventDefault());
    const cases = [inputs.map((i) => i.value)].concat((form.getAttribute('data-cases') || '').split('|').filter((c) => c.trim())
      .map((c) => c.split(',').map((v) => v.trim())));
    const steps = cases.slice(1).map(() => stepAfter(form.lastElementChild));
    let shownCase = -1;
    sec.choose = (k) => (k === 1 ? steps[0] && stepTo(steps[0], false) : steps[k - 2] && stepTo(steps[k - 2], true));
    parts.push({ sec, sync: () => {
      const k = steps.filter(isShown).length;
      if (k === shownCase) return;
      shownCase = k;
      cases[k].forEach((v, i) => { if (inputs[i] && v !== '' && isFinite(v)) inputs[i].value = v; });
      update();
    } });
    update();
  });

  // Details layer (read mode): every .detail on a slide is one build step after its builds; D or the button opens it.
  slides.forEach((sec) => {
    const layer = $$(sec, '.detail');
    if (!layer.length) return;
    // reveal puts numbered steps before unnumbered ones: number the rest in its own order, then the layer last
    const others = $$(sec, '.fragment:not(.detail)');
    let n = Math.max(-1, ...others.filter((f) => f.hasAttribute('data-fragment-index')).map((f) => +f.getAttribute('data-fragment-index'))) + 1;
    others.forEach((f) => { if (!f.hasAttribute('data-fragment-index')) f.setAttribute('data-fragment-index', n++); });
    layer.forEach((x) => { x.classList.add('fragment', 'ps-step'); x.setAttribute('data-fragment-index', n); });
    const b = button(controls(sec), 'details-toggle', WORDS[0], () => stepTo(layer[0], !isShown(layer[0])));
    sec.details = b;
    parts.push({ sec, sync: () => b.setAttribute('aria-expanded', String(isShown(layer[0]))) });
  });
  const syncSlide = (sec) => parts.forEach((x) => { if (x.sec === sec) x.sync(); });

  // Clicker-safe: the keys a clicker sends always move the deck, even when a control has focus, and from a hotspot's
  // detail slide they return to the hotspot. Up and down still change a focused slider or number field.
  const NAV = ['ArrowLeft', 'ArrowRight', 'PageUp', 'PageDown', ' '];
  function clickerSafe(e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const a = document.activeElement, typing = a && /^(input|textarea)$/i.test(a.tagName);
    if (back && Reveal.getCurrentSlide().id === back.to && (NAV.includes(e.key) || (e.key === 'Backspace' && !typing))) {
      e.preventDefault();
      e.stopImmediatePropagation();
      goBack();
    } else if (NAV.includes(e.key) && a && a !== document.body && a.closest('.reveal .slides')) {
      e.preventDefault();   // the control keeps its value
      a.blur();             // and reveal, seeing no focused field, moves the slide
    }
  }

  /* ---------- Fitting: statements, titles, seams, close and poll questions fill their measure ---------- */

  // Placard narrows the width axis first (--fit-widths), then every direction steps the size down
  // from --fit-max to --fit-min until the block fits in --fit-lines lines without a word overflowing.
  const LONG_WORDS = /^(cs|sk|de|pl|fi|hu)\b/.test(lang);
  const FIT_KINDS = ':is([data-kind="title"], [data-kind="statement"], [data-kind="section"], [data-kind="close"], [data-kind="qa"], [data-kind="poll"])';
  const FIT = ':scope' + FIT_KINDS + ' > :is(h1, h2), :scope > .number, :scope > .compare > .ref, :scope > blockquote.quote > p, :scope > .timer, ' +
    ':scope:is([data-kind="chart"], [data-kind="diagram"], [data-layout="chart"], [data-layout="diagram"]) > h2, ' +
    ':scope:is([data-kind="split"], [data-layout="split"], [data-kind="table"], [data-layout="table"], [data-kind="backup"]:not([data-layout]):has(> table)) > h2, [data-fit]';
  function fit(e, sec) {
    const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize);
    const num = (p, d) => parseFloat(cs.getPropertyValue(p)) || d;
    const lines = num('--fit-lines', 3), min = num('--fit-min', fs * 0.6), tall = num('--fit-height', Infinity);
    const max = Math.max(min, num('--fit-max', fs) * (LONG_WORDS ? 0.9 : 1));
    const widths = cs.getPropertyValue('--fit-widths').trim().split(/\s+/).map(Number).filter((w) => w > 0);
    if (widths.length && LONG_WORDS) widths.push(62);
    const raw = parseFloat(cs.lineHeight), lh = raw > 4 ? raw / fs : raw || 1.1;
    const set = (size, w) => { e.style.fontSize = size + 'px'; if (w) e.style.fontStretch = w + '%'; };
    const fits = (size) => e.scrollWidth <= e.clientWidth + 1 && e.offsetHeight <= Math.min(tall, lines * lh * size + 2) &&
      sec.scrollHeight <= sec.clientHeight + 1;
    for (const w of widths.length ? widths : [0]) { set(max, w); if (fits(max)) return; }
    let lo = min, hi = max;
    while (hi - lo > 1) { const mid = (lo + hi) / 2; set(mid); if (fits(mid)) lo = mid; else hi = mid; }
    set(Math.floor(lo));
  }
  function fitSlide(sec) {
    const els = $$(sec, FIT);
    if (!els.length) return;
    const style = sec.getAttribute('style');
    sec.style.display = 'grid';   // reveal hides the slides it isn't showing; measure them visible
    // ... and at the canvas size: in the print layout (PDF, style preview) reveal may not have sized them yet.
    sec.style.setProperty('width', W + 'px', 'important');
    sec.style.setProperty('height', H + 'px', 'important');
    els.forEach((e) => fit(e, sec));
    if (style === null) sec.removeAttribute('style'); else sec.setAttribute('style', style);
  }

  /* ---------- Photos: ink or white type, whichever has the better worst-case contrast ---------- */

  const lumOf = (c) => c.slice(0, 3).map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); })
    .reduce((s, x, i) => s + x * [0.2126, 0.7152, 0.0722][i], 0);
  function photoTone(sec) {
    const img = sec.querySelector(':scope > img, :scope > figure.hotspots > img'), text = sec.querySelector(':scope > :is(h1, h2, p, .scrim)');
    if (!img || !text || !img.naturalWidth || /photo-(dark|light)/.test(sec.className)) return;
    const shown = sec.style.display;
    sec.style.display = 'grid';
    try {
      const k = 8, c = el('canvas'), x = c.getContext('2d', { willReadFrequently: true });
      c.width = W / k; c.height = H / k;
      const s = Math.max(W / img.naturalWidth, H / img.naturalHeight), dw = img.naturalWidth * s, dh = img.naturalHeight * s;
      const pos = getComputedStyle(img).objectPosition.split(' ').map((v) => (/%$/.test(v) ? parseFloat(v) / 100 : 0.5));
      x.drawImage(img, (W - dw) * pos[0] / k, (H - dh) * pos[1] / k, dw / k, dh / k);
      const d = x.getImageData(text.offsetLeft / k, text.offsetTop / k, Math.max(1, text.offsetWidth / k), Math.max(1, text.offsetHeight / k)).data;
      const ls = [];
      for (let i = 0; i < d.length; i += 4) ls.push(lumOf([d[i], d[i + 1], d[i + 2]]));
      ls.sort((a, b) => a - b);
      const dark = ls[Math.floor(ls.length * 0.1)], light = ls[Math.floor(ls.length * 0.9)];
      const ink = lumOf(rgba(getComputedStyle(sec).getPropertyValue('--ink')) || [20, 20, 20]);
      const onWhite = 1.05 / (light + 0.05), onInk = (dark + 0.05) / (ink + 0.05);
      sec.classList.add(onWhite >= onInk ? 'photo-dark' : 'photo-light');
      const g = Math.round(255 * Math.pow(onWhite >= onInk ? light : dark, 1 / 2.2));   // worst 10 % of the area, for the check
      sec.photoBg = [g, g, g, 1];
    } catch (e) { /* image from another origin: keep the authored colour */ }
    sec.style.display = shown;
  }

  /* ---------- Checks: overflow, text size, contrast, alt text, and the design detectors ---------- */

  const u = W / 1920;                                  // floors are defined on a 1920 px wide canvas
  const room = H * (T.view_ratio || 6) * 0.005;        // P16: smallest size for the farthest viewer
  const SMALL_ROLES = '.caption, .qr, .poll-code, .poll-status, .poll-notice, figcaption, cite, footer, table, .chart, .diagram, .placeholder, .attribution, .byline, .materials, .marker, .compare';
  function floorFor(e) {
    if (e.closest('.source, .gen-label, .talk-footer')) return 24 * u;
    const block = e.closest('h1, h2, p, li, blockquote, dd');
    if (block && /^H[12]$/.test(block.tagName)) return Math.max(64 * u, room);
    if (block && !e.closest(SMALL_ROLES)) return Math.max(48 * u, room);
    return Math.max(36 * u, room);
  }
  function rgba(s) {   // computed colours: rgb(), rgba(), color(srgb …) or #hex
    s = (s || '').trim();
    if (/^#[0-9a-f]{6}$/i.test(s)) return [0, 2, 4].map((i) => parseInt(s.slice(i + 1, i + 3), 16)).concat(1);
    const n = s.match(/-?[\d.]+(e-?\d+)?/g);
    if (!n || /^(none|url)/.test(s)) return null;
    const v = n.map(Number), k = /^color\(/.test(s) ? 255 : 1;
    return [v[0] * k, v[1] * k, v[2] * k, v.length > 3 ? v[3] : 1];
  }
  const over = (t, b) => [0, 1, 2].map((i) => t[i] * t[3] + b[i] * (1 - t[3])).concat(1);
  const ratio = (a, b) => { const x = lumOf(a), y = lumOf(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const hex = (c) => '#' + c.slice(0, 3).map((x) => Math.round(x).toString(16).padStart(2, '0')).join('');
  function oklch(c) {   // [r, g, b] 0–255 -> [L, C, H°]
    const [r, g, b] = c.slice(0, 3).map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
    const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b),
      s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, Math.hypot(A, B), (Math.atan2(B, A) * 180 / Math.PI + 360) % 360];
  }
  const TODO = oklch([176, 0, 122]);
  const hueOf = (c) => { if (!c || c[3] < 0.5) return null; const [, C, h] = oklch(c); return C > 0.04 && Math.abs(h - TODO[2]) > 6 ? Math.round(h) : null; };
  // Backgrounds behind e: its layers composited onto the first opaque one. Over a photo: the sampled
  // worst case when talk.js could read the image, else both white and black.
  function backgrounds(e, sec) {
    const layers = [];
    const flatten = (base) => layers.reduceRight((acc, l) => over(l, acc), base);
    for (let n = e; n; n = n.parentElement) {
      if (n === sec && sec.matches('[data-kind="image"], .full-bleed') && sec.querySelector(':scope > img, :scope > video')) {
        return sec.photoBg ? [flatten(sec.photoBg)] : [[255, 255, 255, 1], [0, 0, 0, 1]].map(flatten);
      }
      const c = rgba(getComputedStyle(n).backgroundColor);
      if (c && c[3] >= 1) return [flatten(c)];
      if (c && c[3] > 0) layers.push(c);
    }
    return [flatten([255, 255, 255, 1])];
  }
  const STATE = /^(present|past|future|visible|current-fragment|talk-flag|photo-dark|photo-light)$/;
  const part = (e, sec) => (e === sec ? 'section'
    : e.tagName.toLowerCase() + Array.from(e.classList).filter((c) => !STATE.test(c)).map((c) => '.' + c).join(''));
  const sel = (e, sec) => (e.parentElement && e.parentElement !== sec ? part(e.parentElement, sec) + ' > ' : '') + part(e, sec);
  const ownText = (e) => Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.data.trim());
  const VISUAL = 'svg, img:not(.logo), video, canvas, table, .number, .placeholder, .units, .timer, .exhibit, .calc';   // an exhibit is the document itself
  const FURNITURE = 'aside.notes, .talk-footer, .source, .gen-label, .talk-box, .vh, .talk-controls';
  const STRUCTURAL = /^(title|section|qr|poll|close|backup|qa)$/;
  const LIVE = (W - 240) * (H - 240);   // the live area inside the 120 px margins
  // D6: no dominant element. No text reaches the statement floor (128 px), and the content is short or the
  // biggest visual is drawn small (an SVG is measured by what it draws, not by its box).
  const underfilled = (d) => d.max_font_px < 128 * u && (d.height_share < 0.55 || (!d.text_only && d.visual_share < 0.4));

  function check(sec) {
    const k = Reveal.getScale() || 1, box = sec.getBoundingClientRect(), flagged = [];
    // In-flow content must stay inside the margins; positioned elements (logo, photo, labels) inside the slide.
    const pad = getComputedStyle(sec);
    const safe = { left: box.left + parseFloat(pad.paddingLeft) * k, right: box.right - parseFloat(pad.paddingRight) * k,
      top: box.top + parseFloat(pad.paddingTop) * k, bottom: box.bottom - parseFloat(pad.paddingBottom) * k };
    const positioned = (e) => { for (let n = e; n && n !== sec; n = n.parentElement) if (/absolute|fixed/.test(getComputedStyle(n).position)) return true; return false; };
    const res = { id: sec.id || null, index: slides.indexOf(sec), overflow: [], small_text: [], low_contrast: [], missing_alt: 0, notes: [] };
    const kind = sec.getAttribute('data-kind') || '', layout = sec.getAttribute('data-layout') || kind;
    const design = { id: res.id, index: res.index, kind, layout, bbox: null, height_share: 0, visual_share: 0, max_font_px: 0, second_font_px: 0,
      kickers: [], stripes: [], cards: 0, hues: [], accents: 0, big_coloured: [], signature: '', text_only: false, list: false };
    let svgTextSeen = false;
    const flag = (e, list, item) => { list.push(item); flagged.push(e); };
    const rel = (r) => ({ x: (r.left - box.left) / k, y: (r.top - box.top) / k, w: r.width / k, h: r.height / k });
    const content = [], sizes = [], texts = [], hues = new Set(), accentSvgs = new Set();
    let accents = 0;
    if (sec.scrollHeight > sec.clientHeight + 2) flag(sec, res.overflow, { selector: 'section', by_px: sec.scrollHeight - sec.clientHeight });
    const secBg = rgba(getComputedStyle(sec).backgroundColor);
    [sec].concat($$(sec, '*')).forEach((e) => {
      if (e !== sec && (e.closest(FURNITURE) || !e.getClientRects().length)) return;
      const cs = getComputedStyle(e);
      if (cs.visibility === 'hidden') return;
      const svgEl = e instanceof SVGElement, svgText = e.tagName === 'text';
      // D15: chromatic hues in text, fills, strokes, backgrounds and borders (chart categories and to-do marks excluded)
      if (!e.closest('.placeholder, img, mark.placeholder-text, .s3, .s4, .s5, .s6, .l3, .l4, .l5, .l6')) {
        const textColour = svgText || (!svgEl && ownText(e));
        const found = (svgEl ? [rgba(cs.fill), parseFloat(cs.strokeWidth) ? rgba(cs.stroke) : null]
          : [rgba(cs.backgroundColor), parseFloat(cs.borderTopWidth) ? rgba(cs.borderTopColor) : null])
          .concat(textColour ? [rgba(cs.color)] : []).map(hueOf).filter((h) => h != null);
        found.forEach((h) => hues.add(h));
        if (found.length && e !== sec) { const s = e.closest('svg'); if (s) accentSvgs.add(s); else accents++; }
      }
      if (e === sec) return;
      const r = e.getBoundingClientRect(), b = positioned(e) ? box : safe;
      const by = Math.max(b.left - r.left, r.right - b.right, b.top - r.top, r.bottom - b.bottom) / k;
      // Content taller than its box. Glyphs of tight-leaded headings overhang their line box by
      // up to ~0.3 em without any layout problem, so unclipped boxes must spill half a line.
      const sh = e instanceof HTMLElement && e.clientHeight > 0 ? e.scrollHeight - e.clientHeight : 0;
      const slack = cs.overflowY === 'visible' ? parseFloat(cs.fontSize) / 2 : 2;
      if (!e.closest('svg') && (by > 1 || sh > slack) && !flagged.some((f) => f !== sec && f.contains(e))) {
        flag(e, res.overflow, { selector: sel(e, sec), by_px: Math.round(Math.max(by, sh)) });
      }
      if (e.matches(VISUAL) && !e.parentElement.closest('svg')) {
        let v = rel(r);
        if (e.tagName === 'svg') {   // what it draws: a small drawing in a big box is still small
          const parts = $$(e, 'rect, line, path, circle, ellipse, polyline, polygon, text, image, use')
            .map((p) => p.getBoundingClientRect()).filter((p) => p.width || p.height);
          if (parts.length) {
            const L = Math.min(...parts.map((p) => p.left)), T = Math.min(...parts.map((p) => p.top));
            v = rel({ left: L, top: T, width: Math.max(...parts.map((p) => p.right)) - L, height: Math.max(...parts.map((p) => p.bottom)) - T });
          }
        }
        content.push(v);
        const seen = Math.max(0, Math.min(v.x + v.w, W) - Math.max(v.x, 0)) * Math.max(0, Math.min(v.y + v.h, H) - Math.max(v.y, 0));
        design.visual_share = Math.max(design.visual_share, Math.round(seen / LIVE * 100) / 100);
      }
      if (svgText ? !e.textContent.trim() : (svgEl || !ownText(e))) return;
      let px = parseFloat(cs.fontSize);
      if (svgText) { const m = e.getScreenCTM(); if (m) px *= Math.hypot(m.a, m.b) / k; }
      const range = document.createRange();
      range.selectNodeContents(e);
      const tr = svgText ? r : range.getBoundingClientRect();
      texts.push({ e, px, rect: rel(tr), cs });
      if (!svgText) content.push(rel(tr));
      sizes.push(Math.round(px));
      const floor = floorFor(e);
      if (px < floor - 0.5) flag(e, res.small_text, { selector: sel(e, sec), px: Math.round(px), floor_px: Math.round(floor) });
      // D17: a big number set in a colour
      if (px >= 240 * u && hueOf(rgba(cs.color)) != null) design.big_coloured.push(sel(e, sec));
      // SVG text sits on SVG shapes, which backgrounds() can't see (white on a filled circle read as 1:1).
      // Chart colours are checked statically by check_deck.py.
      if (svgText) { svgTextSeen = true; return; }
      const fg = rgba(cs.color);
      if (!fg) return;
      const large = px >= 36 * u || (px >= 28 * u && parseInt(cs.fontWeight, 10) >= 700);
      let worst = null;
      backgrounds(e, sec).forEach((bg) => {
        const f = fg[3] < 1 ? over(fg, bg) : fg, q = ratio(f, bg);
        if (!worst || q < worst.q) worst = { q, f, b: bg };
      });
      if (worst.q < (large ? 3 : 4.5)) {
        flag(e, res.low_contrast, { selector: sel(e, sec), ratio: Math.floor(worst.q * 100) / 100, fg: hex(worst.f), bg: hex(worst.b), large });
      }
    });
    res.missing_alt = $$(sec, 'img').filter((i) => {
      const a = i.getAttribute('alt');
      return a === null || (a === '' && !i.hasAttribute('data-decorative'));
    }).length + $$(sec, 'svg.chart, svg.diagram, [role="img"]').filter((s) => !s.getAttribute('aria-label') && !s.getAttribute('aria-labelledby')).length;
    if (svgTextSeen) res.notes.push('SVG text not contrast-checked');

    // D6/D7: the content box (union of text boxes and visuals)
    if (content.length) {
      const x = Math.min(...content.map((c) => c.x)), y = Math.min(...content.map((c) => c.y));
      const x2 = Math.max(...content.map((c) => c.x + c.w)), y2 = Math.max(...content.map((c) => c.y + c.h));
      design.bbox = [Math.round(x), Math.round(y), Math.round(x2 - x), Math.round(y2 - y)];
      design.height_share = Math.round((y2 - y) / H * 100) / 100;
    }
    // D8/D9: scale and hierarchy
    const distinct = Array.from(new Set(sizes)).sort((a, b) => b - a);
    design.max_font_px = distinct[0] || 0;
    design.second_font_px = distinct[1] || 0;
    design.text_only = !sec.querySelector(VISUAL);
    design.list = !!sec.querySelector(':scope > :is(ul, ol), :scope > .steps');
    // D1: small, tracked or capitalised text above the headline
    const head = sec.querySelector('h1, h2'), headInfo = head && texts.find((t) => t.e === head);
    if (headInfo) {
      texts.forEach((t) => {
        if (t.e === head || head.contains(t.e) || t.e.contains(head) || t.e.closest('.marker, .logo')) return;
        if (!(head.compareDocumentPosition(t.e) & Node.DOCUMENT_POSITION_PRECEDING) || t.rect.y >= headInfo.rect.y) return;
        const words = t.e.textContent.trim();
        const caps = t.cs.textTransform === 'uppercase' || (/\p{L}{2}/u.test(words) && words === words.toUpperCase());
        const tracked = parseFloat(t.cs.letterSpacing) >= 0.05 * t.px;
        if ((caps || tracked) && t.px <= 0.6 * headInfo.px) { design.kickers.push(sel(t.e, sec)); flagged.push(t.e); }
      });
    }
    // D4: one-sided borders of 4 px or more, rules under headlines, and empty pseudo-element bars
    const side = (cs) => ['Top', 'Right', 'Bottom', 'Left'].map((s) => (cs['border' + s + 'Style'] !== 'none' ? parseFloat(cs['border' + s + 'Width']) : 0));
    [sec].concat($$(sec, ':scope > *, h1, h2, h3, blockquote, .quote, pre, .scrim')).forEach((e) => {
      if (e.matches(FURNITURE) || e.closest('table, svg, .placeholder')) return;
      const w = side(getComputedStyle(e)), n = w.filter((x) => x > 0).length;
      const rule = /^H[1-3]$/.test(e.tagName) && w[2] > 0;
      let bar = false;
      ['::before', '::after'].forEach((p) => {
        const ps = getComputedStyle(e, p);
        if (!/^["']{2}$/.test(ps.content) || ps.display === 'none') return;
        const pw = parseFloat(ps.width) || 0, ph = parseFloat(ps.height) || 0, painted = hueOf(rgba(ps.backgroundColor)) != null || (rgba(ps.backgroundColor) || [0, 0, 0, 0])[3] > 0 || side(ps).some((x) => x > 0);
        if (painted && ((pw <= 16 && ph > e.offsetHeight / 2) || (ph <= 16 && pw > e.offsetWidth / 2))) bar = true;
      });
      if ((n === 1 && Math.max(...w) >= 4) || rule || bar) { design.stripes.push(sel(e, sec)); flagged.push(e); }
    });
    // D5: two or more sibling text blocks set on their own fill, frame or rounded box
    const groups = new Map();
    $$(sec, '*').forEach((e) => {
      if (e.closest('svg, table, .placeholder, .qr-pending, .hotspots, ' + FURNITURE) || !e.textContent.trim() || !e.getClientRects().length) return;
      const cs = getComputedStyle(e), bg = rgba(cs.backgroundColor);
      const filled = bg && bg[3] > 0.1 && (!secBg || hex(bg) !== hex(secBg));
      const framed = side(cs).every((x) => x > 0) || parseFloat(cs.borderTopLeftRadius) > 0 && (filled || side(cs).some((x) => x > 0));
      if (filled || framed) groups.set(e.parentElement, (groups.get(e.parentElement) || []).concat(e));
    });
    groups.forEach((list) => { if (list.length >= 2) { design.cards = Math.max(design.cards, list.length); list.forEach((e) => flagged.push(e)); } });
    // D15 per slide, D12 signature: top-level blocks snapped to the 144 px module
    design.hues = Array.from(hues);
    design.accents = accents + accentSvgs.size;
    const snap = (v, max) => Math.min(max, Math.max(1, Math.round((v - 120 * u) / (144 * u)) + 1));
    design.signature = layout + '|' + $$(sec, ':scope > *').filter((e) => !e.matches(FURNITURE) && e.getClientRects().length)
      .map((e) => { const q = rel(e.getBoundingClientRect()); return e.tagName.toLowerCase() + '@' + snap(q.x, 12) + '-' + snap(q.x + q.w - 96 * u, 12) + ',' + snap(q.y, 6) + '-' + snap(q.y + q.h - 120 * u, 6); })
      .join(' ');
    return { res, design, flagged };
  }

  // D19: characters of the talk's language that a used face lacks (they would fall back mid-word).
  const SAMPLES = { cs: 'ěščřžýáíéůúťďňĚŠČŘŽÝÁÍÉŮÚŤĎŇ„“', sk: 'áäčďéíĺľňóôŕšťúýžÁÄČĎÉÍĹĽŇÓÔŔŠŤÚÝŽ„“', pl: 'ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”',
    de: 'äöüßÄÖÜẞ„“', fr: 'àâçéèêëîïôûùüÿœæ«»', en: '“”‘’–€' };
  function glyphFallback() {
    const sample = SAMPLES[lang.slice(0, 2)] || SAMPLES.en, out = [];
    const families = new Set(slides.flatMap((sec) => $$(sec, 'h1, h2, p, li, td, text').map((e) => getComputedStyle(e).fontFamily.split(',')[0].trim())));
    const ctx = el('canvas').getContext('2d');
    const width = (f, ch) => { ctx.font = '100px ' + f; return ctx.measureText(ch).width; };
    families.forEach((f) => {
      if (/^(serif|sans-serif|monospace|system-ui|cursive)$/i.test(f)) return;
      const missing = Array.from(sample).filter((ch) => Math.abs(width(f + ', monospace', ch) - width(f + ', serif', ch)) > 0.5);
      if (missing.length) out.push({ family: f.replace(/["']/g, ''), lang: lang.slice(0, 2), missing: missing.join('') });
    });
    return out;
  }

  // Deck-level design findings (Derived thresholds; warnings and info, never errors).
  function designDeck(list) {
    const findings = [], add = (id, level, slide, message) => findings.push({ id, level, slide, message });
    const live = list.filter((d) => d.kind !== 'backup');
    const body = live.filter((d) => !STRUCTURAL.test(d.kind));
    live.forEach((d) => {
      const s = d.id || '#' + (d.index + 1);
      if (d.kickers.length) add('D1', 'warning', s, 'Kicker above the headline: ' + d.kickers.join(', ') + '. Delete it; the headline carries the slide.');
      if (d.stripes.length) add('D4', 'warning', s, 'Stripe or rule: ' + d.stripes.join(', ') + '. Remove the border or bar.');
      if (d.cards >= 2) add('D5', 'info', s, d.cards + ' text blocks on their own fill or frame. Group by space and alignment instead.');
      if (underfilled(d) && !STRUCTURAL.test(d.kind)) add('D6', 'info', s, d.height_share < 0.55
        ? 'Content uses ' + Math.round(d.height_share * 100) + '% of the canvas height and no text reaches 128 px. Use the archetype placement or a bigger element.'
        : 'The biggest visual covers ' + Math.round(d.visual_share * 100) + '% of the live area. Draw it at canvas scale (viewBox 1680 × 696) or let it fill its area.');
      if (d.bbox && d.bbox[1] + d.bbox[3] < 0.6 * H && d.bbox[1] < 0.25 * H) add('D7', 'info', s, 'Content sits in the top-left and ends above 60% of the height.');
      if (d.text_only && d.max_font_px < 88 * u) add('D8', 'info', s, 'Largest text ' + d.max_font_px + ' px on a slide without a visual.');
      if (d.text_only && d.second_font_px && d.max_font_px / d.second_font_px < 1.33) add('D9', 'info', s, 'Flat hierarchy: ' + d.max_font_px + ' / ' + d.second_font_px + ' px. Make the levels differ by 1.33× or 200 in weight.');
      if (d.accents > 2) add('D15', 'info', s, d.accents + ' coloured elements. Keep one or two accents per slide (P14).');
      if (d.big_coloured.length) add('D17', 'info', s, 'Big number in colour: set it in ink and put the colour on its comparison.');
      if (d.layout === 'number' && !slides[d.index].querySelector('.compare, .units, svg, table')) add('D17', 'warning', s, 'A number without its comparison (denominator, before and after, reference).');
    });
    const carded = live.filter((d) => d.cards >= 2);
    if (carded.length > 2) add('D5', 'warning', null, 'Cards on ' + carded.length + ' slides: drop the boxes and group by space.');
    const under = body.filter(underfilled);   // title, seams, polls and close have fixed compositions
    if (under.length >= 2 && under.length > 0.2 * body.length) add('D6', 'warning', null, under.length + ' of ' + body.length + ' content slides have no dominant element.');
    const topLeft = live.filter((d) => d.bbox && d.bbox[1] + d.bbox[3] < 0.6 * H && d.bbox[1] < 0.25 * H);
    if (topLeft.length > 3) add('D7', 'warning', null, topLeft.length + ' slides cluster in the top-left.');
    const maxes = live.filter((d) => d.text_only).map((d) => d.max_font_px).sort((a, b) => a - b);
    const median = maxes.length ? maxes[Math.floor(maxes.length / 2)] : 0;
    if (median && median < 120 * u) add('D8', 'warning', null, 'Median of the largest text on slides without a visual is ' + median + ' px; aim for 120 px or more.');
    // D12: runs of the same layout, ignoring a declared series (data-series)
    let run = 1;
    for (let i = 1; i < live.length; i++) {
      const a = slides[live[i - 1].index], b = slides[live[i].index];
      const series = a.getAttribute('data-series') && a.getAttribute('data-series') === b.getAttribute('data-series');
      run = live[i].signature === live[i - 1].signature && !series ? run + 1 : 1;
      if (run === 4) add('D12', 'warning', live[i - 3].id || '#' + (live[i - 3].index + 1), 'More than 3 slides in a row with the same layout; change the archetype.');
    }
    const variety = live.length ? new Set(live.map((d) => d.signature)).size / live.length : 1;
    if (live.length >= 6 && variety < 0.3) add('D12', 'warning', null, 'Layout variety ' + variety.toFixed(2) + ' (distinct ÷ slides) is under 0.3.');
    const deckHues = [];
    live.forEach((d) => d.hues.forEach((h) => { if (!deckHues.some((x) => Math.min(Math.abs(x - h), 360 - Math.abs(x - h)) < 20)) deckHues.push(h); }));
    if (deckHues.length > 2) add('D15', 'warning', null, deckHues.length + ' chromatic hues in the deck (' + deckHues.join('°, ') + '°). Keep to two besides chart categories.');
    // D2: furniture the audience sees in present mode
    const furniture = [];
    if (T.mode !== 'read' && !printing && !T.slide_numbers && document.querySelector('.reveal .slides .talk-footer')) furniture.push('page numbers or footer');
    ['.reveal > .progress', '.reveal > .playback', '.reveal > .slide-number'].forEach((q) => {
      const e = document.querySelector(q);
      if (e && e.getClientRects().length && getComputedStyle(e).display !== 'none') furniture.push(q.replace('.reveal > .', ''));
    });
    if (furniture.length) add('D2', 'warning', null, 'Furniture on screen: ' + furniture.join(', ') + '.');
    const glyphs = glyphFallback();
    glyphs.forEach((g) => add('D19', 'warning', null, g.family + ' lacks ' + g.missing + ' for ' + g.lang + '.'));
    return {
      ratios: {
        underfilled: body.length ? Math.round(under.length / body.length * 100) / 100 : 0,
        text_only: body.length ? Math.round(body.filter((d) => d.text_only).length / body.length * 100) / 100 : 0,
        list: body.length ? Math.round(body.filter((d) => d.list).length / body.length * 100) / 100 : 0,
        variety: Math.round(variety * 100) / 100,
        median_max_font_px: median,
      },
      hues: deckHues, glyph_fallback: glyphs, furniture, findings,
    };
  }

  // Motion facts for check_deck.py: what animates when the slide arrives (measured by playing it once), when the
  // arrival settles (the lively emphasis and photo drift left out), builds, interactive elements, and anything that repeats.
  function motionData(sec) {
    const out = { motion: 0, motion_ms: 0, builds: new Set($$(sec, '.fragment:not(.ps-step)').map((f) => f.getAttribute('data-fragment-index'))).size,
      interactive: $$(sec, 'figure.hotspots, .poll.quiz, form.calc, svg[data-states]').length + (sec.querySelector('.detail') ? 1 : 0), repeating: [] };
    if (levelOf(sec) === 'calm') return out;
    html.classList.add('ps-measure');
    play(sec);
    const targets = new Set();
    sec.getAnimations({ subtree: true }).forEach((a) => {
      const t = a.effect.getComputedTiming(), e = a.effect.target, name = a.animationName || a.id;
      if (e) targets.add(e);
      if (t.iterations > 1) out.repeating.push({ selector: e ? sel(e, sec) : name, period_ms: Math.round(t.duration), iterations: isFinite(t.iterations) ? t.iterations : 'infinite' });
      else if (!/^ps-(drift|pulse)$/.test(name)) out.motion_ms = Math.max(out.motion_ms, Math.round(t.endTime));
      a.cancel();
    });
    sec.classList.remove('arrive');
    html.classList.remove('ps-measure');
    out.motion = targets.size;
    return out;
  }

  function runAllChecks() {
    const out = { canvas: [W, H], slides: [], design: { slides: [], deck: null } };
    slides.forEach((sec, i) => {
      Reveal.slide(i, 0);
      $$(sec, '.fragment').forEach((f) => f.classList.add('visible'));
      syncSlide(sec);
      const { res, design } = check(sec);
      out.slides.push(res);
      out.design.slides.push(Object.assign(design, motionData(sec)));
    });
    out.design.deck = designDeck(out.design.slides);
    out.design.deck.motion = { level: T.motion || 'calm', interactive: !!T.interactive, transition: (T.reveal || {}).transition || 'fade',
      auto_animate: slides.filter((s) => s.hasAttribute('data-auto-animate')).length };
    let pre = document.getElementById('talk-check-results');
    if (!pre) { pre = document.body.appendChild(el('pre')); pre.id = 'talk-check-results'; }
    pre.textContent = JSON.stringify(out);
  }

  let panel = null, marks = [];
  function refreshOverlay() {
    if (!panel) return;
    marks.forEach((e) => (e.classList ? e.classList.remove('talk-flag') : e.remove()));
    const sec = Reveal.getCurrentSlide(), { res, design, flagged } = check(sec);
    marks = flagged;
    marks.forEach((e) => e.classList.add('talk-flag'));
    if (design.bbox) {   // the content box, for D6 and D7
      const b = sec.appendChild(el('div', 'talk-box'));
      Object.assign(b.style, { left: design.bbox[0] + 'px', top: design.bbox[1] + 'px', width: design.bbox[2] + 'px', height: design.bbox[3] + 'px' });
      marks.push(b);
    }
    const items = [].concat(
      res.overflow.map((o) => 'Overflow: ' + o.selector + ' by ' + o.by_px + ' px'),
      res.small_text.map((o) => 'Small text: ' + o.selector + ' ' + o.px + ' px (floor ' + o.floor_px + ')'),
      res.low_contrast.map((o) => 'Low contrast: ' + o.selector + ' ' + o.ratio + ':1 (' + o.fg + ' on ' + o.bg + ')'),
      res.missing_alt ? ['Missing alt text: ' + res.missing_alt] : [],
      design.kickers.map((s) => 'Kicker (D1): ' + s), design.stripes.map((s) => 'Stripe or rule (D4): ' + s),
      design.cards >= 2 ? ['Cards (D5): ' + design.cards + ' boxed text blocks'] : [],
      underfilled(design) ? ['Underfilled (D6): content ' + Math.round(design.height_share * 100) + '% of the height, biggest visual ' +
        Math.round(design.visual_share * 100) + '% of the live area'] : []);
    panel.textContent = '';
    panel.appendChild(el('h2', null, 'Slide ' + (res.index + 1) + (res.id ? ' (' + res.id + ')' : '') + ': ' +
      (items.length ? items.length + ' issue' + (items.length > 1 ? 's' : '') : 'no issues')));
    const ul = panel.appendChild(el('ul'));
    items.concat(res.notes.map((t) => 'Note: ' + t)).forEach((t) => ul.appendChild(el('li', null, t)));
    panel.appendChild(el('p', null, 'Dotted box: the content. Press C to close.'));
  }
  function toggleOverlay() {
    if (panel) {
      panel.remove();
      panel = null;
      marks.forEach((e) => (e.classList.contains('talk-box') ? e.remove() : e.classList.remove('talk-flag')));
      marks = [];
      return;
    }
    panel = document.body.appendChild(el('div'));
    panel.id = 'talk-check-panel';
    panel.setAttribute('role', 'status');
    refreshOverlay();
  }

  /* ---------- Rehearsal log: slide-change times since the first slide was shown ---------- */

  const KEY = 'presentation-studio:log:' + (T.title || location.pathname);
  let log = null, t0 = 0;
  function store(value) {
    try {
      if (value === undefined) return JSON.parse(localStorage.getItem(KEY));
      localStorage.setItem(KEY, JSON.stringify(value));
    } catch (e) { return null; }   // storage blocked (sandbox, private mode): keep the log in memory
  }
  function record(sec) {
    const last = log.events[log.events.length - 1];
    if (last && last.id === (sec.id || null)) return;
    log.events.push({ t: Math.round((Date.now() - t0) / 100) / 10, id: sec.id || null, index: slides.indexOf(sec) });
    store(log);
  }
  function startLog() {
    const old = store();
    const lastAt = old && old.events && old.events.length ? Date.parse(old.started) + old.events[old.events.length - 1].t * 1000 : 0;
    // Resume after an accidental reload; otherwise this is a new run-through.
    t0 = Date.now();
    if (t0 - lastAt < 10 * 60e3) { log = old; t0 = Date.parse(old.started); }
    else log = { title: T.title || document.title, started: new Date(t0).toISOString().replace(/\.\d+Z$/, 'Z'), events: [] };
    record(Reveal.getCurrentSlide());
    Reveal.on('slidechanged', (e) => record(e.currentSlide));
  }
  function downloadLog() {
    const a = el('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(log, null, 1)], { type: 'application/json' }));
    a.download = 'rehearsal-log-' + log.started.slice(0, 16).replace(/[:T]/g, '-') + '.json';
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  /* ---------- Auto-advance (Ignite, PechaKucha): starts paused until the speaker starts the clock ---------- */

  // Uses reveal's own auto-slide: paused at load; Space, → or A on the first slide resumes it (reveal's A key
  // also resumes it anywhere). Once it runs, reveal's keys behave as usual. Its playback ring stays hidden.
  function holdAutoSlide() {
    Reveal.toggleAutoSlide(false);
    const hint = document.body.appendChild(el('div', null,
      'Press Space to start (auto-advance ' + Reveal.getConfig().autoSlide / 1000 + ' s)'));
    hint.id = 'talk-autoslide-hint';
    hint.setAttribute('role', 'status');
    document.head.appendChild(el('style', null, '#talk-autoslide-hint { position: fixed; z-index: 1000; left: 50%; ' +
      'bottom: 16px; transform: translateX(-50%); padding: 6px 14px; background: #fff; color: #111; ' +
      'border: 2px solid #111; border-radius: 6px; font: 16px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; } ' +
      '@media print { #talk-autoslide-hint { display: none; } }'));
    const onFirst = () => { hint.hidden = !Reveal.isFirstSlide(); };
    const start = (e) => {
      if (![32, 39, 65].includes(e.keyCode) || e.shiftKey || e.altKey || e.ctrlKey || e.metaKey || !Reveal.isFirstSlide()) return;
      e.preventDefault();
      e.stopImmediatePropagation();   // capture phase on window: reveal's own key handler never sees this press
      Reveal.toggleAutoSlide(true);
    };
    window.addEventListener('keydown', start, true);
    Reveal.on('slidechanged', onFirst);
    Reveal.on('autoslideresumed', function started() {
      hint.remove();
      window.removeEventListener('keydown', start, true);
      Reveal.off('slidechanged', onFirst);
      Reveal.off('autoslideresumed', started);
    });
    onFirst();
  }

  /* ---------- Start reveal ---------- */

  const config = Object.assign({}, T.reveal, { plugins: window.RevealNotes ? [RevealNotes] : [] });
  if (reduce || still) Object.assign(config, { transition: 'none', backgroundTransition: 'none', autoAnimate: false });
  // reveal measures a moving part by offsetLeft (center: false), which SVG parts lack: measure those by their box.
  config.autoAnimateMatcher = function (from, to) {
    return this.getAutoAnimatePairs(from, to).map((x) => (x.to instanceof SVGElement
      ? Object.assign(x, { options: Object.assign({}, x.options, { measure: (e) => e.getBoundingClientRect() }) }) : x));
  };
  if (checking) Object.assign(config, { autoSlide: 0, hash: false });

  // Embedded faces load on first use; load them all before fitting and measuring.
  const fontsLoaded = Promise.all(Array.from(document.fonts || []).map((f) => f.load().catch(() => null)))
    .then(() => document.fonts && document.fonts.ready);
  const imagesDecoded = Promise.all($$(document, '.reveal .slides > section img').map((i) => (i.decode ? i.decode().catch(() => null) : null)));

  Promise.all([Reveal.initialize(config), fontsLoaded, imagesDecoded]).then(() => {
    slides.forEach(fitSlide);
    slides.forEach(photoTone);
    if (still) { $$(document, '.reveal .slides .fragment').forEach((f) => f.classList.add('visible')); slides.forEach(syncSlide); }   // end states
    const shown = (sec, from) => {
      const a = document.activeElement;
      if (a && a !== document.body && a.closest('.reveal .slides') && !sec.contains(a)) a.blur();   // no focus left on a slide out of view
      onShow.forEach((f) => f(sec));
      arrive(sec, from);
      syncSlide(sec);
      backControl(sec);
      refreshOverlay();
    };
    Reveal.on('slidechanged', (e) => shown(e.currentSlide, e.previousSlide));
    Reveal.on('fragmentshown', (e) => { countIn(e.fragments || [e.fragment]); syncSlide(Reveal.getCurrentSlide()); refreshOverlay(); });
    Reveal.on('fragmenthidden', () => { syncSlide(Reveal.getCurrentSlide()); refreshOverlay(); });
    if (window.matchMedia) matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', (m) => { reduce = m.matches; html.classList.toggle('ps-moving', moving()); });
    Reveal.layout();
    shown(Reveal.getCurrentSlide());
    if (checking) runAllChecks();
    window.talkReady = true;
    if (checking || printing || receiver) return;
    if (Reveal.getConfig().autoSlide) holdAutoSlide();
    startLog();
    Reveal.addKeyBinding({ keyCode: 67, key: 'C', description: 'Check overlay' }, toggleOverlay);
    Reveal.addKeyBinding({ keyCode: 76, key: 'L', description: 'Download the rehearsal log' }, downloadLog);
    Reveal.addKeyBinding({ keyCode: 68, key: 'D', description: 'Details layer' }, () => { const b = Reveal.getCurrentSlide().details; if (b) b.click(); });
    for (let k = 1; k <= 9; k++) {
      Reveal.addKeyBinding(k === 1 ? { keyCode: 49, key: '1–9', description: 'Quiz answer, hotspot, chart view or calculator case' } : 48 + k,
        () => { const s = Reveal.getCurrentSlide(); if (s.choose) s.choose(k); });
    }
    window.addEventListener('keydown', clickerSafe, true);
  });
})();
