"""Interior OAuth and isolated anonymous MCP: FastAPI + HTTP, no Blender.

All 3D is rendered client-side. No export tool and no user GLB download.
"""
from __future__ import annotations
import asyncio
import pathlib
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Header
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from mcp.server.transport_security import TransportSecuritySettings
from urllib.parse import urlsplit

import engine
import store
import agent_service
import auth
import view_access
import anonymous_mcp
import tool_auth
import request_limit
from oauth_verifier import OAuthConfig, JwtOAuthVerifier, mcp_oauth_settings
from result_types import CapabilityResult, DesignResult, SceneResult, DeleteResult

HERE = pathlib.Path(__file__).resolve().parent
BASE_URL = os.getenv("INTERIOR_PUBLIC_BASE_URL") or ("https://" + os.environ["VERCEL_URL"] if os.getenv("VERCEL_URL") else "http://127.0.0.1:8000")
# MCP Apps: one read-only inline result card, not a second UI service.
SCENE_CARD_URI = "ui://interior/scene-card-v1.html"
HTTP_MAX_BODY = 100_000
OAUTH_CONFIG = OAuthConfig.from_environment(BASE_URL)
OAUTH_VERIFIER = JwtOAuthVerifier(OAUTH_CONFIG) if OAUTH_CONFIG else None

mcp = FastMCP("Interior", instructions=(
    "Interior is an agent-first room design service. Available tools: "
    "get_capabilities, create_design, get_design, refine_design, add_furniture, "
    "remove_furniture, undo_design, delete_design, get_scene. "
    "Use a structured space measured in centimetres; request missing dimensions instead of guessing. "
    "The server alone validates layouts and QA-approved assets. "
    "Private reads and writes require OAuth; never ask for access tokens or passwords as tool inputs. "
    "Viewer URLs are short-lived and read-only. No GLB export or download tool."),
    stateless_http=True, json_response=True, streamable_http_path="/mcp",
    token_verifier=OAUTH_VERIFIER,
    auth=mcp_oauth_settings(OAUTH_CONFIG) if OAUTH_CONFIG else None,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["localhost:*", "127.0.0.1:*", "[::1]:*",
                       "interior.world2.co", urlsplit(BASE_URL).netloc,
                       *([os.environ["VERCEL_URL"]] if os.getenv("VERCEL_URL") else [])],
        allowed_origins=["http://localhost:*", "http://127.0.0.1:*",
                         "https://interior.world2.co", BASE_URL],
    ))

# Single canonical MCP route: no Authorization => capability-isolated anonymous
# tools; any Authorization => strict OAuth resource server, never anonymous fallback.
# No legacy /anonymous/mcp route and no pre-authenticated tunnel compatibility.
anonymous_server = anonymous_mcp.create_server(BASE_URL, mcp.settings.transport_security)
tool_auth.annotate_tool_list(mcp, tool_auth.OAUTH_ONLY)
tool_auth.annotate_tool_list(anonymous_server, tool_auth.ANONYMOUS_OR_OAUTH)

def _error(ex):
    if isinstance(ex, engine.CloudError):
        # Do NOT expose available_tiers, private asset IDs, raw DB/solver
        # references or a full catalog as part of a validation failure.
        return {"ok": False, "error": {"code":ex.code,"message":str(ex)[:180]}}
    # No user input, stack trace, DB URL or provider credentials in response.
    return {"ok": False, "error": {"code":"INTERNAL_ERROR","message":"Interior service error"}}

async def _work(fn, *args, **kwargs):
    return await asyncio.to_thread(fn, *args, **kwargs)


@mcp.tool(name="get_capabilities", title="Check room design capabilities",
          description="Check which room designs, input formats and furniture assets Interior currently supports. Use before designing only when capability limitations matter; this call never changes a design.",
          annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                      openWorldHint=False, idempotentHint=True))
def get_capabilities() -> CapabilityResult:
    try: return agent_service.capabilities()
    except Exception as exc: return _error(exc)

@mcp.tool(name="create_design", title="Create a room design",
          description="Create a private furnished room from a short prompt plus measured room_width_cm/room_depth_cm, or from a structured space when doors and unusual geometry matter. Interior selects QA-approved furniture internally; clients need not know its catalog or Blender schema. Provisional ceiling, doors and finishes are labelled as unmeasured assumptions. Does not invent room dimensions or generate Blender assets. Supply an opaque idempotency_key when an Agent might retry after a timeout; identical retries return the same design and a conflicting request is rejected.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                      openWorldHint=False, idempotentHint=False))
async def create_design(request: str, goal: str = "new_design",
                        space: dict | None = None, items: list[dict] | None = None,
                        media_refs: list[str] | None = None,
                        allow_empty_room: bool = False,
                        room_width_cm: float | None = None,
                        room_depth_cm: float | None = None,
                        room_function: str | None = None,
                        ceiling_height_cm: float | None = None,
                        idempotency_key: str | None = None,
                        brief: dict | None = None) -> DesignResult:
    try:
        # Fail closed even for incomplete designs: no unauthenticated planning
        # endpoint or implicit secret-based draft fallback.
        owner_id = auth.actor(auth.WRITE)
        assumptions = []
        if space is None:
            space, assumptions = agent_service.compact_room(
                request, width_cm=room_width_cm, depth_cm=room_depth_cm,
                room_function=room_function, ceiling_height_cm=ceiling_height_cm)
        elif any(x is not None for x in (room_width_cm,room_depth_cm,
                                        room_function,ceiling_height_cm)):
            raise engine.CloudError("AMBIGUOUS_ROOM_INPUT",
                                    "Use either structured space or compact room dimensions, not both")
        prepared = agent_service.prepare_design(request, goal, space, items,
                                                media_refs, allow_empty_room, brief)
        if prepared["status"] == "ready" and prepared["ok"] and assumptions:
            prepared["data"]["intent"]["assumptions"] = assumptions
        if prepared["status"] != "ready" or not prepared["ok"]:
            return prepared
        # Never persist a scene the browser cannot view: the signer must be
        # configured before any write can happen in a deployed environment.
        if view_access.url("imd_" + "0"*32, BASE_URL) is None:
            raise engine.CloudError("VIEW_NOT_CONFIGURED",
                                    "Read-only viewer is not configured")
        row = await _work(store.create, owner_id, prepared["data"],
                          prepared["compiled"], prepared["data"]["space"]["id"],
                          idempotency_key)
        result = agent_service.design_projection(row, view_access.url(row["handle"], BASE_URL))
        return result
    except Exception as exc: return _error(exc)

@mcp.tool(name="get_design", title="Check a room design",
          description="List your most recent room designs when design_id is omitted, or open a particular private design by design_id to check its version, status and short-lived Viewer link. Owner OAuth read scope required. Only your own saved designs are discoverable; never lists another user's rooms or exposes catalog internals.",
          annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                      openWorldHint=False, idempotentHint=True))
async def get_design(design_id: str | None = None) -> DesignResult:
    try:
        owner = auth.actor(auth.READ)
        if design_id is None:
            saved = await _work(store.list_for_owner, owner)
            return {"ok": True, "status":"ready", "designs":saved,
                    "summary":f"{len(saved)} available saved room designs"}
        row = await _work(store.get_for_owner, design_id, owner)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc: return _error(exc)

@mcp.tool(name="refine_design", title="Adjust existing furniture",
          description="Refine one existing furniture item from natural language, e.g. 'make the sofa smaller'. If the target is unambiguous, Interior privately selects the nearest QA-approved size tier; optional item_id and structured changes allow exact edits. Never guesses unsupported colors or unapproved variants, never moves unrelated items, and enforces owner OAuth and expected revision.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                      openWorldHint=False, idempotentHint=False))
async def refine_design(design_id: str, expected_revision: int,
                        instruction: str, item_id: str | None = None,
                        changes: dict | None = None,
                        operations: list[dict] | None = None) -> DesignResult:
    try:
        owner = auth.actor(auth.WRITE)
        def transform(old):
            if operations is not None:
                if item_id is not None or changes is not None:
                    raise engine.CloudError("AMBIGUOUS_REFINEMENT",
                                            "Use either structured operations or single-item edit")
                planned = operations
            else:
                planned = [agent_service.plan_refinement(old,instruction,item_id,changes)]
            return agent_service.revision_transform(old, expected_revision, instruction, planned)
        row = await _work(store.mutate, design_id, owner, transform,
                          False, expected_revision)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except engine.CloudError as exc:
        if exc.code in ("REFINE_TARGET_REQUIRED","REFINE_CHANGES_REQUIRED",
                        "FURNITURE_NOT_READY","NO_APPROVED_SIZE"):
            return {"ok": True, "status": "needs_input",
                    "reason": exc.code.lower(), "question": str(exc)[:180]}
        return _error(exc)
    except Exception as exc:
        return _error(exc)


@mcp.tool(name="add_furniture", title="Add furniture to a room",
          description="Add one approved furniture item using a plain-language instruction such as 'add a floor lamp near the sofa'. Interior privately chooses the exact published model and a valid relation anchor; no catalog IDs or Blender parameters required. Advanced callers can supply a structured item. Owner OAuth and expected revision required; no save if the asset or safe placement is unavailable.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                      openWorldHint=False, idempotentHint=False))
async def add_furniture(design_id: str, expected_revision: int,
                        item: dict | None = None,
                        instruction: str = "Add selected furniture") -> DesignResult:
    try:
        owner = auth.actor(auth.WRITE)
        def transform(old):
            chosen = item if item is not None else agent_service.select_added_furniture(
                old, instruction)
            return agent_service.revision_transform(
                old, expected_revision, instruction,
                [{"type": "add", "item": chosen}])
        row = await _work(store.mutate, design_id, owner, transform,
                          False, expected_revision)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except engine.CloudError as exc:
        if exc.code in ("FURNITURE_TYPE_REQUIRED", "FURNITURE_NOT_READY",
                        "FURNITURE_NO_FIT"):
            return {"ok": True, "status": "needs_input",
                    "reason": exc.code.lower(), "question": str(exc)[:180]}
        return _error(exc)
    except Exception as exc:
        return _error(exc)


@mcp.tool(name="remove_furniture", title="Remove furniture from a room",
          description="Permanently remove ONE named furniture or decor object from a private design revision. This changes layout and may be difficult to reverse after history expiry; requires the latest revision and OAuth permission. It does NOT delete the underlying reusable model asset.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                      openWorldHint=False, idempotentHint=False))
async def remove_furniture(design_id: str, expected_revision: int,
                           item_id: str) -> DesignResult:
    try:
        row = await _work(
            store.mutate, design_id, auth.actor(auth.WRITE),
            lambda old: agent_service.revision_transform(
                old, expected_revision, "Remove furniture " + str(item_id),
                [{"type": "remove", "item_id": item_id}]),
            False, expected_revision)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc:
        return _error(exc)


@mcp.tool(name="undo_design", title="Undo the last design change",
          description="Restore the previous saved revision of a private room design. This replaces the current state and creates a new revision; requires ownership and expected_revision to prevent overwriting concurrent changes. Cannot undo beyond retained history.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                      openWorldHint=False, idempotentHint=False))
async def undo_design(design_id: str, expected_revision: int) -> DesignResult:
    try:
        row = await _work(store.mutate, design_id, auth.actor(auth.WRITE), None, True,
                          expected_revision)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc:
        return _error(exc)


@mcp.tool(name="delete_design", title="Delete a room design",
          description="Irreversibly delete a private Interior room design and its stored revision history. Requires OAuth permission; does not delete shared catalog furniture or other designs. Use only for a clear user request to delete this design.",
          annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                      openWorldHint=False, idempotentHint=False))
async def delete_design(design_id: str) -> DeleteResult:
    try:
        await _work(store.delete, design_id, auth.actor(auth.DELETE))
        return {"ok": True, "deleted": True}
    except Exception as exc:
        return _error(exc)


@mcp.tool(name="get_scene", title="Get the completed room scene",
          description="Read the final room geometry, approved furniture placements, current revision and read-only viewer URL for a private design. Shows an interactive inline MCP Apps result card in supported Agent hosts, and still returns usable structured content without UI. Never modifies the design.",
          meta={"ui": {"resourceUri": SCENE_CARD_URI},
                "openai/toolInvocation/invoking": "Preparing room preview…",
                "openai/toolInvocation/invoked": "Room design ready"},
          annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                      openWorldHint=False, idempotentHint=True))
async def get_scene(design_id: str) -> SceneResult:
    try:
        row = await _work(store.get_for_owner, design_id, auth.actor(auth.READ))
        return agent_service.scene_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc: return _error(exc)

@mcp.resource(
    SCENE_CARD_URI,
    name="Interior interactive room result",
    title="Interior room design card",
    description="A self-contained, read-only room summary that renders inside compatible MCP Apps hosts. Interactive sketch is schematic, not a Blender GLB render.",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": True, "csp": {
        "connectDomains": [], "resourceDomains": [], "frameDomains": []
    }}},
)
def inline_design_card() -> str:
    # Keep MCP Apps HTML in the server bundle; Vercel promotes public/ files
    # to its static CDN and may omit them from the Python function.
    return (HERE / "ui" / "scene-card-v1.html").read_text(encoding="utf-8")


@asynccontextmanager
async def lifespan(app):
    # Mounted MCP sub-app lifespan is NOT started by FastAPI; without this,
    # every real Streamable HTTP request fails Task group is not initialized.
    if os.environ.get("VERCEL_ENV") == "production" and OAUTH_CONFIG is None:
        raise RuntimeError("Interior cannot start in production without a configured OAuth issuer")
    async with mcp.session_manager.run():
        async with anonymous_server.session_manager.run():
            yield

app=FastAPI(title="Interior Cloud MCP",docs_url=None,redoc_url=None,
            openapi_url=None,lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[BASE_URL] + [
        origin.strip() for origin in os.getenv("INTERIOR_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ],
    allow_methods=["GET", "POST", "OPTIONS", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "Mcp-Session-Id", "Mcp-Protocol-Version",
                   "X-Viewer-Capability", "Last-Event-ID"],
    expose_headers=["Mcp-Session-Id"],
)

@app.middleware("http")
async def bounds_and_rate(request:Request,call_next):
    if request.url.path.startswith(("/mcp", "/api/view/")):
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
                ip, "mcp-" + request.method if request.url.path.startswith("/mcp")
                else "viewer-" + request.method, 30 if request.method=="POST" else 60)
            if not allowed:
                return JSONResponse({"error":"rate limit exceeded"},status_code=429)
        except Exception:
            return JSONResponse({"error":"request temporarily unavailable"},status_code=503)
    response = await call_next(request)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

# OAuth authorization pages: Neon Auth validates the signed oauth_query,
# issues bearer tokens and owns identity. Interior only hosts user-facing
# sign-in and consent screens. No local password storage.
_AUTH_CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; "
             "base-uri 'none'; object-src 'none'; "
             "frame-ancestors 'none'; form-action 'none'")

@app.get("/auth/config", include_in_schema=False)
def public_auth_config():
    base = os.environ.get("INTERIOR_NEON_AUTH_BASE_URL", "").strip().rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".neon.tech"):
        return JSONResponse({"ok":False,"error":"AUTH_NOT_CONFIGURED"},status_code=503,
                            headers={"Cache-Control":"no-store"})
    return JSONResponse({"base_url":base},
                        headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})


def auth_html(filename: str):
    base = urlsplit(os.getenv("INTERIOR_NEON_AUTH_BASE_URL", ""))
    trusted = (
        base.scheme + "://" + base.netloc
        if base.scheme == "https" and base.hostname and base.hostname.endswith(".neon.tech")
        else "'none'"
    )
    return HTMLResponse((HERE/"ui"/filename).read_text(encoding="utf-8"),
                        headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer",
                                 "Content-Security-Policy":_AUTH_CSP + "; connect-src 'self' " + trusted,
                                 "X-Frame-Options":"DENY",
                                 "X-Robots-Tag":"noindex,nofollow"})


@app.get("/auth/login", include_in_schema=False)
def auth_login():
    return auth_html("auth-login.html")


@app.get("/auth/consent", include_in_schema=False)
def auth_consent():
    return auth_html("auth-consent.html")


@app.get("/auth/client.js", include_in_schema=False)
def auth_client_bundle():
    return FileResponse(HERE/"ui"/"auth-client.js",media_type="application/javascript",
                        headers={"Cache-Control":"public,max-age=120"})


@app.get("/auth/style.css", include_in_schema=False)
def auth_style():
    return FileResponse(HERE/"ui"/"auth-style.css",media_type="text/css",
                        headers={"Cache-Control":"public,max-age=120"})


@app.get("/")
def home():
    return HTMLResponse("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Interior · Agent-driven spaces</title><style>body{font:18px system-ui;background:#f4f1eb;color:#39342e;max-width:740px;margin:16vh auto;padding:20px}h1{font-size:3rem}</style>
<h1>Interior</h1><p>Build room scenes with an AI agent. Open the design result in a simple read-only 3D viewer.</p>
<p>MCP endpoint: <code>https://interior.world2.co/mcp</code></p>
<p>Anonymous design requires only a private per-design key. OAuth sign-in optionally allows account-bound designs; both use /mcp. Viewer links are read-only. All editing happens in your Agent.</p></html>""")

@app.get("/health")
def health():
    return {"status":"ok","engine":"bpy-free","published_assets":agent_service.capabilities()["catalog"]["published_approved_assets"],"mcp":"/mcp"}

@app.get("/api/view/{handle}")
async def authorized_view(handle: str, x_viewer_capability: str | None = Header(None)):
    if not view_access.authorize(handle, x_viewer_capability):
        return JSONResponse({"ok": False, "error": {"code": "VIEW_FORBIDDEN"}},
                            status_code=403, headers={"Cache-Control": "no-store"})
    try:
        row = await _work(store.get, handle)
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
    # browser presents the short-lived capability from the URL fragment.
    return HTMLResponse(viewer_html(),headers={
        "Cache-Control":"no-store", "Referrer-Policy":"no-referrer",
        "X-Robots-Tag":"noindex, nofollow",
    })

@app.get("/viewer.js", include_in_schema=False)
def viewer_javascript():
    return FileResponse(HERE / "public" / "viewer.js", media_type="application/javascript")

@app.get("/viewer.css", include_in_schema=False)
def viewer_stylesheet():
    return FileResponse(HERE / "public" / "viewer.css", media_type="text/css")

# Both FastMCP servers own the SAME exact /mcp path. Authenticated requests
# are handed to the independently verified OAuth server, so a malformed or
# expired Authorization header can never silently downgrade to anonymous.
_oauth_http = mcp.streamable_http_app()
_anonymous_http = anonymous_server.streamable_http_app()


async def _unified_mcp_app(scope, receive, send):
    headers = scope.get("headers") or []
    has_authorization = any(key.lower() == b"authorization" for key, _ in headers)
    target = _oauth_http if has_authorization else _anonymous_http
    await target(scope, receive, send)


@app.get("/.well-known/oauth-protected-resource", include_in_schema=False)
@app.get("/.well-known/oauth-protected-resource/mcp", include_in_schema=False)
def discover_optional_oauth():
    if OAUTH_CONFIG is None:
        return JSONResponse({"error": "oauth_not_configured"}, status_code=404)
    return JSONResponse({
        "resource": BASE_URL.rstrip("/") + "/mcp",
        "authorization_servers": [OAUTH_CONFIG.issuer],
        "bearer_methods_supported": ["header"],
    }, headers={"Cache-Control": "no-store"})


app.mount("/", _unified_mcp_app)
