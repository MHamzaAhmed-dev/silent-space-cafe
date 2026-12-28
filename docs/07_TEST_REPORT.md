# 07 — Automated Test Report

**Date:** 2026-12-28  
**Branch:** `feature/vercel-supabase-migration`  
**Database (automated tests):** Isolated in-memory SQLite (`silent_space.settings_ci`)

## Summary

| Check | Command | Result |
|---|---|---|
| System check | `python manage.py check` | **PASS** — 0 issues (0 silenced) |
| Migration drift | `python manage.py makemigrations --check --dry-run` | **PASS** — No changes detected |
| Static collection | `python manage.py collectstatic --noinput --dry-run` | **PASS** — 151 static files |
| Production guardrail | `DJANGO_ENV=production` without `DATABASE_URL` | **PASS** — Raised `ImproperlyConfigured` |
| Full Django test suite | `python manage.py test --settings=silent_space.settings_ci` | **PASS** — **91 / 91 tests OK** (36.351s) |

## New Tests Added (`orders/test_migration_readiness.py`)
1. `test_health_endpoint_ok` — verifies `/health/` returns `{"status": "ok", "database": "ok"}` with no leaked secrets.
2. `test_buy_now_preserves_existing_bag_items` — verifies Buy Now does not drop unrelated bag items.
3. `test_buy_now_rejects_unavailable_item` — verifies inactive items cannot be bought via direct POST.
4. `test_receipt_status_endpoint_is_non_sensitive` — verifies `/orders/receipt/<ref>/status/` omits customer phone, address, and name.
5. `test_staff_overview_displays_live_database_kpis` — verifies live DB counts and that **only paid orders** count as collected sales.
6. `test_supabase_storage_public_url_never_leaks_key` — verifies public URL format excludes the service role key.

## Blocked / Pending External Verification
- **Live Supabase PostgreSQL connection & migration:** `BLOCKED` (Supabase MCP returned `Unauthorized`; no `DATABASE_URL` configured in this environment).
- **Live Supabase Storage upload persistence:** `BLOCKED` (requires `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and bucket creation).
- **Live Vercel deployment & 2-browser deployed FYP demo:** `BLOCKED` (`vercel` CLI not installed / not authenticated).
