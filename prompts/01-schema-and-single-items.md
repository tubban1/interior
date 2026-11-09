请通过 OWL LAB 在我的 Windows 电脑上开始一个新项目的第一步。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

先阅读这些文件，按里面的约定工作：
- README.md
- docs\ARCHITECTURE.md、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（视觉标准）和 reference\benchmark\ref_08.png（材质近景）
- reference\schema-v0\（原型阶段的 schema 和组件规范，只作参考）

项目的核心：像 Bloomroom 一样，每件家具都是一个**单独的、带参数的 item**，能单独生成、单独导出、单独预览；以后再把它们组合进空间。原型（C:\Users\i95i\mcp-workspace\space-mcp-prototype\）的问题是只输出合并好的整个场景，这次从一开始就以单个模型为基本单位。原型文件夹只作参考，不要修改。

这一步只做路线图里的 A1、A2，外加 B1 的一部分：

一、A1 正式 schema（写在 schema\）
- item.v1.json：一个模型注册项的结构（family、form、params 的类型/范围/默认值/枚举、metadata：包围盒、安装方式、净空、可承载台面、layout_rules、thumbnail）。
- space.v1.json 和 scene.v1.json：先按 docs\ARCHITECTURE.md 写出草案，场景只存物件清单（模型 + 参数 + 关系），不存坐标。

二、材质库（interior_engine\materials\，B1 的一部分）
- 按 visual_standard.md 第 C 节做：浅橡木、胡桃木、亚麻、沙发织物、哑光陶瓷、透明玻璃、拉丝黄铜、哑光墙漆。只用 Blender 节点程序化生成，不用外部贴图；尺寸用真实世界比例。
- 做一张材质球对照图（EEVEE 或 Cycles 低采样都可以），检查五种主要材质能否清楚区分。

三、A2 模型注册表 + 首批 3 个品类（interior_engine\catalog\）
- 注册表：register / get / list，按 item.v1 校验参数，超出范围钳制并在结果里说明。
- 品类和形态（每个品类一个文件 catalog\items\<family>.py）：
  - table：round / rect / drop_leaf
  - chair：dining_wood / upholstered
  - sofa：two_seat / three_seat / L_corner
- 质量要求按视觉标准：比例真实、硬边有 1–4 mm 倒角、软垫有体积和接缝、使用上面的材质库。不要方块拼凑的感觉。
- 每个形态都能单独 generate(params)，不依赖空间或场景。

四、单模型工具（tools\）
- tools\item_cli.py：输入 family、form、params 的 JSON，输出到 output\items\<family>_<form>_<hash>\：
  - item.glb（只有这一个模型）
  - preview.png（单模型预览，统一的影棚背景和机位，Workbench 或 EEVEE，960×960）
  - item.json（实际参数、钳制说明、包围盒、metadata）
- tools\catalog_sheet.py：生成目录图 output\catalog\<family>.png，每个形态一列，每列 3 组不同参数的预览，标出形态名和参数。
- 确定性：同样的参数生成 3 次，glb 和 item.json 内容一致。

五、汇报 output\task01\report.md
- schema 是否完整；材质对照图路径及自评（五种材质能否区分）。
- 3 个品类目录图的路径，按 visual_standard.md 的评分表给每个形态打分（1–5），写出不够好的地方。
- 确定性测试结果；单模型 glb 能否独立打开（列出 glb 里的节点名）。
- 下一步建议。

要求：只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图或付费资源；不要修改 reference\ 和原型文件夹；如实汇报，做不到就写做不到。完成后告诉我 report.md 和三张目录图的路径。
