# Space MCP — Engine v1 固化验收报告

**验收日期**：2026-11-09。**Windows / Blender**：5.2.3 LTS，后台 `-b -t 4`；只使用内置 Python、Workbench 和原生 glTF 导出，未下载外部资源，也未执行 Cycles 批量渲染。

## 1. v1 Schema 与模块交付

- **`schema/space.v1.json`**：明确 Space 的 `shell`、`ceiling`、`openings`、`features`、`surfaces`、`context`、`room_function`、单位 cm 与所有固定枚举。支持 shell `rect / L / bay / sloped_attic`、ceiling `flat / sloped / beam`、opening `door / window / french_window`、feature `column / niche / step / radiator`、room_function `living / bedroom / attic_study / dining`，并约束四种已测试的空间/功能组合。
- **`schema/catalog.v1.json`**：正式组件目录 JSON Schema。`catalog.json` 已生成，包含 **20 个**内置 family/form 注册条目、参数范围、默认值、生成器 ID、安装与净空元数据、布局规则。组件族与 form 的具体可用值以注册表为准，新形态由注册扩展。
- **`schema/design.v1.json`**：v1 设计请求（`version / id / space / intent / components / render / export`）。两个意图枚举 `tea / dinner4`；锚点关系枚举 `zone_center / zone_offset / wall_offset / host_top / host_side`。不接受直接注入 Python 场景脚本。
- **独立模块**：`space.py`（空间、墙段），`components.py` 与 `registry.py`（几何及可注册组件），`zones.py`（分区），`arrange.py`（关系锚点），`validate.py`（结构化错误/修复建议），`render.py`（Workbench preview、EEVEE hero），`export.py`（GLB 与尺寸清单），`cli.py`（唯一入口）。`_legacy/` 为 round2–4 的本地冻结实现副本，不在运行时读写旧轮次目录。
- **组件接入规范**：`COMPONENT_SPEC.md` 规定注册接口、生成函数签名、形态族、范围、元数据、布局规则、缩略图和验证要求。`README.md` 含调用方法与未来 MCP 接口草案。

## 2. CLI 输入、输出与测试方法

调用示例（Windows PowerShell）：

```powershell
& 'C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe' -b -t 4 --python 'C:\Users\i95i\mcp-workspace\space-mcp-prototype\engine\cli.py' -- 'C:\Users\i95i\mcp-workspace\space-mcp-prototype\engine\cases\01_l_living_tea.json'
```

成功时 `engine/output/<design_id>/` 包含 `result.json`（墙段、楼面、分区、每件物品的真实参数与位置、锚点、校验结果和耗时）、`preview.png`（960×540）、`scene.glb` 和 `dimensions.json`（cm）。8 个正式测试输入位于 `cases/`，测试数据位于 `test_results.json` 和 `test_runs/`。

测试方法：每个组合通过 Blender **重新生成 3 次**，对比 3 次对象名称、family/form、参数、坐标和锚点是否相同；并与原 `round4/results.json` 的冻结副本 `reference_round4.json` 对比对象、分区、墙段和业务状态。每次检查预览 PNG、GLB 和尺寸清单是否生成。

## 3. 稳定性和预览耗时：实际结果

- **8 个组合 / 24 次执行**：三次位置和参数完全一致 **8/8**；与 round4 原布局完全一致 **8/8**；三次预览全部低于 10 秒 **8/8**；每次 GLB 和尺寸单成功 **8/8**。
- **Workbench 实测单张耗时**：0.125–1.451 秒，**中位 0.142 秒**（n=24，渲染步骤耗时，不含 Blender 启动、场景构建及导出）。

| 组合 | 3 次确定性 | round4 一致 | 预览耗时 1 / 2 / 3（秒） | <10 秒 | GLB/尺寸单 | 业务状态 |
|---|---|---|---|---|---|---|
| 01_l_living_dinner4 | PASS | PASS | 1.451 / 0.153 / 0.143 | PASS | PASS | PASS |
| 01_l_living_tea | PASS | PASS | 0.14 / 0.136 / 0.14 | PASS | PASS | PASS |
| 02_bay_bedroom_dinner4 | PASS | PASS | 0.172 / 0.141 / 0.168 | PASS | PASS | PARTIAL_UNSUITABLE |
| 02_bay_bedroom_tea | PASS | PASS | 0.144 / 0.156 / 0.154 | PASS | PASS | PASS |
| 03_sloped_attic_dinner4 | PASS | PASS | 0.177 / 0.18 / 0.157 | PASS | PASS | PASS |
| 03_sloped_attic_tea | PASS | PASS | 0.164 / 0.127 / 0.135 | PASS | PASS | PASS |
| 04_narrow_dining_dinner4 | PASS | PASS | 0.131 / 0.139 / 0.137 | PASS | PASS | PASS |
| 04_narrow_dining_tea | PASS | PASS | 0.125 / 0.126 / 0.13 | PASS | PASS | PASS |

**特别说明**：`02_bay_bedroom_dinner4` 是预期的 **`PARTIAL_UNSUITABLE`**。卧室必须保留床，只能提供两人凸窗茶座；静态几何通过，但**四人吃饭意图未实现**。不能将其计为完整满足意图。

**对照误报处理**：初版批量测试把 Python 内存坐标 tuple 与 JSON 文件中的 list 直接比较，使 8 组均误报 `zone diff`（原始汇总 0/8）。已修正 `stability.py`，并由 `reverify.py` 逐份重新读取 **24 个落盘 `result.json`**，独立核对完整对象、分区、墙段、status，兼查 PNG 960×540、GLB 文件头和尺寸文件。结果 **24/24 无差异**；校正记录及证据保存在 `test_results.json`。这是实测数据复核，并非虚构重新渲染。

## 4. 距离真正 MCP 服务还缺什么

1. **协议 façade**：拟提供 `get_catalog`、`get_schema`、`create_space`、`arrange`、`validate`、`preview`、`render_hero`、`export`；需要独立的 MCP Tool 输入/输出 Schema、结构化状态、授权、工件引用与错误处理。
2. **部署运行**：长生命周期 Blender worker / 调度队列、request_id 幂等、取消与超时、并发和资源隔离、日志/可观测性、安全文件分发和清理策略。**当前只交付 CLI 引擎，尚未部署 MCP Server。**
3. **组件资产**：当前内置组件的预览缩略图元数据为空，真实的视觉标杆、精修模型、材质/照明 QA 仍待另一个并行工作流完成；不能宣称通过视觉审美验收。
4. **几何与人因**：仍需椅子拉出、人体就座、开门路径、全屋通行寻路、任意组件组合碰撞、结构/建筑规范；现有 AABB / 墙体 / 局部 60cm 门入口 / 斜顶净空校验不能等同工程安全认证。
5. **覆盖与性能**：仅冻结 round4 的四类空间和 `tea/dinner4` 两意图；新注册组件插件的全量边界测试、EEVEE 高清 hero 的压力/视觉测试尚未在 24 次基准中进行。

## 5. 文件范围、安全性与结论

**所有新增文件与运行输出仅写入 `engine/`**；`round1/`–`round4/`、`benchmark/`、`assets/` 均未修改或删除。8×3 测试无 Cycles 批量渲染，也未下载外部资源。机器证据：`engine/test_results.json`、`engine/test_runs/`、`engine/reference_round4.json`。

**结论：在冻结的 round4 八个组合内，确定性 8/8、布局一致性 8/8、Workbench 10 秒预览目标 8/8、GLB 导出 8/8 达标。** 组件视觉精修和真正的 MCP 网络服务仍属未完成工作。
