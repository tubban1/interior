#!/usr/bin/env python3
"""Create readable Chinese top-500 model queue from the immutable S1 candidate plan."""
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
doc=json.loads((ROOT/"catalog/model_500_priority_plan.v1.json").read_text("utf8"))
receipt=json.loads((ROOT/"catalog/model_500_plan_receipt.v1.json").read_text("utf8"))
selected=doc["selection"]
labels={
"S3_candidate_after_acceptance":"源码可预检",
"requires_geometry_foundation":"几何基础未完成",
"requires_space_contract_preflight":"空间安装合同未完成",
"requires_Form_topology_definition":"Form 待定义",
}
m=[
"# Interior 500 个新模型：从 2,973 个 Family 中优先选型",
"",
"**规划日期：2026-11-12。此清单是待授权的 S1 生产计划，没有启动模型生产，也没有提交 OpenAI。**",
"",
"## 统计与数量口径",
"",
"- 全部 **2,973 个 Family 候选都已评分并排名**，另用覆盖约束选择 500 个首批新模型。",
"- 本轮 **500 个是新增的独立首个参考 Form 模型目标**；已有 88 个 Blender 注册 Form 不重新生产。理想源码总量为 588，但不能将其等同于已验收或已发布资产。",
"- 500 个当中，**209 个有已枚举 Form 且没有已知几何阻断**，121 个需补高级几何能力，170 个新 Family 还需要确定首个 Form。",
"- 413 个近名重叠待核对 Family 已从这 500 个候选中排除；名字/同义词复核记录见 catalog/home_inventory_name_collisions.v4.json。",
"- 生产速度 50/夜是计划目标，**不是已经验证的 50 个合格资产/夜**。实际模型要经过 S4 构建、S5 技术验收、S6 视觉验收和发布审核。",
"",
"## 10 晚生产计划（从 MCP 实际提交后的第一个合格生产夜起算）",
"",
"| 夜晚 | 目标新增 | 目前有 Form | 无已知几何阻断 | 需先解阻 | 状态 |",
"|---:|---:|---:|---:|---:|---|",
]
for b in doc["nightly_batches"]:
    m.append("| {} | 50 | {} | {} | {} | 未派发 |".format(
      b["night"],b["known_form"],b["ready_in_S1_subject_to_acceptance"],
      b["blocked_at_plan_time"]))
m += [
"",
"**注意：第 5 晚起按当前证据会出现依赖阻断。** 为达 50/夜，必须同时由源码作者补齐缺少的几何引擎和首个 Form 身份，经过独立校验后才能领取；无法解阻的槽位不得使用假模型或重复尺寸变体填数。",
"",
"## 30 个 Category 首批新增模型配额",
"",
"覆盖额度体现家居设计使用场景，而不是官方商品数量或用户行为统计；下一版可以按真实客户需求数据再排序。",
"",
"| Category | 新增模型目标 |",
"|---|---:|"
]
for cat,n in sorted(doc["category_quota"].items(),key=lambda x:(-x[1],x[0])):
    m.append("| {} | {} |".format(cat,n))
m +=[
"",
"## 500 个模型逐项清单",
"",
"同一个 Family 在本批只选择一个待建参考 Form。已有 S0 Form 指向原始定义；新 Family 的 Form 不编造，明确标成待定义。",
"",
"| 顺序 | 夜晚 | Category | 中文名 | Family ID | Form ID | 开工状态 |",
"|---:|---:|---|---|---|---|---|"
]
for row in selected:
    i=row["rank"]
    m.append("| {} | {} | {} | {} | {} | {} | {} |".format(
      i,(i-1)//50+1,row["category"],row["name_zh"].replace("|","/"),
      row["family_id"],row["first_form_proposal"] or "待定义",
      labels.get(row["readiness"],row["readiness"])))
m +=[
"",
"## 谁来做，怎么记录验收",
"",
"- S1 作者：将 2,973 Family 的排名结果与前 500 名生产目标保存在 catalog/model_500_priority_plan.v1.json，连同 30 品类配额、每项分数及阻断原因。",
"- S2：在原 37 条遗留队列安全迁移后，单一 durable 队列领取已解除门禁的任务；本轮**不写入、不启动** S2 队列。",
"- S3 ChatGPT/Codex：逐个确定 Family/Form 几何身份，产出独立参数化 item 源码；不得将大小、颜色和材质变体作为新增独立 Form 冲量。",
"- S4 Windows Night Factory：单 Blender 进程、后台参数化构建、记录日志及 SHA 和输出资产；不得并行多 Blender 进程。",
"- S5/S6 独立技术与视觉 QA：不通过不入库；Claude 只接 S7 有证据的缺陷修复。",
"- Cloud 发布：仅发布通过 QA 且所有权、材质、尺寸和 GLB/Viewer 验收的资产，与公开 MCP 9 个工具合同解耦。",
"",
"## 并行提交 OpenAI 的策略",
"",
"- **冻结 MCP 9 个用户目的明确的工具**，不要为了新增家具添加新的公有工具或改变工具 Schema。以当时真实云端功能与当前可公开资产作为宣传范围。",
"- 提交前先用真正可用的模型验证有家具的 create_design、修改、查询、Viewer；OpenAI 不只审核工具，还检查隐私、权限、服务器、案例和 UX。",
"- 官方没有固定两周审核 SLA。审核窗口期间允许持续补充模型并经过独立 QA；不建议未经验证就改工具定义。",
"- 机器和身份：Mac 主仓库负责规划/服务端，Windows Worker 做 Blender，双方共享 Git 主线和工单协议。Night Worker 不使用开发工作树的临时代码进行自动派发。",
"",
"**本次计划不是线上任务执行报告。不能把 500 个已排号模型称为已生产、已通过审核或已上架。**",
]
out=ROOT/"docs"/"MODEL_FIRST_500_10_NIGHTS_V1.md"
out.write_text("\n".join(m)+"\n",encoding="utf8")
print("500_READABLE_MODEL_ROWS",len(selected),"DOC_LINES",len(m),"DOC_FILE",out)
