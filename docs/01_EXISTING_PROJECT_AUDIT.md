# 01 — Existing Project Audit (Silent Space Café)

**Audit date:** 2026-12-28  
**Repository branch:** `feature/vercel-supabase-migration` (branched from `main` @ `857c05e`)  
**Remote:** `https://github.com/MHamzaAhmed-dev/silent-space-cafe.git`  
**Backup created:** `d:\Silent Space Backups\backup-20261228-pre-migration` (outside Git repository)

## Architecture Snapshot

- **Python:** 3.14.7 locally (`.python-version` specifies `3.13`)
- **Django:** 5.2.19
- **Installed apps:** `core`, `menu`, `bookings`, `orders`, `notifications`, `staff_portal`
- **Database (existing):** SQLite (`db.sqlite3`, 282,624 bytes)
- **Existing tests:** 85 tests via `python manage.py test --settings=silent_space.settings_ci` — **85/85 passing**
- **System check:** `python manage.py check` — **0 issues**
- **Current hosting config:** PythonAnywhere (`deploy/PYTHONANYWHERE.txt`, `deploy/pythonanywhere_wsgi.py`, `silent_space/settings_staging.py`). Kept untouched as required.
- **Timezone & Currency:** `Asia/Karachi` (PKT), `PKR`

## Existing Database Record Counts (Local SQLite)

| Model | Count | Notes |
|---|---:|---|
| `auth.User` | 1 | `admin` (staff=True, superuser=True) |
| `auth.Group` | 0 | — |
| `auth.Permission` | 69 | Django-managed |
| `contenttypes.ContentType` | 17 | Django-managed |
| `sessions.Session` | 32 | — |
| `menu.MenuItem` | 6 | Classic Cappuccino, Bubble Shot, Waffle Sandwich, Orange Malt, Rose Latte, Hot Double Chocolate |
| `bookings.ReservationRequest` | 1 | — |
| `bookings.ZoneCapacity` | 3 | Quiet Corner, Reading Zone, Solo Space |
| `bookings.BookingHours` | 7 | Mon–Sun |
| `orders.DeliveryArea` | 1 | — |
| `orders.PaymentMethod` | 5 | jazzcash, easypaisa, card, cod, cash |
| `orders.ServiceLocation` | 3 | QR locations |
| `orders.DineInOrder` | 2 | 1 delivery (received/cod/unpaid, PKR 2100), 1 pickup (completed/jazzcash/paid, PKR 1100) |
| `orders.OrderLine` | 3 | — |
| `orders.PaymentEvent` | 0 | — |
| `notifications.Notification` | 3 | — |

## Feature Audit Matrix

| Feature | Current implementation | Current status | Identified issue | Severity | Required action |
|---|---|---|---|---|---|
| Homepage & brand identity | `core/views.py`, `templates/core/home.html`, `templates/base.html` | WORKING | None — warm ivory/espresso/olive editorial design preserved | Low | Preserve strictly (see `AGENTS.md`) |
| Shared header & footer | `templates/base.html` | WORKING | Standing rule requires identical header/footer across all customer pages | Low | Preserve strictly |
| Menu & product catalogue | `menu.MenuItem`, `core/views.py`, `templates/core/partials/menu.html` | WORKING | No direct "Buy Now" shortcut on cards; local SQLite only | Medium | Add non-destructive "Buy Now" action |
| Shopping bag (session) | `orders/bag.py`, `orders/views.py`, `templates/orders/bag.html` | WORKING | Uses DB-backed Django sessions; server-side repricing works | Low | Preserve; ensure PostgreSQL session persistence |
| Dine-in QR checkout | `orders/checkout.py`, `templates/orders/checkout.html` | WORKING | Idempotency via `submission_key` + signed quote works | Low | Preserve |
| Delivery / Pickup checkout | `orders/customer_checkout.py`, `templates/orders/bag.html` | WORKING | No clearly marked academic simulated payment option (`demo`) | High | Add simulated demo payment flow (success/fail/retry) without real card data |
| Payment verification | `orders/payments.py`, `orders/services.py` | WORKING | Stripe webhook disabled by default; manual transfers need review | Medium | Keep Stripe unused; add simulated demo payment recording |
| Order confirmation / tracking | `orders/checkout.py:receipt`, `templates/orders/receipt.html` | PARTIALLY WORKING | No automatic status polling or visual progress bar | High | Add lightweight polling + status JSON endpoint + visual stepper |
| Staff login & RBAC | `staff_portal/access.py`, `staff_portal/views.py` | WORKING | Properly enforces `is_staff`, permissions, `never_cache` | Low | Preserve |
| Staff overview metrics | `staff_portal/views.py:overview`, `templates/staff/overview.html` | PARTIALLY WORKING | Shows received/preparing/reservations/emails, missing total orders, today's sales, total sales, menu counts | Medium | Add live DB-calculated sales & order/menu KPIs |
| Staff live order queue | `static/js/staff.js`, `staff_portal/views.py:orders` | PARTIALLY WORKING | Polls every 20s; prompt requires 5–10s polling with retry/backoff & timestamp | Medium | Upgrade to 8s polling with pause-when-hidden & backoff |
| Order status lifecycle | `orders/services.py:TRANSITIONS` | WORKING | Validated backend transitions; no `cancelled` state | Low | Preserve existing transitions; keep all 85 tests green |
| Menu management | Django Admin + `staff_portal/views.py:catalogue` | WORKING | Uploaded images saved to local filesystem `MEDIA_ROOT` | High | Add Supabase Storage backend for persistent uploads on Vercel |
| Table reservations | `bookings/` app | WORKING | Stored in SQLite currently; migrates cleanly to PostgreSQL | Low | Verify via PostgreSQL-compatible config |
| Static assets delivery | `STATIC_ROOT = BASE_DIR / 'staticfiles'` | BROKEN (for Vercel) | No WhiteNoise / Vercel static serving configured | High | Configure WhiteNoise + `collectstatic` + `vercel.json` |
| Vercel deployment | None (only PythonAnywhere) | MISSING | No `vercel.json`, `api/` entry point, or `DATABASE_URL` support | High | Add `vercel.json`, production settings, health check endpoint |
| Supabase PostgreSQL | Commented out in `silent_space/settings.py` | MISSING | No `psycopg`, no `dj-database-url`, no pooler settings | High | Wire `DATABASE_URL` + `MIGRATION_DATABASE_URL` with PgBouncer compatibility |
| Supabase Storage | None | MISSING | Local `FileSystemStorage` is ephemeral on Vercel | High | Add REST-based `SupabaseStorage` backend in `silent_space/storage.py` |
| Production env safety | `settings.py` falls back to insecure key & SQLite | PARTIALLY WORKING | Vercel production must fail clearly if `SECRET_KEY` / `DATABASE_URL` missing | High | Enforce strict env checks when `VERCEL=1` or `DJANGO_ENV=production` |
| Live Supabase/Vercel deploy | Not authenticated in this environment | UNVERIFIED | MCP Supabase returned `Unauthorized`; no `vercel`/`supabase` CLI installed | High | Complete all code/config/tests; document exact manual connection steps |

## PythonAnywhere Synchronization Note

Local `db.sqlite3` may not reflect the latest live data on PythonAnywhere if orders were placed after the last local pull. Do **not** overwrite production until a fresh export from PythonAnywhere is taken and compared using `docs/02_DATABASE_MIGRATION.md`.
