# Interior 参数化组件与材质合同 v1 — 先定义规则再扩展家居模型

> 状态：**架构合同 + 机器可读全品类适配 + 单元测试**，不是 Three.js 连续几何/材质已实现。
> 最后审查：2026-11-12。遵循 `AGENTS.md`、`docs/SYNC_POLICY.md` 和
> `docs/ONE_WORKSPACE_POLICY.md`；Mac 拥有 Schema/空间/Studio，Windows 拥有 Blender 几何与材质。
> 公开九工具 MCP 合同不变；不影响 Windows task22、Claude 和夜间 Night Factory 工作树。

## 1. 核心结论：模型与参数有直接关系，但不是相同概念

- **模型扩展 = 新的独立形态或拓扑**：沙发直排 / L 型、衣柜平开 / 推拉；
  当前 Roadmap 中 37 个新增形态（P1=13、P2=18、P3=6）。
- **几何参数扩展 = 在同一形态内调整尺寸、模块数或机构状态**：
  150/180/200 cm 的同一结构沙发不是三个新模型，除非座位结构
  实质变成独立形态或需要离散几何模板。
- **材质参数扩展 = 不改变物体几何的前提下重新指派物理材料/配色/图案**：
  布料的颜色、纹理和 pattern 不应膨胀成 GLB 版本组合；仅特殊
  织物几何、压花、刺绣、厚度等真正影响形状时才联动几何或换模板。
- **真实尺寸不是外观参数**：所有单位 cm；请求尺寸、实际拼装后
  有效尺寸、最终 Mesh 包围盒、通行/门扇净空分别记录并验证。
- **算法只能执行已有授权能力**：`form` 必须声明可缩放区域、
  固定件、可重复件、合法参数区间和结构阈值。未知数值、超界、
  尚未实现的浏览器变形必须报错或明确降级，不得静默放大 GLB。

## 2. 合同分层与实现位置

| 层 | 数据 | 权威来源 | 作用 |
|---|---|---|---|
| Category | 24 类 + 共享语义 + 材质族 | `catalog/home_categories.v1.json` 和 `catalog/parametric_rules.v1.json`（Mac） | 明确空间约束和类别通用规则 |
| Family/Form | 31 family / 72 form | Windows Blender 注册表 `e833d10` | 具体验证的建模入口和字段 |
| Source params | 504 字段、默认值、范围、枚举、单位 | `catalog/form_parameters_windows.v1.json`（Windows 只读快照，需 PR 更新） | 不猜测尺寸范围 |
| Form adapters | 72 项参数角色映射 + 几何建议 | `catalog/parametric_adapters.v1.json`（Mac） | 统一类别与实际 Form 的衔接 |
| Future template | 部件、锚点、变形规则、表面槽位和 QA | `schema/parametric_template.v1.json` | 所有 Windows 新 Form 的目标建模合同 |
| Validator | 完整性、尺寸枚举、材质模式 | `tools/parametric_contract.py` | 后续 CI、Agent 检查入口 |

**继承优先**：Category 规定共同语义；Family/Form 只声明差异；
Instance 仅保存不同于默认值的实际配置。不要每个 Form 复制 14 套材质定义。
旧的 `schema/item.v1.json` 和九工具是稳定基线；v1 新合同
**不替代、不自动迁移、不作为已上线的 MCP 输入结构**。

## 3. 九种几何操作（按 Form 组合，不是统一 scale 倍数）

| 操作 | 做什么 | 示例 |
|---|---|---|
| `fixed_parts` | 维持部件物理大小 | 沙发扶手、门铰链、柜体板厚 |
| `rigid_uniform` | 验收后才整体等比缩放 | 简单花瓶/纯几何装饰 |
| `stretch_zone` | 仅沿标记轴拉伸特定中段 | 餐桌台面、柜体中间背板 |
| `repeat_modules` | 复制或删除独立模块 | 沙发坐垫、书架层板、旗帜 |
| `reposition_supports` | 按跨度调整底脚和支撑 | 桌腿、沙发腿、柜体横梁 |
| `discrete_structure` | 切换拓扑/结构模板 | 两座/三座、双门/三门 |
| `rebuild_surface` | 重新生成有机/软装局部曲面 | 窗帘褶皱、毛毯、叶片 |
| `articulate` | 绕约束转轴或导轨运动 | 柜门、抽屉、折叠桌 |
| `static_template` | 尚无有效规则时只用原始已批准 GLB | 当前 Viewer 对所有现有形态 |

**禁止全品类统一 0.8–1.2 或 2–3 倍**。限制由 Form +
部件结构 + 原始 Registry + 物理验收得出；未验证的 `scale` 范围
必须是 `none_until_tested`。

例：`sofa/two_seat` Windows Registry 实际宽度为 **150–208cm**，
深度为 **78–110cm**。左右扶手在现有生成器是 17cm，并不会随宽度
同比变大；靠背、座板、座垫宽度和支撑脚位置会重新计算。
Three.js 当前尚无此功能；Windows 源码的参数化不自动变成浏览器能力。
新增组件模板需明确 `left_arm`、`right_arm`、`seat_module`、
`back_module`、`support_foot` 的部件 ID/锚点/材质槽和依赖尺寸，
然后对参数端点 + 模块数量切换边界执行浏览器回归。

## 4. 表面材质系统：每个 Surface Slot 独立，物品可有多 Slot

物理材料、颜色和图案三个维度分离：

1. **Physical material family / type**：布料、木材、金属、玻璃、陶瓷、
   石材、涂料、塑料、纸、植物、蜡、镜面、泡棉、发光体，共 14 个
   物理族；各自有合法的 roughness/metalness/IOR/transmission 等属性。
2. **Slot**：每个不同表面或部件分配独立语义名。沙发可分别有
   `upholstery`、`seat_cushions`、`frame`、`legs`，
   一件家具不强制“只能一种材料”；而一个 Slot 可以呈现多个颜色。
3. **Colorway**：
   - `solid`：单色；
   - `multi`：多区配色（分独立 Slot 或带审核的材质 mask）；
   - `heather`：仅对织物的异色纱线混色（不是 RGB 简单平均）；
   - `blend`：木材、石材、陶瓷、植被等的颜色交织/渐变，不伪装成纱线；
   - `pattern`：条纹、格纹、几何、花卉、木纹、石纹等。
4. **Pattern / texture metric**：贴图重复宽/高以 cm 或 mm 为单位，
   相对组件**局部表面坐标**，无论家具变长、座垫复制还是重建
   都必须保持条纹宽度、木纹密度和织线尺度；UV 需要随尺寸重新计算。
5. **Seed / 版权**：随机噪声可复现，贴图来自可验证的内部资产
   与许可；不允许 Agent 直接上传任意外部 Shader URL 来逃过审查。

推荐物品材质表达（**未来目标，不是当前可直接提交线上 MCP**）：

```json
{
  "material_slots": {
    "upholstery": {
      "material_family": "fabric",
      "material_type": "linen",
      "colorway": {
        "mode": "pattern",
        "colors": ["#D8D3C4", "#526B82"]
      },
      "pattern": {
        "pattern_type": "stripe",
        "repeat_cm": 4,
        "rotation_deg": 0
      },
      "texture_basis": "local_cm",
      "roughness": 0.82
    },
    "legs": {
      "material_family": "wood",
      "material_type": "oak",
      "colorway": { "mode": "solid", "colors": ["#A9875C"] },
      "texture_basis": "local_cm"
    }
  }
}
```

Blender 现有的 `pbr.py` 已有木纹/亚麻/釉面程序化节点，
但**GLB 并不天然复制所有 Blender 节点程序**。Windows 必须提供
烘焙贴图或可支持的 glTF PBR，Mac Three.js 对照验收；
只改 `material.color` 不能证明实现了真实的亚麻、木纹或混色。

## 5. 全类别如何“适配”

`catalog/parametric_rules.v1.json` 对 24 类逐一给出：
`geometry_archetype`、允许的几何操作、计划组件材质槽、
可使用的物理材质族、空间/安装/安全约束。
`catalog/parametric_adapters.v1.json` 则将现有 **72 Form** 的
**全部 504 参数**完整分配到尺寸/结构/外观/图案/光照/程序化分组。

- 现有 **13 个有真实模型的类别**：可找到 Form 和实际 Blender 范围，
  但 `runtime_state=static_glb_only_not_parameterized`，
  `material_slot_status=browser_binding_unverified`。
- 尚无现成模型的 **11 类**：统一形态/表面/安装合同已定义，
  状态 `future_category_contract_only`；在缺少 Windows 生成器前
  绝不能把它当成已经上线的家居模型。
- 未来新类别按相同 Category 规范新增；新 Form 需要
  Windows `schema/parametric_template.v1.json` 包含具名部件、
  锚点、几何操作和材质槽，再走 Mac/Windows PR。
- 场景结构（门窗、承重、湿区、厨房给排水、消防合规）不能用
  活动家具的自由缩放规则处理；需先通过 Mac Space 结构与地区规范。

这是“统一规则已覆盖”，**不等于 72 个 GLB 已经完成部件导出或
Three.js 运行时改造**。测试必须明确区分这两个里程碑。

## 6. 新模型准入流程：规则必须走在建模前面

1. **Mac**：从 24 Category 选择一类，确认 Family/Form 是否已存在；
   已存在且仅尺寸/颜色不同 = runtime QA，不计新模型。仅真正新 Form
   才使用 37 项 Roadmap 的下一任务。
2. **Mac**：选几何操作、参数合法区间、部件命名和材质 Slot；
   未经批准不能提前把 Type/Slot 标记 Browser Ready。
3. **Windows**：在独立干净组件工作树，使用唯一 Blender
   `tools/component_factory/workflow.py build/verify` 输出源网格，
   结构分段、命名锚点、材质 Slot、真实 cm 包围盒、GLB SHA 和 QA 图。
   不动 Claude、task22 和 Night Factory 运行目录。
4. **Mac**：Three.js 根据部件元数据做确定性组装，
   以实际拼装几何测量空间占地；形态不支持的变更报清晰错误，
   不做无条件单轴整体缩放。
5. **双机 QA**：参数边界、离散模块临界点、贴图比例、材质对照、
   Browser Studio、门扇/路径/碰撞、移动端性能、版权和 reviewer
   分别验收。批准后才按已有 immutable SHA/PR/Blob 发布程序入库。

例：用户要求一张 187cm 宽的米白亚麻沙发，靠 235cm 墙、
加蓝白条纹靠垫。Agent 只表达设计意图；Mac 参数规则校验 187cm
落在对应 Form 的范围；Three.js 只有当有经过验收的部件规则时
才能组装和回报实测宽度、两侧剩余宽度（若宽确实为 187cm，
居中各 24cm）。材质槽独立处理亚麻底色和靠垫条纹。

## 7. 当前可以验证的实际能力

```bash
.venv/bin/python -B tools/parametric_contract.py validate
.venv/bin/python -B tools/parametric_contract.py describe --family sofa --form two_seat
.venv/bin/python -B tools/parametric_contract.py check-params \
  --family sofa --form two_seat --params '{"width":180,"fabric":"linen"}'
.venv/bin/python -B tools/parametric_contract.py check-material \
  --json '{"category":"seating","slot":"upholstery","material_family":"fabric","material_type":"linen","colorway":{"mode":"pattern","colors":["#D8D3C4","#526B82"]},"pattern":{"pattern_type":"stripe","repeat_cm":4}}'
.venv/bin/python -B -m unittest discover -s tests -p 'test_parametric_contract.py' -v
```

上面只能证明规则读取、分组、合法范围、颜色/图案和
新模型模板本身可用，**不证明任何 Three.js 在浏览器动态改变尺寸**。

## 8. 后续真正需要开发什么

- 第一阶段：挑 `sofa/two_seat`、`table/rect`、`wardrobe/two_door`
  三个已有形态，Windows 通过组件资产/语义节点+锚点输出实际可解析
  模板；Mac 完成最小的 Three.js 部件伸缩、模块复制、材质槽绑定。
- 第二阶段：用 `catalog/parameter_scenarios.v1.json` 的 18 个
  参数场景测尺寸、视觉比例、纹理尺度及场景净空，锁定浏览器行为。
- 第三阶段：Windows 夜间 ChatGPT 只创作 **新 Form**；
  几何源码+部件合同进入 PR 后，由 Mac 扩展运行时规则；
  不再为连续参数逐尺寸烘焙 GLB。
- 第四阶段：等浏览器参数化稳定，审慎退出旧 Night Factory 中
  只为尺寸/颜色预烘焙的重复任务；保留必要原始基准和复杂形态的
  离散高质量模板。

**结论：** 完整的 Category/Family/Form/Part/Material 合同会让
后续新模型少改接口、少返工、减少 GLB 组合爆炸。
它不能代替建模和浏览器部件重建，特别不能把现有“Blender 有参数”
等同于“Three.js 能实时拉伸”。

## 9. 全家居物品枚举反向审计（2026-11-12）

只为已有 31 家族 / 72 形态制定 24 个主类并不足以证明“全家居适配”。
现已增加以下**审查用、未上线**目录：

- catalog/home_object_inventory.v1.json：室内、阳台、露台、花园、庭院、
  屋顶露台、温室、车库、车道等共 44 个细分组；
  枚举 500 个物品家族、1,206 个**待去重的候选形态标签**。
- catalog/home_family_coverage.v1.json：500 个家族逐一对应当前主类、
  环境、几何原语、物理材料、所需空间参数以及未验收状态。
- docs/HOME_OBJECT_INVENTORY_AUDIT.md：完整逐类物品清单、公开分类
  参考和缺口审计；自动再生成 tools/audit_home_inventory.py render。
- tools/audit_home_inventory.py：避免缺失既有 72 个注册形态、重复
  Family 或主类漂移；输出未支持的几何/材料/安装能力。

审计发现 17 个细分组需要当前九种几何操作以外的新原语：
spline_extrusion、cutout_boolean、surface_tiling、terrain_heightfield、
scatter_instances、fabric_tension、water_surface。
此外 33 个细分组存在主类别材料准入缺口；拟补充
rubber、concrete_cement、soil_substrate、water_liquid、composite 等
真实物理材料，而不是仅通过改 RGB 假装支持。

**技术补充**：室内/户外不应直接复制两个 Sofa Family，而应通过
独立的 environment/exposure profile 验证 UV、湿度、冻融、风压、
基础/屋面荷载和适用材质等。厨房/浴室水电、平台承重、户外消防与
防坠落要求都需要安装/规范审查。

现有 37 项新模型 Roadmap 中有 29 项名称无法精确匹配枚举候选、
12 项把数字尺寸写在 Form ID，需要逐项标准化去重；自动领取前
不应将纯尺寸变体算作新几何。原 Night Factory 工区与生产调度
不在本轮修改范围内。

这份清单覆盖的是实用的场景可见物品原型，不是全球物品/各品牌
全部 SKU、所有植物品种或合法建筑工程的完整清单。不能从
“已枚举 1,206 标签”推出“需开发 1,206 个模型”或“全量参数已兼容”。
新家族可继续经审查增量登记，只有 Browser 中的真实几何/材质/
空间 QA 才能将其标记为参数化已实现。
