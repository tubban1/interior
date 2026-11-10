请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task18：MCP 服务层（路线图 A5 单件操作、A6 分对象导出、A7 MCP 服务层）。**这个任务和 task19（视觉修复）同时进行，先读 `prompts\parallel-rules-3.md`，严格遵守里面的文件归属、`scene_cli` 契约和防超时规则。**

## 先阅读

- README.md、docs\ARCHITECTURE.md（第 4 节 MCP 工具草案、第 5 节硬性要求）、docs\ROADMAP.md（A5–A7 的验收标准）、docs\STRUCTURE.md、docs\LESSONS.md
- prompts\parallel-rules-3.md、prompts\wrapup-common.md
- output\task16\report.md（第 8、9 节：给 MCP 层的接口建议）、output\task13\report.md 第 6 节、output\task15\report.md 第九节
- 代码（只读）：`interior_engine\space\layout.py`、`interior_engine\solver\`、`interior_engine\validate\`、`interior_engine\scene\source.py`、`interior_engine\catalog\registry.py`、`tools\item_cli.py`、`tools\space_cli.py`、`tools\scene_cli.py`、`schema\*.json`

## 技术选型

- 用 Python 官方 MCP SDK（`mcp` 包，系统 Python 3.14 已安装），`FastMCP`，stdio 传输。
- **注意导入冲突**：项目里的 `mcp\` 文件夹名和 SDK 包名 `mcp` 相同。服务器代码放在 `mcp\interior_mcp\` 包里，入口 `python mcp\run_server.py`，并确保 `import mcp` 拿到的是 SDK 而不是项目文件夹。在报告里写清楚怎么启动。
- 纯 Python 的操作（目录、空间推导、求解、校验）在服务器进程里直接调用；需要 Blender 的操作（生成单品、出图、导出 glb）通过子进程调用 `item_cli.py` / `space_cli.py` / `scene_cli.py`，加 `-b -t 1`，有超时控制。
- 状态存在磁盘上：每个场景一个工作目录 `output\mcp\scenes\<scene_id>\`（目录可通过环境变量或启动参数改），里面有当前 `scene.json`、每次修改的版本历史 `history\v0001.json …`、最近一次求解结果和预览图。服务器重启后能接着用。

## 要实现的工具

参照 ARCHITECTURE 第 4 节，至少：

| 工具 | 作用 |
|---|---|
| `get_catalog` | 列出全部品类和形态，每个形态的参数（名称、类型、范围、默认值、说明）、mount、尺寸范围。数据来自目录索引（见下） |
| `get_item_schema(family, form)` | 单个形态的完整参数 schema |
| `preview_item(family, form, params)` | 生成单品预览图和尺寸，返回图片路径和包围盒 |
| `create_space(params)` / `edit_space(space_id, changes)` | 返回墙段、分区、面积、校验结果；可选出平面图 |
| `create_scene(space, items, intent)` | 空间 + 物件清单 → 求解、校验，返回每件物件的解析位置和校验结果；不默认出图（出图走 `preview`） |
| `add_item` / `edit_item` / `remove_item` | 单件操作。返回：被改的那件的新位置；`moved_item_ids`（理应为空，若不为空必须带原因和前后坐标）；新的校验结果；版本号 |
| `validate(scene_id)` | 结构化错误和警告 `{code, message, suggestion, item_ids, reference, level}` |
| `preview(scene_id, views?, quality?)` | 调 `scene_cli.py` 出平面图和室内图，返回图片路径和耗时 |
| `export(scene_id)` | 分对象 glb（每件物品独立对象，名字等于场景 id）+ 尺寸清单 + 物件清单，返回路径 |
| `get_scene(scene_id)` / `list_scenes` / `undo(scene_id)` | 读取、列出、回退到上一个版本 |

- 每个工具：清晰的描述（写给调用它的 AI agent 看，说明什么时候用、参数怎么填、坐标不用传）、参数 schema、错误时返回结构化错误而不是抛异常。
- 所有长度对外用厘米。不接受 agent 传 XYZ 坐标。

### 目录索引

`get_catalog` 需要每个形态的参数定义和尺寸范围。如果 `registry` 必须在 Blender 里才能导入，写 `tools\build_catalog_index.py`：在 Blender 里遍历 registry，输出 `output\mcp\catalog_index.json`（品类、形态、参数定义、默认参数下的包围盒、mount、support_surfaces）。服务器启动时读这个文件；文件不存在时给出明确提示。索引生成必须确定性（跑 2 次 sha256 一致）。

## 验收

1. **端到端测试 `tests\verify_mcp.py`**：用 MCP SDK 的客户端通过 stdio 启动服务器，像 AI agent 一样只通过工具调用完成一个完整流程：`get_catalog` → `create_space`（L 型客厅）→ `create_scene`（沙发、茶几、地毯、落地灯、绿植）→ `preview` → `add_item`（加一把单椅）→ `edit_item`（把沙发换颜色）→ `remove_item`（删掉绿植）→ `validate` → `export`。
2. **A5 验收**：连续改 3 次，每次只有被改的那件变化（比较每一步所有其他物件的坐标、朝向、参数，必须完全相同）。
3. **A6 验收**：导出的 glb 里每件物品是独立对象，名字等于场景 id；用 Blender 重新导入检查。
4. **确定性**：把第 1 条的完整流程从头跑 3 次（每次全新的工作目录），每一步返回的 json（去掉耗时、绝对路径等字段）和最终 glb 的 sha256 一致。
5. **错误处理**：至少 6 个错误调用（不存在的品类、参数超范围、引用不存在的墙段、引用不存在的物件、造成穿插的 add、对不存在的 scene_id 操作），都返回结构化错误，服务器不崩溃，之后还能继续正常调用。
6. **速度**：记录每个工具的耗时。纯 Python 工具应在 1 秒内；`preview` 目标 10 秒内（如实记录）。
7. **能被真实客户端接上**：写一份 `mcp\README.md`，给出在 Claude Desktop / Claude Code 和 ChatGPT（如果支持本地 MCP）中配置这个服务器的 JSON 示例；用 MCP SDK 自带的检查方式（例如 `mcp dev` 或列出工具）确认工具列表和 schema 正确。

## 汇报 `output\task18\report.md`

- 目录结构、启动方式、导入冲突怎么处理的；
- 工具清单（名字、参数、返回值摘要）；
- 端到端测试、A5/A6 验收、3 次确定性、错误用例的结果（附日志路径和关键返回值示例）；
- 每个工具的耗时表；
- 没做到的事；需要合并的改动（例如需要 solver / registry 增加什么）；下一步建议。

完成后告诉我 report.md 的路径和启动服务器的命令。如实汇报，做不到就写做不到。
