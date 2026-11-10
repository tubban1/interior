请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task16：场景组合、求解和校验（路线图 A4）。**这个任务和 task17（灯光与机位）同时进行，先读 `prompts\parallel-rules-2.md`，严格遵守里面的文件归属、接口约定和防超时规则。**

## 先阅读

- README.md、docs\ARCHITECTURE.md（第 3 节场景、第 4 节 MCP 工具、第 5 节硬性要求）、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（D 节：禁止悬浮和穿模；布局相关条目）
- reference\prototype-notes\round4-report.md（原型的 8 个场景：4 个空间 × “两个人晚上喝茶聊天 evening”“四个人吃饭 daylight”，每个场景的物件、分区和评分）、round4-overview.png、round3-report.md
- 原型代码 C:\Users\i95i\mcp-workspace\space-mcp-prototype\ 里的场景求解部分（只读参考，不要修改）
- prompts\parallel-rules-2.md、prompts\wrapup-common.md
- output\task13\report.md 第 6 节、output\task15\report.md 第九节（给 A4 的接口建议）
- 代码（只读）：`interior_engine\space\layout.py`（`derive()`、`roof_height()`、`validate()`）、`interior_engine\catalog\registry.py`、`tools\item_cli.py`、`tools\space_cli.py`；现有草案 `schema\scene.v1.json`

## 要做的事

### 一、场景 schema `schema\scene.v1.json`

按 ARCHITECTURE 第 3 节补全：`space`（空间参数或空间文件引用）、`items[]`、`intent`（人数、活动、光线预设）。

- 每个物件：`id`（稳定、唯一）、`family`、`form`、`params`、`place`。
- `place` 用**关系**描述，不用坐标。至少支持：
  - 靠墙：`{"wall": "wall_B", "along": "center" | 数值cm | "start" | "end", "gap_cm": 0}`
  - 墙角：`{"anchor": "corner", "walls": ["wall_A","wall_B"]}`
  - 分区内：`{"zone": "zone_01", "at": "center" | "window_side" | ...}`
  - 相对另一件：`{"relative_to": "sofa_1", "side": "front" | "left" | "right" | "back", "distance_cm": 40}`
  - 围绕：`{"around": "table_1", "count": 4, "spacing": "even"}`（椅子围桌）
  - 放在表面上：`{"on": "table_1", "at": "center" | "corner_ne" | ...}`（用物件的 support_surfaces）
  - 挂墙/吊顶：按物件 mount 类型（wall / ceiling），用墙段 + 高度或分区 + 位置描述
  - 跟随：`{"attach_to": "sofa_1"}`（地毯跟着沙发、桌布跟着桌子）
- `rotation` 只允许语义值（“面向 wall_A”“面向 sofa_1”“背靠墙”），不允许任意角度坐标；求解器算实际角度。
- 每个字段：类型、范围、默认值、说明。

### 二、求解器 `interior_engine\solver\`

- **核心是纯 Python**（不依赖 bpy），输入：空间的 `derive()` 结果 + 每件物件的包围盒和元数据（mount、support_surfaces、clearance）+ 场景描述；输出：每件物件的位置（cm）、朝向、所在分区、解析依据。
- 物件包围盒和元数据的来源：优先从 registry 的元数据得到；如果必须在 Blender 里生成才能得到，就用 `item_cli.py --dest output\task16\items` 生成后读 item.json，并做一个按 (family, form, params) 哈希的缓存，避免重复生成。
- 求解顺序有依赖：先墙边、墙角的大件，再相对关系，再围绕、表面、跟随。解析失败要给出结构化原因。
- **稳定性（硬性要求）**：
  - 同样的输入，结果完全一致。
  - 增加、删除、修改一件物件后，其他物件的位置不变；除非校验要求调整，此时必须在结果里写明哪几件被移动、为什么。
  - 写测试证明：对一个场景做 add / edit / remove 各一次，比较前后其他物件坐标。

### 三、校验 `interior_engine\validate\`

返回结构化错误 `{code, message, suggestion, item_ids, reference}`。至少检查：

- 物件之间穿插（包围盒或更精确的检测）；
- 悬空和穿地：落地物件底面在地面上，放在表面上的物件在表面上；
- 超出空间外轮廓、穿墙；
- 门窗禁摆区：门的开启范围、落地窗前不能挡；
- 净高：阁楼里物件高度不能超过该位置的 `roof_height()`；
- 通道宽度：主要通道 ≥ 80 cm（可配置），椅子要有拉出空间；
- 物件不属于任何分区或分区功能不匹配时给出警告。

准备至少 6 个故意写错的场景（穿插、悬空、挡门、阁楼顶到头、通道太窄、引用不存在的墙段或物件），放在 `cases\scenes\invalid\`，每个都要返回对应的错误码。

### 四、场景生成和导出 `interior_engine\scene\`、`interior_engine\export\`

- 在 Blender 里：生成空间（调用 `interior_engine.space.generator`）→ 按求解结果生成并摆放每件物件（调用 registry）→ 渲染。
- 导出：`scene.glb` 里每件物件是独立对象，名字和场景里的 `id` 一致；`scene.json` 含解析后的坐标、朝向、所在分区、校验结果；尺寸清单。
- 渲染两张图：俯视平面图（标出物件 id、分区、墙段编号）和一张室内视角图。灯光按 `parallel-rules-2.md` 的接口约定调用 task17 的 `apply_preset` / `apply_camera`，导入不到就用自己的临时灯光兜底。

### 五、命令行 `tools\scene_cli.py`

`blender -b -t 1 --python tools\scene_cli.py -- --input cases\scenes\<id>.json --dest output\task16\scenes`，输出到 `<dest>\<id>\`：scene.glb、scene.json、plan.png、interior.png。和 `item_cli`、`space_cli` 的用法保持一致。

### 六、复现原型 round4 的 8 个场景

- 写 8 个场景文件 `cases\scenes\01_l_living_tea.json` … `04_narrow_dining_dinner4.json`，空间引用 `cases\spaces\` 下对应的 4 个空间。物件和摆法参照 round4-report.md，用现有 30 个品类。缺品类的写进报告，用最接近的代替。
- 每个场景：求解成功、校验无错误（警告可以有，要说明），各跑 3 次 scene.glb 和 scene.json 的 sha256 一致。
- 拼一张总览图 `output\task16\overview.png`：8 行 × 2 列（平面图、室内图），和原型 round4-overview.png 同样的顺序，方便对比。
- 每个场景按 round4-report 的四项评分口径打分（1–5 分，满分 5 分），和原型对比。

### 七、测试

`tests\verify_scene.py`（纯 Python 部分用系统 Python 跑，不需要 Blender）：8 个场景求解、6 个错误场景、add/edit/remove 稳定性测试。

## 汇报 `output\task16\report.md`

- schema 的设计；求解器支持的关系和求解顺序；校验项和错误码表；
- 8 个场景的图路径、校验结果、评分及与原型对比；
- 确定性结果；稳定性测试结果；错误场景的结构化输出示例；
- 每个场景从输入到出图的耗时（ARCHITECTURE 要求预览 10 秒内，如实记录能不能做到）；
- 没做到的事；需要合并的改动（包括需要 registry、space 提供的额外信息）；给 MCP 工具层（下一步 A5）的建议。

完成后告诉我 report.md 和 overview.png 的路径。如实汇报，做不到就写做不到。
