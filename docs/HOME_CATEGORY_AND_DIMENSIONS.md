# Interior 全家居语义类别与真实尺寸体系（v1 规划）

> **2026-11-12 后续规范**：模型与材质的统一生产合同已在
> [PARAMETRIC_COMPONENT_SYSTEM.md](PARAMETRIC_COMPONENT_SYSTEM.md) 建立；机器可读数据见
> `catalog/parametric_rules.v1.json`、`catalog/parametric_adapters.v1.json`
> 及 `schema/parametric_template.v1.json`。下文关于 37 个新形态及 18 个
> 运行时参数场景的边界仍保持生效。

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

## D. 模型扩展与参数化渲染的边界（用户确认）

**新的模型 = 新的几何形态（family/form），不是相同形态的不同尺寸或颜色。**
一个可调宽度的双人沙发无论 150、180 还是 200cm，都属于同一
`sofa/two_seat` 模型。改变尺寸、材质和符合现有形态定义的布置，
应通过参数和 Three.js 运行时表现；**不得为每个数值烘焙一个新 GLB 并计入模型数**。

正式家居模型扩展路线图：`catalog/model_roadmap.v1.json`，共 **37 个新模型形态**：
- P1（13）：新的活动家具形态，供夜间 Windows ChatGPT 在独立工作区编写生成器、Blender 验收。
- P2（18）：厨房、卫浴、门窗等固定设施，先由 Mac 完成空间/安装规则，再由 Windows 建模。
- P3（6）：户外、儿童/宠物、安全与暖通，等待领域与安全标准确认。

原来的 18 项 P0 **已从模型生产队列移除**，作为 `catalog/parameter_scenarios.v1.json`
里的 **18 个运行时参数与空间比例验收场景**；不属于“待建模型”。

### Three.js 真正参数化，并不只是 `scene.scale.set`

当前生产 Viewer `cloud/public/viewer.js` 只通过 GLTFLoader 加载静态 GLB，
设置 `position_cm` 和 `rotation_deg`，**还没有按模型参数重建几何**。
之后的 Mac 运行时设计应采用按形态声明的三种策略：

1. **真实可参数化几何**：Three.js `BufferGeometry` / 装配部件节点，
   例如伸缩沙发座面/重复坐垫模块，而扶手、沙发脚和缝线维持真实尺寸。
2. **带约束的部件局部变形**：分离固定端件与可伸缩中间件，
   只能作用于已声明的可变形组件；保持 UV、法线、接缝正确。
3. **仅在形状安全时进行整体缩放**：如纯盒体、某些简洁桌面。
   绝不能把整个沙发、人物、圆灯或复杂织物整体横向拉长来伪装参数化。

Agent 负责传递 `width_cm`、`depth_cm`、材质、相对墙/物件的关系；
Mac Schema 验证范围和单位；Three.js 生成或变换符合形态声明的几何，
再回传有效占地（或使用经过证明的参数化包围盒）给布局验证。
一个数值是否支持**连续变形**由 `form` 的运行时能力声明，而不是默认全部支持。
缺少这种支持时，不能谎称“传任意参数即可渲染”；应给用户有据可查的最近可用资产或提示尚未支持。

例如 2.5m 完整可用墙上的 1.8m 沙发，按有效几何尺寸 180cm
可得 72% 占墙比、剩余 70cm，居中每边 35cm；
这是一项**计算预期**，并非当前 Three.js Viewer 已通过的几何测量，
实施后必须在 Browser Viewer 和空间校验器中验证。

## E. 夜间自动化与旧 Night Factory 的关系

现有 Windows `InteriorNightFactory-Windows` 和 Mac Night Factory 仍有
原来 144 条参数变体清单；它们执行的是**旧的预烘焙计划**，
不能因为旧计划的成功数上升，就认为新增了全家居几何模型。
本次没有擅自修改、停用这两台机器的系统计划任务；
后续通过单独的有验收证据的 PR，在 Three.js 连续参数渲染功能完成后，
调整或退休多余的 GLB 变体烘焙。

新的 ChatGPT 夜间新模型任务读取 `catalog/model_roadmap.v1.json`，
由 `tools/catalog_roadmap.py` 管理独立的每晚最多一项领取状态。
**只有 P1 的新 form** 属于可以先尝试自动建模的队列；
P2、P3 尚需 Mac Space 语义与安全准入。

```bash
python3 tools/catalog_roadmap.py validate
python3 tools/catalog_roadmap.py next
# 第一个真正新模型 IR-019 = ottoman/round
python3 tools/catalog_roadmap.py claim
# Windows 生成器 source + Blender workflow.py build/verify + 实测 SHA 之后
python3 tools/catalog_roadmap.py complete --job IR-019 \
  --run-id ir-019-ottoman-round --sha256 <ACTUAL_64_HEX_SHA>
```

Night Agent 通过 OWL LAB 在 Windows **独立干净组件工作树**
设计新 `family/form`，申报准确的尺寸、共享语义、部件结构、
材料与挂靠方式，执行 Blender `-b -t 1`、`workflow.py build/verify`
并保留日志、GLB、SHA、预览图。源码走独立 Windows 组件 PR，
人工视觉审核之前**不 stage、不写 approved manifest、不上传 Blob、不公开发布**。

夜间推理调度依赖授权 Agent 工具在线和正确工作区；若无权限、
机器离线或 Blender 占用则报告阻塞，不捏造成功。
既有 Night Factory 每 30 分钟批产变体不是夜间 ChatGPT
自行创作全新家具的证明。

## F. 验收与产品方向

1. 类别和 31 个现有 Family 维持唯一映射；当前 72 Form 继续有效。
2. **18 个参数场景**验证 Three.js 的真实尺寸、形状保持、材料、
   浏览器中比例显示和布局校验；这些不需要 18 个新 Blender 模型。
3. Mac 实现 `requested/effective/measured_dimensions_cm` 的区分，
   不允许旧 GLB 的单轴整体缩放把用户感知尺寸做假。
4. 37 个新增 Form 由 Windows 生成器生产，按实际 GLB、预览、SHA、
   视觉审核、PR、云端发布各阶段分别验收。
5. MCP 九个公开工具保持不变；Runtime 适配先在 Preview 验证。
6. 当前一切均为设计+排产范围的改动，**Three.js 参数化运行时尚未实现**，
   不冒充用户已能在线自由调节所有家具尺寸。

本次修正只改变 Mac 的分类/路线图/队列与测试，
不修改原有 Blender generator、旧 Night Factory 工作树、
Vercel 生产、GLB 资产或 OAuth。
