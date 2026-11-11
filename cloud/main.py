"""Interior anonymous cloud MCP: FastAPI + stateless Streamable HTTP, no Blender.

All 3D is rendered client-side. No export tool and no user GLB download.
"""
from __future__ import annotations
import asyncio
import copy
import json
import pathlib
import os
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Header
from fastapi.responses import HTMLResponse, JSONResponse, Response, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from urllib.parse import urlsplit

import engine
import store
import agent_service
import view_access

HERE = pathlib.Path(__file__).resolve().parent
BASE_URL = os.getenv("INTERIOR_PUBLIC_BASE_URL") or ("https://" + os.environ["VERCEL_URL"] if os.getenv("VERCEL_URL") else "http://127.0.0.1:8000")
HTTP_MAX_BODY = 100_000

mcp = FastMCP("Interior", instructions=(
    "Interior is an agent-first room design service. Available tools: "
    "get_capabilities, create_design, get_design, refine_design, get_scene. "
    "Use a structured space measured in centimetres; request missing dimensions instead of guessing. "
    "The server alone validates layouts and QA-approved assets. "
    "Keep the one-time creator_secret private; it is required for reads and edits. "
    "Viewer URLs are short-lived and read-only. No GLB export or download tool."),
    stateless_http=True, json_response=True, streamable_http_path="/mcp",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["localhost:*", "127.0.0.1:*", "[::1]:*",
                       "interior.world2.co", urlsplit(BASE_URL).netloc],
        allowed_origins=["http://localhost:*", "http://127.0.0.1:*",
                         "https://interior.world2.co", BASE_URL],
    ))

def _error(ex):
    if isinstance(ex, engine.CloudError):
        # Do NOT expose available_tiers, private asset IDs, raw DB/solver
        # references or a full catalog as part of a validation failure.
        return {"ok": False, "error": {"code":ex.code,"message":str(ex)[:180]}}
    # No user input, stack trace, DB URL or provider credentials in response.
    return {"ok": False, "error": {"code":"INTERNAL_ERROR","message":"Interior service error"}}

def _public_record(row):
    return {"ok": True, "handle": row["handle"], "kind": row["kind"], "version": row["version"],
            "expires_at": row["expires_at"], "studio_url": BASE_URL+"/studio/"+row["handle"],
            "validation": row["validation"]}

def _create_result(row, secret):
    return {**_public_record(row), "secret": secret,
            "creator_note": "Store this secret privately. It will not appear in share links; all edits require it."}

async def _work(fn, *args, **kwargs):
    return await asyncio.to_thread(fn,*args,**kwargs)

def get_catalog(family: str | None = None) -> dict:
    try: return {"ok":True,**engine.get_catalog(family)}
    except Exception as exc: return _error(exc)

def get_item_schema(family: str, form: str) -> dict:
    try:return {"ok":True,**engine.get_item_schema(family,form)}
    except Exception as exc:return _error(exc)

def preview_item(family: str, form: str, params: dict | None = None) -> dict:
    try:
        a=engine.find_asset(family,form,params or {})
        return {"ok":True,"asset_id":a["id"],"glb_url":a["public_url"],
                "bbox_cm":a["bbox"],"studio_url":BASE_URL+"/studio/item/"+a["id"]}
    except Exception as exc:return _error(exc)

async def create_space(params: dict) -> dict:
    try:
        layout=engine.make_space(params)
        row,secret=await _work(store.create,"space",params,{"layout":layout},params.get("id","Room"))
        return {**_create_result(row,secret),"space":layout}
    except Exception as exc:return _error(exc)

async def create_scene(space: str | dict, items: list[dict], intent: dict | None = None, scene_id: str | None = None) -> dict:
    try:
        if isinstance(space,str):
            space_draft=await _work(store.get,space)
            if space_draft["kind"]!="space":
                raise engine.CloudError("NOT_A_SPACE","Provided handle is not a space draft")
            params=space_draft["data"]
        else: params=space
        content={"version":"1.0","id":engine.safe_id(scene_id or ("scene_"+uuid.uuid4().hex[:12])),
                 "space":copy.deepcopy(params),"items":copy.deepcopy(items),
                 "intent":copy.deepcopy(intent or {})}
        compiled=engine.compile_scene(content)
        row,secret=await _work(store.create,"scene",content,compiled,content["id"])
        return {**_create_result(row,secret),"scene_id":content["id"],
                "items":compiled["solution"].get("items",[])}
    except Exception as exc:return _error(exc)

def _mutation(row, operation, item_id=None, item=None, changes=None):
    if row["kind"]!="scene":
        raise engine.CloudError("NOT_A_SCENE","This handle points to a space draft")
    scene=copy.deepcopy(row["data"])
    existing=scene["items"]
    if operation=="add":
        engine.safe_id(item.get("id"))
        if any(x["id"]==item["id"] for x in existing):
            raise engine.CloudError("ITEM_EXISTS","Duplicate item ID")
        existing.append(copy.deepcopy(item))
        changed=item["id"]
    elif operation=="edit":
        changed=engine.safe_id(item_id)
        found=next((x for x in existing if x["id"]==changed),None)
        if not found:raise engine.CloudError("UNKNOWN_ITEM","No item with this ID")
        if not isinstance(changes,dict) or set(changes)-{"params","place","rotation","form","family"}:
            raise engine.CloudError("INVALID_CHANGES","Only params/place/rotation/form/family are editable")
        engine.reject_coordinates(changes)
        for key,value in changes.items():
            if key in ("params","place") and isinstance(value,dict):
                found.setdefault(key,{}).update(copy.deepcopy(value))
            else: found[key]=copy.deepcopy(value)
    elif operation=="remove":
        changed=engine.safe_id(item_id)
        if not any(x["id"]==changed for x in existing):
            raise engine.CloudError("UNKNOWN_ITEM","No item with this ID")
        dependents=[x["id"] for x in existing if x["id"]!=changed and changed in engine.dependencies(x)]
        if dependents:
            raise engine.CloudError("ITEM_HAS_DEPENDENTS","Reanchor dependent items first",reference=dependents)
        scene["items"]=[x for x in existing if x["id"]!=changed]
    else:
        raise engine.CloudError("INVALID_OPERATION","Unsupported edit operation")
    return scene,engine.compile_scene(scene),changed

async def add_item(handle: str, secret: str, item: dict) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"add",item=item))
        return _public_record(row)
    except Exception as exc:return _error(exc)

async def edit_item(handle: str, secret: str, item_id: str, changes: dict) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"edit",item_id=item_id,changes=changes))
        return _public_record(row)
    except Exception as exc:return _error(exc)

async def remove_item(handle: str, secret: str, item_id: str) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"remove",item_id=item_id))
        return _public_record(row)
    except Exception as exc:return _error(exc)

async def undo(handle: str, secret: str) -> dict:
    try: return _public_record(await _work(store.mutate,handle,secret,None,True))
    except Exception as exc:return _error(exc)

async def validate(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        return {"ok":True,"handle":handle,"version":row["version"],
                "validation":row["validation"],
                "items":(row["solution"] or {}).get("items",[]),
                "space_validation":(row["layout"] or {}).get("validation")}
    except Exception as exc:return _error(exc)

async def _legacy_get_scene(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        if row["kind"]!="scene":raise engine.CloudError("NOT_A_SCENE","Handle is a space")
        return {"ok":True,"handle":handle,"version":row["version"],
                "scene":row["data"],"space":row["layout"],
                "solution":row["solution"],"validation":row["validation"],
                "studio_url":BASE_URL+"/studio/"+handle}
    except Exception as exc:return _error(exc)

async def preview(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        svg=engine.schematic_svg(row["layout"], row["solution"] or {"items":[]},title=row["title"])
        return {"ok":True,"handle":handle,"version":row["version"],"preview_kind":"room_plan_svg",
                "svg":svg,"svg_url":BASE_URL+"/api/preview/"+handle,
                "studio_url":BASE_URL+"/studio/"+handle}
    except Exception as exc:return _error(exc)


@mcp.tool(name="get_capabilities", description="Discover Interior's supported inputs and public capabilities.")
def get_capabilities() -> dict:
    try: return agent_service.capabilities()
    except Exception as exc: return _error(exc)

@mcp.tool(name="create_design", description="Create a private design from a request and measured space. Missing dimensions yield needs_input.")
async def create_design(request: str, goal: str = "new_design",
                        space: dict | None = None, items: list[dict] | None = None,
                        media_refs: list[str] | None = None,
                        allow_empty_room: bool = False) -> dict:
    try:
        prepared = agent_service.prepare_design(request, goal, space, items,
                                                media_refs, allow_empty_room)
        if prepared["status"] != "ready" or not prepared["ok"]:
            return prepared
        # Never persist a scene the browser cannot view; the secret must be
        # configured before any write can happen in a deployed environment.
        if view_access.url("imd_" + "0"*32, BASE_URL) is None:
            raise engine.CloudError("VIEW_NOT_CONFIGURED",
                                    "Read-only viewer is not configured")
        row, secret = await _work(store.create, "scene", prepared["data"],
                                  prepared["compiled"], prepared["data"]["space"]["id"])
        result = agent_service.design_projection(row, view_access.url(row["handle"], BASE_URL))
        result["creator_secret"] = secret
        result["creator_note"] = "Save privately; required for get_design, refine_design and get_scene."
        return result
    except Exception as exc: return _error(exc)

@mcp.tool(name="get_design", description="Get private design status and a temporary viewer URL using the creator secret.")
async def get_design(design_id: str, creator_secret: str) -> dict:
    try:
        row = await _work(store.get_for_creator, design_id, creator_secret)
        if row["kind"] != "scene":
            raise engine.CloudError("NOT_A_SCENE", "Design ID is not a scene")
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc: return _error(exc)

@mcp.tool(name="refine_design", description="Modify a design with checked revision and structured changes. Without changes returns needs_input.")
async def refine_design(design_id: str, creator_secret: str, expected_revision: int,
                        instruction: str, operations: list[dict] | None = None) -> dict:
    try:
        agent_service._valid_request(instruction)
        if not operations:
            # Even a non-mutating request must prove read access to this
            # design before returning further instructions.
            await _work(store.get_for_creator, design_id, creator_secret)
            return {"ok": True, "status": "needs_input",
                    "reason": "structured_operations_required",
                    "question": "Which item should change, and what are the requested parameters?",
                    "allowed_operations": ["set_intent", "add", "edit", "remove", "undo"]}
        if operations == [{"type": "undo"}]:
            row = await _work(store.mutate, design_id, creator_secret, None, True,
                              expected_revision)
        else:
            row = await _work(store.mutate, design_id, creator_secret,
                              lambda old: agent_service.revision_transform(
                                  old, expected_revision, instruction, operations),
                              False, expected_revision)
        return agent_service.design_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc: return _error(exc)

@mcp.tool(name="get_scene", description="Get the final minimal scene summary; creator secret required.")
async def get_scene(design_id: str, creator_secret: str) -> dict:
    try:
        row = await _work(store.get_for_creator, design_id, creator_secret)
        if row["kind"] != "scene":
            raise engine.CloudError("NOT_A_SCENE", "Design ID is not a scene")
        return agent_service.scene_projection(row, view_access.url(design_id, BASE_URL))
    except Exception as exc: return _error(exc)

@asynccontextmanager
async def lifespan(app):
    # Mounted MCP sub-app lifespan is NOT started by FastAPI; without this,
    # every real Streamable HTTP request fails Task group is not initialized.
    async with mcp.session_manager.run():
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
    if request.url.path.startswith(("/mcp", "/api/view/", "/api/preview/")):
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
            allowed=await _work(store.check_rate,ip,"mcp-"+request.method,30 if request.method=="POST" else 60)
            if not allowed:
                return JSONResponse({"error":"rate limit exceeded"},status_code=429)
        except Exception:
            return JSONResponse({"error":"request temporarily unavailable"},status_code=503)
    response = await call_next(request)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.get("/")
def home():
    return HTMLResponse("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Interior · Agent-driven spaces</title><style>body{font:18px system-ui;background:#f4f1eb;color:#39342e;max-width:740px;margin:16vh auto;padding:20px}h1{font-size:3rem}</style>
<h1>Interior</h1><p>Build room scenes with an AI agent. Browse the result in an interactive 3D studio.</p>
<p>MCP endpoint: <code>https://interior.world2.co/mcp</code></p>
<p>No account or API token required. Temporary studio drafts expire after 24 hours.</p></html>""")

@app.get("/health")
def health():
    return {"status":"ok","engine":"bpy-free","published_assets":agent_service.capabilities()["catalog"]["published_approved_assets"],"mcp":"/mcp"}

@app.get("/api/scene/{handle}")
async def legacy_public_scene(handle: str):
    return JSONResponse({"ok": False, "error": {"code": "VIEW_AUTH_REQUIRED"}},
                        status_code=403, headers={"Cache-Control": "no-store"})

@app.get("/api/view/{handle}")
async def authorized_view(handle: str, x_viewer_capability: str | None = Header(None)):
    if not view_access.authorize(handle, x_viewer_capability):
        return JSONResponse({"ok": False, "error": {"code": "VIEW_FORBIDDEN"}},
                            status_code=403, headers={"Cache-Control": "no-store"})
    try:
        row = await _work(store.get, handle)
        if row["kind"] != "scene":
            raise engine.CloudError("NOT_A_SCENE", "Not a scene")
        return JSONResponse(agent_service.render_projection(row),
                            headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})
    except Exception:
        return JSONResponse({"ok": False, "error": {"code": "SCENE_UNAVAILABLE"}},
                            status_code=404, headers={"Cache-Control":"no-store"})

@app.get("/api/assets")
def public_assets():
    return {"ok": True, "published_approved_count":
            agent_service.capabilities()["catalog"]["published_approved_assets"]}

@app.get("/api/assets/{asset_id}")
def public_asset(asset_id:str):
    # Asset references are scoped to the authorized scene renderer, never
    # individually enumerated through a public asset-ID-to-GLB resolver.
    return JSONResponse({"ok":False,"error":{"code":"ASSET_ACCESS_DENIED"}},status_code=404)

@app.get("/api/preview/{handle}")
async def svg_preview(handle: str, x_viewer_capability: str | None = Header(None)):
    if not view_access.authorize(handle, x_viewer_capability):
        return JSONResponse({"ok": False, "error": {"code": "VIEW_FORBIDDEN"}},
                            status_code=403, headers={"Cache-Control":"no-store"})
    try:
        row = await _work(store.get, handle)
        svg = engine.schematic_svg(row["layout"],row["solution"] or {"items":[]},
                                  title=row["title"])
        return Response(svg,media_type="image/svg+xml",
                        headers={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"})
    except Exception:
        return JSONResponse({"ok":False,"error":{"code":"SCENE_UNAVAILABLE"}},
                            status_code=404)

def studio_html():
    return (HERE/"public"/"studio.html").read_text(encoding="utf-8")

@app.get("/studio/item/{asset_id}")
def studio_item(asset_id:str):
    return HTMLResponse("Use your Agent's scene result link.",status_code=404)

@app.get("/studio/{handle}")
async def legacy_studio_scene(handle: str):
    return HTMLResponse("Use a fresh read-only viewer link from your Agent.",
                        status_code=410, headers={"Cache-Control":"no-store"})

@app.get("/view/{handle}")
def viewer_shell(handle: str):
    # The HTML shell is public; actual design data is withheld until the
    # browser presents the short-lived capability from the URL fragment.
    return HTMLResponse(studio_html(),headers={
        "Cache-Control":"no-store", "Referrer-Policy":"no-referrer",
        "X-Robots-Tag":"noindex, nofollow",
    })

@app.get('/studio.js',include_in_schema=False)
def studio_javascript():
    return FileResponse(HERE/'public'/'studio.js',media_type='application/javascript')

@app.get('/studio.css',include_in_schema=False)
def studio_stylesheet():
    return FileResponse(HERE/'public'/'studio.css',media_type='text/css')

# Keep FastMCP on its exact /mcp URL; do not redirect to /mcp/.
app.mount("/",mcp.streamable_http_app())
