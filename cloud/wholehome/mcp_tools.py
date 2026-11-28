"""ChatGPT-facing Whole-home V2 tools. Installed only behind the release flag."""
from __future__ import annotations

from mcp.types import ToolAnnotations
from . import integration, source_guard
import pathlib
import os

HOME_CARD_URI = "ui://interior/wholehome-editor-v1.html"
from .input_contract import WholeHomeBrief, HomeOperation, as_dict


def register(service, base_url, run_blocking, fail):
    # Only Vercel's exact deployment host is eligible in Preview.
    # Do not broaden the published app's CSP or trust an arbitrary URL.
    preview_origin = ""
    if os.getenv("VERCEL_ENV") == "preview":
        host = (os.getenv("VERCEL_URL") or "").lower()
        if (host.startswith("interior-agent-preview-") and
                host.endswith(".vercel.app") and
                "/" not in host and ":" not in host and " " not in host):
            preview_origin = "https://" + host
    def marks(title: str, readonly=False, destructive=False):
        return ToolAnnotations(title=title, readOnlyHint=readonly,
                               idempotentHint=readonly, destructiveHint=destructive,
                               openWorldHint=False)

    # Published 335/335 GLB URLs use this ONE reviewed Blob origin.
    # No wildcard: OpenAI blocks UI templates with overly broad CSP.
    @service.resource(
        HOME_CARD_URI, name="Interior 全屋交互设计器",
        description="在 ChatGPT 内查看 2D/3D 全屋，门窗和房间修改由服务端验收保存",
        mime_type="text/html;profile=mcp-app",
        meta={"ui": {"prefersBorder": True,
                     "csp": {"connectDomains": [
                                 "https://interior.world2.co",
                                 "https://vlwyg51hasygvszb.public.blob.vercel-storage.com",
                                 *([preview_origin] if preview_origin else [])],
                             "resourceDomains": ["https://cdn.jsdelivr.net",
                                                 "https://interior.world2.co",
                                                 "https://vlwyg51hasygvszb.public.blob.vercel-storage.com",
                                                 *([preview_origin] if preview_origin else [])],
                             "frameDomains": []}}})
    def wholehome_editor() -> str:
        return (pathlib.Path(__file__).resolve().parent / "ui" /
                "wholehome-card-v1.html").read_text(encoding="utf-8")

    @service.tool(
        name="plan_home", title="生成并比较全屋方案",
        description="全屋住宅/户型/公寓的首选只读工具。用户说'60㎡一室一厅'、'三室两厅'、'房屋外轮廓'、'两间独立房间'、'门窗与分区'时，Agent 应主动选择本工具，用户无需知道 V2 或 plan_home 名称。生成 2–3 套按评分排序的全屋概念方案，包含独立房间、门窗、已发布家具和布局验证，不保存项目；实测尺寸须来自用户，否则 plan_basis=concept。当前不支持半弧形/曲线外墙，务必明确告诉用户，不能悄悄回退 create_design 或改成矩形并声称满足要求。示例 brief：{'schema':'interior.wholehome.brief.v0','target_area_m2':60,'rooms':{'entry':1,'living':1,'kitchen':1,'master_bedroom':1,'bathroom':1},'variants':3}。",
        annotations=marks("生成并比较全屋方案", True))
    async def plan_home(brief: WholeHomeBrief) -> dict:
        try:
            result = await run_blocking(integration.propose, as_dict(brief))
            if not result.get("ok"):
                return result
            return {"ok": True, "saved": False, "plan_basis": result.get("plan_basis"),
                    "brief_id": result.get("brief_id"),
                    "planning_context": result.get("planning_context", {}),
                    "ranking": result["ranking"], "variants": [
                        {"rank": v["rank"], "variant_id": v["variant_id"],
                         "template": v["template"],
                         "generation_method": ("role_graph_search_v1" if
                                               v["template"].startswith("s") else "template"),
                         "topology_edges": sorted([[d["room"], d["via"]]
                                                   for d in v["doors"]]),
                         "score": v["score"],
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
            network_hash = source_guard.require_network_for_creation()
            return await run_blocking(integration.create, as_dict(brief), title, rank,
                                      base_url, retry_token, source_hash, network_hash)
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
        description="\u4fee\u6539\u5df2\u4fdd\u5b58\u7684\u5168\u5c4b\u9879\u76ee\u3002\u5148\u8c03\u7528 get_home \u8bfb\u53d6\u5f53\u524d project_id\u3001plan \u548c revision\uff0c\u5e76\u5c06 revision \u4f20\u7ed9 expected_revision \u9632\u6b62\u5e76\u53d1\u8986\u76d6\u3002operation.kind \u652f\u6301\uff1afurnish_space\uff08\u91cd\u65b0\u89c4\u5212\u623f\u95f4\u5bb6\u5177\uff0c\u63d0\u4f9b space_id \u4e0e furnish.request\uff09\u3001move_furniture\uff08\u79fb\u52a8\u5df2\u53d1\u5e03\u4e14\u843d\u5730\u7684\u6307\u5b9a\u5bb6\u5177\uff0c\u63d0\u4f9b space_id\u3001item_id\u3001position_floor_cm:[x,y]\uff0c\u5355\u4f4d\u5398\u7c73\uff1b\u670d\u52a1\u7aef\u9a8c\u8bc1\u78b0\u649e\u4e0e\u901a\u884c\u540e\u624d\u4fdd\u5b58\uff09\u3001set_opening\uff08\u65b0\u589e\u6216\u4fee\u6539\u95e8\u7a97\uff0c\u4f20 opening\uff09\u3001remove_opening\uff08\u5220\u9664\u95e8\u7a97\uff0c\u4f20 opening_id\uff09\u3001set_space_boundary\uff08\u66f4\u6539\u623f\u95f4\u8fb9\u754c\uff09\u3001replace_plan\uff08\u66ff\u6362\u6574\u5957\u65b9\u6848\uff09\u3002\u79fb\u52a8\u793a\u4f8b\uff1a{'kind':'move_furniture','space_id':'living','item_id':'armchair','position_floor_cm':[540,410]}\u3002\u95e8\u7a97\u793a\u4f8b\uff1a{'kind':'remove_opening','opening_id':'window_living'}\u3002\u6240\u6709\u4fee\u6539\u5fc5\u987b\u6301\u6709 project_key\uff0c\u672a\u6307\u5b9a\u7684\u5176\u4ed6\u623f\u95f4\u4fdd\u6301\u4e0d\u53d8\uff1b\u5931\u8d25\u4e0d\u4f1a\u4fdd\u5b58\uff0c\u53ef\u4f7f\u7528 undo_home \u64a4\u9500\u3002",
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
