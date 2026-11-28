"""Interior no-auth MCP with design-scoped capabilities.

No account IDs or client-supplied owners. Read/write/delete require a private
random design key, verified against a digest inside the database transaction.
Interior website account sessions are never accepted through MCP.
"""
from __future__ import annotations

from typing import Annotated, Any
import os
import asyncio
import hashlib
import json
import pathlib

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations, CallToolRequest, CallToolResult, ServerResult
from pydantic import Field

import agent_service
import engine
import catalog_discovery
import parameter_system
import room_styling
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
            "AGENT ROUTING IS YOUR RESPONSIBILITY: users never need to know "
            "the terms V1, V2, plan_home, or create_design. Choose tools by "
            "their natural-language intent and proactively call the correct one. "
            "If the request describes a whole dwelling, floor plan, apartment, "
            "house, home size with bedrooms/living rooms (e.g. 60 m2 one-bedroom "
            "one-living-room), multiple separately enclosed rooms, building "
            "outline, structural walls or doors/windows across rooms, ALWAYS "
            "start with read-only plan_home (V2) when enabled. After presenting "
            "results and user chooses a plan, create_home then get_home_scene. "
            "If the request concerns ONE already-defined room's furniture, "
            "lighting, finishes or layout, use create_design/get_scene (V1). "
            "Never choose V1 merely because a V2 floor plan is small or because "
            "V2 lacks a requested outline. A requested arc/semicircular exterior "
            "is not supported by current measured-outline planning: disclose "
            "this before creating anything, and do not silently turn it into a "
            "rectangular room or claim the curved constraint is satisfied. "
            "On any unsupported mandatory house constraint return a clear "
            "limitation; do not silently downgrade from V2 to V1. "
            "Do not make users type API/tool names or switch plugin versions. "
            "Interior: design rooms without an account. Creating a design "
            "returns a private design_key exactly once. Treat it as a secret; "
            "provide design_id and design_key on later reads, edits and deletes. "
            "Do not share keys or paste them in URLs. Viewer links are read-only. "
            "For safe retries after network timeout, generate a cryptographically "
            "random 32+ char base64url token and pass brief.retry_token; retry "
            "with the exact same token and input to recover the same design. "
            "Choose a TOOL by intent: NEW ROOM -> create_design; ADD one new "
            "furniture item -> add_furniture (never refine_design); CHANGE an "
            "existing item or room finish -> refine_design; REMOVE an existing "
            "item -> remove_furniture; UNDO latest change -> undo_design; "
            "permanently DELETE draft -> delete_design. Read get_design first "
            "to obtain item IDs and current revision, then get_scene after "
            "successful edits. A needs_input, needs_generation or error result "
            "is NOT a completed design. "
            "For a measured full-room design omit items to use the verified "
            "multi-candidate automatic layout planner; send items for exact "
            "agent-selected furniture. refine_design also supports natural "
            "dark-colour/children mural instructions or operations set_finishes "
            "and set_wall_theme. get_capabilities is a compact overview. "
            "Tool-only Agents can search with create_design(goal=catalog_search, "
            "request=natural-language query or family:<id> or form:<family>/<form>, "
            "brief={offset:0,limit:8}); this performs NO writes. "
            "Use MCP resource templates interior://catalog/search/{query}, "
            "interior://catalog/family/{family}/{offset}, "
            "interior://catalog/form/{family}/{form} for bounded, on-demand "
            "discovery of Blender Form parameters; never load the full catalog. "
            "Use get_scene.objects[].parameter_contract to see "
            "effective params, published tiers and audited material slots. "
            "For geometry/structure/form parameter edits use refine_design "
            "changes.params with native Blender names: if no approved GLB "
            "exists, needs_generation and saved=false means NO changes applied. "
            "For material colour edits use appearance.material_colors "
            "{audited_slot:'#RRGGBB'} on any approved form with verified opaque "
            "materials; changing physical material type or model geometry "
            "requires Blender build, QA and publication. "
            "When a user provides a reference photo, the CALLING AGENT should "
            "describe visible evidence and uncertainty, set brief.space_type "
            "and required functional zones, and never guess measured dimensions; "
            "reference imagery is not ingested by this MCP server. "
            "Commercial spaces must not fall back to generic study/office "
            "furniture; missing refrigeration, POS and display fixtures "
            "must be disclosed. Existing get_scene UI supports owner-authorized "
            "drag/quarter-turn through refine_design on hosts delivering "
            "tool-input; signed external Viewer remains read-only. "
            "No door or window is inferred."
        ),
    }
    if transport_security is not None:
        kwargs["transport_security"] = transport_security
    service = FastMCP("interior", **kwargs)

    async def run_blocking(fn, *args, **kwargs):
        return await asyncio.to_thread(fn, *args, **kwargs)

    def fail(exc: Exception):
        if isinstance(exc, engine.CloudError):
            return {"ok": False, "error": {"code": exc.code, "message": str(exc)[:180]}}
        return {"ok": False, "error": {"code": "INTERNAL_ERROR",
                                       "message": "Interior service error"}}

    def viewer(design_id: str):
        return view_access.url(design_id, base_url)

    @service.tool(name="get_capabilities", title="Interior capabilities and model discovery", description="Read this compact capability summary to choose tools automatically: a complete home/apartment, multiple rooms, an exterior outline or doors/windows across rooms means plan_home (V2); just one existing room/furniture means create_design (V1). Never ask a user to name tools or silently downgrade an unsupported V2 request. Read-only.",
                  annotations=ToolAnnotations(title="Interior capabilities and model discovery", readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    def get_capabilities() -> dict[str, Any]:
        try:
            response = dict(agent_service.compact_capabilities())
            response["mcp_endpoint"] = "/mcp"
            if os.getenv("INTERIOR_WHOLEHOME_V2_ENABLED") == "1":
                v2_tools = ["plan_home", "create_home", "get_home", "edit_home",
                            "undo_home", "get_home_scene", "delete_home"]
                # The top-level summary MUST expose all available tools, not
                # just the nine V1 actions, or hosts may choose create_design.
                response["tools"] = list(dict.fromkeys([*response.get("tools", []),
                                                        *v2_tools]))
                response["workflow_by_intent"] = {
                    "whole_dwelling_or_multiple_rooms": "plan_home -> create_home -> get_home_scene",
                    "single_existing_room": "create_design -> get_scene",
                    "unsupported_mandatory_outline": "explain limitation; never silently downgrade",
                    "users_must_know_tool_names": False,
                }
                response["whole_home"] = {"enabled": True, "mode": "measured_or_concept",
                    "tools": v2_tools,
                    "workflow": "get_capabilities -> plan_home (read-only) -> user chooses rank -> "
                                "create_home -> get_home_scene; get_home before versioned edits",
                    "agent_context": {
                        "optional": True,
                        "priority": ["balanced","daylight","privacy","circulation","area"],
                        "evidence_kind": ["user","uploaded_document","web","inference"],
                        "regional_rules": "Calling Agent researches/summarizes sources; this engine never certifies local law",
                        "measured": "Use only user-confirmed outline in cm; never infer sizes",
                    },
                    "geometry_scope": "Rectangles; first exact six-corner rectilinear L family; other measured outlines may be unsupported",
                    "auto_routing": {
                        "users_name_tools": False,
                        "whole_dwelling_or_multiple_rooms_or_outline": "plan_home",
                        "single_existing_room_furniture": "create_design",
                        "unsupported_required_shape": "report limitation; no silent V2-to-V1 fallback",
                        "semicircular_outline": "not supported",
                    },
                    "safety": "project_key is secret; viewer_url is signed read-only; never invent measurements"}
            return response
        except Exception as exc:
            return fail(exc)

    @service.tool(name="create_design", title="Create one room or discover model catalog", description="V1 ONLY: create one individual existing room (living, bedroom, dining, multi_use) and arrange its furniture. NOT for a whole home/apartment, one-bedroom-one-living-room dwelling, separate bedrooms/living rooms, external building outline or multi-room doors/windows; Agent should proactively choose plan_home (V2) instead without requiring the user to name a tool. A curved exterior cannot be solved by silently creating a V1 rectangle. Do not use to change an existing draft. Alternatively goal=catalog_search performs bounded READ-ONLY model lookup. For a created draft the private design_key is returned once; protect it.",
                  annotations=ToolAnnotations(title="Create room or discover model catalog", readOnlyHint=False, destructiveHint=False,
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
            # Existing frozen input schema, new read-only goal value:
            # tool-only Hosts can discover the catalog without MCP resource
            # API support or a direct HTTP/browser channel. Never creates a
            # draft, returns no secret, and cannot affect published GLBs.
            if goal=="catalog_search":
                if space is not None or items is not None or media_refs or any(
                    value is not None for value in (
                        room_width_cm,room_depth_cm,room_function,ceiling_height_cm)
                ):
                    raise engine.CloudError("AMBIGUOUS_CATALOG_SEARCH",
                                            "Catalog search accepts query only, no design inputs")
                options=brief or {}
                if not isinstance(options,dict):
                    raise engine.CloudError("INVALID_CATALOG_SEARCH","Invalid search options")
                offset=options.get("offset",0)
                limit=options.get("limit",8)
                if request.startswith("family:"):
                    result=catalog_discovery.family(request[len("family:"):],offset)
                elif request.startswith("form:"):
                    parts=request[len("form:"):].split("/")
                    if len(parts)!=2:raise ValueError("Use form:<family>/<form>")
                    result=catalog_discovery.form(*parts)
                else:
                    result=catalog_discovery.search(request,limit,offset)
                return {"ok":True,"status":"catalog_results","saved":False,
                        "catalog":result}
            assumptions = []
            original_space=space
            if space is None:
                space, assumptions = agent_service.compact_room(
                    request, width_cm=room_width_cm, depth_cm=room_depth_cm,
                    room_function=room_function, ceiling_height_cm=ceiling_height_cm)
            elif any(x is not None for x in (
                    room_width_cm, room_depth_cm, room_function, ceiling_height_cm)):
                raise engine.CloudError(
                    "AMBIGUOUS_ROOM_INPUT",
                    "Use either structured space or compact room dimensions")
            # Optional retry_token rides in the already-reviewed brief
            # dictionary: NO tool input schema change. Strip it before any
            # persisted user design or public projection.
            retry_token = brief.get("retry_token") if isinstance(brief,dict) else None
            cleaned_brief={k:v for k,v in brief.items() if k!="retry_token"} if isinstance(brief,dict) else brief
            if retry_token is not None:
                # Validate BEFORE any source inference, geometry work or DB.
                import anonymous_access
                anonymous_access.derive_retry_key(retry_token)
            fingerprint = None
            if retry_token is not None:
                canonical={"request":request,"goal":goal,"space":original_space,
                           "items":items,"allow_empty_room":allow_empty_room,
                           "room_width_cm":room_width_cm,"room_depth_cm":room_depth_cm,
                           "room_function":room_function,"ceiling_height_cm":ceiling_height_cm,
                           "brief":cleaned_brief}
                fingerprint=hashlib.sha256(json.dumps(
                    canonical,ensure_ascii=False,sort_keys=True,
                    separators=(",",":")).encode("utf8")).hexdigest()
            prepared = agent_service.prepare_design(
                request, goal, space, items, media_refs, allow_empty_room, cleaned_brief)
            if prepared["status"] == "ready" and prepared["ok"] and assumptions:
                prepared["data"]["intent"]["assumptions"] = assumptions
            if prepared["status"] != "ready" or not prepared["ok"]:
                return prepared
            if viewer("imd_" + "0" * 32) is None:
                raise engine.CloudError("VIEW_NOT_CONFIGURED",
                                        "Read-only viewer is not configured")
            kw={} if retry_token is None else {
                "retry_token":retry_token,"request_fingerprint":fingerprint}
            row, key = await run_blocking(
                store.create_anonymous, prepared["data"], prepared["compiled"],
                prepared["data"]["space"]["id"],**kw)
            result = agent_service.design_projection(row, viewer(row["handle"]))
            result["design_key"] = key
            return result
        except (ValueError,TypeError) as exc:
            return {"ok":False,"error":{"code":"INVALID_CATALOG_QUERY",
                                         "message":str(exc)[:180]}}
        except engine.CloudError as exc:
            if exc.code=="PARAM_TIER_UNAVAILABLE" and exc.details:
                return parameter_system.needs_generation(
                    exc.details["family"],exc.details["form"],exc.details["params"])
            return fail(exc)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_design", title="Read private room design", description="READ an existing authorized draft with design_id and private design_key. Return compact item IDs, positions and latest revision; call before versioned edits or to confirm an edit. No changes or global listing.",
                  annotations=ToolAnnotations(title="Read private room design", readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    async def get_design(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            row = await run_blocking(store.get_for_anonymous, design_id, design_key)
            return agent_service.design_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    @service.tool(name="refine_design", title="Refine room and furniture", description="CHANGE an EXISTING furniture item (position, parameter, material) or room finish. Requires design_id, private design_key and expected_revision. An existing item ID identifies furniture edits. This operation changes furniture already present or a room finish.",
                  annotations=ToolAnnotations(title="Refine room and furniture", readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def refine_design(design_id: str, design_key: str, expected_revision: int,
                            instruction: str, item_id: str | None = None,
                            changes: dict | None = None,
                            operations: list[dict] | None = None) -> dict[str, Any]:
        try:
            def transform(old):
                if agent_service.design_requirements.missing_opening_for_instruction(
                        instruction,(old.get("data") or {}).get("space") or {}):
                    raise engine.CloudError("WINDOW_LOCATION_REQUIRED",
                                            "Window location is not measured; provide a window opening before moving furniture near it")
                if operations is not None:
                    if item_id is not None or changes is not None:
                        raise engine.CloudError("AMBIGUOUS_REFINEMENT",
                                                "Use either operations or single-item edit")
                    planned = operations
                elif item_id is None and isinstance(changes, dict) and (
                        "finishes" in changes or "accent_wall" in changes):
                    if set(changes) - {"finishes", "accent_wall"}:
                        raise engine.CloudError("AMBIGUOUS_REFINEMENT",
                                                "Use only finishes and accent_wall for room edits")
                    planned = []
                    if "finishes" in changes:
                        planned.append({"type": "set_finishes",
                                        "changes": changes["finishes"]})
                    if "accent_wall" in changes:
                        planned.append({"type": "set_wall_theme",
                                        "changes": changes["accent_wall"]})
                elif item_id is None and changes is None:
                    if agent_service.is_add_furniture_intent(instruction):
                        raise engine.CloudError(
                            "USE_ADD_FURNITURE",
                            "This asks to ADD a new item: use add_furniture with the current revision, not refine_design")
                    planned = room_styling.plan_natural(instruction)
                    colour_edit = agent_service.plan_appearance_refinement(old, instruction)
                    if colour_edit is None:
                        colour_edit = agent_service.plan_general_material_refinement(
                            old, instruction)
                    if colour_edit is not None:
                        planned = (planned or []) + [colour_edit]
                    if not planned:
                        planned = [agent_service.plan_refinement(
                            old, instruction, item_id, changes)]
                else:
                    planned = [agent_service.plan_refinement(
                        old, instruction, item_id, changes)]
                return agent_service.revision_transform(
                    old, expected_revision, instruction, planned)
            row = await run_blocking(store.mutate_anonymous, design_id, design_key,
                                     transform, False, expected_revision)
            return agent_service.design_projection(row, viewer(design_id))
        except engine.CloudError as exc:
            if exc.code=="PARAM_TIER_UNAVAILABLE" and exc.details:
                return parameter_system.needs_generation(
                    exc.details["family"],exc.details["form"],exc.details["params"])
            if exc.code in ("WINDOW_LOCATION_REQUIRED","REFINE_TARGET_REQUIRED", "REFINE_CHANGES_REQUIRED",
                            "USE_ADD_FURNITURE", "FURNITURE_NOT_READY", "NO_APPROVED_SIZE",
                            "FURNITURE_FINISH_UNAVAILABLE", "REFINE_MATERIAL_REQUIRED",
                            "NO_ACCENT_WALL",
                            "ACCENT_WALL_HAS_OPENINGS", "ACCENT_WALL_TOO_SHORT"):
                answer = {"ok": True, "status": "needs_input",
                          "reason": exc.code.lower(), "question": str(exc)[:180]}
                if exc.code == "USE_ADD_FURNITURE":
                    answer["suggested_tool"] = "add_furniture"
                return answer
            return fail(exc)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="add_furniture", title="Add reviewed furniture",
                  description=("ADD exactly ONE new QA-approved furniture item to an EXISTING draft; "
                               "for new furniture. For normal requests pass instruction "
                               "(e.g. 'Add one wooden dining chair') and omit item to let Interior choose "
                               "a published asset and safe placement. Reuse the current design_id, private "
                               "design_key and expected_revision. Existing furniture stays in place."),
                  annotations=ToolAnnotations(title="Add reviewed furniture", readOnlyHint=False, destructiveHint=False,
                                              idempotentHint=False, openWorldHint=False))
    async def add_furniture(design_id: str, design_key: str, expected_revision: int,
                            item: Annotated[dict | None, Field(description=(
                                "Optional exact catalog item and placement. Omit for natural-language requests. "
                                'Example: {"id":"chair_1","family":"chair","form":"dining_wood",'
                                '"params":{},"place":{"zone":"zone_01","at":"center"}}. '
                                "Use a unique safe ASCII id and exactly one supported anchor in place. "
                                "Use the room's actual zone IDs and avoid raw coordinates."
                            ))] = None,
                            instruction: Annotated[str, Field(description=(
                                "Describe the single piece of furniture in plain language. Omit item "
                                "to let Interior select the approved asset and place it safely."
                            ))] = "Add selected furniture") -> dict[str, Any]:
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
            if exc.code=="PARAM_TIER_UNAVAILABLE" and exc.details:
                return parameter_system.needs_generation(
                    exc.details["family"],exc.details["form"],exc.details["params"])
            if exc.code in ("FURNITURE_QUANTITY_REQUIRED","FURNITURE_TYPE_REQUIRED", "FURNITURE_NOT_READY",
                            "FURNITURE_NO_FIT"):
                return {"ok": True, "status": "needs_input",
                        "reason": exc.code.lower(), "question": str(exc)[:180]}
            if exc.code in ("INVALID_ID", "AMBIGUOUS_ANCHOR", "RAW_COORDINATES_FORBIDDEN"):
                return {"ok": False, "error": {"code": exc.code, "message": (
                    f"{exc}. No change saved. Retry on this draft with a plain-language "
                    "instruction and omit item to use automatic placement."
                )[:180]}}
            return fail(exc)
        except Exception as exc:
            return fail(exc)

    @service.tool(name="remove_furniture", title="Remove furniture", description="REMOVE one existing furniture item by its exact existing item_id, using the private design_key and current expected_revision. This is a state-changing edit, not permanent deletion of the whole draft.",
                  annotations=ToolAnnotations(title="Remove furniture", readOnlyHint=False, destructiveHint=True,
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

    @service.tool(name="undo_design", title="Undo room revision", description="UNDO the immediately previous edit of an authorized draft by adding a new revision. Requires design_id, private design_key and the latest expected_revision.",
                  annotations=ToolAnnotations(title="Undo room revision", readOnlyHint=False, destructiveHint=True,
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

    @service.tool(name="delete_design", title="Permanently delete room design", description="PERMANENTLY DELETE the entire authorized private draft and its history using design_id and private design_key. Irreversible; confirm user intent first. Do not use to remove a single furniture item.",
                  annotations=ToolAnnotations(title="Permanently delete room design", readOnlyHint=False, destructiveHint=True,
                                              idempotentHint=False, openWorldHint=False))
    async def delete_design(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            await run_blocking(store.delete_anonymous, design_id, design_key)
            return {"ok": True, "deleted": True}
        except Exception as exc:
            return fail(exc)

    @service.tool(name="get_scene", title="View 3D room scene and parameters", description="READ the final authorized 3D room, objects, parameter contracts and read-only Viewer URL after creating/editing. Requires design_id and private design_key. The result includes the observed status and scene revision.",
                  meta={"ui": {"resourceUri": SCENE_CARD_URI}},
                  annotations=ToolAnnotations(title="View 3D room scene and parameters", readOnlyHint=True, idempotentHint=True,
                                              destructiveHint=False, openWorldHint=False))
    async def get_scene(design_id: str, design_key: str) -> dict[str, Any]:
        try:
            row = await run_blocking(store.get_for_anonymous, design_id, design_key)
            return agent_service.scene_projection(row, viewer(design_id))
        except Exception as exc:
            return fail(exc)

    # Optional MCP prompts are design-method guidance, not additional tools.
    # Hosts that do not expose prompts can still call the nine existing tools.
    @service.prompt(name="design_room_concepts", title="Interior · Room concept options",
                    description="Compare functional layout concepts before creating a measured 3D room.")
    def design_room_concepts(room_type: str, requirements: str,
                             dimensions_cm: str = "unknown") -> str:
        patterns = {
            "children_bedroom": (
                "睡眠区：优先低矮儿童床；学习区：可调节儿童书桌；"
                "收纳区：低位玩具收纳及衣柜；活动区：保留连续净空。"
                "不要把窗、门、插座位置当成已知；避免高处攀爬风险。"
            ),
            "tea_room": (
                "饮茶区：茶桌及适量座椅；备茶/收纳区：柜体；"
                "动线区：进出与倒水路线；氛围区：克制的灯光和陈设。"
            ),
            "living": (
                "会客区：沙发与茶几的观看和交流关系；通道区：出入口净空；"
                "储物区：适度的柜架；景观区：不要以家具阻挡已知开窗。"
            ),
            "bedroom": (
                "睡眠区：床与床侧通行；收纳区：衣柜和床头辅助家具；"
                "使用区：采光及日常活动，不让柜门开启阻挡通道。"
            ),
            "study": (
                "专注区：桌面与座椅；资料区：书架及收纳；"
                "活动区：保留走动与取物空间；光环境按已知窗口设计。"
            ),
        }
        kind = room_type.strip().lower()[:60]
        detail = patterns.get(kind, "区分主要功能、次要功能、收纳、通行及空白区域。")
        return (
            "你正在为 Interior MCP 规划空间：" + kind + "。用户需求：" + requirements[:1200] +
            "。尺寸(cm)：" + dimensions_cm[:120] + "。\n"
            "先调用 get_capabilities 获取精简摘要，再经 catalog 搜索资源按需找到已发布的家具；不要声称未发布家具可用。\n"
            "先提出两套真正不同的方案：A 动线/功能优先、B 氛围/收纳优先，"
            "每套列出核心家具、功能分区、邻接关系与可能冲突；"
            "根据动线、完整功能、视觉平衡、风险和已批准模型的可用性选择方案。\n"
            "针对该空间：" + detail + "\n"
            "没有实测尺寸时只能讨论概念；示例尺寸必须明确标注 estimated，不能假装实测。"
            "门窗/电源位置未知时不要虚构。根据用户目标优先满足核心家具，"
            "可用 create_design 的结构化 items 或分次 add_furniture；"
            "发生碰撞必须调整关系/规格，不能悄悄删掉必要家具。"
            "设计完成后调用 get_scene，注明尚未满足的需求。"
        )

    @service.prompt(name="extract_reference_design_brief",
                    title="Interior · Reference image to factual design brief",
                    description="Translate an image the calling Agent can see into bounded design evidence, without guessing dimensions or nonexistent furniture.")
    def extract_reference_design_brief(requirements: str,
                                       observed_image: str = "image in current chat") -> str:
        return (
            "Interior 图片参考设计流程。先仔细观察用户在聊天中上传的原始图片，"
            "只描述明确可见的事实，不猜测物理尺寸、隐藏门窗、家具品牌或商品材质。"
            "如图片看不清，明确写未知，不要声称服务端已经接收图片。"
            "用户目标：" + requirements[:1000] + "；图片说明：" + observed_image[:300] + "。"
            "向 create_design 的 brief 传入：space_type（从 convenience_cafe、"
            "convenience_store、bakery_cafe 或普通家居房型选择）、"
            "reference_kind='chat_image_observation'、"
            "measurement_status='unknown'（除非用户另行实测）、"
            "evidence_summary、reference_observations（明确看见的特征）、"
            "functional_zones（空间分区）、must_have（不可省略的功能设备）、"
            "uncertainties（未知信息），并将客户说的风格配色放入 style、palette。"
            "案例：便利店+轻食咖啡必须识别零售货架、收银、饮料冷柜、咖啡吧台、"
            "烘焙展示区、客人动线与座位，不能自动退化成 multi_use 的书桌和扶手椅。"
            "请调用 get_capabilities 核对已发布的具体模型。"
            "没有尺寸时只返回概念并请用户确认空间宽深；"
            "用户明确同意使用示例尺寸时标为 estimated。"
            "缺少已批准的冷柜、收银台或玻璃展示柜时必须报告 missing_roles，"
            "不能拿普通桌子伪装成冷柜/收银台，也不能声称完整设计已保存。"
            "照片分析由 Agent 执行，不使用未开放的 media_refs 上传途径。"
        )

    @service.prompt(name="edit_model_parameters",
                    title="Interior · Native model parameter editing",
                    description="Use actual Blender source dimensions and published GLB material slots, never invent geometry.")
    def edit_model_parameters(family: str, form: str,
                              request: str = "Inspect and edit the selected model") -> str:
        return (
            "Interior 通用参数修改。目标模型："+family[:70]+"/"+form[:70]+
            "；用户需求："+request[:750]+"。禁止继续为单个模型写特例。"
            "先 get_capabilities 查找渐进资源 URI，并通过搜索/Family/Form 资源区分 "
            "source_registered_forms 与 published GLB tiers。再 get_scene 读取 "
            "objects 的 item_id、有效 params 和 parameter_contract.source_parameters；"
            "逐项尊重类型、单位、上下限、enum、renderable_values。"
            "材质颜色使用 refine_design 的 operations 指定 type=edit、item_id、"
            "changes.appearance.material_colors，例如 oak 对应 #F6F3EC。"
            "只有 parameter_contract.current_material_slots 中 color_edit=ready "
            "的实际 GLB 材质槽才可改变颜色；不可冒充已改变物理材质种类。"
            "尺寸、结构、抽屉数或部件类型使用 changes:{params:{width:260}} "
            "（实际键由 Form 合同决定）。若返回 needs_generation/saved=false，"
            "说明原生 Blender 参数合法但未有已审核发布的 GLB，不能声称尺寸已修改。"
            "必须走 Blender 真实生成、bbox/几何与视觉 QA、独立审核和发布流程，"
            "然后重新调用 refine_design。"
            "S0 设计候选没有真实 Blender 源时不能声明运行时已实现。"
            "每次修改成功后 get_scene 核对实际参数、GLB asset_id、空间净空，"
            "必要时 undo_design。不得输出设计密钥。"
        )

    @service.prompt(name="review_design_quality", title="Interior · Design quality review",
                    description="Critique a room's furnishing quality beyond geometric validation.")
    def review_design_quality(room_type: str, requirements: str) -> str:
        return (
            "请评估 Interior 已创建的 " + room_type[:80] + " 方案；原始要求：" +
            requirements[:1200] + "。先通过有权限的 get_design/get_scene 读取事实，"
            "不要请求或输出设计私钥。区分几何验证合格和设计质量合格。"
            "分别以 1–5 分评价：功能完整度、通行与安全、布局比例/留白、"
            "收纳与日常使用、风格/材料协调、需求覆盖；注明证据及未知门窗/净空。"
            "给出至少两项可执行的改进，先确认每个要求的家具确实放入并通过验证，"
            "再使用 refine_design/add_furniture 逐次改动，最后调用 get_scene。"
            "若已无安全位置，不要伪称全部完成；解释哪些目标尚未满足。"
        )

    # Resource templates are distinct from the frozen 9 MCP tools. They
    # expose bounded public catalog slices and never request design keys.
    @service.resource("interior://catalog/search/{query}", name="Interior catalog search",
                      description="Search 2973 candidate families, maximum eight ranked results",
                      mime_type="application/json")
    def catalog_search_resource(query: str) -> str:
        try:
            return __import__("json").dumps(catalog_discovery.search(query),ensure_ascii=False)
        except ValueError as exc:
            return __import__("json").dumps({"error":{"code":"INVALID_CATALOG_QUERY","message":str(exc)}})

    @service.resource("interior://catalog/search-page/{query}/{offset}",
                      name="Interior paged catalog search",
                      description="Continue a bounded Family search at the given offset",
                      mime_type="application/json")
    def catalog_search_page_resource(query: str, offset: str) -> str:
        try:
            return __import__("json").dumps(
                catalog_discovery.search(query,offset=int(offset)),ensure_ascii=False)
        except (ValueError,TypeError) as exc:
            return __import__("json").dumps(
                {"error":{"code":"INVALID_CATALOG_QUERY","message":str(exc)}})

    @service.resource("interior://catalog/family/{family}/{offset}", name="Interior family forms",
                      description="At most twelve Forms of a Family, with source vs published status",
                      mime_type="application/json")
    def catalog_family_resource(family: str, offset: str) -> str:
        try:
            return __import__("json").dumps(catalog_discovery.family(family,int(offset)),ensure_ascii=False)
        except (ValueError,TypeError) as exc:
            return __import__("json").dumps({"error":{"code":"INVALID_CATALOG_FAMILY","message":str(exc)}})

    @service.resource("interior://catalog/form/{family}/{form}", name="Interior Form parameter contract",
                      description="Actual bounded native parameter schema for one Form only",
                      mime_type="application/json")
    def catalog_form_resource(family: str, form: str) -> str:
        try:
            return __import__("json").dumps(catalog_discovery.form(family,form),ensure_ascii=False)
        except (ValueError,engine.CloudError) as exc:
            return __import__("json").dumps({"error":{"code":"UNKNOWN_CATALOG_FORM","message":str(exc)}})

    @service.resource(SCENE_CARD_URI, name="Interior anonymous room result",
                      description="Private read-only room result card",
                      mime_type="text/html;profile=mcp-app",
                      meta={"ui": {"prefersBorder": True,
                                   "csp": {"connectDomains": [],
                                           "resourceDomains": [],
                                           "frameDomains": []}}})
    def scene_card() -> str:
        return (HERE / "ui" / "scene-card-v1.html").read_text(encoding="utf-8")

    # Keep successful tool contracts unchanged; align actual failures with
    # MCP isError for Claude/Codex/Cursor/Gemini while preserving the original
    # structured JSON {ok:false,error:{code,...}} for existing ChatGPT apps.
    original_call=service._mcp_server.request_handlers[CallToolRequest]

    async def signal_tool_failure(request):
        response=await original_call(request)
        result=getattr(response,"root",response)
        if (isinstance(result,CallToolResult) and
            isinstance(result.structuredContent,dict) and
            result.structuredContent.get("ok") is False):
            return ServerResult(result.model_copy(update={"isError":True}))
        return response

    service._mcp_server.request_handlers[CallToolRequest]=signal_tool_failure
    if os.getenv("INTERIOR_WHOLEHOME_V2_ENABLED") == "1":
        from wholehome import mcp_tools
        mcp_tools.register(service, base_url, run_blocking, fail)

    return service
