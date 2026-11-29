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
from mcp.types import CallToolRequest, CallToolResult, ServerResult, ToolAnnotations

import agent_service
import catalog_discovery
import engine
import unified_design as design
from wholehome import source_guard
from wholehome.curved_geometry import CurveError
from wholehome.input_contract import HomeOperation, as_dict

HERE = pathlib.Path(__file__).resolve().parent
EDITOR_URI = "ui://interior/unified-editor-v1.html"
TOOL_NAMES = ["get_capabilities", "plan_design", "create_design", "get_design",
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
            "or building type list. Agents must actually propose geometry: "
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
            "plan_design will validate genuine 3D floor and wall meshes and "
            "display the House in the SAME card, with level selection. "
            "House persists as a PRIVATE GEOMETRY-ONLY DRAFT using the SAME "
            "revision/undo store, never a completed, code-certified House. "
            "create_design, edit_design, get_scene and undo_design support "
            "House source geometry with exact storey/connector operations; "
            "Only source-verified straight stair flights can be drawn/traversed; "
            "switchback/spiral stairs, fittings and finished rooms are missing. "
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
            "Keep project_key secret; never place it in narrative or URLs. "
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

    async def blocking(fn, *params):
        return await asyncio.to_thread(fn, *params)

    @service.resource(
        EDITOR_URI, name="Interior unified Room / Home / House editor",
        description="One Interior editor for Room, Home, and verified multi-storey House geometry",
        mime_type="text/html;profile=mcp-app",
        meta={"ui": {"prefersBorder": True,
                     "csp": {"connectDomains": [
                         "https://interior.world2.co",
                         "https://vlwyg51hasygvszb.public.blob.vercel-storage.com"],
                         "resourceDomains": [
                             "https://cdn.jsdelivr.net",
                             "https://interior.world2.co",
                             "https://vlwyg51hasygvszb.public.blob.vercel-storage.com"],
                         "frameDomains": []}}})
    def unified_editor() -> str:
        # Reuse the existing (vetted) 3D editor; do not fork its rendering core.
        from wholehome.ui_runtime import editor_html
        html = editor_html()
        for old, new in (('"get_home_scene"', '"get_scene"'),
                         ('"get_home"', '"get_design"'),
                         ('"edit_home"', '"edit_design"'),
                         ('"undo_home"', '"undo_design"')):
            html = html.replace(old, new)
        return html.replace("Interior Whole-home", "Interior Design").replace(
            "INTERIOR · VERIFIED WHOLE-HOME", "INTERIOR · VERIFIED DESIGN")

    @service.tool(
        name="get_capabilities", title="Interior design and published asset capabilities",
        description="One-room and whole-home design share the same project, editor, tools and revision store. Automatically choose scope from ordinary user language; no version names required. Read-only.",
        annotations=marks("Interior capabilities", readonly=True))
    def get_capabilities() -> dict[str, Any]:
        source = agent_service.compact_capabilities()
        return {
            "ok": True, "version": "interior-unified",
            "tools": TOOL_NAMES,
            "scopes": {
                "room": {"dimension_basis": "clear_internal_cm",
                         "room_types": ["living", "dining", "bedroom", "study", "multi_use"]},
                "home": {"mode": "legacy residential automatic topology planner"},
                "house": {
                    "mode": "private revisioned real multi-storey geometry draft",
                    "input_schema": "interior.realworld.site.v1",
                    "renderer": "same native Interior card; level selector and 2D/3D",
                    "verified": ["analytic boundaries", "floor meshes with voids",
                                 "real walls", "verified vertical connector footprints"],
                    "not_verified": ["spiral/switchback stairs and lift traversal",
                                     "door/window placement", "full-house furniture GLBs",
                                     "regional building-code compliance"],
                    "saved": True,
                    "saved_scope": "geometry-only building source; not a finished 3D building",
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
            "unsupported": ["full multi-level House 3D stair traversal and code certification",
                             "curved Room/Home persistence; House geometry preview is supported",
                             "text-only geometry generation inside deterministic core",
                             "national building-code certification",
                             "unpublished GLB assets", "unverified mandatory constraints"],
            "catalog": source.get("catalog", {}),
            "asset_discovery": "interior://catalog/search/{query}",
        }

    @service.tool(
        name="plan_design", title="Plan any agent-specified interior spatial program",
        description="Read-only Room/Home/House planning in one Interior UI. For House supply scope=house and house.schema=interior.realworld.site.v1 with real storey elevations, analytic envelopes, voids and explicit stair/lift/ramp connectors. A valid source may include stair_geometry: explicit straight flight path, width and riser_count, validated against upper slab and structural cores. Planning returns geometry-only preview, not a finished building or certification. Mandatory curved/elliptical constraints must remain explicit; never substitute a rectangle.",
        meta={"ui": {"resourceUri": EDITOR_URI}},
        annotations=marks("Plan design", readonly=True))
    async def plan_design(brief: design.UnifiedDesignBrief) -> dict[str, Any]:
        try:
            return await blocking(design.plan_design, brief)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="create_design", title="Create a private Interior project",
        description="Create private revisioned Room/Home/House drafts in ONE existing store after verified plan_design. House stores audited architectural geometry only, NOT furnished/certified finished House. Never invent fixtures or leak project_key.",
        meta={"ui": {"resourceUri": EDITOR_URI}},
        annotations=marks("Create Interior project"))
    async def create_design(brief: design.UnifiedDesignBrief, title: str = "",
                            rank: int = 1, retry_token: str | None = None) -> dict[str, Any]:
        try:
            # Identity and network provenance ONLY from trusted middleware.
            source_hash = source_guard.require_for_creation()
            network_hash = source_guard.require_network_for_creation()
            return await blocking(design.create_design, brief, title, rank,
                                  retry_token, source_hash, network_hash, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_design", title="Read a private Interior project",
                  description="Return a single room or entire home plus current revision; keep project_key private.",
                  annotations=marks("Get Interior project", readonly=True))
    async def get_design(project_id: str, project_key: str) -> dict[str, Any]:
        try:
            return await blocking(design.get_design, project_id, project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="edit_design", title="Edit room, furniture, walls or openings",
                  description="One revision-checked edit for Room/Home/House. House operations: set_house_level (complete existing storey, confirm a measured outline change), set_house_connector (complete existing verified link), replace_house_site (requires explicit confirmation). Every House edit revalidates all actual geometry and stair openings. Re-read latest revision on conflicts.",
                  annotations=marks("Edit Interior project"))
    async def edit_design(project_id: str, project_key: str, expected_revision: int,
                          operation: HomeOperation, retry_token: str | None = None) -> dict[str, Any]:
        try:
            return await blocking(design.edit_design, project_id, project_key,
                                  expected_revision, as_dict(operation), retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_scene", title="Open the unified interactive 2D/3D editor",
                  description="Real room(s), shared walls, actual published GLB models and editable geometry; uses one native ChatGPT card, read-only external viewer.",
                  meta={"ui": {"resourceUri": EDITOR_URI}},
                  annotations=marks("Open Interior editor", readonly=True))
    async def get_scene(project_id: str, project_key: str) -> dict[str, Any]:
        try:
            return await blocking(design.get_scene, project_id, project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="undo_design", title="Undo latest design change",
                  description="Undo creates an immutable new revision for Room, Home or House geometry draft.",
                  annotations=marks("Undo Interior edit", destructive=True))
    async def undo_design(project_id: str, project_key: str, expected_revision: int,
                          retry_token: str | None = None) -> dict[str, Any]:
        try:
            return await blocking(design.undo_design, project_id, project_key,
                                  expected_revision, retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="delete_design", title="Permanently delete private Interior project",
                  description="Delete the private room or whole-home project and its revisions irreversibly.",
                  annotations=marks("Delete Interior project", destructive=True))
    async def delete_design(project_id: str, project_key: str) -> dict[str, Any]:
        try:
            return await blocking(design.delete_design, project_id, project_key)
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
        response = await original_call(request)
        result = getattr(response, "root", response)
        if (isinstance(result, CallToolResult) and
                isinstance(result.structuredContent, dict) and
                result.structuredContent.get("ok") is False):
            return ServerResult(result.model_copy(update={"isError": True}))
        return response

    service._mcp_server.request_handlers[CallToolRequest] = signal_tool_failure
    return service
