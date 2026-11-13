# Interior S0 — 全家居分类与参数合同 v2（候选验收）

**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


> **状态：分类结构与候选合同已完成验证，整个全家居 Form 级参数系统尚未达到最终验收门槛。** 不得将 1,206 个形态、173 个语义或 schema-only 几何/材质能力宣传为 Blender / Three.js 均已支持。

## 1. 唯一对外层级（取消重复 Group）

**Category → [可选 Subcategory] → Family → Form → Parameter**。

- **Category**：按物品的主要功能归类。当前 24 个；每个 Family 只能有 1 个主 Category。
- **Subcategory**：仅当确有专业参数/几何规则差异时存在。当前 **20 个有意义的专业细分领域**；其余 **24 个与 Category 同名的占位 Group 不进入统一 S0 输出**，即不要求同一实体重复分类两次。
- **Family**：物品/部件族，当前 500 个，唯一名称；其中 **283 个直接属于 Category、217 个属于专业细分域**。
- **Form**：结构拓扑、功能机制或不可通过现有 Form 参数/离散结构开关表达的差异，当前 1,206 个候选。尺寸、颜色、材料、朝向、场景摆放**不是**新 Form。真实身份使用 `family/form`，与 Category/环境标签分开。
- **Parameter**：可复用的类型语义字典（173 名称）＋ Form 原生具体控件＋实例值。强制说明来源、物理单位、有效性、约束、物理影响及是否通过实际运行时验证。

**分类示例：** `seating → sofa → two_seat → width_cm/seat_height_cm`，**没有重复的 seating Group**；`outdoor_garden → outdoor_shade → parasol → cantilever → span_cm/deploy_angle_deg` 才使用专业 Subcategory。

**继承规则：** 全局类型/单位字典 → **Category 默认参数域 或 专业 Subcategory 独立参数域（二选一，不盲目合并）** → Family 的结构与材质槽 → Form 专属参数范围和几何操作 → 实例传值。例如健身车不应从办公书桌继承桌面高度。室内/阳台/户外、安装方式、环境暴露是**正交属性**，不能靠复制 Family 名称表示。

## 2. 已核对的真实数字

| 范畴 | 数量 | 可否称已实现 |
|---|---:|---|
| Category | 24 | 分类基线，非所有世界物件 |
| 有效可选 Subcategory | 20 | 已移除 24 个重复的强制 Group |
| Family | 500（283 直系 + 217 专业域） | 全部有设计级资料，非全部有 Blender |
| 候选 Form | 1,206 | 均有继承的设计级参数/几何/材质描述；非全部有专属数值范围 |
| 全局语义词汇 | 173 | 类型/单位/来源明确；**173/173 仍为合同级** |
| 历史 Windows Form 参数快照 | 72 个 Form、504 个原生参数 | 已记录各参数的原生类型、默认值/枚举/范围与角色 |
| 原生参数直接映射到所属参数域 | 79 | 语义名称及单位吻合；不是视觉/几何实现验收 |
| 材质控件与槽位关联 | 117 | 是导出前的槽位提案，不是 Browser PBR 验收 |
| 额外候选全局同名映射 | 59 | **需人工/代码审核才能确认** |
| 其余 Form 原生专用控件 | 249 | 需明确保留为 Form-local 或映射到全局语义，不能随便猜 |
| 仍待正式语义归属审查 | **308 = 59 + 249** | **S0 参数映射门禁未通过** |
| 尚无 Form 原生规格快照的候选 | **1,134** | 新 Form 在 S3 建模前必须补专属参数约束 |
| 已注册 Blender Form | **88（46 Family）** | 其中 16 项未纳入历史 72 Form 快照，1 项不在原始 1,206 候选清单 |
| 新扩展路线图与基线不一致 | **29/37** 项 | 部分疑似别名或尺寸后缀，例如 `door/swing_80`，不得直接新建重复 Form |
| 几何操作 | 16（9 基础 + 7 新增） | 新增 7 项仍为 schema-only |
| 材料体系 | 23（14 基础 + 9 新增） | 新增 9 项仍为 schema-only |

**范围边界：** 枚举的是适用于室内、阳台、庭院等场景的可见物品形态，不是全球商品 SKU 全量，也不是所有装置符合建筑、消防、电气或安全认证的保证。新增品类、专业参数必须通过唯一的版本化词汇管理入口扩展，不能偷偷创建参数别名。

## 3. 各层应该承载什么参数

| 层 | 范围及数据 | 规则 |
|---|---|---|
| Global | `width_cm`、`height_cm`、位置、单位、材质通道等通用语义 | 只定义语义、类型、单位，**不臆造全品类尺寸范围** |
| Category | 家具用途、基本空间适用、基类物理约束 | 直接隶属的 Family 才默认继承 |
| Optional Subcategory | 户外遮阳风荷载/展开、健身器材运动净空、给排水等 | 专业参数域按适用性选用，不强制每种物品具备 |
| Family | 组成结构、通用操作、所需 Material Slot、候选 Form | 无法表达的结构差异进入 Form |
| Form | 精确参数键、类型、取值范围、默认值、受影响几何 part/anchor、碰撞与结构依赖 | **Form 作者必须逐项签署具体数值与效果后，才能进入构建 QA** |
| Instance | 用户请求参数与环境、分区、坐标、朝向、版本指纹 | 校验是否与 Form 已接受的范围一致；不覆盖物理约束 |

**控制参数分类**：几何尺寸 252、几何结构 88、外观/材质选择 117、图案 3、灯光 20、程序性控制 24（历史 72 Form 的 504 个原生控件）；不是所有控件都应映射成 173 个全局语义。例如材质控件应该绑定 Material Slot，而随机种子是 Form-local 程序控制。

## 4. 什么才叫 S0 真正完整（不能跳过）

1. 分类治理：以 v2 可选 Subcategory 为唯一对外合同，清理其他入口中的重复 Category/Group 要求；评估 `home_fitness` 归 `workstations`、`solar_power_outdoor` 归 `media_smart_home` 是否合理。
2. 物品身份：对 29 个路线图候选和 1 个已注册但不在候选列表中的形态逐条判定 **reuse existing / genuinely new topology / rename canonical / reject size-only**；唯一 Family/Form 索引无别名冲突。
3. 参数字典：308 个未审映射逐条明确是通用物理语义、Form-local 控件还是材质/灯光控制；禁止无依据的跨物品同名映射。
4. Form 约束：对 1,134 个**未建模候选**，S0 保留正确的 Form 作者待办合同；真正数值范围、默认值、尺寸适配与物理效果由 S3 逐件实现并验收，不能提前伪造。现有新 16 Form 由 Windows 同步真实 Registry 参数规格及证据。
5. 实现边界：7 个几何和 9 个材料扩展的 schema 完整性与 Blender/Browser 实现状态必须分列，后者不属于 S0 直接完成的证明。
6. 审核通过后，生成明确的 **S0 签收回执**（分类、语义、身份、范围、版本 SHA、负责人），再允许 S1 以新合同刷新任务规划。

## 5. 已实现的可重复审计

`python tools/production/s0_canonical.py --out output/production/s0_v2/canonical_catalog.json --runtime output/production/s0s2-acceptance/registry_runtime.json`

产生 **一个统一投影视图**：24 Category、20 个可选 Subcategory、500 Family、1,206 Form、173 个语义定义、504 个原生参数的分类回执与 29 个身份冲突清单。不会启动 Blender、执行 S3、批准模型或改变云端资源。

CURRENT: The old combined S0-S2 audit entrypoint is retired. S0 source is catalog/home_inventory_open_world.v4.json and Stage-1 worklist is catalog/execution_worklist.v1.json.

**当前适合的结论：S0 分类继承机制已定型，整体全家居参数体系仍处于待补全/待审核状态。不要提前推进 S1/S2 的新任务。**
