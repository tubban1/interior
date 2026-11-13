# QA34 → ChatGPT 交接（参数合同 / 分类 / 材质槽）

来源：Claude 接管 Codex 的 QA34 模型优化，分支 `win/qa34-codex-model-fixes`。下列事项属于 ChatGPT 负责的合同范围；Claude 没有修改任何 Schema、S0 分类、MCP 工具定义、Manifest 或线上服务。

## 1. S0 运行时快照需要重新对齐（阻塞 8 个合同测试）

- `catalog/s0_runtime_source_parameter_snapshot.v1.json` 与 `catalog/s0_acceptance_receipt.v1.json` 将 `interior_engine/catalog/items` 的 Git tree OID 固定为 `2551616093fbaaefe59cc31aa2b63496eac4426f`，即 `0bd551b` 时的树。
- 本分支修改了生成器：`bench.py`（Codex 原始修复）、`curtain.py`、`_decor.py`。修改后的树为：

  | 提交 | 内容 | items tree OID |
  |---|---|---|
  | `6274a87` | bench | `9959a663…` |
  | `3067400` 及之后 | 全部修改 | `b864319aeee90d21d151b43ea99b98273655c1db` |

- 因此 `tests/test_s0_s2_contract.py`（7 项）和 `tests/test_s1_prioritize.py`（setUpClass）会报 `runtime Registry item source tree mismatch`。这是这些测试的设计行为，不是模型错误。
- **请求：** 在 Windows Blender 5.2.3 上重新生成运行时 Registry 快照，并由你方重新签收验收回执。Claude 不代签。

## 2. floor_mat/door 的产品语义与材质枚举

**结论：源码中的 `floor_mat/door` 是纺织型门垫，并带刮泥肋条（ribbed entrance mat）。它不是金属或硬质刮泥格栅。**

依据：
- 主体材质 `pile` 只能取纺织材料（`linen_oat`、`fabric_clay`、`fabric_ink`、`sofa_fabric`）。
- 刮泥肋条 `scraper_ridge_*` 同样使用 pile 纺织材质，是一体织造的凸起绒条，不是金属条。
- 有凹陷绒面 `fiber_field` 和 `non_slip_backing`。
- 元数据描述为 "Thin entrance mat … inset fiber surface … scraper ribs"，总厚度 1.655 cm。

之前“像硬质格栅”的观感有两个原因：
1. **导出缺陷（Claude 已修复）。** glTF sheen 被导出为满强度白色，深色 `fabric_ink` 绒面被渲染成接近白色，像塑料或金属。
2. **合同层问题（需要 ChatGPT）。** `edge` 枚举只有 `dark_wood`、`metal_dark`、`walnut`，`material_slots.binding = "wood_or_metal_proxy"`，`backing = "non_slip_unverified"`。纺织门垫的包边通常是橡胶、PVC 或织带。实木或金属的 1.5 cm 高边框会让产品读起来像格栅框。

请决定：
- **A.** 保持单一 Form（纺织刮泥门垫），把 `edge` 改为包边材质语义（rubber / vinyl / woven binding）。如果需要新材质（如 `rubber_black`），请在合同中登记，并再开一个 Claude 工单实现材质。
- **B.** 如果产品线确实需要硬质刮泥格栅（铝条 + 橡胶或刷条插件，开放排水格），那应是**另一个 Form**（例如 `floor_mat/scraper_grate`），具有不同的几何、参数（条间距、开孔率、可嵌入地坑深度）和材质槽，由你方定义合同后再派 Claude 建模。不建议把现有 `door` 改造成格栅。

在你方决定前，Claude 没有修改 floor_mat 的几何和参数。

## 3. 其他需要合同同步的事项

- **bench/entry：** `component_rules.stretch_zone` 现在按坐面材质只列出实际存在的部件：木面 → `seat_panel`，软包 → `seat_cushion`。sidecar 中如有“两者都存在”的假设，请同步。
- **curtain/straight：** 布面改为生成器自带的展开 UV（`authored_m`：u 为沿幅宽的弧长，v 为高度，单位 m）。Three.js 端如果按 UV 做图案或纹理比例，可以直接使用“1 UV 单位 = 材质 tile_m”的约定。
- **所有含 sheen 的布料 GLB：** 新导出的 `KHR_materials_sheen.sheenColorFactor` = 色调 × 原 Sheen Weight（例如 0.2），不再是 (1,1,1)。如果 sidecar 或 Studio 依赖旧值，请更新。所有旧 GLB 的 SHA 保持不变；新 SHA 见 `qa_results.json`。
- **candle/tealight：** 未改变参数或部件。共享 `vessel_profile` 修复后，部分 vase / plant / tableware / flowers 的参数组合在重建后可能得到新 SHA（只有内壁在 floor_t+0.2…+0.3 cm 区间有轮廓点的组合会变）。
