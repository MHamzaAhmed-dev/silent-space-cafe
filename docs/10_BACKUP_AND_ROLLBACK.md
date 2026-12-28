# 10 — Backup and Rollback

- **Pre-migration backup (outside Git):** `d:\Silent Space Backups\backup-20261228-pre-migration\`
  - `db.sqlite3`
  - `.env.backup`
  - `requirements.txt`
  - `settings.py.backup`
- **Original branch untouched:** `main` @ `857c05e`
- **Migration branch:** `feature/vercel-supabase-migration`
- **PythonAnywhere staging untouched:** `deploy/PYTHONANYWHERE.txt`, `deploy/pythonanywhere_wsgi.py`, `silent_space/settings_staging.py`

## Rollback Steps
1. Local code rollback: `git checkout main`
2. Local DB rollback: copy `d:\Silent Space Backups\backup-20261228-pre-migration\db.sqlite3` back to `d:\Silent Space\db.sqlite3`.
3. Hosting rollback: keep PythonAnywhere live until Vercel + Supabase cutover is fully verified with live orders.
