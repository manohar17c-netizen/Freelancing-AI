"""Same-origin Nexcruit application and SQLite API."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager, closing
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.concurrency import run_in_threadpool

from hiring import ROLES, SCHEMA, hiring_action
from resumes import MAX_FILE

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("NEXCRUIT_DB", ROOT / "workspace.sqlite3"))
HTTPS = os.environ.get("NEXCRUIT_HTTPS") == "1"
STAGES = ("Applied", "Interview", "Hired", "Closed")
SESSION_AGE = 8 * 60 * 60
COOKIE = "nexcruit"
FILES = {
    "/": ROOT.parent / "hrms-ai-demo/index.html",
    "/styles.css": ROOT.parent / "hrms-ai-demo/styles.css",
    "/app.js": ROOT.parent / "hrms-ai-demo/app.js",
    "/product/": ROOT / "index.html",
    "/product/app.js": ROOT / "app.js",
}


@asynccontextmanager
async def lifespan(_app):
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript(SCHEMA)
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt BLOB, digest BLOB);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, username TEXT, expires INTEGER);
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY, owner TEXT, role TEXT, reference TEXT,
            stage TEXT DEFAULT 'Applied', onboarding INTEGER DEFAULT 0, checkin TEXT DEFAULT '',
            UNIQUE(owner, reference)
        );
        CREATE TABLE IF NOT EXISTS auth_attempts(address TEXT PRIMARY KEY, window INTEGER, count INTEGER);
        """)
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


@app.get("/health")
def health():
    with closing(sqlite3.connect(DB)) as db:
        db.execute("SELECT 1 FROM users LIMIT 1").fetchone()
    return {"status": "ok"}


def serve_page(request: Request):
    return FileResponse(FILES[request.url.path])


for path in FILES:
    app.add_api_route(path, serve_page, methods=["GET"])


@app.get("/product/api/{endpoint}")
@app.post("/product/api/{endpoint}")
async def api(request: Request, endpoint: str):
    if request.method == "GET" and endpoint not in {"records", "hiring"}:
        return JSONResponse({"error": "Method not allowed."}, status_code=405)
    data = {}
    if request.method == "POST":
        expected_origin = os.environ.get("NEXCRUIT_ORIGIN") or f"{'https' if HTTPS else request.url.scheme}://{request.url.netloc}"
        if request.headers.get("origin") != expected_origin:
            return JSONResponse({"error": "Invalid request origin."}, status_code=403)
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"error": "Send JSON."}, status_code=415)
        raw = bytearray()
        async for chunk in request.stream():
            raw.extend(chunk)
            if len(raw) > (3_000_000 if endpoint == "apply" else 8192):
                return JSONResponse({"error": "Request too large."}, status_code=413)
        try:
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError()
        except ValueError:
            return JSONResponse({"error": "Check the submitted fields."}, status_code=400)
    try:
        status, result, cookie = await run_in_threadpool(
            transact, endpoint, data, request.cookies.get(COOKIE, ""),
            request.client.host if request.client else "unknown",
        )
    except ValueError as exc:
        return JSONResponse({"error": str(exc) or "Check the submitted fields."}, status_code=400)
    except (AttributeError, TypeError, OverflowError):
        return JSONResponse({"error": "Check the submitted fields."}, status_code=400)
    except sqlite3.IntegrityError:
        return JSONResponse({"error": "That record already exists."}, status_code=409)
    response = JSONResponse(result, status_code=status, headers={"Cache-Control": "no-store"})
    if cookie is not None:
        response.set_cookie(COOKIE, cookie, path="/product/", httponly=True, secure=HTTPS,
                            samesite="strict", max_age=SESSION_AGE if cookie else 0)
    return response


def transact(endpoint, data, token, address):
    with closing(sqlite3.connect(DB)) as db, db:
        return action(db, endpoint, data, token, address)


def allow_attempt(db, address):
    window = int(time.time()) // 900
    db.execute("DELETE FROM auth_attempts WHERE window < ?", (window,))
    count = db.execute("""
        INSERT INTO auth_attempts VALUES (?, ?, 1)
        ON CONFLICT(address) DO UPDATE SET count=count+1
        RETURNING count
        """, (address, window)).fetchone()[0]
    return count <= 30


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def action(db, endpoint, data, token, address):
    if endpoint in ("register", "login"):
        name = data.get("username", "").strip().lower()
        password = data.get("password", "")
        if not (3 <= len(name) <= 64 and name.isascii() and name.isalnum() and 12 <= len(password) <= 128):
            raise ValueError()
        if not allow_attempt(db, address):
            return 429, {"error": "Too many attempts. Try again in 15 minutes."}, None
        if endpoint == "register":
            role = data.get("role", "job seeker")
            if role not in ROLES:
                raise ValueError()
            if role in ("interviewer", "hiring expert") and HTTPS:
                expected = os.environ.get("NEXCRUIT_STAFF_KEY", "")
                provided = data.get("staff_key", "")
                if not isinstance(provided, str) or not expected or not hmac.compare_digest(provided.encode(), expected.encode()):
                    return 403, {"error": "A staff enrollment code is required."}, None
            salt = secrets.token_bytes(16)
            db.execute("INSERT INTO users VALUES (?, ?, ?)", (name, salt, digest(password, salt)))
            db.execute("INSERT INTO user_roles VALUES (?, ?)", (name, role))
        else:
            row = db.execute("SELECT salt, digest FROM users WHERE name=?", (name,)).fetchone()
            salt = row[0] if row else bytes(16)
            candidate = digest(password, salt)
            if not row or not hmac.compare_digest(candidate, row[1]):
                return 401, {"error": "Invalid credentials."}, None
            account_role = db.execute("SELECT role FROM user_roles WHERE username=?", (name,)).fetchone()
            if data.get("role") and (not account_role or account_role[0] != data["role"]):
                return 403, {"error": "Choose the role used when creating this account."}, None
        token = secrets.token_urlsafe(32)
        db.execute("DELETE FROM sessions WHERE expires <= unixepoch()")
        db.execute("INSERT INTO sessions VALUES (?, ?, unixepoch() + ?)",
                   (hashlib.sha256(token.encode()).hexdigest(), name, SESSION_AGE))
        return 200, {"username": name}, token

    token_hash = hashlib.sha256(token.encode()).hexdigest()
    row = db.execute("SELECT username FROM sessions WHERE token=? AND expires>unixepoch()", (token_hash,)).fetchone()
    if not row:
        return 401, {"error": "Sign in to continue."}, None
    owner = row[0]
    if endpoint == "logout":
        db.execute("DELETE FROM sessions WHERE token=?", (token_hash,))
        return 200, {}, ""
    if endpoint in ("hiring", "publish", "apply", "invite", "accept", "feedback", "decide", "questions", "review"):
        return hiring_action(db, owner, endpoint, data)
    role = db.execute("SELECT role FROM user_roles WHERE username=?", (owner,)).fetchone()
    if not role or role[0] != "hiring expert":
        return 403, {"error": "Employee records are available to hiring experts."}, None
    if endpoint == "create":
        role = data.get("role", "").strip()
        reference = data.get("reference", "").strip()
        if not role or len(role) > 120 or not reference or len(reference) > 32:
            raise ValueError()
        db.execute("INSERT INTO records(owner, role, reference) VALUES (?, ?, ?)", (owner, role, reference))
    elif endpoint == "update":
        stage = data.get("stage")
        onboarding = data.get("onboarding")
        checkin = data.get("checkin", "").strip()
        if stage not in STAGES or type(onboarding) is not bool or len(checkin) > 600:
            raise ValueError()
        if stage != "Hired":
            onboarding, checkin = False, ""
        updated = db.execute(
            "UPDATE records SET stage=?, onboarding=?, checkin=? WHERE id=? AND owner=?",
            (stage, onboarding, checkin, data.get("id"), owner))
        if not updated.rowcount:
            return 404, {"error": "Record unavailable."}, None
        if checkin:
            db.execute("INSERT INTO performance_checkins(record, feedback) VALUES (?,?)",
                       (data["id"], checkin))
    elif endpoint != "records":
        return 404, {"error": "Unknown endpoint."}, None
    db.row_factory = sqlite3.Row
    records = db.execute(
        """SELECT r.id,r.role,r.reference,r.stage,r.onboarding,r.checkin,b.goal,b.skills
        FROM records r LEFT JOIN applications a ON r.reference='application-' || a.id
        LEFT JOIN role_briefs b ON b.job=a.job WHERE r.owner=? ORDER BY r.id DESC""", (owner,))
    payload = []
    for record in records:
        item = dict(record)
        item["history"] = [dict(row) for row in db.execute(
            "SELECT feedback,created_at FROM performance_checkins WHERE record=? ORDER BY rowid DESC", (record["id"],)
        )]
        payload.append(item)
    return 200, {"username": owner, "records": payload}, None
