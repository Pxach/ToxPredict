"""Passwords, sessions, CSRF protection and rate limiting."""
import hashlib
import hmac
import secrets
import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, HTTPException, Request

from . import db
from .config import settings

# ---------------------------------------------------------------- passwords
_hasher = PasswordHasher()  # Argon2id with the library's recommended parameters
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe(16))  # verified against when the user does not exist

MIN_PASSWORD_LENGTH = 12


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(stored_hash: str | None, password: str) -> bool:
    """Constant work whether or not the account exists, so response time does not reveal valid usernames."""
    try:
        return _hasher.verify(stored_hash or _DUMMY_HASH, password) and stored_hash is not None
    except (VerificationError, InvalidHashError):
        return False


def password_problems(password: str, username: str = "") -> list[str]:
    problems = []
    if len(password) < MIN_PASSWORD_LENGTH:
        problems.append(f"at least {MIN_PASSWORD_LENGTH} characters")
    if len(password) > 128:
        problems.append("at most 128 characters")
    if username and username.lower() in password.lower():
        problems.append("must not contain the username")
    if len(set(password)) < 5:
        problems.append("too repetitive")
    return problems


def generate_temporary_password() -> str:
    return secrets.token_urlsafe(12)  # 16 characters


# ---------------------------------------------------------------- rate limiting
class SlidingWindowLimiter:
    """In-memory limiter: at most `limit` events per `window` seconds per key (one server process)."""

    def __init__(self):
        self._events = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, key: str, limit: int, window: int) -> bool:
        """Record an event; return False if the key is over its limit."""
        t = time.monotonic()
        with self._lock:
            q = self._events[key]
            while q and q[0] <= t - window:
                q.popleft()
            if len(q) >= limit:
                return False
            q.append(t)
            return True


limiter = SlidingWindowLimiter()


# ---------------------------------------------------------------- sessions
def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id: int, ip: str | None) -> tuple[str, str]:
    token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    now = db.now()
    with db.get_db() as conn:
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, csrf_token, created_at, last_seen_at, expires_at, ip) "
            "VALUES (?,?,?,?,?,?,?)",
            (_hash_token(token), user_id, csrf, db.iso(now), db.iso(now),
             db.iso(now + timedelta(hours=settings.session_max_hours)), ip))
        # housekeeping: drop expired sessions
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (db.iso(now),))
    return token, csrf


def delete_session(token: str):
    with db.get_db() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))


def delete_user_sessions(user_id: int, except_token: str | None = None):
    with db.get_db() as conn:
        if except_token:
            conn.execute("DELETE FROM sessions WHERE user_id = ? AND token_hash != ?",
                         (user_id, _hash_token(except_token)))
        else:
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))


def set_session_cookie(response, token: str):
    response.set_cookie(settings.cookie_name, token, httponly=True, secure=settings.cookie_secure,
                        samesite="strict", path="/", max_age=settings.session_max_hours * 3600)


def clear_session_cookie(response):
    response.delete_cookie(settings.cookie_name, path="/", secure=settings.cookie_secure,
                           httponly=True, samesite="strict")


@dataclass
class CurrentUser:
    id: int
    username: str
    full_name: str
    role: str
    must_change_password: bool
    csrf_token: str
    token: str


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def get_current_user(request: Request) -> CurrentUser:
    token = request.cookies.get(settings.cookie_name)
    if not token or len(token) > 128:
        raise HTTPException(401, "not_authenticated")
    now = db.now()
    with db.get_db() as conn:
        row = conn.execute(
            "SELECT s.csrf_token, s.last_seen_at, s.expires_at, u.id, u.username, u.full_name, u.role, "
            "u.is_active, u.must_change_password FROM sessions s JOIN users u ON u.id = s.user_id "
            "WHERE s.token_hash = ?", (_hash_token(token),)).fetchone()
        if row is None:
            raise HTTPException(401, "not_authenticated")
        idle_limit = db.parse(row["last_seen_at"]) + timedelta(minutes=settings.session_idle_minutes)
        if not row["is_active"] or now > db.parse(row["expires_at"]) or now > idle_limit:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))
            raise HTTPException(401, "session_expired")
        conn.execute("UPDATE sessions SET last_seen_at = ? WHERE token_hash = ?",
                     (db.iso(now), _hash_token(token)))
    return CurrentUser(row["id"], row["username"], row["full_name"], row["role"],
                       bool(row["must_change_password"]), row["csrf_token"], token)


def require_csrf(request: Request, user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """State-changing requests must echo the per-session CSRF token in a header."""
    sent = request.headers.get("x-csrf-token", "")
    if not hmac.compare_digest(sent.encode(), user.csrf_token.encode()):
        raise HTTPException(403, "csrf_failed")
    return user


def require_ready_user(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """Signed in and has replaced the temporary password."""
    if user.must_change_password:
        raise HTTPException(403, "password_change_required")
    return user


def require_ready_user_csrf(request: Request, user: CurrentUser = Depends(require_csrf)) -> CurrentUser:
    if user.must_change_password:
        raise HTTPException(403, "password_change_required")
    return user
