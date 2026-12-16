"""SQLite storage for accounts, sessions and the audit log. No patient data is ever stored."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id                    INTEGER PRIMARY KEY,
    username              TEXT NOT NULL UNIQUE COLLATE NOCASE,
    full_name             TEXT NOT NULL DEFAULT '',
    role                  TEXT NOT NULL DEFAULT 'doctor' CHECK (role IN ('doctor', 'admin')),
    password_hash         TEXT NOT NULL,
    is_active             INTEGER NOT NULL DEFAULT 1,
    must_change_password  INTEGER NOT NULL DEFAULT 1,
    failed_logins         INTEGER NOT NULL DEFAULT 0,
    locked_until          TEXT,
    created_at            TEXT NOT NULL,
    last_login_at         TEXT,
    password_changed_at   TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash    TEXT PRIMARY KEY,           -- SHA-256 of the cookie value; the raw token is never stored
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    csrf_token    TEXT NOT NULL,
    created_at    TEXT NOT NULL,
    last_seen_at  TEXT NOT NULL,
    expires_at    TEXT NOT NULL,
    ip            TEXT
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE TABLE IF NOT EXISTS audit_log (
    id        INTEGER PRIMARY KEY,
    ts        TEXT NOT NULL,
    event     TEXT NOT NULL,
    user_id   INTEGER,
    username  TEXT,
    ip        TEXT,
    detail    TEXT
);
"""


def now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.isoformat(timespec="seconds")


def parse(ts):
    return datetime.fromisoformat(ts) if ts else None


def connect():
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as db:
        db.execute("PRAGMA journal_mode = WAL")
        db.executescript(SCHEMA)


def audit(event, *, user_id=None, username=None, ip=None, detail=None):
    with get_db() as db:
        db.execute("INSERT INTO audit_log (ts, event, user_id, username, ip, detail) VALUES (?,?,?,?,?,?)",
                   (iso(now()), event, user_id, username, ip, detail))
