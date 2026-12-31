// Run: node --test assets/poll/test/poll.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  validatePoll, validateVote, tally, publicResults, expiresAt, isExpired,
  allowVote, route, safeEqual, newId, hashVoter, voterPage,
} from '../worker.js';

const DAY = 86_400_000;

test('validatePoll: valid poll gets defaults and trimmed text', () => {
  const { poll, error } = validatePoll({ question: '  Will it apply to you? ', options: [' Yes', 'No '] });
  assert.equal(error, undefined);
  assert.deepEqual(poll, { question: 'Will it apply to you?', options: ['Yes', 'No'], lang: 'en', ttl_days: 7, min_votes_to_show: 5 });
});

test('validatePoll: accepts cs, custom ttl and minimum', () => {
  const { poll } = validatePoll({ question: 'Q', options: ['A', 'B', 'C'], lang: 'cs', ttl_days: 1, min_votes_to_show: 10 });
  assert.equal(poll.lang, 'cs');
  assert.equal(poll.ttl_days, 1);
  assert.equal(poll.min_votes_to_show, 10);
});

test('validatePoll: rejects bad input', () => {
  const ok = { question: 'Q', options: ['A', 'B'] };
  const bad = [
    null, [], 'text',
    { ...ok, question: '' },
    { ...ok, question: '   ' },
    { ...ok, question: 'x'.repeat(201) },
    { ...ok, options: ['A'] },
    { ...ok, options: ['1', '2', '3', '4', '5', '6', '7'] },
    { ...ok, options: ['A', ''] },
    { ...ok, options: ['A', 42] },
    { ...ok, options: ['A', 'x'.repeat(81)] },
    { ...ok, options: ['A', 'A'] },
    { ...ok, options: 'A,B' },
    { ...ok, lang: 'de' },
    { ...ok, lang: 'toString' },
    { ...ok, ttl_days: 0 },
    { ...ok, ttl_days: 31 },
    { ...ok, ttl_days: 1.5 },
    { ...ok, ttl_days: '7' },
    { ...ok, min_votes_to_show: 0 },
    { ...ok, type: 'free_text' }, // no free-text type exists
  ];
  for (const body of bad) assert.ok(validatePoll(body).error, `should reject ${JSON.stringify(body)}`);
});

test('validateVote: checks option index and voter id', () => {
  const voter = crypto.randomUUID();
  assert.deepEqual(validateVote({ option: 2, voter }).vote, { option: 2, voter });
  for (const body of [null, {}, { option: -1, voter }, { option: 6, voter }, { option: '1', voter }, { option: 1.5, voter },
    { option: 0, voter: 'short' }, { option: 0, voter: 'x'.repeat(65) }, { option: 0, voter: '<script>alert(1)</script>xx' }]) {
    assert.ok(validateVote(body).error, `should reject ${JSON.stringify(body)}`);
  }
});

test('tally: fills zeros and ignores out-of-range rows', () => {
  assert.deepEqual(tally([], 3), [0, 0, 0]);
  assert.deepEqual(tally([{ option: 0, n: 4 }, { option: 2, n: 1 }, { option: 7, n: 9 }], 3), [4, 0, 1]);
});

test('publicResults: counts hidden below the minimum, total always shown', () => {
  const meta = { question: 'Q', options: ['A', 'B'], min_votes_to_show: 5, open: true };
  assert.deepEqual(publicResults(meta, [3, 1]), { question: 'Q', options: ['A', 'B'], counts: null, total: 4, open: true });
  assert.deepEqual(publicResults(meta, [3, 2]).counts, [3, 2]);
  assert.equal(publicResults({ ...meta, open: false }, [0, 0]).open, false);
});

test('expiry: ttl_days after creation, expired from that moment', () => {
  const created = Date.UTC(2026, 11, 1, 9, 30);
  const expires = expiresAt(created, 7);
  assert.equal(expires, created + 7 * DAY);
  assert.equal(isExpired({ expires }, expires - 1), false);
  assert.equal(isExpired({ expires }, expires), true);
});

test('allowVote: limit per window, then resets', () => {
  const win = { start: 0, count: 0 };
  const t0 = 1_000_000;
  for (let i = 0; i < 3; i++) assert.equal(allowVote(win, t0 + i, 3, 10_000), true);
  assert.equal(allowVote(win, t0 + 5, 3, 10_000), false);
  assert.equal(allowVote(win, t0 + 10_000, 3, 10_000), true);
});

test('route: actions, ids, 404 and 405', () => {
  const id = 'abcdefgh2345';
  assert.deepEqual(route('POST', '/api/polls'), { action: 'create', admin: true, id: undefined });
  assert.deepEqual(route('GET', `/p/${id}`), { action: 'page', admin: false, id });
  assert.deepEqual(route('POST', `/p/${id}/vote`), { action: 'vote', admin: false, id });
  assert.deepEqual(route('GET', `/p/${id}/results`), { action: 'results', admin: false, id });
  assert.deepEqual(route('POST', `/api/polls/${id}/close`), { action: 'close', admin: true, id });
  assert.deepEqual(route('DELETE', `/api/polls/${id}`), { action: 'delete', admin: true, id });
  assert.deepEqual(route('GET', '/'), { status: 404 });
  assert.deepEqual(route('GET', '/p/short'), { status: 404 });
  assert.deepEqual(route('GET', `/p/${id}/`), { status: 404 });
  assert.deepEqual(route('DELETE', `/p/${id}`), { status: 405, allow: 'GET' });
  assert.deepEqual(route('GET', '/api/polls'), { status: 405, allow: 'POST' });
});

test('safeEqual', () => {
  assert.equal(safeEqual('secret-token', 'secret-token'), true);
  assert.equal(safeEqual('secret-token', 'secret-tokeN'), false);
  assert.equal(safeEqual('secret', 'secret-token'), false);
});

test('newId: 12 characters from the unambiguous alphabet', () => {
  for (let i = 0; i < 50; i++) assert.match(newId(), /^[a-km-np-z2-9]{12}$/);
  assert.notEqual(newId(), newId());
});

test('hashVoter: stable SHA-256 hex, not the id itself', async () => {
  const id = crypto.randomUUID();
  const h = await hashVoter(id);
  assert.match(h, /^[0-9a-f]{64}$/);
  assert.equal(h, await hashVoter(id));
  assert.notEqual(h, await hashVoter(crypto.randomUUID()));
});

test('voterPage: escapes text, picks language, disables when closed', () => {
  const meta = { question: 'Is <b>this</b> "safe"?', options: ['Yes & no', "It's <i>fine</i>"], lang: 'cs', open: true, expires: Date.UTC(2026, 11, 8) };
  const html = voterPage(meta, 'n0nce');
  assert.ok(html.includes('Is &#60;b&#62;this&#60;/b&#62; &#34;safe&#34;?'));
  assert.ok(html.includes('Yes &#38; no'));
  assert.ok(!html.includes('<i>fine</i>'));
  assert.ok(html.includes('<html lang="cs">'));
  assert.ok(html.includes('Hlasování vyžaduje JavaScript.'));
  assert.ok(html.includes('2026'));
  assert.ok(html.includes('<script nonce="n0nce">'));
  assert.ok(!/<script[^>]+src=|<link|https?:\/\//.test(html), 'no external assets');
  assert.ok(!html.includes(' disabled>'));
  assert.equal(voterPage({ ...meta, open: false }, 'x').match(/ disabled>/g).length, 2);
  assert.ok(voterPage({ ...meta, lang: 'en' }, 'x').includes('deleted by 8 December 2026'));
});
