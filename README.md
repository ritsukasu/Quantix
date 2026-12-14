<p align="center">
  <img src="assets/logo.svg" alt="Quantix" width="72">
</p>

<h1 align="center">Quantix</h1>

<p align="center">
  Inventory, orders and purchasing for a peso-priced gadget shop.<br>
  A Shopee-style storefront and an admin console on one live database, written entirely in Python with Reflex.
</p>

<p align="center">
  <img alt="Reflex 0.11" src="https://img.shields.io/badge/Reflex-0.11-6e56cf">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Supabase Postgres" src="https://img.shields.io/badge/Supabase-Postgres-3ecf8e?logo=supabase&logoColor=white">
  <img alt="Deployed on Render" src="https://img.shields.io/badge/Deployed%20on-Render-46e3b7?logo=render&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-115%20passing-16c172">
</p>

<p align="center">
  <a href="https://quantix-uhda.onrender.com"><strong>Live demo</strong></a>
  &nbsp;·&nbsp;
  <a href="#getting-started">Getting started</a>
  &nbsp;·&nbsp;
  <a href="DEPLOY.md">Deployment</a>
</p>

<p align="center">
  <img src="docs/demo.gif" alt="Quantix customer walkthrough: sign in, browse, product, cart, orders and help" width="100%">
</p>

> The live demo runs on a free Render instance, so the first visit after a quiet period can take about a minute to wake.

## Overview

Quantix keeps stock, sales and purchasing in one place. Customers shop a catalog with live stock counts and check out through a Shopee-style flow. Staff run the shop from an admin console that updates within a second of every customer action. Both sides read and write the same Supabase Postgres database, so a purchase immediately reduces stock, raises revenue and notifies the right people.

## Features

| Customer | Admin |
| --- | --- |
| Browse 36 products with search, filters and live stock | Dashboard with revenue, open orders and stock levels |
| Cart, vouchers and checkout with demo payment methods | Inventory management with in-stock, low-stock and out-of-stock tags |
| Order tracking from payment to delivery, cancellation and receipt confirmation | Order handling: ship, track and review every customer order |
| Ratings with a comment, photos and video | Purchasing: suppliers, purchase orders and restock suggestions |
| Help centre, live chat with support and reply notifications | Promotions, vouchers, reviews and a support inbox |
| Six languages, saved per account, with product names translated (brands kept) | Role-based access, with ownership checks on every order and ticket |
|  | Analytics: live revenue, order status, top sellers and stock value charts |
|  | Users: search, roles, suspend, sign out everywhere, reset password, add user |

## Screenshots

| | |
| --- | --- |
| ![Shop](docs/screenshots/shop.png) | ![Product page](docs/screenshots/product.png) |
| ![Cart](docs/screenshots/cart.png) | ![My orders](docs/screenshots/orders.png) |
| ![Help centre](docs/screenshots/help.png) | ![Rate an order](docs/screenshots/rate.png) |

## Tech stack

| Layer | Technology |
| --- | --- |
| Framework | Reflex 0.11 (Python frontend and backend) |
| Database | Supabase Postgres, with SQLModel and Alembic migrations |
| File storage | Supabase Storage for review photos, videos and avatars |
| Email | Resend over HTTPS, or SMTP |
| Charts | `rx.recharts`, fed by a background event handler |
| Hosting | Render (Docker), or Docker Compose with Caddy (TLS) and Redis |
| Browser libraries | Framer Motion, react-virtuoso, dnd-kit, react-medium-image-zoom, wrapped through Reflex |

Reflex is the only web framework. The React libraries are loaded through Reflex wrappers, not a separate frontend.

## Getting started

Requires Python 3.11 or later.

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/connect_supabase.py                   # asks for your database password, writes .env
reflex run
```

Open http://localhost:3000. For a quick local trial without Supabase, set `QUANTIX_ALLOW_SQLITE=1`.

| Account | Username | Password |
| --- | --- | --- |
| Administrator | `admin` | `admin123` |
| Customer | `demo` | `demo123` |

These are local defaults. Set `QUANTIX_ADMIN_PASSWORD` before the first run, or change it later with `python scripts/set_admin_password.py`.

### Connecting Supabase

1. In the Supabase dashboard open your project, click **Connect**, and copy the **Session pooler** URI.
2. Put it in `.env` as `QUANTIX_DB_URL=...`, URL-encoding symbols in the password (`@` becomes `%40`). `scripts/connect_supabase.py` does this for you.
3. Run `python -m quantix.dbcheck` to confirm which database is in use and see its row counts.

Tables are created and upgraded automatically and the catalog is seeded when the database is empty. `supabase/schema.sql` holds the same schema with Row Level Security enabled. Never commit `.env`.

## Deployment

Quantix deploys to Render as a single Docker web service and keeps using your own Supabase database. The Docker build compiles the web frontend once, so the server starts quickly on the free 512 MB instance, and the app finds its own public address at start-up.

1. Push the repository to GitHub.
2. On Render choose **New → Blueprint** and select the repository. `render.yaml` sets the service up in the Singapore region.
3. Provide `QUANTIX_DB_URL`, `SUPABASE_URL` and `SUPABASE_SERVICE_KEY`.

For a VPS, `docker compose up -d --build` starts Caddy (automatic HTTPS), the app and Redis. See [DEPLOY.md](DEPLOY.md) for both routes, reverse proxy and TLS notes.

## Configuration

| Variable | Purpose |
| --- | --- |
| `QUANTIX_DB_URL` | Supabase Session pooler connection string |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | Supabase Storage for uploaded photos, videos and avatars |
| `QUANTIX_ADMIN_PASSWORD` | Admin password for the first run |
| `RESEND_API_KEY`, `MAIL_FROM` | Real email delivery over HTTPS (alternative: SMTP settings in `.env.example`) |
| `QUANTIX_ORIGINS` | Allowed site origins in production |
| `QUANTIX_POLL_MS` | How often screens refresh (default 1000) |
| `QUANTIX_SLOW_MS` | Latency at which the slow-database notice appears |
| `QUANTIX_CSP_CONNECT` | Extra origins the browser may connect to |
| `QUANTIX_DOMAIN` | Public domain for Docker Compose and Caddy |
| `REFLEX_REDIS_URL` | Redis for Reflex state (set by `docker-compose.yml`) |
| `GRANIAN_WORKERS` | Server workers. Keep 1, Quantix caches are per process |
| `QUANTIX_LOG_FORMAT`, `QUANTIX_LOG_LEVEL` | `json` or `text` logs, and the level |
| `QUANTIX_SLOW_REQUEST_MS` | Requests slower than this are logged as warnings |
| `QUANTIX_METRICS_TOKEN` | Enables `/metrics` behind a Bearer token. Unset means off |

Without email configured, verification and reset codes appear on screen so the demo works end to end. If Supabase is slow or unreachable, reads fall back to the last good data, a notice explains why, and writes pause until it recovers (`quantix/health.py`).

## Security

- Salted PBKDF2 password hashes and lockout after repeated failed sign-ins.
- Server-side sessions that can be revoked, with ownership checks on every order, ticket and review.
- Response security headers and a Content Security Policy.
- Row Level Security enabled on all Supabase tables.
- 24 automated security checks in `scripts/stress_security.py`.

## Project structure

```
quantix/
├── quantix.py        app, routes, guards
├── models.py         SQLModel tables
├── services/         business rules: orders, catalog, reviews, support, purchasing, storage, mail
├── states/           one Reflex state per screen, plus live sync
├── pages/            one module per screen
├── migrations/       Alembic revisions, applied on start
├── health.py         slow and offline database failsafe
├── observability.py  JSON logs, /healthz, /readyz, /metrics, request ids
└── security.py       password hashing, response headers, CSP
assets/               styles.css, logos, React wrappers
supabase/schema.sql   tables, indexes, Row Level Security
tests/                pytest unit tests and Playwright browser tests
scripts/              connect, migrate, admin password, load test, security checks, screenshots
Dockerfile, serve.py, render.yaml, DEPLOY.md    deployment
docker-compose.yml, Caddyfile                   proxy, app and Redis stack
```

## Part 2 rubric mapping

| Rubric item | Where |
| --- | --- |
| Data visualization and streaming | `pages/analytics.py` draws four `rx.recharts` charts from `AnalyticsState`. `states/analytics.py` refreshes them in a `@rx.event(background=True)` handler: the database work runs off the lock in a thread, state changes happen inside `async with self`, and loading, error and retry states are shown. |
| Performance and state optimization | One substate per screen. Product lists are backend-only (`_products`). Computed vars use `@rx.var(cache=True)`. Search boxes debounce, and refreshes are skipped when the data version has not changed. |
| Deployment and observability | `Dockerfile`, `docker-compose.yml` (Caddy, app, Redis), `Caddyfile`, `render.yaml`. `quantix/observability.py` adds JSON logs, `/healthz`, `/readyz`, `/metrics` and `x-request-id`. |

The compose and Caddy files were checked with `docker compose config` only. The Redis state manager was run against a local Redis, but the full compose stack was not started in the build environment.

## Testing

```bash
pip install -r requirements-dev.txt && playwright install chromium
QUANTIX_ALLOW_SQLITE=1 pytest tests --ignore=tests/e2e     # unit tests
QUANTIX_ALLOW_SQLITE=1 reflex run --env prod &              # then:
QUANTIX_E2E_URL=http://localhost:3000 pytest tests/e2e      # browser tests
python scripts/stress_security.py                           # security checks
```
