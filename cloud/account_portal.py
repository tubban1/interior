"""Interior first-party website accounts (separate from no-auth MCP).

Neon Managed Auth handles passwords, session issuance and verification.
The Interior origin owns its UX; only exact fixed endpoints are proxied.
No credential or account token is sent to an MCP tool or model.
"""
from __future__ import annotations

import os
import re
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

import store
import view_access

HERE = Path(__file__).resolve().parent
ROUTER = APIRouter()
COOKIE_PREFIXES = ("better-auth.", "__Secure-better-auth.", "__Host-better-auth.", "neon_auth.")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def auth_base():
    url = os.getenv("INTERIOR_NEON_AUTH_BASE_URL", "").strip().rstrip("/")
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".neon.tech"):
        return None
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        return None
    return url


def _same_origin(request: Request) -> bool:
    expected = os.getenv("INTERIOR_PUBLIC_BASE_URL", "https://interior.world2.co").rstrip("/")
    origin = request.headers.get("origin", "")
    return (origin == expected and
            request.headers.get("sec-fetch-site", "same-origin") in ("same-origin", "none"))


def _cookies(request: Request) -> str:
    # Never forward cookies belonging to unrelated Interior applications.
    pieces = []
    for fragment in request.headers.get("cookie", "").split(";"):
        if "=" not in fragment:
            continue
        name, val = fragment.strip().split("=", 1)
        if name.startswith(COOKIE_PREFIXES) and len(val) < 4096 and re.fullmatch(r"[\w+=%./:_|-]*", val):
            pieces.append(name + "=" + val)
    return "; ".join(pieces)


async def _upstream(request: Request, method: str, path: str, payload: dict | None = None):
    base = auth_base()
    if base is None:
        raise RuntimeError("ACCOUNT_NOT_CONFIGURED")
    headers = {"Accept": "application/json"}
    cookie = _cookies(request)
    if cookie:
        headers["Cookie"] = cookie
    # Provider receives only a trusted server-side request, never arbitrary client headers.
    headers["Origin"] = urlsplit(base).scheme + "://" + urlsplit(base).netloc
    async with httpx.AsyncClient(timeout=7.0, follow_redirects=False) as client:
        return await client.request(method, base + "/" + path, headers=headers, json=payload)


def _set_cookies(out: JSONResponse, response: httpx.Response, request: Request):
    secure = request.url.scheme == "https" or (
        os.getenv("INTERIOR_PUBLIC_BASE_URL", "").startswith("https://"))
    for line in response.headers.get_list("set-cookie"):
        parsed = SimpleCookie()
        try:
            parsed.load(line)
        except Exception:
            continue
        for name, morsel in parsed.items():
            if not name.startswith(COOKIE_PREFIXES):
                continue
            # Do not trust upstream Domain or Path across public subdomains.
            max_age = morsel["max-age"]
            if max_age and max_age.lstrip("-").isdigit() and int(max_age) <= 0:
                out.delete_cookie(name, path="/")
                continue
            safe_age = min(int(max_age), 60*60*24*7) if max_age and max_age.isdigit() else 60*60*24*7
            out.set_cookie(name, morsel.value, httponly=True, secure=secure,
                           samesite="lax", path="/", max_age=safe_age)


def _reply(body, status=200):
    return JSONResponse(body, status_code=status,
                        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


async def verified_user(request: Request):
    if not _cookies(request):
        return None
    try:
        result = await _upstream(request, "GET", "get-session")
        if result.status_code != 200:
            return None
        obj = result.json()
        user = obj.get("user") if isinstance(obj, dict) else None
        session = obj.get("session") if isinstance(obj, dict) else None
        if not isinstance(user, dict) or not isinstance(session, dict):
            return None
        uid = user.get("id")
        if not isinstance(uid, str) or not 1 <= len(uid) <= 130:
            return None
        if not re.fullmatch(r"[A-Za-z0-9_-]+", uid):
            return None
        return {"id": uid, "email": str(user.get("email", ""))[:200],
                "name": str(user.get("name", ""))[:100]}
    except (RuntimeError, httpx.HTTPError, ValueError):
        return None


def _owner(user: dict) -> str:
    return "account:" + user["id"]


@ROUTER.get("/account", include_in_schema=False)
def account_page():
    return HTMLResponse((HERE / "ui" / "account.html").read_text(encoding="utf-8"),
                        headers={"Cache-Control": "no-store",
                                 "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
                                 "X-Robots-Tag": "noindex"})


@ROUTER.get("/account/style.css", include_in_schema=False)
def account_stylesheet():
    return FileResponse(HERE / "ui" / "account.css", media_type="text/css",
                        headers={"Cache-Control": "public,max-age=3600"})


@ROUTER.get("/account/app.js", include_in_schema=False)
def account_script():
    return FileResponse(HERE / "ui" / "account.js", media_type="application/javascript",
                        headers={"Cache-Control": "no-store"})


@ROUTER.post("/api/account/auth/{action}", include_in_schema=False)
async def account_auth(request: Request, action: str):
    if action not in ("sign-in", "sign-up", "sign-out"):
        return _reply({"ok": False, "error": "ACTION_NOT_ALLOWED"}, 404)
    if not _same_origin(request):
        return _reply({"ok": False, "error": "ORIGIN_DENIED"}, 403)
    payload = None
    if action != "sign-out":
        try:
            raw = await request.body()
            if len(raw) > 4096:
                return _reply({"ok": False, "error": "INVALID_INPUT"}, 413)
            import json
            obj = json.loads(raw)
            if not isinstance(obj, dict) or set(obj) - {"email", "password", "name"}:
                raise ValueError()
            email, password = obj.get("email"), obj.get("password")
            if (not isinstance(email, str) or len(email) > 200 or
                not EMAIL_RE.fullmatch(email) or not isinstance(password, str) or
                not 8 <= len(password) <= 200):
                raise ValueError()
            payload = {"email": email, "password": password}
            if action == "sign-up":
                name = obj.get("name", "")
                if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
                    raise ValueError()
                payload["name"] = name.strip()
        except (ValueError, UnicodeError):
            return _reply({"ok": False, "error": "INVALID_INPUT"}, 400)
    try:
        path = {"sign-in": "sign-in/email", "sign-up": "sign-up/email",
                "sign-out": "sign-out"}[action]
        upstream = await _upstream(request, "POST", path, payload)
        if upstream.status_code not in (200, 201):
            return _reply({"ok": False, "error": "AUTH_FAILED"}, 401 if upstream.status_code in (400,401,403) else 503)
        out = _reply({"ok": True})
        _set_cookies(out, upstream, request)
        if action == "sign-out":
            for name in ("better-auth.session_token", "better-auth.session_data"):
                out.delete_cookie(name, path="/")
        return out
    except (RuntimeError, httpx.HTTPError):
        return _reply({"ok": False, "error": "ACCOUNT_UNAVAILABLE"}, 503)


@ROUTER.get("/api/account/session", include_in_schema=False)
async def account_session(request: Request):
    user = await verified_user(request)
    return _reply({"ok": True, "authenticated": user is not None,
                   "user": {"email": user["email"], "name": user["name"]} if user else None})


@ROUTER.get("/api/account/designs", include_in_schema=False)
async def account_designs(request: Request):
    user = await verified_user(request)
    if user is None:
        return _reply({"ok": False, "error": "LOGIN_REQUIRED"}, 401)
    try:
        import asyncio
        designs = await asyncio.to_thread(store.list_for_owner, _owner(user), 12)
        base = os.getenv("INTERIOR_PUBLIC_BASE_URL", "https://interior.world2.co")
        for design in designs:
            design["viewer_url"] = view_access.url(design["design_id"], base)
        return _reply({"ok": True, "designs": designs})
    except Exception:
        return _reply({"ok": False, "error": "DESIGNS_UNAVAILABLE"}, 503)


@ROUTER.post("/api/account/claim", include_in_schema=False)
async def claim_anonymous(request: Request):
    if not _same_origin(request):
        return _reply({"ok": False, "error": "ORIGIN_DENIED"}, 403)
    user = await verified_user(request)
    if user is None:
        return _reply({"ok": False, "error": "LOGIN_REQUIRED"}, 401)
    try:
        raw = await request.body()
        if len(raw) > 1024:
            raise ValueError()
        import json
        data = json.loads(raw)
        if not isinstance(data, dict) or set(data) != {"design_id", "design_key"}:
            raise ValueError()
        design_id, design_key = data["design_id"], data["design_key"]
        import asyncio
        await asyncio.to_thread(claim_design, design_id, design_key, _owner(user))
        return _reply({"ok": True, "claimed": True})
    except (ValueError, TypeError):
        return _reply({"ok": False, "error": "INVALID_INPUT"}, 400)
    except Exception:
        # Hide existence and account ownership from the caller.
        return _reply({"ok": False, "error": "DESIGN_ACCESS_DENIED"}, 403)


def claim_design(handle: str, key: str, owner: str) -> None:
    # Single row lock and exact old capability; no cross-account takeover.
    with store.db_connection() as conn, conn.cursor() as cur:
        row = store._lookup_anonymous(cur, handle, lock=True)
        store._authorize_anonymous(row, key)
        cur.execute("UPDATE drafts SET owner_id=%s, updated_at=now() WHERE handle=%s",
                    (owner, handle))
        conn.commit()


@ROUTER.delete("/api/account/designs/{handle}", include_in_schema=False)
async def account_delete_design(handle: str, request: Request):
    if not _same_origin(request):
        return _reply({"ok": False, "error": "ORIGIN_DENIED"}, 403)
    user = await verified_user(request)
    if user is None:
        return _reply({"ok": False, "error": "LOGIN_REQUIRED"}, 401)
    try:
        import asyncio
        await asyncio.to_thread(store.delete, handle, _owner(user))
        return _reply({"ok": True, "deleted": True})
    except Exception:
        return _reply({"ok": False, "error": "DESIGN_ACCESS_DENIED"}, 403)
