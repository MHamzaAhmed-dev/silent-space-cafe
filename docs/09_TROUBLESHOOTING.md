# 09 — Troubleshooting & 10 — Backup / Rollback

## Common Issues
- **`ImproperlyConfigured: Production requires DATABASE_URL...`**: Set `DATABASE_URL` in Vercel Environment Variables. Production intentionally refuses to fall back to SQLite.
- **`SupabaseStorage` upload errors**: Verify `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and that the `silent-space-media` bucket exists and is public.
- **CSRF 403 on login/checkout**: Ensure `CSRF_TRUSTED_ORIGINS` includes the exact `https://<your-domain>.vercel.app` origin (with `https://` and no trailing slash).
- **Supabase project paused**: Free-tier Supabase projects pause after 7 days of inactivity. Restore in the Supabase dashboard before your FYP presentation.

## Backup & Rollback
- Pre-migration local backup: `d:\Silent Space Backups\backup-20261228-pre-migration\`
- Original Git branch `main` at commit `857c05e` is completely untouched.
- Existing PythonAnywhere deployment (`deploy/PYTHONANYWHERE.txt`, `deploy/pythonanywhere_wsgi.py`, `silent_space/settings_staging.py`) is completely untouched.
- To roll back locally: `git checkout main`.
