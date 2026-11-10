请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task17：光线和机位预设（路线图 B2）。**这个任务和 task16（场景组合 A4）同时进行，先读 `prompts\parallel-rules-2.md`，严格遵守里面的文件归属、接口约定和防超时规则。**

## 先阅读

- README.md、docs\ARCHITECTURE.md、docs\ROADMAP.md（B2：清晨、白天、傍晚、夜晚；2–3 个标准机位；和参考图同类场景对比，评分 ≥ 80）、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（全文，重点是光线、颜色、构图相关的条目和评分方法）和 reference\benchmark\ref_01.png ～ ref_08.png
- reference\prototype-notes\round4-report.md（原型 evening / daylight 的光线做法和问题）
- prompts\parallel-rules-2.md、prompts\wrapup-common.md
- output\task12\report.md（材质的遗留问题：玻璃发灰、镜子反射不到东西，原因之一是没有可反射的环境）
- output\task15\report.md 第九节（verify_task08 的 “Shadow buffer full” 警告）
- 代码：`interior_engine\render\studio.py`、`interior_engine\materials\pbr.py`、`tools\material_lab.py`（只读）、`tools\space_cli.py`、`tools\item_cli.py`（只读）

## 要做的事

### 一、灯光预设 `interior_engine\render\lighting.py`

按 `parallel-rules-2.md` 约定的接口实现 `apply_preset(preset, ctx)`：

- **4 个预设**：`morning`（清晨，低角度冷暖过渡的侧光）、`daylight`（白天，明亮柔和，窗户是主光源）、`evening`（傍晚，低色温的窗光渐弱 + 室内灯具点亮）、`night`（夜晚，窗外暗，以室内灯具为主）。
- **窗光**：根据 `ctx.windows` 的位置和朝向布置面光源或日光，配合 `orientation_deg` 决定太阳方向。光要从窗户进来，地面上能看到窗户投下的光斑。
- **室内灯具**：`ctx.lamps` 里的灯具在 evening / night 点亮（落地灯、台灯、吊灯各自的光型和色温），白天可以关或很弱。
- **世界环境**：用 Blender 自带的程序化天空或渐变（不下载 HDRI），让窗外有亮度，让玻璃和镜子有东西可以反射和透射。
- **EEVEE 设置**：光线追踪 / 屏幕空间反射和折射、柔和阴影、阴影分辨率（解决 “Shadow buffer full” 警告）、曝光和色彩管理（Filmic / AgX，看哪个更接近参考图）。每个预设的渲染时间要记录，单张预览目标 10 秒内（做不到就写实际时间）。
- 所有参数由输入决定，没有无种子的随机。

### 二、机位预设 `apply_camera(view, ctx)`

- `plan`：俯视，按空间包围盒自动取景留边。
- `corner_wide`：站在一个角落、人眼略高处看向对角，能看到两面墙和大部分家具（参考图的常见构图）。
- `eye_level`：人站立视高（约 150–160 cm），看向空间的主要分区或主要家具。
- 焦距、视野要合理，竖直线保持竖直（不要强烈透视畸变）。自动选择最合适的角落（例如避开对着空墙），选择规则要确定性。

### 三、材质配合（可以改 `pbr.py`）

- 在新的灯光和环境下重新检查玻璃和镜子：玻璃应该通透、能看到后面的东西；镜子应该能反射房间。task12 做到约 2/5，目标提升到 ≥ 3.5/5。
- 其他材质在新灯光下如果明显变差（过曝、发灰、偏色），在 pbr.py 里调整。
- 改了 pbr.py 就跑 30 个品类默认形态的生成回归（`item_cli.py --dest output\task17\items`），确认都能生成；挑 5 个形态做 3 次确定性测试。

### 四、测试台 `tools\lighting_lab.py`

- 用 `tools\space_cli.py --dest output\task17\spaces` 生成 `cases\spaces\` 的 4 个空间。
- 在每个空间里，用自己的脚本手动摆一组家具（用 `item_cli.py --dest output\task17\items` 生成 glb 后导入）：例如客厅放沙发、茶几、地毯、落地灯、绿植；卧室放床、床头柜、台灯；阁楼放书桌、椅子、书架、台灯；餐厅放餐桌、4 把椅子、吊灯。至少包含一个玻璃物件和一面镜子。
- 每个空间 × 4 个预设 × 3 个机位 = 48 张图，输出到 `output\task17\renders\<space>\<preset>_<view>.png`。
- 拼一张总览 `output\task17\overview.png`（4 行空间 × 4 列预设，用 `corner_wide` 机位），再拼一张机位对比图。
- 选 2–3 张和参考图同类的场景（例如 evening 客厅对比 ref_0x），并排出图，按 visual_standard 的评分方法打分（满分 100），写清楚差距在哪。

### 五、测试

`tests\verify_lighting.py`：4 个预设和 3 个机位在空场景和有家具的场景里都能正常调用、不报错；相机位置和灯光参数对同样输入完全一致（比较对象参数，不比较 png）。

## 汇报 `output\task17\report.md`

- 每个预设的设计（灯光、色温、强度、世界环境、EEVEE 设置）和每个机位的取景规则；
- 48 张图和总览图路径；与参考图的并排对比和评分（满分 100）；
- 玻璃和镜子在新环境下的前后对比和评分；
- 每张预览的渲染时间；
- pbr.py 改动和回归、确定性结果；
- 没做到的事；需要合并的改动（例如 studio.py 是否也该用新灯光、task16 怎么接入）；下一步建议。

完成后告诉我 report.md 和 overview.png 的路径。如实汇报，做不到就写做不到。
