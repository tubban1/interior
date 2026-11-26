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
        HOME_CARD_URI, name="Interior 全屋交互设计器",
        description="在 ChatGPT 内查看 2D/3D 全屋，门窗和房间修改由服务端验收保存",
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
        return (pathlib.Path(__file__).resolve().parent / "ui" /
                "wholehome-card-v1.html").read_text(encoding="utf-8")

    @service.tool(
        name="plan_home", title="生成并比较全屋方案",
        description="根据结构化需求生成 2–3 套按评分排序的全屋概念方案，包含门窗、已发布家具和布局验证。本工具不保存项目；只有用户提供实测尺寸时才声称为实测，否则 plan_basis=concept。示例 brief：{'schema':'interior.wholehome.brief.v0','target_area_m2':200,'rooms':{'entry':1,'living':1,'dining':1,'kitchen':1,'master_bedroom':1,'bedroom':3,'bathroom':2},'variants':3}。",
        annotations=marks("生成并比较全屋方案", True))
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
        name="create_home", title="创建并保存全屋设计",
        description="按排名创建一套全新私人全屋项目。首次返回 project_id 和只显示一次的秘密 project_key，后续编辑必须提供此密钥，绝不能公开或放入 URL。Viewer 链接只包含独立签名的只读凭证。概念方案不得冒充实测施工图。项目从创建或最后编辑起保留 30 天；按用户/可信网络来源限额，不会挤掉其他人的项目。创建后调用 get_home_scene 打开 ChatGPT 内交互式编辑器。需要安全重试时，使用不变且随机的长度至少 32 的 base64url retry_token。",
        meta={"ui": {"resourceUri": HOME_CARD_URI}},
        annotations=marks("创建并保存全屋设计"))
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
        name="get_home", title="读取已保存的全屋项目",
        description="读取私人全屋项目中的房间、门窗、家具及当前版本号。必须提供项目密钥 project_key，不得分享或放入 URL。",
        annotations=marks("读取已保存的全屋项目", True))
    async def get_home(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.read, project_id, project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="edit_home", title="修改全屋房间、门窗与家具",
        description="修改已保存的全屋项目。先用 get_home 获取最新版本，expected_revision 防止编辑冲突。operation.kind 可选 furnish_space?move_furniture???????????（家具）、set_opening（门窗）、remove_opening（删除门窗）、set_space_boundary（调整房间边界）、replace_plan（替换方案）。示例：{'kind':'remove_opening','opening_id':'window_living'}。set_opening 需提供 id、type、width_cm 以及 wall/between 位置。未授权房间须保持不变。",
        annotations=marks("修改全屋房间、门窗与家具", destructive=True))
    async def edit_home(project_id: str, project_key: str, expected_revision: int,
                        operation: HomeOperation, retry_token: str | None = None) -> dict:
        try:
            return await run_blocking(integration.edit, project_id, project_key,
                                      expected_revision, as_dict(operation), retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="undo_home", title="撤销上一次全屋修改",
        description="撤销上一次全屋修改并创建新的版本记录。必须提供 project_key 和当前 expected_revision。",
        annotations=marks("撤销上一次全屋修改", destructive=True))
    async def undo_home(project_id: str, project_key: str,
                        expected_revision: int, retry_token: str | None = None) -> dict:
        try:
            return await run_blocking(integration.undo, project_id, project_key,
                                      expected_revision, retry_token, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="get_home_scene", title="打开全屋 3D 设计器",
        description="返回经过验证的 3D 场景和只读 Viewer 链接，包含真实的房间、墙体、门窗、家具与资产缺口 asset_gaps。Viewer 链接绝不包含 project_key。本工具在 ChatGPT 内打开交互式全屋设计组件。",
        meta={"ui": {"resourceUri": HOME_CARD_URI}},
        annotations=marks("打开全屋 3D 设计器", True))
    async def get_home_scene(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.private_scene, project_id,
                                      project_key, base_url)
        except Exception as exc:
            return fail(exc)

    @service.tool(
        name="delete_home", title="永久删除全屋项目",
        description="永久删除私人全屋项目和全部修订记录，不可撤销。",
        annotations=marks("永久删除全屋项目", destructive=True))
    async def delete_home(project_id: str, project_key: str) -> dict:
        try:
            return await run_blocking(integration.remove, project_id, project_key)
        except Exception as exc:
            return fail(exc)
