"""
Silent Space Café — Django Settings

Supports:
- Local development (SQLite by default, or PostgreSQL when DATABASE_URL is set)
- CI isolated testing (silent_space.settings_ci)
- PythonAnywhere staging (silent_space.settings_staging)
- Vercel + Supabase production (DJANGO_ENV=production or VERCEL=1)
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

# Load environment variables from .env (skipped by CI/staging settings)
if os.getenv('SILENT_SPACE_SKIP_DOTENV') != '1':
    load_dotenv()

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment mode
DJANGO_ENV = os.getenv('APP_ENV', os.getenv('DJANGO_ENV', 'development')).strip().lower()
IS_VERCEL = os.getenv('VERCEL', '').strip() == '1'
IS_PRODUCTION = DJANGO_ENV == 'production' or IS_VERCEL

# Security
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY') or os.getenv('SECRET_KEY', 'django-insecure-fallback-key-do-not-use-in-production')
# Prefer a Django-specific variable: some shells already define DEBUG=release.
# Keep the legacy DEBUG setting for existing deployments.
DEBUG = False if IS_PRODUCTION else os.getenv('DJANGO_DEBUG', os.getenv('DEBUG', 'True')).strip().lower() in ('true', '1', 'yes', 'on')
ALLOWED_HOSTS = [host.strip() for host in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if host.strip()]

if IS_PRODUCTION:
    if not SECRET_KEY or SECRET_KEY.startswith('django-insecure-') or len(SECRET_KEY) < 32:
        raise ImproperlyConfigured('Production requires a strong SECRET_KEY environment variable (at least 32 characters).')

# Host-configurable HTTPS protections; local HTTP development stays unchanged.
USE_PROXY_SSL_HEADER = IS_PRODUCTION or os.getenv('USE_PROXY_SSL_HEADER', 'False').lower() == 'true'
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https') if USE_PROXY_SSL_HEADER else None
SECURE_SSL_REDIRECT = os.getenv('SECURE_SSL_REDIRECT', 'True' if IS_PRODUCTION else 'False').lower() == 'true'
SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'True' if IS_PRODUCTION else 'False').lower() == 'true'
CSRF_COOKIE_SECURE = os.getenv('CSRF_COOKIE_SECURE', 'True' if IS_PRODUCTION else 'False').lower() == 'true'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_HSTS_SECONDS = int(os.getenv('SECURE_HSTS_SECONDS', '0'))
CSRF_TRUSTED_ORIGINS = [value.strip() for value in os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',') if value.strip()]

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    # Silent Space Café apps
    'core',
    'menu',
    'bookings',
    'orders',
    'notifications',
    'staff_portal',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'silent_space.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'orders.bag.bag_context',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
            ],
        },
    },
]

WSGI_APPLICATION = 'silent_space.wsgi.application'

# Database — Supabase PostgreSQL when DATABASE_URL is configured; SQLite only for local dev.
_use_migration_db = os.getenv('USE_MIGRATION_DB', '0').strip() == '1'
_database_url = (os.getenv('MIGRATION_DATABASE_URL', '') if _use_migration_db else '') or os.getenv('DATABASE_URL', '').strip()

if _database_url:
    import dj_database_url
    _ssl_require = os.getenv('DB_SSL_REQUIRE', 'True').strip().lower() in ('true', '1', 'yes', 'on')
    _connect_timeout = int(os.getenv('DB_CONNECT_TIMEOUT', '10'))
    _is_postgres = _database_url.startswith(('postgres://', 'postgresql://', 'postgis://'))
    _db_config = dj_database_url.parse(
        _database_url,
        conn_max_age=0,  # Serverless-safe: avoid exhausting pooler connections
        ssl_require=_ssl_require and _is_postgres,
    )
    if _db_config.get('ENGINE') == 'django.db.backends.postgresql':
        _options = _db_config.setdefault('OPTIONS', {})
        _options.setdefault('connect_timeout', _connect_timeout)
        # Supabase transaction pooler (PgBouncer) does not support prepared statements
        # or server-side cursors across transactions.
        if not _use_migration_db:
            _options['prepare_threshold'] = None
            _db_config['DISABLE_SERVER_SIDE_CURSORS'] = True
    DATABASES = {'default': _db_config}
elif IS_PRODUCTION:
    raise ImproperlyConfigured(
        'Production requires DATABASE_URL pointing to Supabase PostgreSQL. '
        'Refusing to fall back to SQLite.'
    )
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalisation
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Karachi'
CURRENCY = 'PKR'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
WHITENOISE_USE_FINDERS = DEBUG

# Media files (uploaded images — Supabase Storage when configured)
MEDIA_URL = os.getenv('MEDIA_URL', '/media/')
MEDIA_ROOT = Path(os.getenv('MEDIA_ROOT', str(BASE_DIR / 'media')))

SUPABASE_URL = os.getenv('SUPABASE_URL', '').strip()
SUPABASE_SERVICE_ROLE_KEY = (os.getenv('SUPABASE_SECRET_KEY') or os.getenv('SUPABASE_SERVICE_ROLE_KEY', '')).strip()
SUPABASE_STORAGE_BUCKET = os.getenv('SUPABASE_STORAGE_BUCKET', 'cafe-media').strip()
SUPABASE_STORAGE_PUBLIC_URL = os.getenv('SUPABASE_STORAGE_PUBLIC_URL', '').strip()

_default_storage = (
    {'BACKEND': 'silent_space.storage.SupabaseStorage'}
    if (SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY and SUPABASE_STORAGE_BUCKET)
    else {'BACKEND': 'django.core.files.storage.FileSystemStorage'}
)

STORAGES = {
    'default': _default_storage,
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}

# Default primary key
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Session engine (database-backed sessions for cart persistence across requests/restarts)
SESSION_ENGINE = 'django.contrib.sessions.backends.db'

# Messages framework
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG: 'debug',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'error',
}

# Academic demo payment toggle (simulated only — never collects real card numbers/CVV)
DEMO_PAYMENT_ENABLED = os.getenv('DEMO_PAYMENT_ENABLED', 'True').strip().lower() in ('true', '1', 'yes', 'on')

# Staff email delivery. SMTP is only used by process_notifications.
STAFF_NOTIFICATION_RECIPIENTS = [v.strip() for v in os.getenv('STAFF_NOTIFICATION_RECIPIENTS', '').split(',') if v.strip()]
SITE_BASE_URL = os.getenv('SITE_BASE_URL', 'http://127.0.0.1:8000').rstrip('/')
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', '')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True') == 'True'
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'False') == 'True'
EMAIL_TIMEOUT = int(os.getenv('EMAIL_TIMEOUT', '30'))
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'cafe@example.test')
ORDER_REMINDER_MINUTES = int(os.getenv('ORDER_REMINDER_MINUTES', '10'))
RESERVATION_REMINDER_MINUTES = int(os.getenv('RESERVATION_REMINDER_MINUTES', '60'))
NOTIFICATION_MAX_ATTEMPTS = int(os.getenv('NOTIFICATION_MAX_ATTEMPTS', '3'))
NOTIFICATION_RETRY_SECONDS = int(os.getenv('NOTIFICATION_RETRY_SECONDS', '60'))

# Card checkout is hidden until both gateway credentials are configured.
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# Structured console logging safe for serverless environments (no secrets logged).
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {
            'format': '[{levelname}] {asctime} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING' if IS_PRODUCTION else 'INFO',
    },
    'loggers': {
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
    },
}
