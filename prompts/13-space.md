请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task13：空间生成和分区（路线图 A3）。**这个任务和 task12、task14 同时进行，先读 `prompts\parallel-rules.md`，严格遵守里面的文件归属和输出规则。**

## 先阅读

- README.md、docs\ARCHITECTURE.md（第 2 节空间）、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（A 节：每张参考图对空间的硬性要求）和 reference\benchmark\ref_01.png ～ ref_04.png
- reference\prototype-notes\round3-report.md（原型的 4 种空间：01_l_living、02_bay_bedroom、03_sloped_attic、04_narrow_dining）、round4-report.md
- reference\schema-v0\space.v1.json（原型的空间 schema，只作参考）
- prompts\parallel-rules.md
- 现有草案：schema\space.v1.json
- 原型代码在 C:\Users\i95i\mcp-workspace\space-mcp-prototype\，只读参考，不要修改

## 要做的事

一、完善 `schema\space.v1.json`
- 按 ARCHITECTURE 第 2 节补全：shell（rect / L / bay / sloped_attic / polygon）、ceiling、openings[]（门、窗、落地窗，挂在墙段上，用“墙段 + 沿墙位置”描述，不用坐标）、features[]（柱子、壁炉、暖气片等固定物）、surfaces（墙、地、顶的材质）、context（朝向、时间）、room_function。
- 每个字段要有类型、范围、默认值和说明。

二、空间生成 `interior_engine\space\`
- `generate(space_params)`：参数 → Blender 里的墙、地、顶、开口、固定物。每面墙、地板、顶都是独立命名的对象。
- 返回结构化结果：墙段列表（编号、起止点、长度、朝向、上面的开口）、分区列表（编号、功能、范围、面积）、可用地面面积、校验结果（参数冲突时给出结构化错误和修复建议，例如开口超出墙段）。墙段编号和分区编号要稳定：同样的参数，编号永远一样。
- 单位：对外厘米，Blender 内部米。
- 材质用 `interior_engine\materials\pbr.py` 里已有的材质（只读，不要改 pbr.py；需要新材质的话写进报告）。

三、命令行工具 `tools\space_cli.py`
- 输入空间参数 JSON，输出到 `output\task13\spaces\<id>\`：space.glb（每面墙独立命名）、space.json（实际参数、墙段、分区、校验结果）、两张预览图（俯视平面图，标出墙段编号和分区；一张室内视角图），Workbench 或 EEVEE。

四、复现原型的 4 种空间
- 按 round3-report.md 写出 4 个空间的参数文件：`cases\spaces\01_l_living.json`、`02_bay_bedroom.json`、`03_sloped_attic.json`、`04_narrow_dining.json`。
- 必须满足 visual_standard A 节：L 型客厅有 L 型外壳；凸窗卧室有三折面凸窗；阁楼有可见斜顶，矮侧和高侧分区清楚；窄长餐厅有立柱、尽头落地窗。
- 4 个空间各跑 3 次，space.glb 和 space.json 的 sha256 一致。

五、汇报 `output\task13\report.md`
- schema 改了什么；4 个空间的预览图路径；每个空间和原型 round3 的对比（忠实度 1–5 分，满分 5 分）；
- 墙段和分区结果示例；确定性结果；
- 需要合并的改动；给下一步 A4（场景组合、求解、校验）的接口建议：场景求解需要从空间拿到哪些信息。

完成后告诉我 report.md 和 4 个空间预览图的路径。如实汇报，做不到就写做不到。
