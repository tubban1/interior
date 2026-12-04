"""Interior no-auth MCP with independent website accounts: FastAPI + HTTP, no Blender.

All 3D is rendered client-side. No export tool and no user GLB download.
"""
from __future__ import annotations
import asyncio
import pathlib
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Header
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, PlainTextResponse, Response
from starlette.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from mcp.server.transport_security import TransportSecuritySettings
from urllib.parse import urlsplit

import engine
import store
import agent_service
import catalog_discovery
import view_access
import anonymous_mcp
import unified_mcp
import mcp_identity
import oauth_portal
import tool_auth
import request_limit
import account_portal
import legal_pages
import modern_mcp
import parameter_system

HERE = pathlib.Path(__file__).resolve().parent
def _public_base_url():
    # Signed read-only viewer links must survive production redeployments.
    # Never return ephemeral Vercel deployment hosts to ChatGPT users.
    if os.getenv("VERCEL_ENV") == "production":
        return "https://interior.world2.co"
    return (os.getenv("INTERIOR_PUBLIC_BASE_URL") or
            ("https://" + os.environ["VERCEL_URL"] if os.getenv("VERCEL_URL")
             else "http://127.0.0.1:8000"))


BASE_URL = _public_base_url()
# MCP Apps: one read-only inline result card, not a second UI service.
SCENE_CARD_URI = "ui://interior/scene-card-v1.html"
# A stable preview branch alias must be explicitly admitted by the MCP
# DNS-rebinding guard. Production receives no additional host permission.
_PREVIEW_BRANCH_HOSTS = []
if os.getenv("VERCEL_ENV") == "preview":
    _PREVIEW_BRANCH_HOSTS = [
        "interior-agent-preview-git-dev-d11649-tubbans-projects-c58b36e6.vercel.app",
        *([os.environ["VERCEL_BRANCH_URL"]] if os.getenv("VERCEL_BRANCH_URL") else []),
    ]
HTTP_MAX_BODY = 100_000

# Public MCP has no OAuth. Website account sessions are never trusted by MCP.
# A single registry is exposed in unified mode; V1/V2 duplicate tools
# are NOT registered. Keep the flag off in production until full migrations,
# material editor and security/visual gates have independently passed.
MCP_PROVIDER = (unified_mcp if os.getenv("INTERIOR_UNIFIED_ENABLED") == "1"
                else anonymous_mcp)
mcp = MCP_PROVIDER.create_server(BASE_URL, TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=["localhost:*","127.0.0.1:*","[::1]:*",
                   "interior.world2.co",urlsplit(BASE_URL).netloc,
                   *([os.environ["VERCEL_URL"]] if os.getenv("VERCEL_URL") else []),
                   *_PREVIEW_BRANCH_HOSTS],
    allowed_origins=["http://localhost:*","http://127.0.0.1:*",
                     "https://interior.world2.co",BASE_URL,
                     *["https://"+h for h in _PREVIEW_BRANCH_HOSTS]]))
if MCP_PROVIDER is not unified_mcp:
    tool_auth.annotate_tool_list(mcp, [{"type":"noauth"}])

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

app=FastAPI(title="Interior Cloud MCP",docs_url=None,redoc_url=None,
            openapi_url=None,lifespan=lifespan)
app.include_router(account_portal.ROUTER)
if MCP_PROVIDER is unified_mcp:
    app.include_router(oauth_portal.router)
app.include_router(legal_pages.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[BASE_URL] + [
        origin.strip() for origin in os.getenv("INTERIOR_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ],
    allow_methods=["GET", "POST", "OPTIONS", "DELETE"],
    allow_headers=["Content-Type", "Mcp-Session-Id", "Mcp-Protocol-Version",
                   "X-Viewer-Capability", "Last-Event-ID", "Authorization"],
    expose_headers=["Mcp-Session-Id"],
)

@app.middleware("http")
async def bounds_and_rate(request:Request,call_next):
    if request.url.path.startswith("/api/account/"):
        ip = request.client.host if request.client else "unknown"
        limit = 10 if request.method in ("POST","DELETE") else 60
        if not request_limit.allow(ip, "account-"+request.method, limit):
            return JSONResponse({"error":"rate limit exceeded"},status_code=429)
    if MCP_PROVIDER is unified_mcp and request.url.path=="/anonymous/mcp":
        return JSONResponse({"error":"not_found"},status_code=404)
    public_mcp = request.url.path in ("/mcp", "/anonymous/mcp")
    catalog_read = request.url.path.startswith("/api/catalog/")
    if catalog_read:
        ip=request.client.host if request.client else "unknown"
        if not request_limit.allow(ip, "catalog-read", 120):
            return JSONResponse({"error":"rate limit exceeded"},status_code=429)
    if public_mcp and MCP_PROVIDER is not unified_mcp and "authorization" in request.headers:
        return JSONResponse({"error": "MCP is no-auth; remove stale OAuth credentials"},
                            status_code=401, headers={"Cache-Control":"no-store"})
    # Interior uses stateless HTTP with no unsolicited server events. An SSE
    # GET can never deliver a useful message, but FastMCP otherwise keeps the
    # stream open until the Vercel function times out (observed after 300s).
    # Streamable HTTP explicitly permits 405 when a server does not offer a
    # GET event stream; ordinary POST tool calls and discovery are unaffected.
    # Match Bloomroom's established "no idle GET" transport behavior.
    if public_mcp and request.method == "GET":
        return Response(status_code=405, headers={
            "Allow": "POST, OPTIONS, DELETE",
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        })
    if public_mcp or request.url.path.startswith(("/api/view/", "/api/v2/scene/")):
        try:
            if int(request.headers.get("content-length") or 0)>HTTP_MAX_BODY:
                return JSONResponse({"error":"payload too large"},status_code=413)
            if request.method in ("POST","PUT","PATCH"):
                data=bytearray()
                async for chunk in request.stream():
                    data.extend(chunk)
                    if len(data)>HTTP_MAX_BODY:
                        return JSONResponse({"error":"payload too large"},status_code=413)
                request._body=bytes(data)
            # Never trust arbitrary client-provided forwarding headers.
            # Configure explicit trusted-proxy parsing separately if deployed
            # behind a provider which does not expose individual client IPs.
            ip = request.client.host if request.client else "unknown"
            # The public MCP handshake must not depend on Postgres uptime.
            # This is only a per-instance burst guard, not a global WAF quota.
            allowed=request_limit.allow(
                ip, "mcp-" + request.method if public_mcp
                else "viewer-" + request.method, 30 if request.method=="POST" else 60)
            if not allowed:
                return JSONResponse({"error":"rate limit exceeded"},status_code=429)
        except Exception:
            return JSONResponse({"error":"request temporarily unavailable"},status_code=503)
    # Source identity is transport-attested and scoped to this MCP request.
    # Both unified creation and V2 creation require attested quota identity.
    # Never accept a client-supplied source ID. The unified registry does not
    # depend on enabling the old V2 tool surface.
    source_guard = None
    source_token = None
    if public_mcp and (MCP_PROVIDER is unified_mcp or
                       os.getenv("INTERIOR_WHOLEHOME_V2_ENABLED") == "1"):
        from wholehome import source_guard
        # The body was already buffered (size-capped) above; only a tools/call
        # _meta subject from attested ChatGPT egress is ever trusted.
        source_token = source_guard.set_from_request(
            request, getattr(request, "_body", None) if request.method == "POST" else None)
    identity_token=None
    try:
        if public_mcp and MCP_PROVIDER is unified_mcp:
            ident=None
            if "authorization" in request.headers:
                try:
                    ident=await run_in_threadpool(mcp_identity.verify,request.headers["authorization"],BASE_URL)
                except mcp_identity.AuthFailure as exc:
                    status=503 if exc.error=="authorization_server_unavailable" else 403 if exc.error=="insufficient_scope" else 401
                    return JSONResponse({"error":"Authentication failed"},status_code=status,headers={"WWW-Authenticate":mcp_identity.challenge(BASE_URL,exc.error),"Cache-Control":"no-store"})
            identity_token=mcp_identity.bind(ident)
        if public_mcp and request.headers.get("Mcp-Protocol-Version")=="2026-07-28":
            response=await modern_mcp.handle(request,mcp)
        else:
            response = await call_next(request)
    finally:
        if identity_token is not None:
            mcp_identity.reset(identity_token)
        if source_token is not None:
            source_guard.reset(source_token)
    if public_mcp and request.method == "POST":
        response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.get("/")
def home():
    return HTMLResponse("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<link rel="icon" type="image/png" href="/favicon.png"><title>interior · Agent-driven spaces</title><style>body{font:18px system-ui;background:#f4f1eb;color:#39342e;max-width:740px;margin:16vh auto;padding:20px}h1{font-size:3rem}.brand{display:flex;align-items:center;gap:18px}.brand img{width:72px;height:72px;object-fit:contain}</style>
<div class="brand"><img src="/logo.png" alt="interior logo"><h1>interior</h1></div><p>Build room scenes with an AI agent. Open the design result in a simple read-only 3D viewer.</p>
<p>MCP endpoint: <code>https://interior.world2.co/mcp</code></p>
<p>Connect your Agent with No authentication. Personal accounts are separate from the MCP connection. <a href="/account">Manage your Interior account</a>.</p><nav><a href="/privacy">Privacy</a> ? <a href="/terms">Terms</a> ? <a href="/support">Support</a></nav></html>""".replace("Connect your Agent with No authentication. Personal accounts are separate from the MCP connection.", "Connect your agent using OAuth for private projects. Catalog and planning tools are public." if MCP_PROVIDER is unified_mcp else "Connect your Agent with No authentication. Personal accounts are separate from the MCP connection."))

@app.get("/favicon.png", include_in_schema=False)
def favicon():
    return FileResponse(HERE / "ui" / "favicon.png", media_type="image/png",
                        headers={"Cache-Control":"public,max-age=86400"})


@app.get("/brand/claude-directory-icon-v1.png", include_in_schema=False)
def claude_directory_icon():
    return FileResponse(HERE / "ui" / "claude-directory-icon-v1.png", media_type="image/png",
                        headers={"Cache-Control": "public, max-age=3600",
                                 "X-Content-Type-Options": "nosniff"})

@app.get("/interior-three-runtime.js", include_in_schema=False)
def interior_three_runtime():
    return FileResponse(HERE / "public" / "interior-three-runtime.js", media_type="application/javascript",
                        headers={"Cache-Control": "public,max-age=86400", "X-Content-Type-Options": "nosniff"})


@app.get("/logo.png", include_in_schema=False)
def logo():
    return FileResponse(HERE / "ui" / "logo.png", media_type="image/png",
                        headers={"Cache-Control":"public,max-age=86400"})


@app.get("/health")
def health():
    return {"status":"ok","engine":"bpy-free",
            "published_assets":agent_service.capabilities()["catalog"]["published_approved_assets"],
            "mcp":"/mcp","revision":os.getenv("VERCEL_GIT_COMMIT_SHA","")[:12]}


@app.get("/ready", include_in_schema=False)
async def readiness():
    """Database/read-model readiness, separate from lightweight liveness."""
    def probe_db():
        with store.db_connection() as conn, conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone()
    try:
        await run_in_threadpool(probe_db)
        if len(catalog_discovery.inventory()["families"])<2900:
            raise RuntimeError("Catalog index unavailable")
        return JSONResponse({"status":"ready","database":"ok",
                             "source_forms":len(parameter_system.SOURCE_INDEX),
                             "published_assets":sum(bool(x.get("public_url")) and x.get("reviewed") is True
                                                     for x in engine.MANIFEST["assets"])},
                            headers={"Cache-Control":"no-store"})
    except Exception as exc:
        # Preview-only diagnostics are limited to safe error categories.
        # Never return a connection string, host, password or SQL statement.
        body={"status":"unavailable","database":"unavailable"}
        if os.getenv("VERCEL_ENV")=="preview":
            body["preview_diagnostics"]={
                "database_url_present": bool(os.getenv("DATABASE_URL")),
                "database_url_scheme_valid": os.getenv("DATABASE_URL","").startswith(
                    ("postgresql://","postgres://")),
                "error_code": getattr(exc,"code",type(exc).__name__)[:48],
            }
        return JSONResponse(body,status_code=503,
                            headers={"Cache-Control":"no-store"})


@app.get("/api/catalog/search", include_in_schema=False)
def public_catalog_search(q: str = "", limit: int = 8, offset: int = 0):
    try:
        return JSONResponse(catalog_discovery.search(q,limit,offset),
                            headers={"Cache-Control":"public,max-age=60"})
    except ValueError as exc:
        return JSONResponse({"ok":False,"error":{"code":"INVALID_CATALOG_QUERY",
                             "message":str(exc)[:160]}},status_code=400)

@app.get("/api/catalog/family/{family}", include_in_schema=False)
def public_family_forms(family: str, offset: int = 0):
    try:
        return JSONResponse(catalog_discovery.family(family,offset),
                            headers={"Cache-Control":"public,max-age=60"})
    except ValueError as exc:
        return JSONResponse({"ok":False,"error":{"code":"INVALID_CATALOG_FAMILY",
                             "message":str(exc)[:160]}},status_code=404)

@app.get("/api/catalog/form/{family}/{form}", include_in_schema=False)
def public_form_parameter_contract(family: str, form: str):
    try:
        return JSONResponse(catalog_discovery.form(family,form),
                            headers={"Cache-Control":"public,max-age=60"})
    except (ValueError,engine.CloudError) as exc:
        return JSONResponse({"ok":False,"error":{"code":"UNKNOWN_CATALOG_FORM",
                             "message":str(exc)[:160]}},status_code=404)

@app.get("/.well-known/oauth-protected-resource", include_in_schema=False)
@app.get("/.well-known/oauth-protected-resource/mcp", include_in_schema=False)
def oauth_resource_metadata():
    if MCP_PROVIDER is not unified_mcp:
        return JSONResponse({"error":"not_found"},status_code=404)
    try:return JSONResponse(mcp_identity.metadata(BASE_URL),headers={"Cache-Control":"public,max-age=300"})
    except mcp_identity.AuthFailure:return JSONResponse({"error":"authorization_server_unavailable"},status_code=503,headers={"Cache-Control":"no-store"})

@app.get("/.well-known/openai-apps-challenge", include_in_schema=False)
def openai_apps_challenge():
    # The exact token is issued only through the OpenAI developer dashboard.
    # Never invent it, serve a placeholder, or include an extra newline.
    token = os.getenv("INTERIOR_OPENAI_APPS_CHALLENGE_TOKEN", "")
    if not token or len(token) > 1024 or not token.isascii() or any(
        ord(c) < 33 or ord(c) > 126 for c in token
    ):
        return PlainTextResponse("",status_code=404)
    return PlainTextResponse(token,headers={"Cache-Control":"no-store"})

@app.get("/api/view/{handle}")
async def authorized_view(handle: str, x_viewer_capability: str | None = Header(None)):
    if not view_access.authorize(handle, x_viewer_capability):
        return JSONResponse({"ok": False, "error": {"code": "VIEW_FORBIDDEN"}},
                            status_code=403, headers={"Cache-Control": "no-store"})
    try:
        # Run the synchronous Postgres read off the event loop.  The former
        # `_work` helper was undefined, silently turning every live Viewer
        # request into a misleading 404 SCENE_UNAVAILABLE response.
        row = await asyncio.to_thread(store.get, handle)
        return JSONResponse(agent_service.render_projection(row),
                            headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})
    except Exception:
        return JSONResponse({"ok": False, "error": {"code": "SCENE_UNAVAILABLE"}},
                            status_code=404, headers={"Cache-Control":"no-store"})

def viewer_html():
    return (HERE / "ui" / "viewer.html").read_text(encoding="utf-8")

@app.get("/view/{handle}")
def viewer_shell(handle: str):
    # The HTML shell is public; actual design data is withheld until the
    # browser presents the signed read-only capability from the URL fragment.
    return HTMLResponse(viewer_html(),headers={
        "Cache-Control":"no-store", "Referrer-Policy":"no-referrer",
        "X-Robots-Tag":"noindex, nofollow",
    })

@app.get("/interior-ui-core.js", include_in_schema=False)
def interior_ui_core_javascript():
    return FileResponse(HERE / "public" / "interior-ui-core.js", media_type="application/javascript",
                        headers={"Cache-Control":"no-store"})


@app.get("/interior-navigation.js", include_in_schema=False)
def interior_navigation_javascript():
    return FileResponse(HERE / "public" / "interior-navigation.js", media_type="application/javascript",
                        headers={"Cache-Control":"no-store"})


@app.get("/viewer.js", include_in_schema=False)
def viewer_javascript():
    return FileResponse(HERE / "public" / "viewer.js", media_type="application/javascript",
                        headers={"Cache-Control": "no-store"})

@app.get("/item_appearance.js", include_in_schema=False)
def viewer_appearance_javascript():
    # Same-origin module used by the read-only GLB Viewer. Keep it no-store
    # so an appearance-aware HTML bundle never loads a stale material shader.
    return FileResponse(HERE / "public" / "item_appearance.js",
                        media_type="application/javascript",
                        headers={"Cache-Control": "no-store"})

@app.get("/viewer.css", include_in_schema=False)
def viewer_stylesheet():
    return FileResponse(HERE / "public" / "viewer.css", media_type="text/css",
                        headers={"Cache-Control": "no-store"})

# Both canonical /mcp and the installed ChatGPT app legacy /anonymous/mcp
# use the exact same no-auth server, size limits and rate guards. Do not remove
# /anonymous/mcp before an actual native ChatGPT app reconnection proves that
# its registered URL has changed. Starlette requires specific mount first.
# Whole-home V2 is opt-in until independent Claude review and a verified release.
# Read-only viewer URLs use domain-separated HMAC, not the creator project key.
if os.getenv("INTERIOR_WHOLEHOME_V2_ENABLED") == "1":
    from wholehome import integration as home_v2

    @app.get("/v2/view/{handle}", include_in_schema=False)
    def home_viewer(handle: str):
        if not home_v2.HANDLE.fullmatch(handle):
            return Response(status_code=404)
        return FileResponse(HERE / "ui" / "wholehome.html", media_type="text/html",
                            headers={"Cache-Control": "no-store",
                                     "Referrer-Policy": "no-referrer"})

    @app.get("/v2/wholehome-viewer.js", include_in_schema=False)
    def home_viewer_js():
        # Vercel deploys cloud/public/* at the site root, not inside the
        # Python lambda. Redirect legacy V2 links to the real static asset.
        return Response(status_code=307, headers={
            "Location": "/wholehome-viewer.js",
            "Cache-Control": "no-store",
        })

    @app.get("/api/v2/scene/{handle}", include_in_schema=False)
    async def authorized_home_view(handle: str, x_viewer_capability: str | None = Header(None)):
        try:
            result = await run_in_threadpool(home_v2.public_scene, handle, x_viewer_capability)
            return JSONResponse(result, headers={"Cache-Control": "no-store",
                                                  "Referrer-Policy": "no-referrer"})
        except PermissionError:
            return JSONResponse({"error": "VIEW_ACCESS_DENIED"}, status_code=403,
                                headers={"Cache-Control": "no-store"})
        except Exception:
            return JSONResponse({"error": "VIEW_UNAVAILABLE"}, status_code=503,
                                headers={"Cache-Control": "no-store"})

if MCP_PROVIDER is not unified_mcp:
    app.mount("/anonymous", mcp.streamable_http_app())
app.mount("/", mcp.streamable_http_app())
