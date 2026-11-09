# 架构

```text
Agent（ChatGPT / Claude / 其他）
   │  MCP 工具调用（只传参数和关系）
   ▼
MCP 服务层 ── 工具：目录、空间、场景、单件操作、校验、预览、导出
   │
   ▼
引擎
 ├─ 模型库（Catalog）：每个模型 = 形态族 + 参数范围 + 生成函数 + 元数据 + 布局规则
 ├─ 空间（Space）：参数 → 墙段、开口、固定物、分区
 ├─ 场景（Scene）：空间 + 物件实例清单（引用模型 + 参数 + 关系）
 ├─ 求解（Arrange）：锚点关系 → 坐标
 ├─ 校验（Validate）：穿插、越界、通道、净空、依附、房间功能 → 结构化错误 + 修复建议
 └─ 输出（Render / Export）：预览图、高清图、分对象 glb、尺寸清单
```

## 1. 模型库（每个模型单独存在）

每个模型是一个注册项：

| 字段 | 说明 |
|---|---|
| `family` / `form` | 品类和形态，例如 sofa / L_corner |
| `params` | 参数名、类型、范围、默认值、枚举（尺寸 cm、材质、颜色……） |
| `generate(params)` | 生成单个模型，只依赖参数 |
| `metadata` | 真实包围盒、安装方式（落地 / 挂墙 / 吊顶 / 台面）、净空需求、可承载台面 |
| `layout_rules` | 例如 L 型沙发贴墙角、吊灯在餐桌正上方、地毯跟随主家具 |
| `thumbnail` | 默认参数的预览缩略图 |

单个模型必须能独立生成、独立导出 glb、独立出预览；同一模型按不同参数出变体对比图。

## 2. 空间（Space item）

参数：`shell`（rect / L / bay / sloped_attic / polygon）、`ceiling`、`openings[]`（挂在墙段上）、`features[]`、`surfaces`、`context`（朝向、时间）、`room_function`。引擎生成墙段编号和分区并返回给 agent。

## 3. 场景（Scene = 物件清单）

```json
{
  "space": { "...": "Space 参数" },
  "items": [
    { "id": "sofa_1", "family": "sofa", "form": "L_corner",
      "params": { "width": 260, "color": "oat" },
      "place": { "anchor": "corner", "wall": "wall_A", "zone": "main" } },
    { "id": "rug_1", "family": "rug", "params": { "extra_each_side": 40 },
      "place": { "attach_to": "sofa_1" } }
  ],
  "intent": { "...": "意图、光线预设" }
}
```

场景文件不存坐标；坐标是求解结果，单独输出。

## 4. MCP 工具（草案）

| 工具 | 作用 |
|---|---|
| `get_catalog` / `get_item_schema` | 列出模型和每个模型的参数 |
| `preview_item` | 单个模型按参数出预览（不放进空间） |
| `create_space` / `edit_space` | 生成或修改空间，返回墙段和分区 |
| `create_scene` | 空间 + 物件清单 → 求解、校验、预览 |
| `add_item` / `edit_item` / `remove_item` | 单件操作，只影响这一件，然后重新校验 |
| `validate` | 返回结构化错误和修复建议 |
| `preview` / `render_hero` | 秒级预览 / 高清图 |
| `export` | 分对象 glb（每件物品独立命名）+ 尺寸清单 + 物件清单 |

## 5. 硬性要求

- 同样的输入多次运行，输出完全一致。
- 单件修改后，未修改物品的位置和参数不变（除非校验要求调整，且必须说明原因）。
- 预览 10 秒内。
- 导出的 glb 里每件物品是独立对象，名字和场景里的 `id` 一致。
