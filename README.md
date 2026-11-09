# Interior

一个给 AI agent 调用的室内空间 MCP。参照 Bloomroom 的做法：**空间是一个带参数的 item，每件家具和陈设也是一个带参数的 item**。agent 只负责选模型、给参数、描述摆放关系；引擎负责生成、算坐标、校验和渲染。

## 核心原则

1. **单个模型是基本单位**：沙发、桌子、椅子、灯、花瓶……每个都单独建模、单独有参数、能单独导出和预览。
2. **空间也是参数 item**：外壳形状（矩形、L 型、凸窗、斜顶……）、开口、固定物、表面、房间功能，都由参数生成，不需要坐标。
3. **场景就是物件清单**：场景只记录"一个空间 + 用了哪些模型、各自的参数、和谁是什么关系"。导出时每件物品是独立的、有名字的对象。
4. **可以单独修改**：增、删、改一件物品，只影响这一件，然后重新校验；其他物品保持不变。
5. **agent 不碰坐标**：用锚点关系描述摆放（靠哪面墙、在什么旁边、放在哪个台面上），引擎求解并返回结构化错误和修复建议。
6. **视觉有标准**：所有模型和渲染都按 `reference/benchmark/visual_standard.md` 打分。

## 文件夹

- `docs/`：架构、路线图、测试结论
- `reference/benchmark/`：8 张视觉标杆参考图（AI 生成的风格参考，不是真实商品照片）和视觉标准
- `reference/schema-v0/`：原型阶段的 schema 草案和组件规范，只作参考，正式 schema 在新代码里重新定义
- `reference/prototype-notes/`：四轮原型测试和引擎 v1 的报告

原型代码在 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`，保留不动，只作参考。

## 运行环境

- Windows，Blender 5.2.3 LTS：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`（后台 `-b` 模式）
- CPU 渲染（i7-7700，无独显）：Workbench 预览不到 1 秒，Cycles 高清图每张 1–7 分钟
- 只用 Blender 自带功能和自写代码，不下载外部模型、贴图或付费资源
