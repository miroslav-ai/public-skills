// Own live poll for presentation-studio decks. One Cloudflare Worker, one SQLite-backed
// Durable Object per poll. Stores per vote only a hash of a random per-device id and the
// chosen option; no IP, no user agent, no vote timestamps. See README.md.

const MAX_QUESTION = 200;
const MAX_OPTION = 80;
const MAX_OPTIONS = 6;
const MAX_BODY = 4096; // bytes
const MAX_VOTERS = 5000; // per poll; bounds storage if someone scripts fake devices
const RATE_LIMIT = 200; // votes per poll per window
const RATE_WINDOW_MS = 10_000;
const DAY_MS = 86_400_000;
const ID_ALPHABET = 'abcdefghijkmnpqrstuvwxyz23456789'; // no 0/o, 1/l
const VOTER_RE = /^[A-Za-z0-9_-]{16,64}$/;
const CREATE_KEYS = ['question', 'options', 'lang', 'ttl_days', 'min_votes_to_show'];

export const STRINGS = {
  en: {
    locale: 'en-GB',
    hint: 'Tap one answer. You can change it until voting closes.',
    saved: 'Saved. You can still change your answer.',
    closed: 'Voting is closed.',
    busy: 'Many people are voting at once. Please try again in a few seconds.',
    error: 'Your vote was not saved. Please try again.',
    noscript: 'Voting needs JavaScript.',
    notice: (date) => `Anonymous · no sign-in · no cookies · only totals are shown · deleted by ${date}`,
  },
  cs: {
    locale: 'cs-CZ',
    hint: 'Klepněte na jednu odpověď. Změnit ji můžete, dokud hlasování neskončí.',
    saved: 'Uloženo. Odpověď můžete ještě změnit.',
    closed: 'Hlasování je ukončeno.',
    busy: 'Hlasuje mnoho lidí najednou. Zkuste to prosím za pár sekund.',
    error: 'Hlas se neuložil. Zkuste to prosím znovu.',
    noscript: 'Hlasování vyžaduje JavaScript.',
    notice: (date) => `Anonymně · bez přihlášení · bez cookies · ukazují se jen součty · smaže se nejpozději ${date}`,
  },
};

// ---------- pure helpers (tested in test/poll.test.mjs) ----------

function cleanText(value, max) {
  if (typeof value !== 'string') return null;
  const s = value.trim();
  return s && s.length <= max ? s : null;
}

const intIn = (value, lo, hi) => (Number.isInteger(value) && value >= lo && value <= hi ? value : null);

// A poll is always multiple choice: there is no free-text question type.
export function validatePoll(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return { error: 'body must be a JSON object' };
  const unknown = Object.keys(body).find((k) => !CREATE_KEYS.includes(k));
  if (unknown) return { error: `unknown field "${unknown}"; allowed: ${CREATE_KEYS.join(', ')}` };

  const question = cleanText(body.question, MAX_QUESTION);
  if (!question) return { error: `question: 1–${MAX_QUESTION} characters` };

  const raw = body.options;
  if (!Array.isArray(raw) || raw.length < 2 || raw.length > MAX_OPTIONS) return { error: `options: 2–${MAX_OPTIONS} answers` };
  const options = raw.map((o) => cleanText(o, MAX_OPTION));
  if (options.includes(null)) return { error: `each option: 1–${MAX_OPTION} characters` };
  if (new Set(options).size !== options.length) return { error: 'options must differ' };

  const lang = body.lang ?? 'en';
  if (!Object.hasOwn(STRINGS, lang)) return { error: `lang: one of ${Object.keys(STRINGS).join(', ')}` };
  const ttl_days = intIn(body.ttl_days ?? 7, 1, 30);
  if (ttl_days === null) return { error: 'ttl_days: whole number 1–30' };
  const min_votes_to_show = intIn(body.min_votes_to_show ?? 5, 1, 1000);
  if (min_votes_to_show === null) return { error: 'min_votes_to_show: whole number 1–1000' };

  return { poll: { question, options, lang, ttl_days, min_votes_to_show } };
}

// Shape check at the edge; the poll's own option count is checked in the Durable Object.
export function validateVote(body) {
  if (!body || typeof body !== 'object') return { error: 'body must be a JSON object' };
  if (intIn(body.option, 0, MAX_OPTIONS - 1) === null) return { error: 'option: answer index' };
  if (typeof body.voter !== 'string' || !VOTER_RE.test(body.voter)) return { error: 'voter: random device id' };
  return { vote: { option: body.option, voter: body.voter } };
}

// rows: [{ option, n }] from `SELECT option, COUNT(*) AS n ... GROUP BY option`
export function tally(rows, optionCount) {
  const counts = new Array(optionCount).fill(0);
  for (const { option, n } of rows) if (option >= 0 && option < optionCount) counts[option] = n;
  return counts;
}

// Small-room privacy: per-option counts stay hidden until enough people have voted.
export function publicResults(meta, counts) {
  const total = counts.reduce((a, b) => a + b, 0);
  return {
    question: meta.question,
    options: meta.options,
    counts: total >= meta.min_votes_to_show ? counts : null,
    total,
    open: meta.open,
  };
}

export const expiresAt = (createdMs, ttlDays) => createdMs + ttlDays * DAY_MS;
export const isExpired = (meta, nowMs) => nowMs >= meta.expires;

// Fixed-window counter; `win` is { start, count } and is updated in place.
export function allowVote(win, nowMs, limit = RATE_LIMIT, windowMs = RATE_WINDOW_MS) {
  if (nowMs - win.start >= windowMs) {
    win.start = nowMs;
    win.count = 0;
  }
  win.count += 1;
  return win.count <= limit;
}

const ID = '([a-z0-9]{12})';
const ROUTES = [
  ['POST', new RegExp('^/api/polls$'), 'create', true],
  ['POST', new RegExp(`^/api/polls/${ID}/close$`), 'close', true],
  ['DELETE', new RegExp(`^/api/polls/${ID}$`), 'delete', true],
  ['GET', new RegExp(`^/p/${ID}$`), 'page', false],
  ['POST', new RegExp(`^/p/${ID}/vote$`), 'vote', false],
  ['GET', new RegExp(`^/p/${ID}/results$`), 'results', false],
];

export function route(method, path) {
  const hits = ROUTES.filter(([, re]) => re.test(path));
  if (!hits.length) return { status: 404 };
  const hit = hits.find(([m]) => m === method);
  if (!hit) return { status: 405, allow: hits.map(([m]) => m).join(', ') };
  const [, re, action, admin] = hit;
  return { action, admin, id: path.match(re)[1] };
}

export function safeEqual(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

export function newId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(12)), (b) => ID_ALPHABET[b & 31]).join('');
}

export async function hashVoter(voter) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(voter));
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, '0')).join('');
}

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

export function voterPage(meta, nonce) {
  const t = STRINGS[meta.lang] ?? STRINGS.en;
  const date = new Date(meta.expires).toLocaleDateString(t.locale, { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  const messages = JSON.stringify({ saved: t.saved, closed: t.closed, busy: t.busy, error: t.error }).replace(/</g, '\\u003c');
  const buttons = meta.options
    .map((o, i) => `<button type="button" data-i="${i}" aria-pressed="false"${meta.open ? '' : ' disabled'}>${esc(o)}</button>`)
    .join('\n');
  return `<!doctype html>
<html lang="${esc(meta.lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${esc(meta.question)}</title>
<style>
:root { color-scheme: light dark; --bg: #fff; --fg: #111; --muted: #444; --btn: #0b3d91; --btn-fg: #fff; --sel: #0a6b3a; --focus: #b35c00; }
@media (prefers-color-scheme: dark) { :root { --bg: #111; --fg: #f2f2f2; --muted: #c8c8c8; --btn: #9cc3ff; --btn-fg: #0b1a33; --sel: #7fe0a8; --focus: #ffb35c; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 1.125rem/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 36rem; margin: 0 auto; padding: 1.5rem 1rem 3rem; }
h1 { font-size: 1.5rem; line-height: 1.3; margin: 0 0 .5rem; }
.options { display: grid; gap: .75rem; margin: 1.5rem 0; }
button { min-height: 3.5rem; padding: .75rem 1rem; font: inherit; font-weight: 600; text-align: left; color: var(--btn-fg); background: var(--btn); border: 0; border-radius: .5rem; cursor: pointer; }
button[aria-pressed="true"] { background: var(--sel); }
button[aria-pressed="true"]::before { content: "✓ "; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
button:disabled { opacity: .55; cursor: not-allowed; }
.muted { color: var(--muted); font-size: 1rem; }
</style>
</head>
<body>
<main>
<h1 id="q">${esc(meta.question)}</h1>
<p class="muted">${esc(meta.open ? t.hint : t.closed)}</p>
<div class="options" role="group" aria-labelledby="q">
${buttons}
</div>
<p id="status" role="status" aria-live="polite"></p>
<noscript><p>${esc(t.noscript)}</p></noscript>
<p class="muted">${esc(t.notice(date))}</p>
</main>
<script nonce="${nonce}">
const T = ${messages};
const key = 'poll:' + location.pathname; // a separate random id per poll, so polls cannot be linked
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch {} },
};
let voter = store.get(key);
if (!voter) { voter = crypto.randomUUID(); store.set(key, voter); }
const buttons = [...document.querySelectorAll('button[data-i]')];
const msg = document.getElementById('status');
const mark = (i) => buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.i === i)));
const chosen = store.get(key + ':choice');
if (chosen !== null) mark(chosen);
for (const b of buttons) {
  b.addEventListener('click', async () => {
    msg.textContent = '';
    let res = null;
    try {
      res = await fetch(location.pathname + '/vote', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ option: Number(b.dataset.i), voter }),
      });
    } catch {}
    if (res && res.ok) {
      mark(b.dataset.i);
      store.set(key + ':choice', b.dataset.i);
      msg.textContent = T.saved;
    } else if (res && (res.status === 404 || res.status === 409)) {
      buttons.forEach((x) => { x.disabled = true; });
      msg.textContent = T.closed;
    } else {
      msg.textContent = res && res.status === 429 ? T.busy : T.error;
    }
  });
}
</script>
</body>
</html>`;
}

// ---------- HTTP ----------

const JSON_HEADERS = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' };
const CORS = { 'access-control-allow-origin': '*' }; // decks opened from file:// send Origin: null

const json = (data, status = 200, headers = {}) => new Response(JSON.stringify(data), { status, headers: { ...JSON_HEADERS, ...headers } });
const relay = (res, headers = {}) => new Response(res.body, { status: res.status, headers: { ...JSON_HEADERS, ...headers } });

async function readJson(request) {
  const text = await request.text();
  if (new TextEncoder().encode(text).length > MAX_BODY) return { error: 'body too large', status: 413 };
  try {
    return { body: JSON.parse(text) };
  } catch {
    return { error: 'body must be JSON', status: 400 };
  }
}

function pageResponse(body, status, nonce) {
  const script = nonce ? `'nonce-${nonce}'` : "'none'";
  return new Response(body, {
    status,
    headers: {
      'content-type': 'text/html; charset=utf-8',
      'cache-control': 'no-store',
      'content-security-policy': `default-src 'none'; style-src 'unsafe-inline'; script-src ${script}; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`,
      'referrer-policy': 'no-referrer',
      'x-content-type-options': 'nosniff',
    },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const r = route(request.method, url.pathname);
    if (r.status === 404) return json({ error: 'not found' }, 404);
    if (r.status === 405) return json({ error: 'method not allowed' }, 405, { allow: r.allow });

    if (r.admin) {
      const token = env.POLL_ADMIN_TOKEN ?? '';
      if (token.length < 24) return json({ error: 'POLL_ADMIN_TOKEN is not set or shorter than 24 characters' }, 500);
      const given = (request.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, '');
      if (!safeEqual(given, token)) return json({ error: 'unauthorized' }, 401, { 'www-authenticate': 'Bearer' });
    }

    const ns = env.JURISDICTION ? env.POLLS.jurisdiction(env.JURISDICTION) : env.POLLS;
    const id = r.id ?? newId();
    const stub = ns.get(ns.idFromName(id));
    const call = (action, body = null) => stub.fetch(`https://poll/${action}`, { method: 'POST', body: JSON.stringify(body) });

    if (r.action === 'create') {
      const { body, error, status } = await readJson(request);
      if (error) return json({ error }, status);
      const v = validatePoll(body);
      if (v.error) return json({ error: v.error }, 400);
      const { ttl_days, ...poll } = v.poll;
      const res = await call('create', { ...poll, expires: expiresAt(Date.now(), ttl_days) });
      if (!res.ok) return relay(res);
      const join_url = `${url.origin}/p/${id}`;
      return json({ id, join_url, results_url: `${join_url}/results` }, 201);
    }

    if (r.action === 'vote') {
      const { body, error, status } = await readJson(request);
      if (error) return json({ error }, status);
      const v = validateVote(body);
      if (v.error) return json({ error: v.error }, 400);
      // The Durable Object never sees the device id itself, only its hash.
      return relay(await call('vote', { option: v.vote.option, voter: await hashVoter(v.vote.voter) }));
    }

    if (r.action === 'page') {
      const res = await call('meta');
      if (!res.ok) return pageResponse('<!doctype html><title>Poll not found</title><p>Poll not found. / Anketa nenalezena.</p>', 404);
      const nonce = crypto.randomUUID();
      return pageResponse(voterPage(await res.json(), nonce), 200, nonce);
    }

    // results, close, delete
    return relay(await call(r.action), r.action === 'results' ? CORS : {});
  },
};

// ---------- one Durable Object per poll ----------

export class Poll {
  constructor(ctx) {
    this.ctx = ctx;
    this.sql = ctx.storage.sql;
    this.window = { start: 0, count: 0 }; // rate limit, in memory only
    this.counts = null; // tally cache, rebuilt from storage after the object wakes up
  }

  async fetch(request) {
    const action = new URL(request.url).pathname.slice(1);
    const body = await request.json(); // only the Worker above calls this
    const meta = await this.ctx.storage.get('meta');

    if (action === 'create') {
      if (meta) return json({ error: 'poll id already used, try again' }, 409);
      this.sql.exec('CREATE TABLE IF NOT EXISTS votes (voter TEXT PRIMARY KEY, option INTEGER NOT NULL)');
      await this.ctx.storage.put('meta', { ...body, open: true });
      await this.ctx.storage.setAlarm(body.expires);
      return json({ ok: true }, 201);
    }
    if (!meta || isExpired(meta, Date.now())) return json({ error: 'not found' }, 404);

    switch (action) {
      case 'meta':
        return json(meta);
      case 'results':
        return json(publicResults(meta, this.tally(meta)));
      case 'vote':
        return this.vote(meta, body);
      case 'close':
        await this.ctx.storage.put('meta', { ...meta, open: false });
        return json({ ok: true });
      case 'delete':
        await this.wipe();
        return json({ ok: true });
      default:
        return json({ error: 'not found' }, 404);
    }
  }

  tally(meta) {
    this.counts ??= tally(this.sql.exec('SELECT option, COUNT(*) AS n FROM votes GROUP BY option').toArray(), meta.options.length);
    return this.counts;
  }

  // Synchronous from here on, so no other request can interleave between read and write.
  vote(meta, { option, voter }) {
    if (option >= meta.options.length) return json({ error: 'option: answer index' }, 400);
    if (!meta.open) return json({ error: 'voting is closed' }, 409);
    if (!allowVote(this.window, Date.now())) return json({ error: 'too many votes, try again shortly' }, 429, { 'retry-after': '10' });
    const counts = this.tally(meta);
    const prev = this.sql.exec('SELECT option FROM votes WHERE voter = ?', voter).toArray()[0];
    if (!prev && counts.reduce((a, b) => a + b, 0) >= MAX_VOTERS) return json({ error: 'poll is full' }, 409);
    this.sql.exec('INSERT INTO votes (voter, option) VALUES (?, ?) ON CONFLICT(voter) DO UPDATE SET option = excluded.option', voter, option);
    if (prev) counts[prev.option] -= 1;
    counts[option] += 1;
    return json({ ok: true });
  }

  // Expiry: runs ttl_days after creation.
  async alarm() {
    await this.wipe();
  }

  async wipe() {
    await this.ctx.storage.deleteAll(); // with compatibility_date 2026-02-24 or later this also removes the alarm
    this.counts = null;
  }
}
