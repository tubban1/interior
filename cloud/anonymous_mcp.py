"""Interior no-auth MCP with design-scoped capabilities.

No account IDs or client-supplied owners. Read/write/delete require a private
random design key, verified against a digest inside the database transaction.
Interior website account sessions are never accepted through MCP.
"""
from __future__ import annotations

from typing import Any
import asyncio
import pathlib

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

import agent_service
import engine
import store
import view_access

SCENE_CARD_URI = "ui://interior/scene-card-v1.html"
HERE = pathlib.Path(__file__).resolve().parent


def create_server(base_url: str, transport_security=None) -> FastMCP:
    kwargs = {
        "stateless_http": True,
        "json_response": True,
        "streamable_http_path": "/mcp",
        "instructions": (
            "Interior: design rooms without an account. Creating a design "
            "returns a private design_key exactly once. Treat it as a secret; "
            "provide design_id and design_key on later reads, edits and deletes. "
            "Do not share keys or paste them in URLs. Viewer links are read-only."
        ),
    }
    if transport_security is not None:
        kwargs["transport_security"] = transport_security
    service = FastMCP("Interior", **kwargs)

    async def run_blocking(fn, *args, **kwargs):
        return await asyncio.to_thread(fn, *args, **kwargs)

    def fail(exc: Exception):
        if isinstance(exc, engine.CloudError):
            return {"ok": False, "error": {"code": exc.code, "message": str(exc)[:180]}}
        return {"ok": False, "error": {"code": "INTERNAL_ERROR",
                                       "message": "Interior service error"}}

    def viewer(design_id: str):
        return view_access.url(design_id, base_url)

    @service.tool(name="get_capabilities", description="Public anonymous Interior room-design capabilities.",
                  annotations=ToolAnnotations(readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    def get_capabilities() -> dict[str, Any]:
        try:
            response = dict(agent_service.capabilities())
            response["mcp_endpoint"] = "/mcp"
            response["notes"] = (
                "No login required. Keep the design_key returned at creation: "
                "it is required for all later operations on that design. "
                "Unapproved furniture assets cannot be used."
            )
            return response
        except Exception as exc:
            return fail(exc)

    @service.tool(name="create_design", description="Create a private anonymous room without OAuth. A secret design_key is returned only once; keep it for later edits and reads.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                              idempotentHint=False, openWorldHint=False))
    async def create_design(request: str, goal: str = "new_design",
                            space: dict | None = None, items: list[dict] | None = None,
                            media_refs: list[str] | None = None,
                            allow_empty_room: bool = False,
                            room_width_cm: float | None = None,
                            room_depth_cm: float | None = None,
                            room_function: str | None = None,
                            ceiling_height_cm: float | None = None,
                            brief: dict | None = None) -> dict[str, Any]:
        try:
            assumptions = []
            if space is None:
                space, assumptions = agent_service.compact_room(
                    request, width_cm=room_width_cm, depth_cm=room_depth_cm,
                    room_function=room_function, ceiling_height_cm=ceiling_height_cm)
            elif any(x is not None for x in (
                    room_width_cm, room_depth_cm, room_function, ceiling_height_cm)):
                raise engine.CloudError(
                    "AMBIGUOUS_ROOM_INPUT",
                    "Use either structured space or compact room dimensions")
            prepared = agent_service.prepare_design(
                request, goal, space, items, media_refs, allow_empty_room, brief)
            if prepared["status"] == "ready" and prepared["ok"] and assumptions:
                prepared["data"]["intent"]["assumptions"] = assumptions
            if prepared["status"] != "ready" or not prepared["ok"]:
                return prepared
            if viewer("imd_" + "0" * 32) is None:
                raise engine.CloudError("VIEW_NOT_CONFIGURED",
                                        "Read-only viewer is not configured")
            row, key = await run_blocking(
                store.create_anonymous, prepared["data"], prepared["compiled"],
                prepared["data"]["space"]["id"])
            result = agent_service.design_projection(row, viewer(row["handle"]))
            result["design_key"] = key
            return result
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_design", description="Read one anonymous design using its private design_key. No global anonymous design listing.",
                  annotations=ToolAnnotations(readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    async def get_design(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            row = await run_blocking(store.get_for_anonymous, design_id, design_key)
            return agent_service.design_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    @service.tool(name="refine_design", description="Change furniture in one anonymous design; requires the matching design_key and current revision.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def refine_design(design_id: str, design_key: str, expected_revision: int,
                            instruction: str, item_id: str | None = None,
                            changes: dict | None = None,
                            operations: list[dict] | None = None) -> dict[str, Any]:
        try:
            def transform(old):
                if operations is not None:
                    if item_id is not None or changes is not None:
                        raise engine.CloudError("AMBIGUOUS_REFINEMENT",
                                                "Use either operations or single-item edit")
                    planned = operations
                else:
                    planned = [agent_service.plan_refinement(
                        old, instruction, item_id, changes)]
                return agent_service.revision_transform(
                    old, expected_revision, instruction, planned)
            row = await run_blocking(store.mutate_anonymous, design_id, design_key,
                                     transform, False, expected_revision)
            return agent_service.design_projection(row, viewer(design_id))
        except engine.CloudError as exc:
            if exc.code in ("REFINE_TARGET_REQUIRED", "REFINE_CHANGES_REQUIRED",
                            "FURNITURE_NOT_READY", "NO_APPROVED_SIZE"):
                return {"ok": True, "status": "needs_input",
                        "reason": exc.code.lower(), "question": str(exc)[:180]}
            return fail(exc)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="add_furniture", description="Add a QA-approved piece of furniture to one anonymous design using its design_key.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                              idempotentHint=False, openWorldHint=False))
    async def add_furniture(design_id: str, design_key: str, expected_revision: int,
                            item: dict | None = None,
                            instruction: str = "Add selected furniture") -> dict[str, Any]:
        try:
            def transform(old):
                chosen = item if item is not None else agent_service.select_added_furniture(old, instruction)
                return agent_service.revision_transform(
                    old, expected_revision, instruction,
                    [{"type": "add", "item": chosen}])
            row = await run_blocking(store.mutate_anonymous, design_id, design_key,
                                     transform, False, expected_revision)
            return agent_service.design_projection(row, viewer(design_id))
        except engine.CloudError as exc:
            if exc.code in ("FURNITURE_TYPE_REQUIRED", "FURNITURE_NOT_READY",
                            "FURNITURE_NO_FIT"):
                return {"ok": True, "status": "needs_input",
                        "reason": exc.code.lower(), "question": str(exc)[:180]}
            return fail(exc)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="remove_furniture", description="Remove one furniture item from a private anonymous design using its design_key.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def remove_furniture(design_id: str, design_key: str,
                               expected_revision: int, item_id: str) -> dict[str, Any]:
        try:
            row = await run_blocking(
                store.mutate_anonymous, design_id, design_key,
                lambda old: agent_service.revision_transform(
                    old, expected_revision, "Remove furniture " + str(item_id),
                    [{"type": "remove", "item_id": item_id}]),
                False, expected_revision)
            return agent_service.design_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    @service.tool(name="undo_design", description="Undo the previous anonymous design revision using its design_key.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def undo_design(design_id: str, design_key: str,
                          expected_revision: int) -> dict[str, Any]:
        try:
            row = await run_blocking(store.mutate_anonymous,
                                     design_id, design_key, None, True,
                                     expected_revision)
            return agent_service.design_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    @service.tool(name="delete_design", description="Permanently delete one anonymous design with its private design_key.",
                  annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def delete_design(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            await run_blocking(store.delete_anonymous, design_id, design_key)
            return {"ok": True, "deleted": True}
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_scene", description="Read the completed anonymous room and Viewer URL, requires its private design_key.",
                  meta={"ui": {"resourceUri": SCENE_CARD_URI}},
                  annotations=ToolAnnotations(readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    async def get_scene(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            row = await run_blocking(store.get_for_anonymous, design_id, design_key)
            return agent_service.scene_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    @service.resource(SCENE_CARD_URI, name="Interior anonymous room result",
                      description="Private read-only room result card",
                      mime_type="text/html;profile=mcp-app",
                      meta={"ui": {"prefersBorder": True,
                                   "csp": {"connectDomains": [],
                                           "resourceDomains": [],
                                           "frameDomains": []}}})
    def scene_card() -> str:
        return (HERE / "ui" / "scene-card-v1.html").read_text(encoding="utf-8")

    return service
