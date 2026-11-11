# Interior 全家居语义类别与真实尺寸体系（v1 规划）

事实依据：2026-11-11 Windows Blender 5.2.3 / Claude 源码 `e833d10` 实测
`31 families / 72 forms / 504 param slots / 173 distinct parameter keys`。
Mac 的 `cloud/manifest.json` 独立含相同的 31 families / 72 forms，
但尚不代表资产已经经过云端批准和发布。

本规划遵守 `AGENTS.md`、`docs/SYNC_POLICY.md`、
`docs/SCHEMA_DISCOVERY.md`、`docs/ONE_WORKSPACE_POLICY.md`：
Mac 负责语义、Space、布局求解、MCP 和 UI；Windows 负责 Blender 几何、
参数源注册和 QA。不改正式九工具合同，不为每个类别增加 MCP 工具。
无历史版本兼容适配器，不复制或强制改变现有 72 个生成器。

## A. 与 Bloomroom 相同的组合方法

- **Category**：用户看得懂的家居功能类，如 Seating、Storage、Lighting；
  含共用设计语义，不是假设所有家具共享全部物理字段。
- **Family**：几何生成家族，如 `sofa`、`chair`、`wardrobe`；
  对应 Windows canonical Blender generator/registry。
- **Form**：具体结构，如 `sofa/two_seat`、`sofa/L_corner`。
  形态拥有独立支持参数表，禁止传入未知参数。
- **Instance**：一件物品在某个真实空间中的配置，包含稳定 item_id、
  form、已选参数、已确认的 GLB asset SHA、实际测量 bbox、与墙/门窗/其他
  物品的相对 anchor。相同 Family 可有多个物品实例与材料。
- **Space**：真实结构；墙段、门、窗、柱、固定暖气片、层高/斜顶。
  它们先于家具求解；门窗属于 Space openings，不能当随意摆放的沙发。

`catalog/home_categories.v1.json` 包含 24 个可扩展 Category，
现有 31 Family 分别明确归到一个主类别；
未来可以提供跨类别的标签，但不复制生成器或对外提供并行实现。

### 24 类别与现有 Family

| Category | 当前 Family | 新增范围 |
|---|---|---|
| seating 坐具 | sofa、armchair、chair、banquette | 脚凳、长椅、办公椅、模块化座椅 |
| dining_tables 餐桌 | table | 桌板/支撑组合 |
| occasional_tables 茶几边几 | coffee_table、side_table | 玄关窄台、可升降茶几 |
| workstations 工作家具 | desk | 转角台、升降桌、工作椅 |
| storage 收纳 | cabinet、wardrobe、shelf | 鞋柜、模块柜、入口挂架 |
| sleeping 床具 | bed | 高低床、床边收纳 |
| lighting 灯具 | lamp、string_lights、candle | 线性吊灯、壁灯、轨道灯 |
| soft_furnishings 织物 | curtain、cushion、rug、throw、tablecloth | 百叶帘、遮光帘、窗纱 |
| tabletop 桌面用品 | tableware、tray | 餐具、厨房小物 |
| mirrors_art 镜子墙饰 | mirror | 画框、挂画 |
| plants_floral 植物花艺 | plant、flowers、vase | 花箱、花架 |
| accessories 装饰物 | books | 收纳篮、小摆件 |
| celebrations 活动布置 | balloon、banner、gift_box、cake | 更多节日饰品 |
| architectural_shell 建筑结构 | 暂无 | 门窗、墙板、踢脚线、隔断、台阶 |
| kitchen_systems 厨房 | 暂无 | 橱柜、台面、水槽、吊柜 |
| bath_plumbing 卫浴 | 暂无 | 马桶、台盆、淋浴、浴缸 |
| laundry_utility 家务 | 暂无 | 洗衣收纳、清洁工作区 |
| appliances 家电 | 暂无 | 冰箱、烤箱、洗衣机 |
| media_smart_home 影音智能 | 暂无 | 电视、音响、网络设备 |
| climate_air 暖通 | 暂无 | 暖气片、空调、新风 |
| circulation_accessibility 动线无障碍 | 暂无 | 门净宽、走廊净宽、扶手、楼梯 |
| outdoor_garden 户外庭院 | 暂无 | 花箱、户外座椅、铺地 |
| children_pets 儿童宠物 | 暂无 | 儿童房家具、宠物床 |
| safety_security 安全消防 | 暂无 | 烟感、报警器、灭火设施 |

此表为**开放类别总表，不是当前已生产的 24 类模型**。
新增厨房、卫浴、门窗、楼梯等先要 Mac Space/安装/安全语义准入，
再可在 Windows 生成对应 Blender 模型。示意资产不宣称建筑规范合规。

## B. 共享参数组织方式

共同**语义**不等于所有形态同样宽高。在相同类别内共享字段含义和单位：

- universal: `category`, `family`, `form`, `material_ref`, `mount_ref`,
  `measured_bbox_cm`, `orientation`, `clearance_profile`。
- dimensions: `width_cm`, `depth_cm`, `height_cm`, `diameter_cm`,
  `seat_height_cm`, `surface_height_cm`；
  只针对形态实际拥有的项目暴露。
- appearance: `finish_ref`, `wood_ref`, `fabric_ref`, `colorway`；
  只有已注册/已生成的材质值有效。
- function: `seating_capacity`, `drawer_count`, `shelf_count`,
  `door_action`, `light_power_w`, `light_temperature_k`；
  由 form 专属能力声明。
- spatial: `mounting`, `anchor_wall_id`, `anchor_item_id`,
  `wall_offset_cm`, `swing_envelope_cm`, `clearance_front_cm`；
  Mac 空间引擎校验，Agent 不应任意传 GLB 地址或自由世界坐标。

最终物品可表示成：

```json
{
  "category":"seating",
  "family":"sofa",
  "form":"two_seat",
  "dimensions_cm":{"width":180,"depth":89},
  "appearance":{"fabric":"sofa_fabric"},
  "placement":{"relation":"against_wall","wall_id":"wall-west","align":"center"},
  "validation":{"measured_bbox_cm":null,"clearance_passed":null}
}
```

这是 **目标语义 DTO**，不是现在生产 MCP 的输入 Schema。
未知的实测值必须留 null；不能把形态默认尺寸等同实测尺寸。
最终服务端将语义映射到 Windows 注册表有效参数、再到已批准预生成尺寸，
禁止对外提供任意参数时假装云端能够即时 Blender 生成。

## C. 真实空间感知与尺寸验收

### 1.8 米沙发 / 2.5 米墙

固定使用厘米：墙面可用宽 = 250，沙发生成实测宽 = 180。
比例 = 180/250 = **0.72**；剩余宽度 = **70**，居中时两侧各 **35**。
若墙上有门窗/散热片/结构柱应先从可用墙段中扣除；
装饰比例通过固定现实比例的俯视/轴测机位表现，而非自动缩放。

运行顺序：
1. 获取墙面 **实测** 250cm、净高、关联门窗、家具和障碍。
2. 读取沙发实例经过 Blender 测量的尺寸，不把名义 `width=180`
   当作已验证 mesh 宽度（bbox 可能因脚、扶手或软包略有变化）。
3. 计算家具投影范围、默认居中偏移量；靠墙距离按实际背部、踢脚线配置。
4. 在墙段及整个房间做碰撞、门扇开启、放置净空、可达性验证。
5. 输出真实尺寸标签、离墙两侧剩余距离和警告；提供不同宽度方案比较。
6. 3D Viewer 物理一致：`100 cm = 1 Blender m`，
   相同空间与家具 mesh 单位一致，记录 camera/orthographic scale；
   不为了“看上去更宽敞”私自把家具缩小。

`clearance` 不是一刀切 90cm：不同房间/用途/用户要求不同。
例如餐椅拉出空间、衣柜门扇、厨房台面作业距离各自独立。
安全与无障碍合规标准需要按国家/项目另外核对，不能凭渲染假设通过。

### 每件模型最小数据合同

`source_commit`、`category/family/form`、`requested_params`、
`normalized_params`、`measured_bbox_cm`、`mount/anchor`、
`support_surfaces`、`clearance_envelopes`、`material_slots`、
`glb_sha256`、`geometry_qa`、`visual_qa`、`rights`、`reviewer`。
未审核字段不得填虚假的通过状态。

## D. 从类别列表扩展模型

机器读取 `catalog/model_roadmap.v1.json`；现有 55 项候选任务分四级：

- P0（18）：已经注册的模型，生产真实尺寸/材质变体；
  第一个是 180cm 双人沙发，以 250cm 墙面验证。
- P1（13）：缺少的普通家具形态；ChatGPT/Codex/Claude 需要编写
  Windows 注册表/生成器的真正新几何、经 QA 和 PR。
- P2（18）：厨房/卫浴/门窗/固定家电；
  必须先做 Mac Space/安装/接口准入，防止生成精美但不可装入房间的模型。
- P3（6）：户外/儿童/宠物/安全及 HVAC 延伸；需先核实适用工程标准。

Roadmap 是增量的：继续从 24 类别扩充，先完善日常家居实际使用，
不追求用堆砌 GLB 的数量充当空间设计能力。

## E. 夜间自动化如何协同既有 Night Factory

已在用的 Windows `InteriorNightFactory-Windows` 每晚 00:30–08:30
每 30 分钟检查一次；它处理 144 项固定 `jobs.v1.json` 的一半任务，
以及 Mac 在本机处理另一半。不改它的调度、状态库或执行代码。

另有 `tools/catalog_roadmap.py`（Mac owner，独立 SQLite 状态、
输出在 `output/catalog_roadmap.sqlite3`），为新的 ChatGPT 夜间
选单保存当夜最多**一个**任务。其设计不替代已有 Night Factory：

```bash
# Mac：纯只读 Schema 检查
python3 tools/catalog_roadmap.py validate
# Mac：仅查看下一个可生产任务
python3 tools/catalog_roadmap.py next
# 真实授权的 ChatGPT 夜间执行前
python3 tools/catalog_roadmap.py claim
# 仅完成 Windows workflow build+verify、重新读取 item GLB SHA 后
python3 tools/catalog_roadmap.py complete --job IR-001 \
  --run-id ir-001-some-run --sha256 <ACTUAL_64_HEX_SHA>
# 若设备、源码或 QA 不可用，记录阻塞，绝不伪造完成
python3 tools/catalog_roadmap.py block --job IR-001 --note "reason"
```

Windows ChatGPT（通过已授权 OWL LAB）按 `AGENTS.md`：
- 只使用**独立干净的 Windows 模型工作区**；保护 task22、Claude 和
  detached Night Factory 工作区。新几何代码需按 Windows 组件 PR 管理。
- Windows 原生 `Blender 5.2.3 -b -t 1`，
  `tools/component_factory/workflow.py build/verify`；
  检测已有 Blender 或锁占用时跳过，不并行烧机器。
- 夜间只允许产出 `candidate_verified`；不 `stage`、不写 approved
  manifest、不上传 Blob、不发布生产、不更改 MCP 九工具。
- 早晨现有 08:45 日报继续只读汇总；用于模型质量/版本审查。

**限制：** 系统 Task Scheduler 是可靠本地执行器，
ChatGPT 的夜间推理/编写新几何则依赖单独的定时 Agent 任务和当时
OWL Windows 权限。订阅不等于自动的 API 后台建模服务；
如果调度器运行时无法访问 Windows，必须报告阻塞，
不能说“夜里已生成”。未审核的模型仍不得上线。

## F. 验收门槛与下一轮

1. 分类映射覆盖现有 31 family，27 个多形态家族应共享类别语义，
   不覆盖各 form 独立有效参数；
2. 1.8m/2.5m 比例案例生成实际 GLB + 相同厘米坐标的 Viewer 图；
3. 优先覆盖狭窄、常规和大空间，验证不同长宽的家具关系/门扇；
4. 新 P1/P2 form 需要真实 Blender 产生 + 复导入 + 视觉评审 + PR，
   不能仅凭目录待办字段标记模型已实现；
5. 公共九工具不变；类别发现与建议规则先内部，正式 UI/Schema
   改动在 Preview 验收通过后纳入单一集成 PR。

本次规划不启动 Blender、不变更线上资产目录/Blob、不自动扩容
生产数据库。现在需要的是可审计的“真实尺寸 → 位置 → 验证 → 预览”
闭环，而非更多未经验证的模型数量。
