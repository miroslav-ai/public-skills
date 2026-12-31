# Own live poll

A tiny live-poll service that a firm deploys once into **its own Cloudflare account**. The audience votes on their phones, and the deck shows the totals live. No poll vendor ever sees the answers.

It's optional. The skill also supports Particify, Slido, Mentimeter, Wooclap and a show of hands (`service` in `data-poll`, see `references/deck-format.md`). Use this one when the firm wants the answers to stay in its own infrastructure.

Files:

| File | What it is |
|---|---|
| `worker.js` | The whole service: a Cloudflare Worker and one Durable Object per poll |
| `wrangler.toml.example` | Deploy settings; copy it to `wrangler.toml` |
| `test/poll.test.mjs` | Tests: `node --test assets/poll/test/poll.test.mjs` (Node 20 or later, no install needed) |

## What it stores, and what it doesn't

| Stored | Not stored |
|---|---|
| The question and 2–6 answer options | Names, emails, sign-ins |
| Per vote: a SHA-256 hash of a random id the phone made up, and the chosen option | IP addresses, user agents, cookies, analytics |
| When the poll expires, and whether voting is open | When anyone voted |

- **Multiple choice only.** No free-text question type exists, so nobody can type client details into a poll (P22).
- **One vote per phone.** The phone keeps a random id for each poll in its browser storage (not a cookie). A new tap changes that phone's vote. Polls can't be linked to each other, because each one gets its own id.
- **Aggregates only.** The results address returns totals. Per-answer counts stay hidden (`null`) until at least `min_votes_to_show` people have voted (default 5), so a "1 person voted B" result can't single anyone out. In rooms under about 15 people, use a show of hands instead (P22).
- **Deleted automatically.** Each poll deletes all of its data `ttl_days` after creation (default 7, at most 30). You can delete it sooner yourself.
- **Logs off.** `wrangler.toml.example` switches Workers Logs off. Cloudflare still handles IP addresses at its network edge to deliver the pages, as it does for any website on Cloudflare. The poll code never reads them.
- **EU storage.** `JURISDICTION = "eu"` keeps each poll's storage in the European Union. Pages are still served from the Cloudflare data centre nearest each phone.

## Deploy once (the firm's IT person, about 10 minutes)

You need Node.js 20 or later and a Cloudflare account that belongs to the firm. The free plan is enough.

1. Copy the `assets/poll/` folder to its own folder, and work there. Then copy `wrangler.toml.example` to `wrangler.toml`. Change `name` if you want, and read the comments.
2. Log in to the **firm's own** Cloudflare account. This opens a browser:
   ```sh
   npx wrangler@4 login
   ```
   If the login can see several accounts, set `account_id` in `wrangler.toml`.
3. Deploy:
   ```sh
   npx wrangler@4 deploy
   ```
   Wrangler prints the address, for example `https://poll.<your-subdomain>.workers.dev`.
4. Make an admin token and store it as a secret. It lives in Cloudflare, never in a file:
   ```sh
   node -e "console.log(crypto.randomBytes(32).toString('hex'))"
   npx wrangler@4 secret put POLL_ADMIN_TOKEN
   ```
   Paste the token when asked, and keep it in the firm's password manager. The admin endpoints refuse to work without a token of at least 24 characters.

To try it locally first, run `npx wrangler@4 dev`, with a `.dev.vars` file holding `POLL_ADMIN_TOKEN=...` and an empty `JURISDICTION=` line (local Wrangler can't simulate jurisdictions).

## For each talk

**1. Create a poll** (one per question, the day before is fine):

```sh
export POLL=https://poll.<your-subdomain>.workers.dev
export POLL_ADMIN_TOKEN=...   # from the password manager

curl -X POST "$POLL/api/polls" \
  -H "Authorization: Bearer $POLL_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"Will the new rule apply to your contracts?",
       "options":["Yes, most of them","Only a few","No","Not sure yet"],
       "lang":"en", "ttl_days":7, "min_votes_to_show":5}'
```

The fields are:

- `question`: 1–200 characters.
- `options`: 2–6 answers, each 1–80 characters, all different.
- `lang`: the voter page's language, `en` or `cs`. Default `en`.
- `ttl_days`: 1–30. Default 7.
- `min_votes_to_show`: 1–1000. Default 5.

Any other field is rejected. The reply looks like this:

```json
{"id":"k3m9x2q7wz4h","join_url":"https://poll.…/p/k3m9x2q7wz4h","results_url":"https://poll.…/p/k3m9x2q7wz4h/results"}
```

**2. Put both addresses into the poll slide.** `talk.js` turns `join_url` into the QR code and reads `results_url` live:

```html
<section data-kind="poll" data-poll='{
  "service": "own",
  "question": "Will the new rule apply to your contracts?",
  "options": ["Yes, most of them", "Only a few", "No", "Not sure yet"],
  "join_url": "https://poll.…/p/k3m9x2q7wz4h",
  "results_url": "https://poll.…/p/k3m9x2q7wz4h/results",
  "notice": "Anonymous · no sign-in · stored by [Firm] in its own Cloudflare account in the EU · deleted within 7 days"
}'>
```

The results address answers any origin (`Access-Control-Allow-Origin: *`), so a deck opened straight from a file works too. It returns `{question, options, counts, total, open}`, with `counts: null` until enough people have voted.

**The data notice on the join slide.** Put one line on the slide, matching your settings:

> Anonymous · no sign-in · stored by [Firm] in its own Cloudflare account in the EU · deleted within 7 days

The voter page shows the same promise, with the exact deletion date.

When to reveal the results is the presenter's call. P22 says to hide them until after a revote. Voters can change their answer, so a revote is the same poll.

**3. After the talk:**

```sh
# Stop voting (totals stay readable)
curl -X POST "$POLL/api/polls/k3m9x2q7wz4h/close" -H "Authorization: Bearer $POLL_ADMIN_TOKEN"

# Delete everything now, rather than waiting for expiry. Note the totals first if you need them.
curl -X DELETE "$POLL/api/polls/k3m9x2q7wz4h" -H "Authorization: Bearer $POLL_ADMIN_TOKEN"
```

## Endpoints

| Method and path | Who | What |
|---|---|---|
| `POST /api/polls` | admin | Create a poll; returns `201` and `{id, join_url, results_url}` |
| `GET /p/:id` | voter | The voting page: no external files, no cookies, works on phones, keyboard and screen readers |
| `POST /p/:id/vote` | voter page | `{option, voter}`; `409` once closed, `429` if more than 200 votes arrive in 10 seconds |
| `GET /p/:id/results` | deck | Totals as JSON, with CORS |
| `POST /api/polls/:id/close` | admin | Stop voting |
| `DELETE /api/polls/:id` | admin | Delete the poll and all of its votes |

Admin calls need `Authorization: Bearer <POLL_ADMIN_TOKEN>`. Bad input gets a `400` with a short reason. An unknown or expired poll gets a `404`. Each poll accepts at most 5,000 phones.

## Free-tier limits

On the Workers Free plan, Workers and Durable Objects each allow **100,000 requests a day** (as of late 2026; check current limits on Cloudflare's pricing page). Durable Object storage on the free plan also allows 100,000 rows written a day and 5 GB in total.

A typical talk uses far less. Take 200 people answering 3 polls, with the deck refreshing the results every 2 seconds for an hour. That's a few thousand requests. Daily limits reset at 00:00 UTC. If a limit is hit, further requests fail until then; nothing is billed.

## Data protection: the firm decides

This setup is built to collect as little as possible. Whether it counts as anonymous under the GDPR, and whether and how it goes into the firm's records of processing, is for the firm to decide. Cloudflare is the firm's infrastructure provider here, under the firm's own Cloudflare account terms. Check Cloudflare's data processing addendum for your plan. This isn't legal advice.
