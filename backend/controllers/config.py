# Application configuration.
# Every value can be overridden with an environment variable (or a backend/.env file),
# the defaults below are the local development settings.

import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))


def _bool(name, default):
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY", "ppa_v2_2026_super_secure_secret_key")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///placement_portal.sqlite3")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECURITY_PASSWORD_HASH = "bcrypt"
    SECURITY_PASSWORD_SALT = os.getenv("SECURITY_PASSWORD_SALT", "placement_portal_v2_salt_key")

    WTF_CSRF_ENABLED = False

    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)  # True only when served over https
    SESSION_COOKIE_HTTPONLY = True                                 # JavaScript can not read the session cookie
    SESSION_PERMANENT = True

    # Disable flask Security's redirect on unauth behavior for API routes
    SECURITY_UNAUTHORIZED_VIEW = None        # returns 401 instead of redirect
    SECURITY_REDIRECT_BEHAVIOR = "spa"      # SPA mode, no HTML redirects

    # Max upload size (resume PDFs) = 5 MB
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # Default admin account created on first start
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@gmail.com")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin@123")

    # Vue dev server origin(s) allowed by CORS (comma separated)
    FRONTEND_ORIGINS = [o.strip() for o in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

    # flask Mail Setting for Mailhog
    MAIL_SERVER = os.getenv("MAIL_SERVER", "localhost")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "1025"))
    MAIL_USE_TLS = _bool("MAIL_USE_TLS", False)
    MAIL_USE_SSL = _bool("MAIL_USE_SSL", False)
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "admin@gmail.com")

    # REDIS CACHE (falls back to an in-memory cache when Redis is not reachable, see app.py)
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = os.getenv("CACHE_REDIS_URL", "redis://localhost:6380/1")
    CACHE_DEFAULT_TIMEOUT = 300

    # CELERY (broker + result backend)
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6380/0")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6380/0")
