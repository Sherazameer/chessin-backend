"""
Django settings for ChessIn backend project.

Environment-based configuration:
  - Development (default): permissive CORS, DEBUG on, console email
  - Production: strict CORS/CSRF, DEBUG off, secure cookies

Set DJANGO_ENV=production in environment for production.
"""

import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

# ═══════════════════════════════════════════════════════════════
# BASE PATHS & ENV
# ═══════════════════════════════════════════════════════════════
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file if present (project root)
load_dotenv(BASE_DIR / '.env')

DJANGO_ENV    = os.getenv('DJANGO_ENV', 'development').lower()
IS_PRODUCTION = DJANGO_ENV == 'production'


# ═══════════════════════════════════════════════════════════════
# CORE SECURITY
# ═══════════════════════════════════════════════════════════════
SECRET_KEY = os.getenv(
    'DJANGO_SECRET_KEY',
    'django-insecure-$!k)1)w!c#a#$wn--el&&$)ml%%#oc)(_=gzi4h)moyz0!$mh+',
)

DEBUG = os.getenv('DJANGO_DEBUG', 'True').lower() == 'true'
if IS_PRODUCTION:
    DEBUG = False  # Force off in production, no matter what .env says


# ═══════════════════════════════════════════════════════════════
# ALLOWED HOSTS
# ═══════════════════════════════════════════════════════════════
def _split_env(name, default=''):
    return [x.strip() for x in os.getenv(name, default).split(',') if x.strip()]


if IS_PRODUCTION:
    ALLOWED_HOSTS = _split_env('DJANGO_ALLOWED_HOSTS', 'yourdomain.com,www.yourdomain.com')
else:
    # Development — Flutter Web / Android Emulator / Local device
    ALLOWED_HOSTS = _split_env(
        'DJANGO_ALLOWED_HOSTS',
        'localhost,127.0.0.1,0.0.0.0,10.0.2.2',
    )


# ═══════════════════════════════════════════════════════════════
# APPLICATIONS
# ═══════════════════════════════════════════════════════════════
INSTALLED_APPS = [
    'daphne',              # WebSocket ke liye runserver replace karega
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'channels',

    # Local
    'chessin.apps.ChessinConfig',
]


# ═══════════════════════════════════════════════════════════════
# MIDDLEWARE
#   NOTE: CorsMiddleware must be as high as possible —
#   before CommonMiddleware (and ideally right after Security).
# ═══════════════════════════════════════════════════════════════
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',          # ← TOP — required
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ═══════════════════════════════════════════════════════════════
# URLS / WSGI
# ═══════════════════════════════════════════════════════════════
ROOT_URLCONF = 'config.urls'          # ✅ project → config
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# ═══════════════════════════════════════════════════════════════
# 🔥 CHANNELS / WEBSOCKET SETTINGS
# ═══════════════════════════════════════════════════════════════
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    },
}

# ═══════════════════════════════════════════════════════════════
# TEMPLATES
#   Only include the directory if it actually exists — avoids
#   the staticfiles/template warnings on fresh clones.
# ═══════════════════════════════════════════════════════════════
_templates_dir = BASE_DIR / 'chessin' / 'templates'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [_templates_dir] if _templates_dir.exists() else [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# ═══════════════════════════════════════════════════════════════
# DATABASE
# ═══════════════════════════════════════════════════════════════
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ═══════════════════════════════════════════════════════════════
# PASSWORD VALIDATION
# ═══════════════════════════════════════════════════════════════
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ═══════════════════════════════════════════════════════════════
# SIMPLE JWT
# ═══════════════════════════════════════════════════════════════
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'SIGNING_KEY': SECRET_KEY,
    'ALGORITHM': 'HS256',
    'AUTH_HEADER_TYPES': ('Bearer',),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': False,
}


# ═══════════════════════════════════════════════════════════════
# I18N / TIMEZONE
# ═══════════════════════════════════════════════════════════════
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ═══════════════════════════════════════════════════════════════
# STATIC & MEDIA
#   Only add STATICFILES_DIRS if the directory actually exists —
#   otherwise Django emits: staticfiles.W004 warning.
# ═══════════════════════════════════════════════════════════════
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

_static_dir = BASE_DIR / 'chessin' / 'static'
STATICFILES_DIRS = [_static_dir] if _static_dir.exists() else []

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ═══════════════════════════════════════════════════════════════
# AUTH REDIRECTS / CSRF
# ═══════════════════════════════════════════════════════════════
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/select-time/'
CSRF_HEADER_NAME = 'HTTP_X_CSRFTOKEN'
CSRF_COOKIE_NAME = 'csrftoken'


# ═══════════════════════════════════════════════════════════════
# COOKIE SECURITY (environment-based)
# ═══════════════════════════════════════════════════════════════
if IS_PRODUCTION:
    SESSION_COOKIE_SECURE   = True
    CSRF_COOKIE_SECURE      = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SAMESITE    = 'Lax'
else:
    # Development over HTTP — cookies must NOT be Secure
    SESSION_COOKIE_SECURE   = False
    CSRF_COOKIE_SECURE      = False
    SESSION_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SAMESITE    = 'Lax'

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY    = False


# ═══════════════════════════════════════════════════════════════
# 🔥 CORS SETTINGS — Flutter (Web + Mobile) friendly
# ═══════════════════════════════════════════════════════════════
CORS_ALLOW_CREDENTIALS = True

# Headers & methods (both environments — always needed)
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# ─── Environment-specific origins ───
if IS_PRODUCTION:
    # ⚠️ PRODUCTION: explicit whitelist only
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = _split_env(
        'CORS_ALLOWED_ORIGINS',
        'https://yourdomain.com,https://www.yourdomain.com',
    )
    # Subdomains (e.g. app.yourdomain.com) — regex
    CORS_ALLOWED_ORIGIN_REGEXES = [
        r'^https://.*\.yourdomain\.com$',
    ]
else:
    # ⚠️ DEVELOPMENT: Flutter Web ka port har run pe badalta hai,
    # isliye sab allow. Production mein ye BLOCKED hai.
    CORS_ALLOW_ALL_ORIGINS = True

    # (These are ignored in dev because ALLOW_ALL=True,
    #  but kept for documentation / quick switch.)
    CORS_ALLOWED_ORIGINS = _split_env(
        'CORS_ALLOWED_ORIGINS',
        ','.join([
            'http://localhost:33393',
            'http://127.0.0.1:33393',
            'http://localhost:8080',
            'http://127.0.0.1:8080',
            'http://localhost:3000',
            'http://127.0.0.1:3000',
        ]),
    )


# ═══════════════════════════════════════════════════════════════
# CSRF TRUSTED ORIGINS (required for Flutter Web POST)
# ═══════════════════════════════════════════════════════════════
if IS_PRODUCTION:
    CSRF_TRUSTED_ORIGINS = _split_env(
        'CSRF_TRUSTED_ORIGINS',
        'https://yourdomain.com,https://www.yourdomain.com',
    )
else:
    CSRF_TRUSTED_ORIGINS = _split_env(
        'CSRF_TRUSTED_ORIGINS',
        ','.join([
            'http://localhost:8000',
            'http://127.0.0.1:8000',
            'http://localhost:8080',
            'http://127.0.0.1:8080',
            'http://localhost:3000',
            'http://127.0.0.1:3000',
            'http://localhost:33393',
            'http://127.0.0.1:33393',
        ]),
    )


# ═══════════════════════════════════════════════════════════════
# DRF DEFAULTS (sensible for JWT + session API)
# ═══════════════════════════════════════════════════════════════
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'chessin.src.authentication.DualAuthentication',
        'chessin.src.authentication.CookieJWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
    'DEFAULT_PARSER_CLASSES': (
        'rest_framework.parsers.JSONParser',
    ),
}


# ═══════════════════════════════════════════════════════════════
# PRODUCTION-ONLY SECURITY HARDENING
# ═══════════════════════════════════════════════════════════════
if IS_PRODUCTION:
    SECURE_SSL_REDIRECT            = True
    SECURE_HSTS_SECONDS            = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD            = True
    SECURE_CONTENT_TYPE_NOSNIFF    = True
    SECURE_REFERRER_POLICY         = 'same-origin'
    X_FRAME_OPTIONS                = 'DENY'
    SECURE_PROXY_SSL_HEADER        = ('HTTP_X_FORWARDED_PROTO', 'https')

    # Trusted proxies (set via env if behind nginx/cloudflare)
    # USE_X_FORWARDED_HOST = True


# ═══════════════════════════════════════════════════════════════
# LOGGING (useful in both dev & prod)
# ═══════════════════════════════════════════════════════════════
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO' if IS_PRODUCTION else 'DEBUG',
    },
    'loggers': {
        'django': {'handlers': ['console'], 'level': 'INFO', 'propagate': False},
        'chessin': {'handlers': ['console'], 'level': 'DEBUG', 'propagate': False},
    },
}