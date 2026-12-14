# Deploying Quantix

Quantix keeps using your own Supabase database on both routes. Pick one.

## Option A: Render (Docker web service)

1. Put the project on GitHub (your repo `ritsukasu/Quantix`). Never commit `.env`.
2. On render.com sign in with GitHub, then New > Blueprint, pick the repo. Render reads `render.yaml`.
   (Or New > Web Service > the repo > Language: Docker.)
3. Fill in the environment variables when asked:
   - `QUANTIX_DB_URL`: your Supabase Session pooler string with your database password
   - `SUPABASE_URL`: `https://pjtdacacvurmrqhbfxkl.supabase.co`
   - `SUPABASE_SERVICE_KEY`: the secret key from Supabase > Project Settings > API Keys
   Optional: `RESEND_API_KEY` and `MAIL_FROM` for real email.
4. Deploy. The first build takes several minutes. When it is live, open the `onrender.com` address, sign in as admin, and check the dashboard shows your products.

Notes
- The site's own address is filled in automatically at start-up from Render, so a changed `onrender.com` address needs no edits.
- The Docker build compiles the web frontend once, so the server starts in seconds and fits the free 512 MB plan.
- The free plan sleeps after a period of no visits, so the first visit afterwards is slow. A paid plan stays on.
- Render health-checks `/healthz` (set in `render.yaml`) and terminates TLS for you.
- Uploaded photos, videos and avatars go to Supabase Storage, so they survive redeploys.
- Migrations run on start and are safe to repeat. Set the admin password with `python scripts/set_admin_password.py` on your computer before or after deploying.

## Option B: Docker Compose on a VPS

Three containers: **proxy** (Caddy, ports 80 and 443), **app** (Quantix) and **redis** (Reflex state).

1. Point a DNS A record for your domain at the server and open ports 80 and 443.
2. Copy `.env.example` to `.env` and set `QUANTIX_DB_URL`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` and `QUANTIX_DOMAIN=shop.example.com`.
3. Run `docker compose up -d --build`. Caddy requests and renews the TLS certificate by itself.
4. Check `https://shop.example.com/readyz`. It reports the database and Redis.

Try it on your own computer first with `QUANTIX_DOMAIN=localhost`. Caddy then uses a local certificate your browser will warn about.

### Reverse proxy and TLS
- `Caddyfile` forwards everything to `app:10000`, adds HSTS and writes JSON access logs. WebSockets (used by Reflex) pass through without extra settings.
- The app trusts only the origin in `QUANTIX_ORIGINS`, which compose sets to `https://${QUANTIX_DOMAIN}`.
- Behind any other proxy (nginx, a cloud load balancer), forward the `Upgrade` and `Connection` headers and keep idle timeouts above 60 seconds.

### Scaling notes
- Keep `GRANIAN_WORKERS=1`. With Redis set, Reflex starts several workers by default. Quantix keeps its open-admin-tab list, caches and sign-in throttle in each process; live pushes between several server copies go through a Redis channel (`quantix:push`), so an order placed on one copy reaches admins connected to another within a second.
- The Redis variable is `REFLEX_REDIS_URL`. A plain `REDIS_URL` is ignored. If Redis is unreachable Reflex refuses to start.
- Back up the Supabase database, not the containers. `redis_data` only holds session state and can be lost safely.

## Option C: Reflex Cloud

Reflex Cloud runs the standard Reflex app, so `serve.py`, the Dockerfile, Compose and Caddy are not used there. Nothing in the code stops it working (`requirements.txt` is at the project root and ffmpeg comes from the `imageio-ffmpeg` pip package), but it was not deployed from here. Treat it as untested.

1. `pip install reflex-hosting-cli`, then `reflex login`.
2. From the project folder, run `reflex cloud config` to create `cloud.yml` (pick the Singapore region, the smallest machine that fits 512 MB).
3. Give it the secrets with `--env` or an env file that stays out of git, never in `cloud.yml`: `QUANTIX_DB_URL`, `QUANTIX_ORIGINS` (your `*.reflex.run` address), `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `QUANTIX_ADMIN_PASSWORD`.
4. `reflex deploy`, then open `/readyz`.

Use the Supabase pooler address for `QUANTIX_DB_URL`. If Reflex Cloud runs more than one copy, set `REFLEX_REDIS_URL` as well so live sync spans them.

## Before you go public

- On a shared database the app prints a warning at start if `admin` or `demo` still has its sample password (`admin123`, `demo123`). Change them in Admin > Users > Reset password.
- The policy pages (`/terms`, `/privacy`, `/content-policy`) describe a school demonstration store. If you ever run real sales, have them reviewed by a lawyer and replace the demo payments with a real gateway.

## Product photos

The seeded catalog links photos on other shops' sites, which can break if they move. To copy them into your Supabase Storage bucket (needs `QUANTIX_DB_URL`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`):

```
python scripts/mirror_product_images.py           # lists what it would copy
python scripts/mirror_product_images.py --apply   # copies and updates the product rows
```

It fetches public https addresses only (never private or local ones), accepts images up to 8 MB, and skips what is already in your bucket.

## Environment reference

| Variable | Needed | Purpose |
| --- | --- | --- |
| `QUANTIX_DB_URL` | yes | Supabase Session pooler connection string |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | yes | Storage for uploads |
| `QUANTIX_DOMAIN` | compose | Domain Caddy serves |
| `QUANTIX_ORIGINS` | production | Allowed site origins |
| `QUANTIX_ADMIN_PASSWORD` | render | Admin password used when the database is first created. Change it later in the app. |
| `QUANTIX_DEMO_PASSWORD` | render | Password of the sample customer `demo` on a new database. Leave unset only for a private demo. |
| `REFLEX_REDIS_URL` | compose | Redis for Reflex state |
| `GRANIAN_WORKERS` | compose | Keep at 1 |
| `QUANTIX_LOG_FORMAT` | no | `json` or `text` |
| `QUANTIX_LOG_LEVEL` | no | `INFO` by default |
| `QUANTIX_SLOW_REQUEST_MS` | no | Slow request warning threshold, 1500 |
| `QUANTIX_METRICS_TOKEN` | no | Turns on `/metrics` |
| `RESEND_API_KEY`, `MAIL_FROM` | no | Real email |

## Performance profile

Measured on a 2-core sandbox with a local SQLite database, one Granian worker, 8 to 12 headless browsers logging in and browsing shop, cart, orders, help and the admin screens for 45 seconds. These are sandbox numbers, not production ones: the browsers shared the same two cores as the server, and the database was local.

| What | Result |
|---|---|
| Server CPU while serving 12 browsers | about 12 CPU-seconds over the 45 s run, so the server was not the bottleneck |
| Memory at idle | about 375 MB real (the two processes share about 56 MB). That is most of the 512 MB free tier |
| Memory per extra browser session | about 2 to 3 MB |
| Rough free-tier ceiling | around 40 simultaneous sessions before the 512 MB limit is a risk |
| SQL queries per page | 0 for the shop list (cached), 2 for orders, 4 for admin reviews, 11 for a product page (run in parallel) |
| 20 threads hitting the product page | p95 about 190 ms on SQLite |

What was changed because of it: review lists are now capped (100 per product, newest first) so a popular product cannot send an unbounded list to every viewer.

What this does not show: latency against the real Supabase database, behaviour with hundreds of users, or memory over days. Idle memory is mostly the framework and its page tree, so if you expect more than about 40 people at once, use a paid Render instance with 1 GB or more.

## Observability

- **Logs**: one line per page or API call with a request id, status and duration, plus events for sign-ins, orders and admin actions. Set `QUANTIX_LOG_FORMAT=json` for log collectors. Compose rotates logs at 10 MB.
- **`/healthz`**: the process is up. No database call, safe for frequent probes.
- **`/readyz`**: the database answers `select 1`, the failsafe is not tripped, and Redis answers when configured. Returns 503 otherwise.
- **`/metrics`**: Prometheus text (requests, errors, slow requests, open admin tabs, failsafe state, peak memory). It returns 404 until `QUANTIX_METRICS_TOKEN` is set, then needs `Authorization: Bearer <token>`.
- Error reporting services such as Sentry are not wired in.

## What was verified

- Two production copies of the app (ports 8081 and 8082) sharing one database and one local Redis: an order placed on one reached the admin screen on the other within 10 seconds (`tests/e2e/test_live_sync.py`). This test failed before the Redis channel was added.
- The page security policy is sent as a real HTTP header and the browser suite passes under it with no violations. It still allows inline scripts, because Reflex's generated pages need them.
- The migration to schema 0007 (`users.suspended`) was applied to the live Supabase project and the Analytics and Users queries were run against it.
- `docker compose config` parses the compose file. The Caddyfile and the full Compose stack were not started where this was built (no Docker daemon or Caddy), and neither were the Render or Reflex Cloud deploys. Run `docker compose up --build` on your server and check `/readyz` before relying on it.
- The image copy script was tested with a stubbed download and upload. It has not run against your real storage bucket.
