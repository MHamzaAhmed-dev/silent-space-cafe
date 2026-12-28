# 03 — Supabase Setup (PostgreSQL + Storage)

## 1. Create Supabase Project (Free Tier)
1. Sign in to [supabase.com](https://supabase.com) and create a new project (choose a region near Pakistan, e.g., Singapore `ap-southeast-1` or Mumbai `ap-south-1`).
2. Save the generated database password securely (never commit it to Git).

## 2. Database Connection Strings
In **Project Settings → Database → Connection String**:

- **Vercel Runtime (`DATABASE_URL`) — Transaction Pooler (port 6543):**
  ```
  postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
  ```
  `silent_space/settings.py` automatically configures `conn_max_age=0`, `prepare_threshold=None`, `DISABLE_SERVER_SIDE_CURSORS=True`, and `ssl_require=True` for PgBouncer compatibility.

- **Migrations (`MIGRATION_DATABASE_URL`) — Session Pooler / Direct (port 5432):**
  ```
  postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
  ```

## 3. Supabase Data API Security (Important)
Django manages its own tables, sessions, orders, and authentication. Ensure Django tables are **not** exposed publicly via PostgREST:
- In Supabase Dashboard → **Authentication / Data API** or **SQL Editor**, either disable public schema exposure for Django tables or enable Row Level Security (RLS) with no `anon` policies on `auth_user`, `django_session`, `orders_dineinorder`, `orders_orderline`, and `bookings_reservationrequest`.

## 4. Supabase Storage Bucket for Uploaded Media
1. Go to **Storage → New bucket**.
2. Name: `silent-space-media`
3. Enable **Public bucket** (for public menu photos only; never upload private customer documents here).
4. Set environment variables on Vercel (server-side only):
   - `SUPABASE_URL=https://<project-ref>.supabase.co`
   - `SUPABASE_SERVICE_ROLE_KEY=<service-role-secret>` (NEVER expose in browser JS or Git!)
   - `SUPABASE_STORAGE_BUCKET=silent-space-media`

`silent_space/storage.py` activates automatically when these three variables are set.
