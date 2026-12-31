#!/usr/bin/env node
// Frame a screenshot for marketing: crop, solid redaction boxes, numbered callouts with a legend, optional window bar. Output at 2x.
import puppeteer from 'puppeteer-core';
import { readFileSync, existsSync } from 'node:fs';
import { extname, resolve } from 'node:path';
import chromePath from './chrome.mjs';

const USAGE = `Usage: node frame.mjs <in.png|jpg> <out.png|jpg|webp> [options]
All coordinates are source-image pixels (read them from a --grid preview).
  --redact x,y,w,h      solid box over sensitive data (repeatable)
  --note x,y,"text"     numbered callout at x,y plus a legend line (repeatable)
  --crop x,y,w,h        show only this part of the source
  --window              add a plain window bar (--chrome still works)
  --width N             display width in CSS px (default 1200; output is 2x)
  --bg #hex             background (default placeholder navy)
  --accent #hex         callout colour (default placeholder orange)
  --grid                preview with a labelled grid for reading coordinates`;

// Placeholder colours: pass the brand's own with --bg and --accent.
const opt = { redact: [], note: [], crop: null, window: false, width: 1200, bg: '#0B1D33', accent: '#F58220', grid: false };

const args = process.argv.slice(2);
if (args.length < 2 || args.includes('--help')) { console.log(USAGE); process.exit(args.includes('--help') ? 0 : 1); }
const [input, output] = args;
const fail = msg => { console.error(`${msg}\n\n${USAGE}`); process.exit(1); };
const box = s => {
  const n = String(s).split(',').map(Number);
  if (n.length !== 4 || n.some(v => !Number.isFinite(v)) || n[2] <= 0 || n[3] <= 0) fail(`Expected x,y,w,h with positive size, got "${s}"`);
  return n;
};
for (let i = 2; i < args.length; i++) {
  const a = args[i];
  if (a === '--redact') opt.redact.push(box(args[++i]));
  else if (a === '--crop') opt.crop = box(args[++i]);
  else if (a === '--note') {
    const m = String(args[++i]).match(/^\s*(\d+)\s*,\s*(\d+)\s*,(.+)$/s);
    if (!m) fail(`Expected x,y,"text" for --note, got "${args[i]}"`);
    opt.note.push([+m[1], +m[2], m[3].trim()]);
  }
  else if (a === '--width') { opt.width = Number(args[++i]); if (!(opt.width > 0)) fail('Bad --width'); }
  else if (a === '--bg') opt.bg = args[++i];
  else if (a === '--accent') opt.accent = args[++i];
  else if (a === '--window' || a === '--chrome') opt.window = true;
  else if (a === '--grid') opt.grid = true;
  else fail(`Unknown option ${a}`);
}
if (!existsSync(input)) fail(`No such file: ${input}`);
const mime = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg' }[extname(input).toLowerCase()];
if (!mime) fail('Input must be .png, .jpg or .jpeg');
if (!['.png', '.jpg', '.jpeg', '.webp'].includes(extname(output).toLowerCase())) fail('Output must be .png, .jpg or .webp');
if (resolve(input) === resolve(output)) fail('Write to a new file; the source stays untouched');
const color = /^#[0-9a-f]{3,8}$/i;
if (!color.test(opt.bg) || !color.test(opt.accent)) fail('Colours must be hex, e.g. #0B1D33');

const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const src = `data:${mime};base64,${readFileSync(input).toString('base64')}`;
const PAD = 2; // grow redaction boxes so anti-aliased glyph edges are covered too

const browser = await puppeteer.launch({ executablePath: chromePath() });
try {
  const page = await browser.newPage();
  await page.setViewport({ width: opt.width + 200, height: 800, deviceScaleFactor: 2 });
  await page.setContent(`<img src="${src}">`, { waitUntil: 'load' });
  const [nw, nh] = await page.$eval('img', i => [i.naturalWidth, i.naturalHeight]);

  const [cx, cy, cw, ch] = opt.crop ?? [0, 0, nw, nh];
  if (cx < 0 || cy < 0 || cx + cw > nw || cy + ch > nh) fail(`--crop is outside the ${nw}x${nh} image`);
  for (const [x, y, w, h] of opt.redact) {
    if (x >= nw || y >= nh || x + w <= 0 || y + h <= 0) fail(`--redact ${x},${y},${w},${h} lies outside the ${nw}x${nh} image, so it would cover nothing`);
  }
  for (const [x, y] of opt.note) {  // a callout outside the shown area would be clipped, yet still listed in the legend
    if (x < cx || y < cy || x >= cx + cw || y >= cy + ch) fail(`--note ${x},${y} lies outside the shown ${cw}x${ch} area at ${cx},${cy}`);
  }
  // Source pixels -> % of the cropped view.
  const px = (x, y) => `left:${((x - cx) / cw) * 100}%;top:${((y - cy) / ch) * 100}%`;
  const size = (w, h) => `width:${(w / cw) * 100}%;height:${(h / ch) * 100}%`;

  const redactions = opt.redact.map(([x, y, w, h]) => `<i class="r" style="${px(x - PAD, y - PAD)};${size(w + 2 * PAD, h + 2 * PAD)}"></i>`).join('');
  const notes = opt.note.map(([x, y], i) => `<b class="n" style="${px(x, y)}">${i + 1}</b>`).join('');
  const legend = opt.note.length ? `<ol>${opt.note.map(([, , t], i) => `<li><b>${i + 1}</b>${esc(t)}</li>`).join('')}</ol>` : '';
  let grid = '';
  if (opt.grid) {
    const step = Math.max(cw, ch) > 2400 ? 200 : 100;
    for (let x = Math.ceil(cx / step) * step; x < cx + cw; x += step) grid += `<i class="gv" style="${px(x, cy)}"><s>${x}</s></i>`;
    for (let y = Math.ceil(cy / step) * step; y < cy + ch; y += step) grid += `<i class="gh" style="${px(cx, y)}"><s>${y}</s></i>`;
  }

  await page.setContent(`<!doctype html><style>
    :root { --bg: ${opt.bg}; --accent: ${opt.accent}; --ink: #F4F1EA; }
    body { margin: 0; font: 15px/1.45 -apple-system, system-ui, sans-serif; }
    #shot { display: inline-block; padding: 48px; background: var(--bg); }
    .win { width: ${opt.width}px; border-radius: 12px; overflow: hidden; background: #fff; box-shadow: 0 24px 60px rgba(0,0,0,.35), 0 0 0 1px rgba(255,255,255,.08); }
    .bar { height: 30px; display: flex; gap: 7px; align-items: center; padding: 0 14px; background: #ECEDF1; border-bottom: 1px solid #DADCE2; }
    .bar i { width: 11px; height: 11px; border-radius: 50%; background: #C8CAD2; }
    .view { position: relative; overflow: hidden; aspect-ratio: ${cw} / ${ch}; }
    .view img { position: absolute; display: block; width: ${(nw / cw) * 100}%; ${px(0, 0)}; }
    .r { position: absolute; background: #D9DCE3; border-radius: 4px; }
    .n { position: absolute; transform: translate(-50%, -50%); width: 28px; height: 28px; border-radius: 50%; background: var(--accent); color: #fff; font-weight: 700; display: grid; place-items: center; box-shadow: 0 0 0 4px rgba(255,255,255,.85), 0 4px 12px rgba(0,0,0,.3); }
    ol { list-style: none; margin: 28px 0 0; padding: 0; color: var(--ink); max-width: ${opt.width}px; }
    li { display: flex; gap: 12px; align-items: baseline; margin: 8px 0; }
    li b { flex: none; width: 24px; height: 24px; border-radius: 50%; background: var(--accent); color: #fff; font-size: 13px; display: grid; place-items: center; }
    .gv, .gh { position: absolute; background: rgba(255,0,90,.55); }
    .gv { width: 1px; height: 100%; top: 0 !important; } .gh { height: 1px; width: 100%; left: 0 !important; }
    s { position: absolute; text-decoration: none; font: 10px/1 ui-monospace, monospace; color: #fff; background: rgba(255,0,90,.85); padding: 1px 3px; }
  </style>
  <div id="shot"><div class="win">${opt.window ? '<div class="bar"><i></i><i></i><i></i></div>' : ''}
  <div class="view"><img src="${src}">${redactions}${notes}${grid}</div></div>${legend}</div>`, { waitUntil: 'load' });

  await (await page.$('#shot')).screenshot({ path: output });
  console.log(`Wrote ${output} (source ${nw}x${nh}${opt.crop ? `, cropped to ${cw}x${ch}` : ''}; ${opt.redact.length} redactions, ${opt.note.length} callouts)`);
} finally {
  await browser.close();
}
