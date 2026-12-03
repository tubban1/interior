"""Unified public MCP: one design system for Room, Home and House.

Enabled only behind INTERIOR_UNIFIED_ENABLED, with the old tool registry not
registered. One shared project store (wholehome_projects), auth/revisions and
a single 2D/3D card. Never expose a hidden V1/V2 product choice to users.
"""
from __future__ import annotations

import asyncio
import os
import pathlib
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolRequest, CallToolResult, ServerResult, ToolAnnotations, TextContent

import agent_service
import mcp_identity
import tool_auth
import catalog_discovery
import engine
import unified_design as design
from wholehome import source_guard
from wholehome.curved_geometry import CurveError
from wholehome.input_contract import UnifiedOperation, as_dict

HERE = pathlib.Path(__file__).resolve().parent
EDITOR_URI = "ui://interior/unified-editor-v1.html"
TOOL_NAMES = ["get_capabilities", "search_assets", "plan_design", "create_design", "get_design",
              "edit_design", "get_scene", "undo_design", "delete_design"]


def create_server(base_url: str, transport_security=None) -> FastMCP:
    args = {
        "stateless_http": True,
        "json_response": True,
        "streamable_http_path": "/mcp",
        "instructions": (
            "World2 Interior is ONE Room/Home/House system. Users do not need to choose "
            "internal tools or V1/V2. For arbitrary interior/spatial projects "
            "(homes, workshops, offices, shops, studios, etc.), the Agent "
            "interprets intent and forms an explicit project program with "
            "any semantic room purposes, centimetre polygons, constraints "
            "and connections to adjacent spaces or exterior. Use scope=project "
            "and schema interior.general.program.v1. This is not a fixed room "
            "or building type list. Call search_assets to discover real catalog families, "
            "published forms and availability before requesting unfamiliar furniture. "
            "Agents must actually propose geometry: "
            "do not pretend the deterministic engine generated a drawing "
            "directly from natural language. Use concept as coordinate_basis "
            "unless measurements came from the user. The server verifies "
            "WallGraph geometry, physical connections, published furniture "
            "and room/door safety. Mandatory constraints that cannot be "
            "validated go to mandatory_unverified, BLOCKING creation. "
            "Do not silently rename commercial uses to residential uses. "
            "For an entire multi-storey House use scope=house and a real "
            "interior.realworld.site.v1 site with storeys, explicit voids, "
            "structural obstacles and linked stair/lift/ramp footprint. "
            "For authored indoor spaces supply room_layout.spaces on each storey "
            "and required_features including room_topology. This verifies per-floor "
            "topology, physical partitions and explicit partition_openings, not egress. Use the returned wall id and offset_origin_cm to author openings in physical arclength. "
            "plan_design will validate genuine 3D floor and wall meshes and "
            "display the House in the SAME card, with level selection. "
            "Use facade_openings with segment index and local arclength. For authored floor furniture use search_assets exact family/form to obtain published asset_id; supply storeys[].furniture with id, room_id, asset_id, position_cm=[x,y], rotation_deg. Alternatively request auto_furniture in the brief with level_id, room_id, asset_id and count; server searches bounded valid placements, returning resolved_site or explicit failure. Choose desired furniture types through catalog discovery. For fixtures, storeys[].fixtures supports id,room_id,asset_id,mount: ceiling(position_cm,rotation_deg), surface(host_id,surface_name,position_cm,rotation_deg), wall(wall_id,offset_cm,bottom_cm) or opening(wall_id,opening_id). Wall ids are exterior_1 etc or returned partition ids. Rigid opening products require exact published bbox size and straight host; installed doors are static closed. "
            "House structural geometry can be saved in the same private "
            "project store with immutable revisions, OAuth-authenticated private owner, "
            "verified edits and undo. Saved does NOT mean fully furnished. "
            "For house_set_* operations supply exact measured structures, "
            "explicit confirm_geometry_change=true, and expected_revision. "
            "Any invalid slab, connector or mandatory ellipse fails before commit. "
            "Stair tread geometry requires explicit stair_run; a connector "
            "footprint alone never proves walkable steps. "
            "For analytic Room, Home or Project use analytic_site in the brief instead of room/home/project. Supply one storey, explicit indoor room_layout.spaces (one for Room, at least two for Home), real analytic boundaries, optional facade/partition openings and published floor furniture. Never use scope=house as a substitute for a single-floor user request. Preserve requested analytic area, level and room counts in analytic_requirements; add any mandatory constraints that cannot be verified to mandatory_unverified (blocks creation). "
            "scope=room is a convenience for one measured room; scope=home "
            "is the existing residential template planner, not the generic "
            "path. Call plan_design before create_design. An invalid result "
            "is never a finished design. No invented real measurements, "
            "unverified national building-code compliance, fake GLBs, or "
            "silent approximations of elliptical, circular, semicircular "
            "or other mandatory curved outer outlines. A user's 椭圆形 "
            "explicitly means required_outline_kind=elliptical. Always "
            "preserve mandatory shape in structured requests; if unsupported, "
            "return unsupported, not a rectangular success. A rectangle or "
            "stepped approximation needs fresh explicit user consent. "
            "Private project tools use OAuth transport identity, never credentials in arguments or URLs. "
            "Re-read latest expected_revision before edit_design. "
        ),
    }
    if transport_security is not None:
        args["transport_security"] = transport_security
    service = FastMCP("interior", **args)

    def marks(title: str, *, readonly=False, destructive=False) -> ToolAnnotations:
        return ToolAnnotations(title=title, readOnlyHint=readonly,
                               idempotentHint=readonly, destructiveHint=destructive,
                               openWorldHint=False)

    def fail(exc: Exception) -> dict[str, Any]:
        if isinstance(exc, CurveError):
            return {"ok": False, "saved": False, "status": "invalid",
                    "error": {"code": exc.code, "message": str(exc)[:200]}}
        if isinstance(exc, engine.CloudError):
            return {"ok": False, "saved": False,
                    "error": {"code": exc.code, "message": str(exc)[:180]}}
        return {"ok": False, "saved": False,
                "error": {"code": "INTERNAL_ERROR", "message": "Interior service error"}}

    async def blocking(fn, *params, **kwargs):
        return await asyncio.to_thread(fn, *params, **kwargs)

    @service.resource(
        EDITOR_URI, name="Interior unified Room / Home / House editor",
        description="One Interior editor for Room, Home, and verified multi-storey House geometry",
        mime_type="text/html;profile=mcp-app",
        meta={"ui": {"prefersBorder": True,
                     "csp": {"connectDomains": [
                         "https://interior.world2.co",
                         "https://vlwyg51hasygvszb.public.blob.vercel-storage.com"],
                         "resourceDomains": [
                             "https://interior.world2.co",
                             "https://vlwyg51hasygvszb.public.blob.vercel-storage.com"],
                         "frameDomains": []}}})
    def unified_editor() -> str:
        # Reuse the existing (vetted) 3D editor; do not fork its rendering core.
        from wholehome.ui_runtime import editor_html
        def rewrite(html):
            for old, new in (('"get_home_scene"', '"get_scene"'),
                             ('"get_home"', '"get_design"'),
                             ('"edit_home"', '"edit_design"'),
                             ('"undo_home"', '"undo_design"')):
                html = html.replace(old, new)
            # The host attaches OAuth bearer credentials to tool calls; widget never handles tokens or keys.
            html = html.replace('projectId=null,key=null,','projectId=null,')
            html = html.replace('&&key','').replace(' && key','').replace('||!key','')
            html = html.replace('if(projectId && projectId!==r.project_id)key=null;','')
            html = html.replace('projectId=null;key=null;','projectId=null;')
            html = html.replace('if(r.project_key&&r.project_id){projectId=r.project_id;key=r.project_key;void refresh();return;}', 'if(r.saved===true && r.project_id && !r.schema){projectId=r.project_id;void refresh();return;}')
            html = html.replace('if(a?.project_id&&a?.project_key){','if(a?.project_id){').replace('projectId=a.project_id;key=a.project_key;','projectId=a.project_id;')
            html = html.replace(',project_key:key','')
            html = html.replace('Private credentials stay out of links.','Private projects require your signed-in account.').replace('私有密钥不会进入分享链接','私有项目由已登录账号保护')
            if 'project_key' in html or 'key=null' in html:
                raise RuntimeError('Private key references in unified editor')
            return html.replace("Interior Whole-home", "Interior Design").replace(
                "INTERIOR · VERIFIED WHOLE-HOME", "INTERIOR · VERIFIED DESIGN")
        return editor_html(rewrite)

    @service.tool(
        name="get_capabilities", title="Interior design and published asset capabilities",
        description="Room, Home and House share the same project, editor, tools and revision store. Automatically choose scope from ordinary user language; no version names required. Read-only.",
        annotations=marks("Interior capabilities", readonly=True))
    def get_capabilities() -> dict[str, Any]:
        source = agent_service.compact_capabilities()
        from wholehome import realworld_profile, curved_geometry
        return {
            "ok": True, "version": "interior-unified",
            "tools": TOOL_NAMES,
            "scopes": {
                "room": {"dimension_basis": "clear_internal_cm for rectangular brief; analytic envelope basis for analytic_site",
                         "analytic_site": "one floor, one authored room",
                         "room_types": ["living", "dining", "bedroom", "study", "multi_use"]},
                "home": {"mode": "residential topology planner or single-floor authored analytic_site"},
                "house": {
                    "mode": "real multi-storey architectural geometry with private save/edit/undo",
                    "input_schema": "interior.realworld.site.v1",
                    "renderer": "same native Interior card; level selector and 2D/3D",
                    "verified": ["analytic boundaries", "floor meshes with voids",
                                 "real exterior walls", "verified vertical connector footprints",
                                 "optional authored per-floor rooms, partitions, openings and usable areas",
                                 "authored or automatically placed requested floor furniture using exact published GLBs and checked bounds", "explicit straight-wall, ceiling, measured top-surface and opening fixture attachments"],
                    "not_verified": ["3D stair walking without explicit verified stair_run",
                                     "room egress", "working door hardware or installation certification", "unconstrained automatic furnishing",
                                     "building-code compliance"],
                    "saved": True,
                    "storage": "same private wholehome_projects with revisions and undo",
                },
                "project": {
                    "domain": "open semantic purposes, no room-type whitelist",
                    "agent_input": "interior.general.program.v1",
                    "requires": ["space polygons in centimetres",
                                 "space purposes", "typed spatial connections"],
                    "provenance": "concept unless user supplies measurements",
                    "verified": ["shared walls", "area", "door clearances",
                                 "published furniture", "circulation where requested"],
                },
            },
            "workflow": "get_capabilities -> plan_design -> user selects -> create_design -> get_scene",
            "storage": "one project/revision store; no new legacy V1 drafts",
            "auto_routing": {
                "arbitrary_spatial_project": "project",
                "whole_multilevel_building": "house",
                "single_existing_room": "room",
                "residential_preset_optional": "home",
                "user_needs_tool_names": False,
            },
            "unsupported": ["unconstrained automatic design, unsupported mounting anchors and full stair-code compliance",
                             "automatic curved Room/Home layout without an authored analytic_site",
                             "text-only geometry generation inside deterministic core",
                             "national building-code certification",
                             "unpublished GLB assets", "unverified mandatory constraints"],
            "catalog": source.get("catalog", {}),
            "asset_discovery": "search_assets",
            "analytic_site_contract": {
                "brief_fields": "house for multi-level House; analytic_site for one-floor Room/Home/Project; analytic_requirements preserves user constraints; auto_furniture resolves selected published floor assets",
                "site_schema": realworld_profile.SCHEMA,
                "boundary_schema": curved_geometry.SCHEMA,
                "units": "centimetres and degrees; m2 for area",
                "site_fields": ["schema","jurisdiction","required_features","storeys","vertical_connections"],
                "jurisdiction": {"country": "ISO country code or null", "locality": "optional declared locality"},
                "boundary_fields": ["schema","coordinate_basis","segments"],
                "coordinate_basis": ["concept","user_measured"],
                "segments": {"line":["start_cm","end_cm"],"circle_arc":["center_cm","radius_cm","start_deg","sweep_deg","rotation_deg (optional)"],"ellipse_arc":["center_cm","radius_x_cm","radius_y_cm","start_deg","sweep_deg","rotation_deg (optional)"]},
                "boundary_rule": "Each segment has kind and closes exactly into a non-self-intersecting analytic loop; signed sweep, common centimetre coordinates.",
                "storey_required": ["id","elevation_cm","clear_height_cm","envelope"],
                "storey_optional": ["voids","fixed_obstacles","room_layout","facade_openings","furniture","fixtures"],
                "space_fields": ["id","purpose","category=indoor","boundary"],
                "room_layout": ["spaces","wall_thickness_cm (optional)","partition_openings (optional)"],
                "room_rule": "Room boundaries tile the entire shell; one room for Room, >=2 for Home. Declare matching analytic seams; voids/obstacles separately.",
                "facade_opening_fields": ["id","segment_index","kind","offset_cm","width_cm","height_cm","sill_cm"],
                "partition_opening_fields": ["id","wall_id","kind","offset_cm","width_cm","height_cm","sill_cm"],
                "opening_rule": "Offsets use physical arclength in cm from the authored facade segment start or returned partition offset_origin_cm. Plan first to discover partition IDs. Door/arch passage requires width >=75 and zero sill.",
                "auto_furniture_fields": ["level_id","room_id","asset_id","count"],
                "connector_fields": ["id","kind","from","to","footprint","from_landing_cm","to_landing_cm","stair_run (optional)"],
                "required_features": sorted(realworld_profile._SUPPORTED),
                "limits": "Up to 12 storeys, 24 rooms per storey, 40 floor placements and 40 fixtures per storey, 120 total published models; all must pass geometry and placement gates.",
            },
        }

    @service.tool(
        name="search_assets", title="Find Interior furniture and model availability",
        description="Search the bounded Interior catalog by natural-language furniture or fixture name before planning or editing. Returns up to eight matching families and their availability; native_source or design_only does not mean a published GLB. Optional family and form together return the exact parameter contract. Read-only; does not browse the public internet.",
        annotations=marks("Find Interior assets", readonly=True))
    def search_assets(query: str = "", limit: int = 8, offset: int = 0,
                      family: str | None = None, form: str | None = None) -> dict[str, Any]:
        try:
            if form is not None and family is None:
                raise ValueError("Form requires family")
            if family is not None:
                if query or limit != 8 or (form is not None and offset != 0):
                    raise ValueError("Choose query search, family page or exact form, not a mixture")
                result = (catalog_discovery.form(family, form) if form is not None
                          else catalog_discovery.family(family, offset))
                if form is not None:
                    published = [a for a in engine.TIERS.get((family, form), []) if a.get("reviewed") is True and a.get("public_url")]
                    result["available_assets"] = [{"asset_id":a["id"], "params":a["params"], "bbox_cm":a["bbox"], "mount":a.get("mount"), "support_surfaces":a.get("metadata",{}).get("support_surfaces",[]), "clearance_cm":a.get("metadata",{}).get("clearance_cm",{})} for a in published[:12]]
                    result["available_asset_count"] = len(published)

            else:
                result = catalog_discovery.search(query, limit, offset)
            return {**result, "ok": True}
        except ValueError as exc:
            return {"ok": False, "error": {"code": "INVALID_ASSET_QUERY", "message": str(exc)[:160]}}
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="plan_design", title="Plan any agent-specified interior spatial program",
        description="Read-only Room/Home/House planning in one Interior UI. For House supply scope=house and house.schema=interior.realworld.site.v1 with real storey elevations, analytic envelopes, voids and explicit stair/lift/ramp connectors. House returns geometry-only preview (no invented models, save or construction certification). For arbitrary single-level uses supply scope=project. Mandatory curved/elliptical constraints must remain explicit. Never substitute a rectangle.",
        meta={"ui": {"resourceUri": EDITOR_URI}},
        annotations=marks("Plan design", readonly=True))
    async def plan_design(brief: design.UnifiedDesignBrief) -> dict[str, Any]:
        try:
            return await blocking(design.plan_design, brief)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="create_design", title="Create a private Interior project",
        description="Create a private Room, Home or House in the SAME revision store after geometry validation. House stores architecture, per-level checks and undo but is not a furnished/code-certified building. OAuth required; private owner identity is verified by the server.",
        meta={"ui": {"resourceUri": EDITOR_URI}},
        annotations=marks("Create Interior project"))
    async def create_design(brief: design.UnifiedDesignBrief, title: str = "",
                            rank: int = 1, retry_token: str | None = None) -> dict[str, Any]:
        try:
            # Identity and network provenance ONLY from trusted middleware.
            owner = mcp_identity.require_owner()
            network_hash = source_guard.require_network_for_creation()
            return await blocking(design.create_design, brief, title, rank, retry_token, network_hash, owner_id=owner)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_design", title="Read a private Interior project",
                  description="Return a private Room, Home, Project or House plus current revision; OAuth required.",
                  annotations=marks("Get Interior project", readonly=True))
    async def get_design(project_id: str) -> dict[str, Any]:
        try:
            return await blocking(design.get_design, project_id, mcp_identity.require_owner())
        except Exception as exc:
            return fail(exc)

    @service.tool(name="edit_design", title="Edit room, furniture, walls or openings",
                  description="Revision-checked edits. Rectilinear Room/Home/Project use audited item/WallGraph operations. Analytic Room/Home/Project and House use house_set_level_elevation/envelope/voids/fixed_obstacles, house_set_room_layout, house_set_facade_openings, house_set_furniture, house_set_fixtures or house_set/remove_vertical_connection or house_set/remove_stair_run. All House edits require explicit confirm_geometry_change=true and revalidate the whole building plus cross-level connectors; no fake furniture.",
                  annotations=marks("Edit Interior project", destructive=True))
    async def edit_design(project_id: str, expected_revision: int,
                          operation: UnifiedOperation, retry_token: str | None = None) -> dict[str, Any]:
        try:
            return await blocking(design.edit_design, project_id, mcp_identity.require_owner(), expected_revision, as_dict(operation), retry_token)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_scene", title="Open the unified interactive 2D/3D editor",
                  description="Open the single native Interior card: Room/Home with audited published GLBs or House with actual multi-level architectural geometry (no invented furniture or stair-code compliance).",
                  meta={"ui": {"resourceUri": EDITOR_URI}},
                  annotations=marks("Open Interior editor", readonly=True))
    async def get_scene(project_id: str) -> dict[str, Any]:
        try:
            return await blocking(design.get_scene, project_id, mcp_identity.require_owner())
        except Exception as exc:
            return fail(exc)

    @service.tool(name="undo_design", title="Undo latest design change",
                  description="Undo appends a new immutable revision for Room, Home, Project or House; requires exact expected_revision and OAuth authorization.",
                  annotations=marks("Undo Interior edit", destructive=True))
    async def undo_design(project_id: str, expected_revision: int,
                          retry_token: str | None = None) -> dict[str, Any]:
        try:
            return await blocking(design.undo_design, project_id, mcp_identity.require_owner(), expected_revision, retry_token)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="delete_design", title="Permanently delete private Interior project",
                  description="Delete a private Room, Home, Project or House and its revisions irreversibly.",
                  annotations=marks("Delete Interior project", destructive=True))
    async def delete_design(project_id: str) -> dict[str, Any]:
        try:
            return await blocking(design.delete_design, project_id, mcp_identity.require_owner())
        except Exception as exc:
            return fail(exc)

    @service.resource("interior://catalog/search/{query}", name="Verified Interior catalog search",
                      description="Discover approved furniture without loading full catalogue",
                      mime_type="application/json")
    def catalog_search(query: str) -> str:
        import json
        try:
            return json.dumps(catalog_discovery.search(query), ensure_ascii=False)
        except Exception:
            return json.dumps({"ok": False, "error": {"code": "CATALOG_SEARCH_FAILED"}})

    original_call = service._mcp_server.request_handlers[CallToolRequest]

    async def signal_tool_failure(request):
        name=request.params.name
        if name in TOOL_NAMES and name not in mcp_identity.PUBLIC_TOOLS and mcp_identity.current() is None:
            return ServerResult(CallToolResult(isError=True,content=[TextContent(type="text",text='Sign in to Interior to access private projects.')],structuredContent={"ok":False,"error":{"code":"AUTH_REQUIRED","message":"Sign in to Interior to access private projects"}},_meta={"mcp/www_authenticate":[mcp_identity.challenge(base_url)]}))
        response = await original_call(request)
        result = getattr(response, "root", response)
        if (isinstance(result, CallToolResult) and
                isinstance(result.structuredContent, dict) and
                result.structuredContent.get("ok") is False):
            return ServerResult(result.model_copy(update={"isError": True}))
        return response

    service._mcp_server.request_handlers[CallToolRequest] = signal_tool_failure
    tool_auth.annotate_tool_list(service, lambda name: tool_auth.NOAUTH_ONLY if name in mcp_identity.PUBLIC_TOOLS else [{"type":"oauth2","scopes":mcp_identity.SCOPES}])
    return service
