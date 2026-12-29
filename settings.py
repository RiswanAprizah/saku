import json
import os
import secrets
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = Path(os.getenv("SAKU_DATA", BASE / "data"))
DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
key = DATA / "secret"
if not key.exists():
    try:
        with key.open("x") as f:
            f.write(secrets.token_urlsafe(64))
    except FileExistsError:
        pass
SECRET_KEY = key.read_text().strip()
ALLOWED_HOSTS = [os.getenv("SAKU_HOST", "127.0.0.1"), "localhost"]
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = bool(os.getenv("SAKU_HOST"))
SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE
ROOT_URLCONF = "ledger.views"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA / "saku.sqlite3"}}
INSTALLED_APPS = ["django.contrib.contenttypes", "django.contrib.auth", "django.contrib.sessions",
                  "django.contrib.staticfiles", "ledger"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}]
LANGUAGE_CODE = "id"
TIME_ZONE = "Asia/Jakarta"
STATIC_URL = "/static/"
STATIC_ROOT = BASE / "staticfiles"
LOGIN_URL = "/masuk/"
PASSWORD_RESET_TIMEOUT = 900
mail_file = Path.home() / ".saku-brevo.json"
mail_config = json.loads(mail_file.read_text()) if mail_file.is_file() else {}
BREVO_API_KEY = os.getenv("BREVO_API_KEY", mail_config.get("key", ""))
BREVO_SENDER = os.getenv("BREVO_SENDER", mail_config.get("sender", ""))
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = LOGIN_URL
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name}
    for name in ("MinimumLengthValidator", "CommonPasswordValidator", "NumericPasswordValidator")
]
