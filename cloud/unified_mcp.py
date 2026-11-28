"""Unified public MCP: one design system for a room or a multi-room home.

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
            "World2 Interior is ONE design system. Select tools yourself from "
            "user intent: an individual room is scope=room; a full apartment, "
            "dwelling, residential multi-room apartment, cross-room doors/windows or "
            "house outline is scope=home. Multi-room commercial/mixed-use facilities "
            "are NOT supported by the residential home planner. A single office/tea "
            "room may use scope=room, but do not invent an office building as a home. "
            "Users do not need internal API names. "
            "Call plan_design before any create_design. In scope=room the "
            "room dimensions are CLEAR INTERNAL centimetres, and wall "
            "thickness is an explicitly disclosed assumption. Never infer "
            "measured dimensions or openings. A curved/semicircular requested "
            "exterior is unsupported: tell the user, never silently change it "
            "to a rectangle or create a fake completed room. "
            "After the user chooses a feasible proposal, call create_design "
            "and get_scene. Protect project_key; it appears only at creation "
            "and must not be included in any narrative or URL. Every edit "
            "requires get_design and its latest expected_revision. "
            "A needs_input/unsupported/invalid response is NOT a completed "
            "design. No national building-code compliance is certified. "
            "Only published GLB assets, reviewed material slots and validated "
            "furniture placements can be included."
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
        if isinstance(exc, engine.CloudError):
            return {"ok": False, "saved": False,
                    "error": {"code": exc.code, "message": str(exc)[:180]}}
        return {"ok": False, "saved": False,
                "error": {"code": "INTERNAL_ERROR", "message": "Interior service error"}}

    async def blocking(fn, *params):
        return await asyncio.to_thread(fn, *params)

    @service.resource(
        EDITOR_URI, name="Interior unified room and home editor",
        description="Single interactive 2D/3D editor for one room or a complete home",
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
        html = (HERE / "wholehome" / "ui" / "wholehome-card-v1.html").read_text("utf-8")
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
            "scopes": {"room": {"room_types": ["living", "dining", "bedroom", "study", "multi_use"],
                                "dimension_basis": "clear_internal_cm"},
                       "home": {"planner": "plan_design",
                                "domain": "residential only",
                                "room_count": "one or more independent residential spaces"}},
            "workflow": "get_capabilities -> plan_design -> user selects -> create_design -> get_scene",
            "storage": "one project/revision store; no new legacy V1 drafts",
            "auto_routing": {"whole_home_multiple_rooms": "home",
                             "single_room_furnishing": "room",
                             "user_needs_tool_names": False},
            "unsupported": ["curved/semicircular measured outlines",
                             "multi-room commercial/mixed-use facility planning",
                             "unverified national building-code compliance"],
            "catalog": source.get("catalog", {}),
            "asset_discovery": "interior://catalog/search/{query}",
        }

    @service.tool(
        name="plan_design", title="Plan one room or a complete dwelling",
        description="Read-only plan for a single room or whole home. User does not name a version or tool. Use scope=home for 60sqm 1-bedroom/1-living-room apartment; scope=room only for furniture inside one existing room. A curved exterior must return unsupported, never a rectangle.",
        annotations=marks("Plan design", readonly=True))
    async def plan_design(brief: design.UnifiedDesignBrief) -> dict[str, Any]:
        try:
            return await blocking(design.plan_design, brief)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="create_design", title="Create a private Interior project",
        description="Create a validated room or home in one unified project/revision store after a successful read-only plan. Returns project_key once; do not expose it. Prefer plan_design first. No automatic fallback from an unsupported whole home to a room.",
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
                  description="One revision-checked edit for any Interior project. add/remove/update furniture uses V1 validated published assets, wall/door editing uses WallGraph. Re-read the current revision on conflicts.",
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
                  description="Undo creates a new immutable project revision for either one room or whole home.",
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
