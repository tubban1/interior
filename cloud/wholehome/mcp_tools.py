"""ChatGPT-facing Whole-home V2 tools. Installed only behind the release flag."""
from __future__ import annotations

from mcp.types import ToolAnnotations
from . import integration, source_guard
import pathlib

HOME_CARD_URI = "ui://interior/wholehome-editor-v1.html"
from .input_contract import WholeHomeBrief, HomeOperation, as_dict


def register(service, base_url, run_blocking, fail):
    def marks(title: str, readonly=False, destructive=False):
        return ToolAnnotations(title=title, readOnlyHint=readonly,
                               idempotentHint=readonly, destructiveHint=destructive,
                               openWorldHint=False)

    @service.resource(
        HOME_CARD_URI, name="Interior validated whole-home editor",
        description="2D/3D whole-home with server-validated room, door and window edits",
        mime_type="text/html;profile=mcp-app",
        meta={"ui": {"prefersBorder": True,
                     "csp": {"connectDomains": [
                                 "https://interior.world2.co",
                                 "https://*.public.blob.vercel-storage.com"],
                             "resourceDomains": ["https://cdn.jsdelivr.net",
                                                 "https://interior.world2.co",
                                                 "https://*.public.blob.vercel-storage.com"],
                             "frameDomains": []}}})
    def wholehome_editor() -> str:
        return (pathlib.Path(__file__).resolve().parents[1] / "ui" /
                "wholehome-card-v1.html").read_text(encoding="utf-8")

    @service.tool(
        name="plan_home", title="Explore whole-home floorplans",
        description="Generate 2-3 ranked, validated whole-home concepts from a structured brief, with real doors, windows and approved furnishings. Does not save. State measured dimensions only if supplied; otherwise plan_basis=concept. Example brief: {'schema':'interior.wholehome.brief.v0','target_area_m2':200,'rooms':{'entry':1,'living':1,'dining':1,'kitchen':1,'master_bedroom':1,'bedroom':3,'bathroom':2},'variants':3}.",
        annotations=marks("Explore whole-home floorplans", True))
    async def plan_home(brief: WholeHomeBrief) -> dict:
        try:
            result = await run_blocking(integration.propose, as_dict(brief))
            if not result.get("ok"):
                return result
            return {"ok": True, "saved": False, "plan_basis": result.get("plan_basis"),
                    "brief_id": result.get("brief_id"),
                    "ranking": result["ranking"], "variants": [
                        {"rank": v["rank"], "variant_id": v["variant_id"],
                         "template": v["template"], "score": v["score"],
                         "area": v["area"], "room_counts": v["room_counts"],
                         "gates": v["gates"], "doors": v["doors"],
                         "asset_gaps": [dict(room=x["room"], **g)
                                        for x in v["furnish_policy"]
                                        for g in x.get("asset_gaps", [])]}
                        for v in result["variants"]]}
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="create_home", title="Create a complete whole-home project",
        description="Create a NEW private whole-home from a structured brief and ranked plan. Returns project_id and a secret project_key ONCE, required for future edits. The Viewer URL contains only a separate read-only signed capability. Do not claim measured floor plans when the result is conceptual. Projects are retained for 30 days since creation or the last edit, then expire. Each ChatGPT user (or other verified network source) has a limited number of active projects; no other user's project is evicted. After creation call get_home_scene to display the interactive in-chat editor. For safe retries pass an unchanged 32+ character cryptographically random base64url retry_token.",
        meta={"ui": {"resourceUri": HOME_CARD_URI}},
        annotations=marks("Create a complete whole-home project"))
    async def create_home(brief: WholeHomeBrief, title: str = "", rank: int = 1,
                          retry_token: str | None = None) -> dict:
        try:
            # Not exposed as a model/tool parameter: set by trusted HTTP middleware.
            source_hash = source_guard.require_for_creation()
            return await run_blocking(integration.create, as_dict(brief), title, rank,
                                      base_url, retry_token, source_hash)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="get_home", title="Read a private whole-home project",
        description="Read all rooms, doors/windows, furniture, and the current revision. Requires private project_key; do not share it or include it in a URL.",
        annotations=marks("Read a private whole-home project", True))
    async def get_home(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.read, project_id, project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="edit_home", title="Edit rooms and openings in a whole-home",
        description="Modify a saved whole-home project. Get the latest revision first. operation.kind is furnish_space, set_opening, remove_opening, set_space_boundary, or replace_plan. Example: {'kind':'remove_opening','opening_id':'window_living'}. For set_opening send an opening object with id/type/width_cm and wall/between placement. Use expected_revision for conflict prevention. Other spaces are scope-protected.",
        annotations=marks("Edit rooms and openings in a whole-home", destructive=True))
    async def edit_home(project_id: str, project_key: str, expected_revision: int,
                        operation: HomeOperation, retry_token: str | None = None) -> dict:
        try:
            return await run_blocking(integration.edit, project_id, project_key,
                                      expected_revision, as_dict(operation), retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="undo_home", title="Undo a whole-home revision",
        description="Undo the last project change by creating a new revision. Requires secret project_key and the expected current revision.",
        annotations=marks("Undo a whole-home revision", destructive=True))
    async def undo_home(project_id: str, project_key: str,
                        expected_revision: int, retry_token: str | None = None) -> dict:
        try:
            return await run_blocking(integration.undo, project_id, project_key,
                                      expected_revision, retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="get_home_scene", title="Open the furnished 3D whole-home",
        description="Return authenticated 3D Viewer URL and a truthful room/wall/opening/furniture scene. Read-only and never embeds project_key in the URL. Report asset_gaps.",
        meta={"ui": {"resourceUri": HOME_CARD_URI}},
        annotations=marks("Open the furnished 3D whole-home", True))
    async def get_home_scene(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.private_scene, project_id,
                                      project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="delete_home", title="Permanently delete a whole-home",
        description="Permanently erase a saved private whole-home and all retained revisions. This operation cannot be undone.",
        annotations=marks("Permanently delete a whole-home", destructive=True))
    async def delete_home(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.remove, project_id, project_key)
        except Exception as exc:
            return fail(exc)
