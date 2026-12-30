"""Development Django settings.

Uses PostgreSQL automatically if DATABASE_URL or USE_POSTGRES=true is set,
otherwise falls back cleanly to SQLite for local offline development.
"""
import os

import dj_database_url

from .base import *  # noqa: F401, F403

DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() in ("true", "1", "yes")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_POSTGRES = os.getenv("USE_POSTGRES", "False").lower() in ("true", "1", "yes")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(DATABASE_URL, conn_max_age=600),
    }
elif USE_POSTGRES:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("POSTGRES_DB", "portfolio_db"),
            "USER": os.getenv("POSTGRES_USER", "portfolio_user"),
            "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
            "HOST": os.getenv("POSTGRES_HOST", "localhost"),
            "PORT": os.getenv("POSTGRES_PORT", "5432"),
        }
    }

# Disable manifest strictness in development for fast iteration
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
