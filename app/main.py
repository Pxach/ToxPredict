"""FastAPI application: authentication, prediction and explanation endpoints, and the web front end."""
from .predictor import predictor, today_in, ModelUnavailable, UnknownClass  # loads lightgbm first

import logging
import secrets
from contextlib import asynccontextmanager
from datetime import timedelta

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import db, security
from .config import settings
from .schemas import ChangePasswordIn, ExplainIn, LoginIn, PatientIn
from .security import CurrentUser, client_ip

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("toxapp")


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    predictor.load(settings.model_dir)
    yield


app = FastAPI(
    title="ToxPredict",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.dev else None,
    redoc_url=None,
    openapi_url="/api/openapi.json" if settings.dev else None,
)

# ---------------------------------------------------------------- middleware
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; manifest-src 'self'; object-src 'none'; "
       "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


class BodySizeLimit:
    """Rejects request bodies larger than the configured limit, even without a Content-Length header."""

    def __init__(self, app, max_bytes):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        for k, v in scope.get("headers", []):
            if k == b"content-length" and v.isdigit() and int(v) > self.max_bytes:
                return await _send_json(send, 413, "payload_too_large")
        seen = 0

        async def limited():
            nonlocal seen
            msg = await receive()
            if msg["type"] == "http.request":
                seen += len(msg.get("body", b""))
                if seen > self.max_bytes:
                    raise HTTPException(413, "payload_too_large")
            return msg

        return await self.app(scope, limited, send)


async def _send_json(send, status, code):
    body = ('{"error":{"code":"%s"}}' % code).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


@app.middleware("http")
async def security_headers(request: Request, call_next):
    request_id = secrets.token_hex(8)
    request.state.request_id = request_id
    response = await call_next(request)
    h = response.headers
    h["Content-Security-Policy"] = CSP
    h["X-Content-Type-Options"] = "nosniff"
    h["X-Frame-Options"] = "DENY"
    h["Referrer-Policy"] = "no-referrer"
    h["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
    h["Cross-Origin-Opener-Policy"] = "same-origin"
    h["Cross-Origin-Resource-Policy"] = "same-origin"
    h["X-Request-ID"] = request_id
    if settings.cookie_secure:
        h["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if request.url.path.startswith("/api/") or request.url.path == "/":
        h["Cache-Control"] = "no-store"
    return response


app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)
app.add_middleware(BodySizeLimit, max_bytes=settings.max_body_bytes)


# ---------------------------------------------------------------- error handling
MESSAGES = {
    400: "bad_request", 401: "not_authenticated", 403: "forbidden", 404: "not_found",
    405: "method_not_allowed", 413: "payload_too_large", 422: "invalid_input", 429: "too_many_requests",
    503: "model_unavailable",
}


def error(status, code, **extra):
    return JSONResponse({"error": {"code": code, **extra}}, status_code=status)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else ""
    # our own codes are snake_case words; framework messages ("Not Found") are replaced by a code
    code = detail if detail and detail.replace("_", "").isalpha() and detail.islower() \
        else MESSAGES.get(exc.status_code, "error")
    resp = error(exc.status_code, code)
    if exc.status_code == 401:
        security.clear_session_cookie(resp)
    return resp


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # report which field is wrong and why, without echoing what was sent
    fields = [{"field": ".".join(str(p) for p in e["loc"][1:]) or "body", "message": e["msg"]}
              for e in exc.errors()]
    return error(422, "invalid_input", fields=fields)


@app.exception_handler(ModelUnavailable)
async def model_unavailable(request: Request, exc):
    return error(503, "model_unavailable")


@app.exception_handler(UnknownClass)
async def unknown_class(request: Request, exc):
    return error(422, "invalid_input", fields=[{"field": "class_code", "message": "unknown class"}])


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    rid = getattr(request.state, "request_id", "-")
    log.exception("unhandled error (request %s)", rid)
    return error(500, "internal_error", request_id=rid)


# ---------------------------------------------------------------- health
@app.get("/api/health")
def health():
    return {"status": "ok", "model_loaded": predictor.ready, "model_version": predictor.version}


# ---------------------------------------------------------------- authentication
def _user_payload(username, full_name, role, must_change_password, csrf):
    return {"user": {"username": username, "full_name": full_name, "role": role},
            "must_change_password": bool(must_change_password), "csrf_token": csrf}


@app.post("/api/auth/login")
def login(body: LoginIn, request: Request, response: Response):
    ip = client_ip(request)
    if not security.limiter.hit(f"login-ip:{ip}", settings.login_ip_limit, settings.login_ip_window_seconds):
        db.audit("login_rate_limited", username=body.username, ip=ip)
        raise HTTPException(429, "too_many_requests")

    now = db.now()
    with db.get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (body.username,)).fetchone()

    ok = security.verify_password(user["password_hash"] if user else None, body.password)

    if user and user["locked_until"] and db.parse(user["locked_until"]) > now:
        db.audit("login_locked", user_id=user["id"], username=user["username"], ip=ip)
        # only someone who knows the password learns that the account is locked
        raise HTTPException(429, "account_locked") if ok else HTTPException(401, "invalid_credentials")

    if not ok or not user["is_active"]:
        if user:
            fails = user["failed_logins"] + 1
            locked = (db.iso(now + timedelta(minutes=settings.lockout_minutes))
                      if fails >= settings.login_max_failures else None)
            with db.get_db() as conn:
                conn.execute("UPDATE users SET failed_logins = ?, locked_until = ? WHERE id = ?",
                             (0 if locked else fails, locked, user["id"]))
        db.audit("login_failed", user_id=user["id"] if user else None, username=body.username[:64], ip=ip)
        raise HTTPException(401, "invalid_credentials")  # same answer for unknown user and wrong password

    if security._hasher.check_needs_rehash(user["password_hash"]):
        new_hash = security.hash_password(body.password)
    else:
        new_hash = user["password_hash"]
    with db.get_db() as conn:
        conn.execute("UPDATE users SET failed_logins = 0, locked_until = NULL, last_login_at = ?, "
                     "password_hash = ? WHERE id = ?", (db.iso(now), new_hash, user["id"]))
    token, csrf = security.create_session(user["id"], ip)
    security.set_session_cookie(response, token)
    db.audit("login_success", user_id=user["id"], username=user["username"], ip=ip)
    return _user_payload(user["username"], user["full_name"], user["role"], user["must_change_password"], csrf)


@app.post("/api/auth/logout")
def logout(request: Request, response: Response, user: CurrentUser = Depends(security.require_csrf)):
    security.delete_session(user.token)
    security.clear_session_cookie(response)
    db.audit("logout", user_id=user.id, username=user.username, ip=client_ip(request))
    return {"ok": True}


@app.get("/api/auth/me")
def me(user: CurrentUser = Depends(security.get_current_user)):
    return _user_payload(user.username, user.full_name, user.role, user.must_change_password, user.csrf_token)


@app.post("/api/auth/change-password")
def change_password(body: ChangePasswordIn, request: Request,
                    user: CurrentUser = Depends(security.require_csrf)):
    ip = client_ip(request)
    if not security.limiter.hit(f"pwchange:{user.id}", 10, 600):
        raise HTTPException(429, "too_many_requests")
    with db.get_db() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user.id,)).fetchone()
    if not security.verify_password(row["password_hash"], body.current_password):
        db.audit("password_change_failed", user_id=user.id, username=user.username, ip=ip)
        return error(400, "wrong_current_password")
    problems = security.password_problems(body.new_password, user.username)
    if body.new_password == body.current_password:
        problems.append("must differ from the current password")
    if problems:
        return error(422, "weak_password", problems=problems)
    with db.get_db() as conn:
        conn.execute("UPDATE users SET password_hash = ?, must_change_password = 0, password_changed_at = ? "
                     "WHERE id = ?", (security.hash_password(body.new_password), db.iso(db.now()), user.id))
    security.delete_user_sessions(user.id, except_token=user.token)  # sign out other devices
    db.audit("password_changed", user_id=user.id, username=user.username, ip=ip)
    return {"ok": True}


# ---------------------------------------------------------------- prediction
def _rate_limit_predict(user: CurrentUser):
    if not security.limiter.hit(f"predict:{user.id}", settings.predict_per_minute, 60):
        raise HTTPException(429, "too_many_requests")


@app.get("/api/options")
def options(user: CurrentUser = Depends(security.require_ready_user)):
    return {**predictor.options(), "max_symptoms": settings.max_symptoms}


@app.post("/api/predict")
def predict(body: PatientIn, request: Request, user: CurrentUser = Depends(security.require_ready_user_csrf)):
    _rate_limit_predict(user)
    result = predictor.predict(body, today_in(settings.timezone))
    # audit who used the tool and when; the patient's details are deliberately not stored
    db.audit("prediction", user_id=user.id, username=user.username, ip=client_ip(request),
             detail=f"model={predictor.version}")
    return result


@app.post("/api/explain")
def explain(body: ExplainIn, request: Request, user: CurrentUser = Depends(security.require_ready_user_csrf)):
    _rate_limit_predict(user)
    patient = PatientIn(**body.model_dump(exclude={"target", "class_code"}))
    return predictor.explain(patient, body.target, body.class_code, today_in(settings.timezone))


# ---------------------------------------------------------------- front end
app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(settings.static_dir / "index.html")


@app.get("/manifest.webmanifest", include_in_schema=False)
def web_manifest():
    return FileResponse(settings.static_dir / "manifest.webmanifest", media_type="application/manifest+json")
