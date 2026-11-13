# Interior S0 — 全家居 Item 模型清单最终合同

**重要修订（2026-11-12）：** 本文件仅签收了早期 500 Family / 1,208 Form 的制作基线，并非全家居的数量上限。已执行新一轮全域枚举，请以 [全家居覆盖报告 v4](HOME_INVENTORY_COVERAGE_REPORT_V4.md) 与 [全量名称清单](HOME_INVENTORY_FULL_NAMES_V4.md) 了解新范围；新增 Family 仍需 Form/语义核对，不能冒充已建资产。

**S1 ????????** [INTERIOR_FIVE_STAGE_PIPELINE_V1.md](INTERIOR_FIVE_STAGE_PIPELINE_V1.md)?? S0 1,208 Form ???? 88 ???? QA + 1,120 ??????????? 37 ? IR ????????????? S2 SQLite ???????????????????????


**S0 范围与结论：完成（机器可核验的设计目录，不代表全部模型已生产或审核发布）。** 这次只冻结物品身份、分类、可复用参数词汇及独立 Form 制作清单；每个 Form 的具体参数范围/几何生成、视觉质量与资产发布是 S3–S9，不应在 S0 虚构。

## 唯一模型和分类规则

**Category → [可选 Subcategory] → Family → Form → Instance 参数。**

- **24 Category**：按主业务功能归类，每个 Family 只有一个主归属。
- **20 个有实际区别的可选 Subcategory**：普通 Family 不经过重复 Group；历史 44 个分类簇中有 24 个与父 Category 重名，因此不再作为对外 API 必经层。子类默认是独立参数域，不盲目继承父类的所有数值。
- **500 Family**：283 个直连 Category、217 个归属专业 Subcategory。
- **1,208 Form**：每个唯一 `family/form` 对应 **一个独立参考形态的 S0 制作记录**；允许多个 Form 通过同一个参数化生成器实现，但必须逐 Form QA。
- **173 个语义参数**是类型/单位/范围职责词汇的设计合同，绝不是已经对 1,208 Form 全部提供可运行尺寸参数。
- 尺寸（80cm、120cm 等）、材质、颜色、旋转、安装环境、摆放数量、组合场景不生成新 Form；若真实拓扑、运动机构或零件关系不能在现有 Form 表示，才增加一个新的 Form。

## 准确制作数目与现有源码

| 层 / 数量 | 当前基线 |
|---|---:|
| S0 独立 Form 参考模型 | **1,208** |
| 当前真实 Blender Registry 已登记 | **88**（含 1 个需统一源码 ID） |
| 还没有对应 Blender 源码的候选 | **1,120** |
| 需要新增的独立生成器代码 | **未固定**，多个 Form 可复用生成器，不能把 1,208 当成代码文件数 |
| 现有源码抽取的实际参数描述 | **601**（88 个 Form 全量；原 72 Form 504 项＋新 16 Form 97 项） |
| 当前正式资产入库 / 浏览器人审 | 本 S0 不确认，不能拿 Registry 数代替已入库数 |

原来的 1,206 个候选 Form，经 **29 条路线图身份裁定**：**27 条复用/规范化到既有 Form（含组合场景与尺寸后缀）**，新增 **2 条真正独立拓扑**：
- `lamp/linear_pendant`：线性吊灯（不同于圆顶/球型吊灯）。
- `partition_screen/open_slat`：开放格栅隔断（不同于折叠屏风）。

`bench/dining_straight` 是 Blender 中已注册的实际源码 ID，S0 统一为 `bench/dining`；**在 S3 统一源码注册名，而不是增加双 ID 向后兼容层。** 实测 Blender 源码有 88 个参数化原生描述条目集合，总计 601 个参数；冻结的 S0 源码快照专门保留证明，不等于 88 个已获正式批准的 GLB。

## 统一产物与谁来接

| 文件 | 唯一职责 | 消费者 |
|---|---|---|
| `catalog/home_categories.v1.json` / `home_object_inventory.v1.json` / `home_parameter_profiles.v1.json` | 主分类、Family/Form 候选、继承需求 | S0、S1 |
| `catalog/s0_identity_decisions.v1.json` | 29 项路线图名称裁定、2 项专业领域归属、1 个旧 Registry 名称迁移 | S1 规划器、S3 源码作者 |
| **`catalog/s0_item_model_inventory.v1.json`** | **1,208 条唯一可生产参考模型制作目录**，每项有 Category/Family/Form/操作/材质槽/参数域/源码状态 | S1 生成真正缺口及任务，S3 逐件作者 |
| `catalog/s0_runtime_source_parameter_snapshot.v1.json` | 88 Form 601 个真实参数规格，真实 Blender 5.2.3 及源码 Tree OID 固定 | S1 Registry 比对、S3 参数模板 |
| `catalog/s0_acceptance_receipt.v1.json` | 分类数量、待建数量、原始资料 SHA、源代码指纹、S0 与 S3 职责边界 | S1 准入门禁 |
| `catalog/home_parameter_ontology.v1.json` | 173 共享语义参数类型/单位的单一字典 | S3 参数设计、S4 构建检查 |

程序：`python -m tools.production.s0_finalize --runtime output/production/s0_final/registry_full.json --out output/production/s0_final`。

*验收边界*：S0 完成意味着上述 **1,208 个 Item/Form 独立制作单位均被枚举且无重复 ID、39? 不存在未解决名称冲突**；**不意味着**已经完成 1,208 个模型、为所有 Form 找到了全部数值范围，或支持全部 Browser 动态编辑。源参数的 308 个可选语义提升决定、1,120 个未来 Form 的具体参数设计、7 个几何扩展和 9 个材质扩展的真实实现，均留给 S3/S4。原 S2 队列引用未归一化旧路线图，**S1 必须重新按本合同对账后才能开放新的 S2 领取**。

**签收形式：S0 机器审计 + ChatGPT 设计合同审查。最终每件模型的人类质量审批始终独立。**