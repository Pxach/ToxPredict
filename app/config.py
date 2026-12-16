"""Settings, read from environment variables (or webapp/.env). Environment variables win over the file."""
import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path: Path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(BASE_DIR / ".env")


def _bool(name, default):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def _int(name, default):
    return int(os.environ.get(name, default))


def _list(name, default):
    return [x.strip() for x in os.environ.get(name, default).split(",") if x.strip()]


@dataclass(frozen=True)
class Settings:
    env: str = os.environ.get("TOX_ENV", "production").lower()
    db_path: Path = Path(os.environ.get("TOX_DB_PATH", BASE_DIR / "instance" / "app.db"))
    model_dir: Path = Path(os.environ.get("TOX_MODEL_DIR", BASE_DIR / "model"))
    static_dir: Path = BASE_DIR / "static"

    # Cookies are only sent over HTTPS unless this is turned off (local development over http only).
    cookie_secure: bool = _bool("TOX_COOKIE_SECURE", True)
    allowed_hosts: list = field(default_factory=lambda: _list("TOX_ALLOWED_HOSTS", "localhost,127.0.0.1"))

    session_idle_minutes: int = _int("TOX_SESSION_IDLE_MINUTES", 30)
    session_max_hours: int = _int("TOX_SESSION_MAX_HOURS", 12)

    login_max_failures: int = _int("TOX_LOGIN_MAX_FAILURES", 5)        # per account, then locked
    lockout_minutes: int = _int("TOX_LOCKOUT_MINUTES", 15)
    login_ip_limit: int = _int("TOX_LOGIN_IP_LIMIT", 20)               # attempts per IP per window
    login_ip_window_seconds: int = _int("TOX_LOGIN_IP_WINDOW_SECONDS", 600)
    predict_per_minute: int = _int("TOX_PREDICT_PER_MINUTE", 60)       # per user

    max_symptoms: int = _int("TOX_MAX_SYMPTOMS", 3)
    max_body_bytes: int = _int("TOX_MAX_BODY_BYTES", 16_384)
    timezone: str = os.environ.get("TOX_TIMEZONE", "Africa/Casablanca")

    @property
    def dev(self) -> bool:
        return self.env == "development"

    @property
    def cookie_name(self) -> str:
        # the __Host- prefix makes browsers refuse the cookie unless it is Secure, host-only and path=/
        return "__Host-tox_session" if self.cookie_secure else "tox_session"


settings = Settings()
