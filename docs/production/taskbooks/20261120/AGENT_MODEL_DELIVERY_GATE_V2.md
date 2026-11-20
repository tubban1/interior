# Interior 1000 模型任务：Agent 交付强制门禁 V2

适用：五份 200 任务 Markdown、1000 份 descriptors JSON。此文件补充现有五阶段流程，**不能代替**独立视觉审阅、正式的 `production_release_guard.py` 和真实部署测试。通过技术交接只代表 `HANDOFF_OK_NOT_PUBLISHED`，绝不是已发布。

## 根因：为什么 INT-A-001 与 INT-A-002 没有达到发布标准

- INT-A-001 `bed_base/slatted` 与 INT-A-002 `bed_rail/safety` 的 GLB 文件有实际分件和材质，静态几何初验基本通过。
- **任务定义缺口**：原任务 JSON 的睡眠类通用参数默认值、边界仍是 `null`，并且没有列清楚床侧栏的用途、宿主床型、安装接口与护栏间距。候选 Form 被表述成类似于已准备好的 Form。
- **执行/验收缺口**：原规范明示先签收 Form 参数再构建，但两件 GLB 的目标 Form 尚不在正式 `cloud/parameter_registry/families` 中。本次用户只提供 GLB，不代表 Agent 从未生成其他文件，但凭这两个 GLB 不能证明参数与发布链路。
- 床侧栏的上传几何中两处栏杆间约 19.15 cm 需要实测复核。这个数字**不是**对具体产品安全法规的符合性结论。

## 一、派工前 S1：强制先完成 Form 参数注册

在启动正式 Blender 建模任务之前，Agent 必须：

1. 确认目标 `family/form` 在**当前 Registry** 中真实存在，而不只是列在 2,982 Family 发现目录或任务书的候选 Form 中。新商业 Family 必须先进行分类、独立性和 Form 审批并登记。
2. 提交符合仓库 `schema/item.v1.json` 的真实 `item.json`，包含注册的 `module:function`、全部参数真实默认值、上下限/枚举、说明、单位、子部件材质、挂载、实测 BBox、空隙和相对布局锚点。任务描述中的 `null` 只是待完成字段，**不是可运行的合同**。
3. 提交 `parameter_resolution.json`，对任务书列出的每个通用参数确认实际纳入 Form，或写明不适用及原因。不能把无关的床长/床宽参数强加给床侧栏，遗漏专属安装与间隙参数。
4. 提交 `form_preflight_approval.json`，至少含 `family`、`form`、具名独立签收人、`approved=true` 与准确绑定 `item.json` 的 SHA。不得自报虚假签收，实际审批仍遵守仓库正式流程。
5. 运行 `tools/production/validate_model_submission.py --phase preflight`，非零退出码必须返回 `BLOCKED_NO_BUILD`。预检通过后才进入正式建模。

## 二、两个模型必须补齐的专门合同

### INT-A-001 床架底座 / bed_base/slatted

确认床头板是否属于独立 `headboard` Family，防止重复组件；声明床宽/床长、框架宽厚、床板条数量、条宽与净距、中梁和支脚数量、床垫承托面高度。测试默认、最小、最大、四个中间档位和至少两项参数组合，验证每次修改后的真实尺寸、排骨条间距、支脚位置、分件身份与材质不损坏。**不得借用已发布 `bed_base/adjustable` 的 Form 发布凭证**。

### INT-A-002 床侧栏 / bed_rail/safety

先声明是**仅供室内数字可视化**，还是具有物理防跌落/儿童防护/医疗辅助用途。若声称真实安全功能，必须独立提供适用产品标准及真实合规测试，不能用模型外观或几何闭合证明。

额外要求 `risk_profile.json`：`intended_use`、`target_user`、`compatible_bed_type`、`host_mount_anchor`、`installation_height_cm`、`measured_opening_gaps_cm`（包括所有相邻立柱和床垫/端部组合空隙）、`gap_measurement_evidence`、`applicable_requirements_or_not_certified`、具名 `reviewer`、`decision`。数字可视化审批用 `APPROVED_FOR_DIGITAL_VISUALIZATION`，**不等于产品物理安全认证**。上传样本观察到约 19.15 cm 间距以及相对原点 -10.24 cm 的下探，必须核对使用场景/安装坐标。安全声明不明确一律不得进入 Ready。

## 三、技术交接 S2/S3：必须交付真实证据

至少：`item.glb`、`item.json`、`parameter_resolution.json`、`form_preflight_approval.json`、`parameter_form.json`、`material_slots.json`、`build.json`、`import_check.json`、`inspection.json`、`parameter_effect_tests.json`、`qa/iso.png`、`qa/front.png`、`qa/back.png`、`qa/side.png`、`qa/top.png`、`qa/material_macro.png`。安全类加 `risk_profile.json`。

实测参数测试必须提供：默认值、边界、至少 4 个中间档位、单参数/双参数影响、非法输入和四方向旋转。结构参数必须实测影响 Mesh/尺寸；材质参数必须影响 GLB PBR/材质槽。不接受仅有绿色测试字段而没有真实的生成记录。用 Blender 真正重新导入，存 `import_check.json`。

示例（先从压缩包解压单任务描述文件）：

```powershell
& C:\Python314\python.exe tools\production\validate_model_submission.py `
  --repo-root . `
  --task C:\path\to\descriptors\INT-A-002.json `
  --candidate-dir C:\path\to\actual_candidate `
  --phase preflight

& C:\Python314\python.exe tools\production\validate_model_submission.py `
  --repo-root . `
  --task C:\path\to\descriptors\INT-A-002.json `
  --candidate-dir C:\path\to\actual_candidate `
  --phase handoff
```

`BLOCKED` 意味着继续修复并提供文件；`PREFLIGHT_OK` 只允许进入建模；`HANDOFF_OK_NOT_PUBLISHED` 只允许进入独立 QA。脚本只检验部分结构与文件存在/可解析性，不能冒充实际 Blender/Studio、版权、物理安全、远端 SHA 或运行时测试。

## 四、独立视觉与最终发布 S4/S5：不能放松的门槛

生产者不能签自己的视觉审核。四个视觉维度每项至少 4/5，confidence 至少 0.85，未解决重大问题为 0；每张审核图必须绑定 GLB SHA 和独立 Reviewer。两轮修复仍失败升级独立审核或人工。正式发布必须通过 `geometry/visual/rights/studio/devices/staging/rollback` 七门禁、远端 HTTPS GET SHA 字节一致、真实桌面与移动端 Viewer、实际 MCP 查找/新增/修改/读取回归和回滚验证。**单独提交 GLB、成功渲染图或一个源码 PR 都不能算模型上线。**

## 五、给 Agent 的最短执行指令

> 你执行的是 Interior 完整可发布模型任务，不是 GLB 生成任务。先看任务 JSON 与本 V2 门禁，完成 Family/Form 登记、真实可编辑参数与独立预检，再开始 Blender。任何缺注册、参数真实值、适用用途、风险声明或签名证据的情况都返回 BLOCKED，并明确列出失败项。建模后必须执行模型参数全覆盖、Blender 重导入及 handoff 门禁。独立视觉审核、版权、远端 GLB 原始 SHA、桌面/手机 Viewer、MCP 与回滚七项均通过，才可声明 Published。不能测到的项目写 NOT_TESTED，不准编造 PASS。
