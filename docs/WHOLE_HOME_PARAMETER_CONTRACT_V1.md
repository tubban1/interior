# Interior 全家居物品参数系统（合同覆盖完成版 v1）

**全域名称补充：** 当前 173 语义仅对应早期 44 个领域。新 [全家居覆盖报告 v4](HOME_INVENTORY_COVERAGE_REPORT_V4.md) 增加 20 个组、33 个设计级参数语义，总计 64 个物品覆盖组/206 个设计级语义。请勿把语义数量等同于实际已实现的 Form 参数能力。

**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


**v2 ???????** [S0_CANONICAL_PARAMETER_SYSTEM_V2.md](S0_CANONICAL_PARAMETER_SYSTEM_V2.md)??? 44 ????? 44 ????? Group??? 173 ????????????? Form ????? Browser ???????????


状态：**全品类参数语义、数据类型、单位、几何操作的可机检合同已建立；不是 1,206 款家具建模完成，也不是 Three.js 参数化功能上线。**

版本化数据：
- `catalog/home_object_inventory.v1.json`：24 顶层类别、44 细分类、500 家族、1,206 候选形态；
- `catalog/home_parameter_profiles.v1.json`：44 细分类参数继承 + 500 家族的候选 form 名称及材质槽位；
- `catalog/home_parameter_ontology.v1.json`：**173 个不同的物理/功能参数**各自具备类型、物理单位、向量轴约定及范围是否已核实的状态；
- `catalog/parametric_rules.v1.json`：原有 9 种标准几何操作、14 个物理材质族及 24 个顶层类别策略；
- `catalog/parametric_extensions.v1.json`：**7 种新几何操作**的带类型输入、拓扑条件和 QA 要求；**9 类新物理材料**的适用细分类、PBR 通道、合法颜色/Pattern 组合和安全要求；
- `schema/parametric_template.v1.json`：新增 Form 的部件、锚点、尺寸、材质槽和专业几何操作输入 JSON Schema；
- `catalog/form_parameters_windows.v1.json`：Windows 已注册 **72** 个 Form 的真实 504 个参数（有现存 numeric 范围/枚举）；属于 Blender 注册表版本快照，并非当前所有 1,206 个形态的实现范围。

## 覆盖是“规范”，不是视觉交付

| 能力 | 合同定义 | Blender/Three.js 实现 |
|---|---|---|
| 24 顶层 / 44 细分 | 已覆盖 | 并非每类有实际模型 |
| 500 家族、1,206 形态 | 全部都有可解析的继承参数合同、形态 ID 和材质/空间需求 | 目前来源快照只有 31 家族、72 形态有 Blender 正式源码；另外夜班源码属于另一个尚未合入 Mac 的 Windows 工作树 |
| 173 参数 | 单位与数据类型已定义，可检验输入；数值下限/上限仅已有 Blender 源可证明 | 新 Form 的具体边界须通过新模型设计/测试后给出 |
| 16 几何机制 | 9 原有 + 7 新机制均已定义 API 的输入 Schema | 7 个新机制目前只是 Schema；运行时没有对应几何执行器 |
| 23 材料族 | 14 原有 + 9 新材质均有类型、颜色/图案规则 | 新增 9 类未通过浏览器材质对照，也不能宣称实际 PBR 支持 |
| Material Slot | 500 家族均有候选表面槽位，216 家族做过专业细分类覆盖 | 真实 Blender 网格的稳定 slot/part 绑定需要每个 Form 导出并审核 |
| 空间和材质 | 真实尺寸、UV 物理尺度、碰撞、门窗/排水/耐候要求明确 | 尚未打通全部 Browser 端到端；载荷/防火/电气等依法需外部专业校验 |

## 基本物理规范

全部外部长度使用 cm；3D 渲染换算 `1cm = 0.01m`，负坐标允许用于位置，
物品宽度/高度等实际尺寸必须为正，面积、容量、荷载等不得是非物理负值。
长度、面积、容量、流量、瓦数等不得混用单位。部件提交须区分：
`requested_dimensions_cm`、`resolved_dimensions_cm` 和 Blender/Three.js
重新测量的 `measured_bbox_cm`。净空由具体场景/地区/用户约束决定。

新形态不需要先猜一个家具的固定宽度和无限多 GLB 变体。需要声明：
固定部件（扶手/板厚/五金）、可伸缩区、可重复模块、支撑重新定位、
切换结构、表面重建、绞链移动，以及涉及户外的路径挤出、洞口切割、
面积铺装、地形高度场、散点植被、张拉膜面、水景面。每个操作有自己的
输入类型、锚点、边界条件与渲染 QA；复杂/安全相关结构不能按沙发策略生搬硬套。

材料必须分离：
- **material_family**（玻璃/亚麻/木材/橡胶/混凝土/水等）和 type/finish；
- **material_slots**（同一家具可同时有布料、木材和金属）；
- **colorway**（单色、具名区域多色、织物纱线混色、其他材质混色、Pattern）；
- **pattern**（图案类型、真实 cm 重复、局部 UV 方向、seed、可追溯纹理版权）。
布料的织线和木纹不能随着家具宽度整体被拉伸；材料外观对照需在
Blender 与 Three.js 实机进行。

## 设计与生产双轨

1. Agent 从家居词典选择 `family/form` 和真实空间 `environment`；
   通过 CLI 解析 `category -> subcategory -> family/form` 有效参数，
   过滤不合理的材料、单位、尺寸类型、未授权的操作。
2. **新形态**必须为确定的操作机制和部件分别写好 anchor、材质槽、
   真实的设计范围、约束与完整生产 Schema；不能简单把某个尺寸当成新
   form 名，不能用未知型号/材质静默替代。
3. Windows 独立工作树通过 `tools/component_factory/workflow.py`
   进行新几何生成、GLB、bbox、复导、preview、inspection、SHA；
   Mac 负责 Three.js 实际组件重建、PBR 材质对照、空间碰撞与 Studio。
4. 若 Form 仅有参数合同、无实际注册源码：只能标记 `design_only`。
   若有 Blender 源但没通过浏览器验证：只能标记 `source_registered`；
   不能声称 Three.js 已支持任意宽度；不能自动批准或发布 GLB。

## CLI（Mac）

```bash
python3 tools/household_param_system.py complete-contract
python3 tools/household_param_system.py resolve --family sofa --form two_seat
python3 tools/household_param_system.py resolve --family decking --form plank
python3 tools/household_param_system.py check-config --stage design \
  --json '{"family":"sofa","form":"two_seat","dimensions":{"width_cm":180},"environment":"indoor"}'
# 对已注册的原生 Blender 参数，校验真实取值范围（注意：不是浏览器生成）
python3 tools/parametric_contract.py check-params --family sofa --form two_seat \
  --params '{"width":180}'
# 包含几何扩展专属参数检查和材料合法性
python3 tools/parametric_contract.py check-template --file <reviewed-form-template.json>
python3 -m unittest discover -s tests -p 'test_*.py'
```

`check-config --stage browser` 在浏览器还没实现该 Form 之前，**必须拒绝**；
`check-config --stage build` 未有 Windows 源或无法一一映射到真实原生参数时
必须拒绝。Windows 夜间的新 Form 不能借此宣称已符合发布条件。

## 还没有完成、不得宣称完成的工作

- 1,134 个未在原有 Blender 源注册的形态各自的 **已验收参数上下限**、
  稳定 Mesh Part 和实际物理几何代码；
- 7 种专业几何操作在 Windows Blender 与 Mac Three.js 的实际实现；
- 9 种材质的 GLB PBR 导出、贴图物理尺度与 Browser 视觉验收；
- 全部 1,206 个形态的空间组合、交互/拖拽、权限/发布自动化、标准/工程安全验证。

参数**系统规范 v1 已经全量适配对象词典**；但是“全家居参数化渲染系统”
仍是一个逐形态、逐机制交付的工程项目。两者严格分开，防止夜间产量统计失真。