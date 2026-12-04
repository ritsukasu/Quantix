<p align="center">
  <img src="assets/logo.svg" alt="Quantix" width="72">
</p>

<h1 align="center">Quantix</h1>

<p align="center">
  Inventory, orders and purchasing for a peso-priced gadget shop.<br>
  A Shopee-style storefront and an admin console on one database, written in Python with Reflex.
</p>

<p align="center">
  <img alt="Reflex 0.11" src="https://img.shields.io/badge/Reflex-0.11-6e56cf">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Supabase Postgres" src="https://img.shields.io/badge/Supabase-Postgres-3ecf8e?logo=supabase&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-72%20passing-16c172">
</p>

<p align="center">
  <img src="docs/screenshots/shop.png" alt="Quantix shop" width="100%">
</p>

## What it does

| Customer | Admin |
| --- | --- |
| Browse 36 products, search, filter, see live stock | Dashboard with revenue, open orders and stock levels |
| Cart, vouchers, checkout, order tracking | Inventory CRUD with in-stock, low-stock and out-of-stock tags |
| Rate an order with stars, a comment and photos | Orders: ship, track and review every customer order |
| Help centre and chat with support, reply notifications | Purchasing: suppliers, purchase orders, restock suggestions |
| Six languages, notifications, profile | Promotions, vouchers, reviews and a support inbox with close and archive |

Admin screens update within a second of a customer action. Accounts use salted PBKDF2 hashes, lockout after repeated failures and per-user ownership checks on every order and ticket.

## Screenshots

| | |
| --- | --- |
| ![Checkout](docs/screenshots/checkout.png) | ![Rate order](docs/screenshots/rate.png) |
| ![Support chat](docs/screenshots/support-customer.png) | ![Dashboard](docs/screenshots/dashboard.png) |
| ![Inventory](docs/screenshots/inventory.png) | ![Support inbox](docs/screenshots/support.png) |

## Quick start

Python 3.11 or later.

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/connect_supabase.py                   # asks for your database password, writes .env
reflex run
```

Open http://localhost:3000. For a quick local trial without Supabase, set `QUANTIX_ALLOW_SQLITE=1`.

| Account | Password |
| --- | --- |
| `admin` | `admin123` |
| `demo` | `demo123` |

Change the admin password with `QUANTIX_ADMIN_PASSWORD` before the first run. For a live demo use `reflex run --env prod`, which is faster than dev mode.

## Supabase

1. In the Supabase dashboard open your project, click **Connect**, and copy the **Session pooler** URI.
2. Put it in `.env` as `QUANTIX_DB_URL=...` (URL-encode symbols in the password, `@` is `%40`). `python scripts/connect_supabase.py` does this for you.
3. Run `python -m quantix.dbcheck` to confirm which database is in use and see its row counts.

Tables are created and upgraded automatically (Alembic) and the catalog is seeded when the database is empty. `supabase/schema.sql` holds the same schema with Row Level Security on. A Singapore project is faster from the Philippines: `python scripts/migrate_supabase.py <password>` copies your data across. Never commit `.env`.

## Configuration

| Variable | Purpose |
| --- | --- |
| `QUANTIX_DB_URL` | Supabase Session pooler connection string |
| `QUANTIX_ADMIN_PASSWORD` | Admin password for the first run |
| `QUANTIX_ORIGINS` | Allowed site origins in production |
| `QUANTIX_POLL_MS` | How often screens refresh (default 1000) |
| `QUANTIX_SLOW_MS` | Latency at which the slow-database notice appears |
| `QUANTIX_CSP_CONNECT` | Extra origins the browser may connect to |

If Supabase is slow or unreachable, reads fall back to the last good data, a notice explains why, and writes pause until it recovers (`quantix/health.py`).

## Project layout

```
quantix/
├── quantix.py        app, routes, guards
├── models.py         SQLModel tables
├── services/         business rules: orders, catalog, reviews, support, purchasing
├── states/           one Reflex state per screen, plus live sync
├── pages/            one module per screen
├── react_libs.py     Reflex wrappers for the React libraries in assets/qx-react.jsx
├── health.py         slow and offline database failsafe
└── security.py       password hashing, response headers, CSP
assets/               styles.css, logos, qx-react.jsx
supabase/schema.sql   tables, indexes, Row Level Security
tests/                pytest unit tests and Playwright browser tests
scripts/              connect, migrate, load test, security stress test, screenshots
```

Reflex is the only web framework. The browser side uses a few React libraries through Reflex wrappers: Framer Motion (entrance motion), react-virtuoso (long lists), dnd-kit (drag to reorder review photos) and react-medium-image-zoom (photo zoom).

## Tests

```bash
pip install -r requirements-dev.txt && playwright install chromium
QUANTIX_ALLOW_SQLITE=1 pytest tests --ignore=tests/e2e     # unit tests
QUANTIX_ALLOW_SQLITE=1 reflex run --env prod &              # then:
QUANTIX_E2E_URL=http://localhost:3000 pytest tests/e2e      # browser tests
python scripts/stress_security.py                           # 24 security checks
python scripts/screenshots.py                               # app running: refresh docs/screenshots with product photos
```

## Rubric coverage

| Area | Where |
| --- | --- |
| Auth and roles | `services/auth.py`, route guards in `quantix.py` |
| Inventory CRUD and stock tags | `states/inventory.py`, `pages/admin.py` |
| Cart and checkout | `states/cart.py`, `pages/checkout.py`, `services/orders.py` |
| Live admin sync | `states/sync.py`, polling in `components.py` |
| State architecture | layered states: `AuthState` → catalog → cart → shop |
| UI and UX | `assets/styles.css`, `components.py` |
