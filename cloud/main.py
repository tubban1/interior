"""Interior anonymous cloud MCP: FastAPI + stateless Streamable HTTP, no Blender.

All 3D is rendered client-side. No export tool and no user GLB download.
"""
from __future__ import annotations
import asyncio
import copy
import json
import pathlib
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastmcp import FastMCP

import engine
import store

HERE = pathlib.Path(__file__).resolve().parent
BASE_URL = "https://interior.world2.co"
HTTP_MAX_BODY = 100_000

mcp = FastMCP("Interior", instructions=(
    "Anonymous, token-free Interior 3D room design. First call get_catalog and get_item_schema; "
    "call create_space with a valid space schema, then create_scene. Save the random creator secret "
    "returned at draft creation: all mutations require both handle and secret. "
    "get_scene and preview use only the handle. Only listed pre-baked parameter tiers are supported; "
    "all positions are determined from relations. No export tool or GLB download."),
    stateless_http=True, json_response=True, streamable_http_path="/mcp")

def _error(ex):
    if isinstance(ex, engine.CloudError):
        return {"ok": False, "error": ex.as_dict()}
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

@mcp.tool(name="get_catalog", description="List 31 categories and 72 forms; optionally filter by family.")
def get_catalog(family: str | None = None) -> dict:
    try: return {"ok":True,**engine.get_catalog(family)}
    except Exception as exc: return _error(exc)

@mcp.tool(name="get_item_schema", description="Get exact allowed parameter tiers and measured bounds; no size estimation.")
def get_item_schema(family: str, form: str) -> dict:
    try:return {"ok":True,**engine.get_item_schema(family,form)}
    except Exception as exc:return _error(exc)

@mcp.tool(name="preview_item", description="Return a pre-baked asset GLB URL for the browser and a single-item studio link.")
def preview_item(family: str, form: str, params: dict | None = None) -> dict:
    try:
        a=engine.find_asset(family,form,params or {})
        return {"ok":True,"asset_id":a["id"],"glb_url":a["public_url"],
                "bbox_cm":a["bbox"],"studio_url":BASE_URL+"/studio/item/"+a["id"]}
    except Exception as exc:return _error(exc)

@mcp.tool(name="create_space",description="Create an anonymous space draft. Returns random handle and one-time creator secret.")
async def create_space(params: dict) -> dict:
    try:
        layout=engine.make_space(params)
        row,secret=await _work(store.create,"space",params,{"layout":layout},params.get("id","Room"))
        return {**_create_result(row,secret),"space":layout}
    except Exception as exc:return _error(exc)

@mcp.tool(name="create_scene",description="Create an anonymous scene from a space handle or inline space, plus anchored items.")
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

@mcp.tool(name="add_item",description="Add one item; requires handle and creator secret.")
async def add_item(handle: str, secret: str, item: dict) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"add",item=item))
        return _public_record(row)
    except Exception as exc:return _error(exc)

@mcp.tool(name="edit_item",description="Update an item's exact tier or placement; requires creator secret.")
async def edit_item(handle: str, secret: str, item_id: str, changes: dict) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"edit",item_id=item_id,changes=changes))
        return _public_record(row)
    except Exception as exc:return _error(exc)

@mcp.tool(name="remove_item",description="Remove an item only if no dependent anchors remain; requires secret.")
async def remove_item(handle: str, secret: str, item_id: str) -> dict:
    try:
        row=await _work(store.mutate,handle,secret,
                        lambda prior:_mutation(prior,"remove",item_id=item_id))
        return _public_record(row)
    except Exception as exc:return _error(exc)

@mcp.tool(name="undo",description="Restore previous draft revision; requires creator secret.")
async def undo(handle: str, secret: str) -> dict:
    try: return _public_record(await _work(store.mutate,handle,secret,None,True))
    except Exception as exc:return _error(exc)

@mcp.tool(name="validate",description="Read validation and solution without mutation; handle only.")
async def validate(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        return {"ok":True,"handle":handle,"version":row["version"],
                "validation":row["validation"],
                "items":(row["solution"] or {}).get("items",[]),
                "space_validation":(row["layout"] or {}).get("validation")}
    except Exception as exc:return _error(exc)

@mcp.tool(name="get_scene",description="Read stable, fully solved scene JSON. Never includes creator secret.")
async def get_scene(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        if row["kind"]!="scene":raise engine.CloudError("NOT_A_SCENE","Handle is a space")
        return {"ok":True,"handle":handle,"version":row["version"],
                "scene":row["data"],"space":row["layout"],
                "solution":row["solution"],"validation":row["validation"],
                "studio_url":BASE_URL+"/studio/"+handle}
    except Exception as exc:return _error(exc)

@mcp.tool(name="preview",description="Return a real room schematic SVG (not a render) and browser 3D studio URL.")
async def preview(handle: str) -> dict:
    try:
        row=await _work(store.get,handle)
        svg=engine.schematic_svg(row["layout"], row["solution"] or {"items":[]},title=row["title"])
        return {"ok":True,"handle":handle,"version":row["version"],"preview_kind":"room_plan_svg",
                "svg":svg,"svg_url":BASE_URL+"/api/preview/"+handle,
                "studio_url":BASE_URL+"/studio/"+handle}
    except Exception as exc:return _error(exc)

app=FastAPI(title="Interior Cloud MCP",docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["GET","POST","OPTIONS","DELETE"],
                   allow_headers=["*"],expose_headers=["Mcp-Session-Id"])

@app.middleware("http")
async def bounds_and_rate(request:Request,call_next):
    if request.url.path.startswith("/mcp"):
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
            ip=request.headers.get("x-vercel-forwarded-for") or request.headers.get("x-forwarded-for") or request.headers.get("x-real-ip") or "unknown"
            ip=ip.split(",")[0].strip()
            allowed=await _work(store.check_rate,ip,"mcp-"+request.method,30 if request.method=="POST" else 60)
            if not allowed:
                return JSONResponse({"error":"rate limit exceeded"},status_code=429)
        except Exception:
            return JSONResponse({"error":"request temporarily unavailable"},status_code=503)
    return await call_next(request)

@app.get("/")
def home():
    return HTMLResponse("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Interior · Agent-driven spaces</title><style>body{font:18px system-ui;background:#f4f1eb;color:#39342e;max-width:740px;margin:16vh auto;padding:20px}h1{font-size:3rem}</style>
<h1>Interior</h1><p>Build room scenes with an AI agent. Browse the result in an interactive 3D studio.</p>
<p>MCP endpoint: <code>https://interior.world2.co/mcp</code></p>
<p>No account or API token required. Temporary studio drafts expire after 24 hours.</p></html>""")

@app.get("/health")
def health():
    return {"status":"ok","engine":"bpy-free","assets":len(engine.MANIFEST["assets"]),
            "forms":engine.MANIFEST["catalog_forms"],"mcp":"/mcp"}

@app.get("/api/scene/{handle}")
async def public_scene(handle: str):
    try:
        row=await _work(store.get,handle)
        return JSONResponse({"ok":True,**row},headers={"Cache-Control":"no-store"})
    except Exception as exc:
        error=_error(exc)
        return JSONResponse(error,status_code=404 if error["error"]["code"] in ("DRAFT_NOT_FOUND","INVALID_HANDLE") else 500,
                            headers={"Cache-Control":"no-store"})

@app.get("/api/assets")
def public_assets():
    return {"ok":True,"assets":[{"id":x["id"],"family":x["family"],"form":x["form"],
                                   "url":x["public_url"],"bbox":x["bbox"]}
                                  for x in engine.MANIFEST["assets"] if x.get("public_url")]}

@app.get("/api/assets/{asset_id}")
def public_asset(asset_id:str):
    try:
        a=engine.get_asset(asset_id)
        return {"ok":True,"asset_id":a["id"],"glb_url":a["public_url"],"bbox_cm":a["bbox"]}
    except Exception as exc:
        return JSONResponse(_error(exc),status_code=404)

@app.get("/api/preview/{handle}")
async def svg_preview(handle:str):
    try:
        row=await _work(store.get,handle)
        svg=engine.schematic_svg(row["layout"], row["solution"] or {"items":[]},title=row["title"])
        return Response(svg,media_type="image/svg+xml",headers={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"})
    except Exception as exc:return JSONResponse(_error(exc),status_code=404)

def studio_html():
    return (HERE/"public"/"studio.html").read_text(encoding="utf-8")

@app.get("/studio/item/{asset_id}")
def studio_item(asset_id:str):
    try:engine.get_asset(asset_id)
    except Exception:return HTMLResponse("Asset not available",status_code=404)
    return HTMLResponse(studio_html(),headers={"Cache-Control":"public, max-age=60"})

@app.get("/studio/{handle}")
async def studio_scene(handle:str):
    try:await _work(store.get,handle)
    except Exception:return HTMLResponse("Scene not found or expired",status_code=404)
    return HTMLResponse(studio_html(),headers={"Cache-Control":"no-store"})

@app.get('/studio.js',include_in_schema=False)
def studio_javascript():
    return FileResponse(HERE/'public'/'studio.js',media_type='application/javascript')

@app.get('/studio.css',include_in_schema=False)
def studio_stylesheet():
    return FileResponse(HERE/'public'/'studio.css',media_type='text/css')

# Keep FastMCP on its exact /mcp URL; do not redirect to /mcp/.
app.mount("/",mcp.streamable_http_app())
