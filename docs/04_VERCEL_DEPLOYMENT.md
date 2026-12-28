# 04 — Vercel Deployment Guide

## Prerequisites
- GitHub repository pushed: `https://github.com/MHamzaAhmed-dev/silent-space-cafe.git`
- Branch: `feature/vercel-supabase-migration` (or merged to `main` after review)
- Supabase PostgreSQL + Storage created (see `docs/03_SUPABASE_SETUP.md`)

## Configuration Files Already Added
- `vercel.json` — Routes `/static/*` to collected `staticfiles/` and all dynamic routes to `silent_space/wsgi.py`.
- `build_files.sh` — Installs `requirements.txt` and runs `collectstatic --noinput --clear`. Does **not** run destructive DB operations during build.
- `silent_space/wsgi.py` — Exports both `application` and `app`.
- `silent_space/settings.py` — Uses WhiteNoise, `DATABASE_URL`, `SupabaseStorage`, `SECURE_PROXY_SSL_HEADER`, and fails loudly if `SECRET_KEY` or `DATABASE_URL` is missing when `DJANGO_ENV=production` or `VERCEL=1`.
- `/health/` — Lightweight health check (`{"status": "ok", "database": "ok"}`).

## Required Vercel Environment Variables
Add these in **Vercel Project → Settings → Environment Variables**:

| Variable | Value |
|---|---|
| `DJANGO_ENV` | `production` |
| `SECRET_KEY` | Strong random 50+ char string |
| `ALLOWED_HOSTS` | `.vercel.app` (and your custom domain if added) |
| `CSRF_TRUSTED_ORIGINS` | `https://<your-project>.vercel.app` |
| `SITE_BASE_URL` | `https://<your-project>.vercel.app` |
| `DATABASE_URL` | Supabase **Transaction Pooler** URL (port `6543`) |
| `DB_SSL_REQUIRE` | `True` |
| `SUPABASE_URL` | `https://<project-ref>.supabase.co` |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key (server-side only) |
| `SUPABASE_STORAGE_BUCKET` | `silent-space-media` |
| `DEMO_PAYMENT_ENABLED` | `True` |

> **Important:** Keep preview deployments pointing at an isolated test Supabase project or branch — never let previews write to the live production database.
