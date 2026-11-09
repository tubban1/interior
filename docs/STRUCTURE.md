# 目录结构和约定

```text
interior/
├─ schema/                  正式 JSON Schema：item.v1、space.v1、scene.v1
├─ interior_engine/         引擎（Python，在 Blender 后台运行）
│  ├─ catalog/              模型注册表
│  │  └─ items/             每个品类一个文件：table.py、chair.py、sofa.py……
│  ├─ materials/            共享材质库（按 visual_standard.md）
│  ├─ presets/              光线和机位预设
│  ├─ space/                空间生成、墙段、分区
│  ├─ scene/                场景（物件清单）加载、add / edit / remove
│  ├─ solver/               锚点关系 → 坐标
│  ├─ validate/             校验，返回结构化错误和修复建议
│  ├─ render/               预览（Workbench / EEVEE）、高清（Cycles）
│  └─ export/               单模型 glb、分对象场景 glb、尺寸清单
├─ mcp/                     MCP 服务层（线 A 第 7 步再做）
├─ cases/                   测试输入：单模型参数、空间、场景 JSON
├─ tests/                   自动测试（确定性、单件修改隔离、校验）
├─ tools/                   命令行工具、目录图生成等
├─ output/                  生成物（不进 git）
├─ prompts/                 发给 agent 的任务提示词存档
├─ docs/                    架构、路线图、结论、本文件
└─ reference/               视觉标杆、原型资料（只读参考）
```

## 约定

- **单位**：对外参数一律厘米；Blender 内部用米，换算只在引擎内部做。
- **每个品类一个文件**：`catalog/items/<family>.py`，用 `register()` 注册所有形态。新增品类不改引擎其他代码。
- **单模型独立**：每个形态都能 `generate(params)` 单独生成，不依赖空间和场景。
- **确定性**：不能用无种子的随机数；同样的输入，输出逐字节或逐数值一致。
- **命名**：场景里每件物品的 Blender 对象名、glb 节点名都等于场景里的 `id`。
- **输出位置**：一律写到 `output/`，不写进源码目录。
- **不改参考资料**：`reference/` 只读；原型文件夹 `space-mcp-prototype` 不改不删。
- **Blender**：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b` 模式；只用自带功能和自写代码。
- **渲染**：日常验证用 Workbench / EEVEE；Cycles 只用于最终图（这台 CPU 每张 1–7 分钟）。
- **汇报**：每个任务结束写 `output/<task>/report.md`，如实写做到和没做到的。
