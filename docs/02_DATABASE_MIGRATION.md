# 02 — Database Migration Guide (SQLite → Supabase PostgreSQL)

## Pre-Migration Record Counts (Local SQLite Backup)

Backup path (outside Git): `d:\Silent Space Backups\backup-20261228-pre-migration\db.sqlite3`

| Model | Local Count |
|---|---:|
| `auth.User` | 1 (`admin`, superuser) |
| `auth.Group` | 0 |
| `menu.MenuItem` | 6 |
| `bookings.ReservationRequest` | 1 |
| `bookings.ZoneCapacity` | 3 |
| `bookings.BookingHours` | 7 |
| `orders.DeliveryArea` | 1 |
| `orders.PaymentMethod` | 5 |
| `orders.ServiceLocation` | 3 |
| `orders.DineInOrder` | 2 |
| `orders.OrderLine` | 3 |
| `orders.PaymentEvent` | 0 |
| `notifications.Notification` | 3 |

> **Important:** Verify whether PythonAnywhere has newer orders/reservations before final cutover. Export from PythonAnywhere first if applicable.

## Safe Repeatable Migration Procedure

### 1. Export data from source SQLite (excluding auto-generated Django tables)
```bash
python manage.py dumpdata \
  --natural-foreign --natural-primary \
  --exclude contenttypes --exclude auth.Permission --exclude sessions.Session \
  --indent 2 > "../silent-space-backup.json"
```
Keep `silent-space-backup.json` **outside** the Git repository.

### 2. Run schema migrations against Supabase PostgreSQL (Direct / Session Pooler)
```bash
set USE_MIGRATION_DB=1
set MIGRATION_DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
python manage.py migrate
```

### 3. Load exported data into Supabase PostgreSQL
```bash
set USE_MIGRATION_DB=1
set MIGRATION_DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
python manage.py loaddata "../silent-space-backup.json"
```

### 4. Reset PostgreSQL sequences & verify record counts
```bash
python manage.py sqlsequencereset auth menu bookings orders notifications | python manage.py dbshell
```
Compare counts across `auth.User`, `menu.MenuItem`, `bookings.ReservationRequest`, `orders.DineInOrder`, `orders.OrderLine`, `orders.PaymentMethod`, and `orders.ServiceLocation`.
Verify `admin` login, prices (PKR decimals), timezone-aware `created_at` timestamps, and order receipts.

## Rollback
If anything fails during migration rehearsal, the original PythonAnywhere site and `d:\Silent Space Backups\backup-20261228-pre-migration\db.sqlite3` remain completely untouched.
