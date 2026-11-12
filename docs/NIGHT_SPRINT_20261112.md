# Interior 全家居参数系统与 2026-11-12 Windows 新模型冲刺

**状态：源于用户指令的实验性冲刺任务；不是承诺产量或可上线的成品。**
当前完整家居词典：24 顶层类别、44 细分类、500 个物品家族、1,206 个候选形态。
`catalog/home_parameter_profiles.v1.json` 给每个家族继承相应细分类的
**带单位参数语义、几何机制要求、材料许可、环境属性与空间规则**，
并给全部 1,206 个形态记录 ID。只有 72 个现有形态从 Windows 源
`e833d10` 取得真实 numeric/enum 范围；新物品的具体尺寸上下限
需要真实建模时逐 form 设计/审核，绝不可编造。
`tools/household_param_system.py validate`、`describe --family` 可检查继承，
`sprint` 核验本轮 80 个候选确实不与已有 Blender 形态、固定尺寸编码混淆。

## 生产范围与截止

目标是 2026-11-12 欧洲/苏黎世 09:00 前，最多
**80 个不同的新 family/form 几何形态候选**，追求每小时最多约 10 个，
不保证实际完成。开始时间约 01:40，实际截止不可延长到 09:00 之后。
`catalog/night_sprint_20261112.v1.json` 冻结 80 个去重候选，分 8 波；
波 0 为当前即时执行，波 1–7 每小时由 ChatGPT 自动化尝试，
如没有授权 Windows 工具、无法访问目录或锁占用，就记录阻塞。
一个小时最多试 10 个，但**不为了填满指标删除 QA 或生成尺寸烘焙**。
禁止并发多个 Blender；本机 Windows 同时有旧 Night Factory
每半小时的参数烘焙任务，生产与它共享 Blender 锁且必须优先避免冲突。

禁止修改 Windows 原始 task22 工作树、Claude 优化工作树、OS Night Factory
运行工作树。唯一受保护的新模型工作树：
`C:\Users\i95i\mcp-workspace\interior-night-batch`
（分支 `win/component-night-batch-20261112`，起点 Claude `e833d10`）。
新代码统一 `interior_engine/catalog/items/<family>.py`。
Blender 5.2.3 LTS，`-b -t 1`，严格走
`tools/component_factory/workflow.py build/verify`；
工具超时先查进程/磁盘、不要重复跑相同 run ID。

## 每件产品必须同时满足

1. `family/form` 是仓库中此前未注册的**不同结构形态**；
   不允许 60/80/100cm、颜色、花纹、材质等假形态名称。
2. `catalog/home_parameter_profiles.v1.json` 中有相应家族/子类及语义；
   选几何操作、固定部件/伸缩部件/可重复模块、尺寸上下限和材料 slot，
   新 Form 以 `schema/parametric_template.v1.json` 为组件合同目标；
   若现有 GLB export 没有经过验证的 Browser Part Mapping，
   只声明 `browser_runtime_parametric_verified=false`。
3. Blender build 生成非空 GLB，保存 `request.json`、
   `build.json`、`build.log`、`item.json`、`preview.png`、
   `import_check.json`、`inspection.json`；
   文件 GLB SHA-256 现场重算、几何尺寸真实可测。
4. 浏览器 Studio、材料、视觉、Rights 和具名人工审核未通过前，
   仅有 `candidate_verified`，**不得 stage、上传 Blob 或上线**。
5. 单小时超过时间/资源，完成多少算多少；遇到未实现的新基础几何操作、
   需要结构/电气/水/风/荷载安全标准的候选应跳过并报告，
   不创建假结构模型。

## 第一波 10 个候选

1. `ottoman/round` 圆软包脚凳
2. `stool/backless` 无靠背凳
3. `bench/entry` 玄关长椅
4. `console_table/narrow` 玄关窄桌
5. `coat_rack/floor` 落地衣帽架
6. `storage_basket/round` 圆收纳篮
7. `picture_frame/rect` 长方形画框
8. `floor_mat/door` 门口脚垫
9. `plant_pot/round` 圆花盆
10. `bookend/pair` 一对书挡

所有新模型都有各自可调尺寸与材料槽位，不为每个尺寸烘焙 GLB。

## 自动化与证据

短时冲刺使用限于本日 02:00–08:00 的 **七次每小时 Agent 尝试**；
原每日 02:00 自动化顺延到 11 月 13 日起以避免本夜重复，之后恢复日常。
其 ChatGPT 工具可用性、设备在线、当前 Windows 源码和资源锁
将直接影响可执行量，因此不能等同于无需 agent 的本地 Task Scheduler。
状态报告必须区分：
- `planned`: 排队，尚未写源码；
- `source_authored`: 有新的源码但无有效 GLB；
- `candidate_verified`: 实际构建复导，SHA、尺寸和 inspection 通过；
- `blocked`: 依赖/资源/QA 未通过；
- `human_approved`：具体 reviewer 与可追溯材料证据；
- `published`：远端 SHA 和真实 Studio 验证后正式发布。

每一件都必须给出源码提交 SHA、机器 QA、GLB SHA 和报告路径。
Windows 本地日志可在 `output/component_factory/runs/ns26-*` 找到，
这些输出不随 Git 同步，也不是 Mac 上线资产。
早晨 09:00 后继续只读复核，未经授权不得自动继续冲刺。
