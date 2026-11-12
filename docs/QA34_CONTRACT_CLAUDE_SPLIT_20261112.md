# Interior 34 个候选模型：合同由 ChatGPT 补，几何优化由 Claude 处理

**2026-11-12 审计交接。范围仅 34 个按真实 `run_id + GLB SHA-256` 验证了静态 Chrome GLTFLoader 技术加载的候选**；不是 34 个上线资产、不是 34 个通过参数化实时缩放，也不是人工视觉审核结果。

## 1. 责任分工（按用户指令）

| 职责 | 负责人 | 不应该做的事 |
|---|---|---|
| 全家居 S0 Category/Family/Form/Parameter 语义、单位、原生合法范围、组件部件映射合同、材质槽位侧车合同及自动审计 | **ChatGPT / Mac** | 不碰 Blender 几何生成器，不把语义猜测说成已验收 |
| Blender 几何、法线、软包褶皱、材料源代码、条件部件真实产物 | **Claude / Windows** | 不修改 S0 权威分类和 Mac 参数语义体系；未确认缺陷不重做外观 |
| Chrome Browser Studio 真正的部件伸缩/UV/材质/空间 QA | 独立 QA / Mac Studio | 静态 GLTFLoader 加载不等于参数化成功 |
| 人工视觉、版权和发布审批 | 授权审查人/发布者 | 不能由模型或 CI 自动假签字 |

## 2. ChatGPT 本轮已落盘的参数与组件合同工作

- `catalog/qa34_parametric_contract_audit.v1.json`：逐 Form 对照 **S0 的真实 88 Form / 1,208 形态候选**、本批 34 件的 Windows/Mac Native Registry、构建实际参数、GLB mesh/node 和浏览器 SHA 回执。
- `catalog/qa34_form_parametric_sidecars.v1.json`：34 件全部具备机器可读 **Form native 参数类型/单位/默认值/范围/枚举**、实际网格及其材料、部分已有几何操作声明、S0 表面角色要求及烘焙材料指标。**该 sidecar 是未审批的设计稿**，不表示 GLB 自身增加任何网格或 Three.js 支持实际操作。
- `tools/production/qa34_contracts.py`：`write|validate|status`，严格重算和对比原生参数、GLB SHA、节点引用、S0 类别和浏览器回执；疑似错误不得自动批准。
- `tests/test_qa34_contracts.py`：模型覆盖、映射版本、遗漏部件、拒绝非法参数及禁止误发布的回归。
- `docs/evidence/qa34_*snapshot*.json` 和 `docs/evidence/qa34_browser_receipts.v1.json`：SHA 绑定的证据快照，Windows 原始 GLB 和截图仍保留原机器 `output/`，不进 Git。

### 真实数字

- 34/34 在单次实际构建参数上通过原生 Registry 类型、枚举、上下限检查；这是**本次实例**，不是所有极限尺寸组合的视觉 QA。
- 15/34 原始 `item.json` 声明 `component_rules`，19/34 缺少（包括 candle/taper）。
- 217 条组件操作引用中 216 条能在同一 SHA 的 GLB mesh/node 名称中匹配；`bench/entry` 中 `stretch_zone.seat_cushion` 1 条缺失。
- 44 条跨原生参数名和 S0 通用物理语义 **名称及 cm 单位均一致的映射提案**；尚未由语义负责人签收。
- 其余 190 条原生字段保留 Form 专属控件，后续区分结构、材质、灯光、种子等；**不要将它们一概伪装成全局同义字段**。
- 34/34 Chrome 静态 GLB 加载 / 精确 SHA 技术通过；实时部件伸缩、材质槽语义/PBR 与真实纹理尺度、人工批准、可发布：**均为 0 项有全套通过证据**。

## 3. Claude 的四项模型类工作（严格区分已确认与待确认）

JSON 工单：`production/qa34_claude_model_workorders.v1.json`。

| Form | 旧 SHA | 责任与验收 |
|---|---|---|
| `bench/entry` | `bf9f261a…f850396` | **已确认** GLB 缺少 metadata 声明的 `seat_cushion`；先核对默认参数是否本来就不产生坐垫。若是可选部件，修正 **Windows 源端条件元数据**；若应该存在则修正几何。新的 run+SHA / S5 / Chrome 复验 |
| `candle/tealight` | `19658634…a4274af` | **待确认** 玻璃法线和暗色近景。先修 QA 小物件摄像机取景并做近景法线检查，只有确认真是模型错误才让 Claude 修改 |
| `curtain/straight` | `7e440914…4a55` | **待确认** 褶皱僵硬、面片/折边法线。先多角度实查，确认后修正 procedural geometry |
| `floor_mat/door` | `f6a1f22f…31aee` | **待确认产品形态**：像硬质门口刮泥格栅；先核对设计意图是否为刮泥型还是纺织型，不能直接认定错误后改造 |

当前工单状态是 **prepared / not dispatched**，并不声称 Claude 已领取或完成。Windows 装有 Claude 桌面应用，但没有发现可直接调用的 Claude Code CLI / 已授权的任务提交接口。因此这里只完成可交接的任务文件与 GitHub 工单，不能伪造 Claude 运行回执。

## 4. 后续验收与发布门槛

对变更的模型，Claude 在独立 Windows 工厂工作树 `win/qa34-claude-*` 更新原生生成器，**不能直接覆盖历史 GLB**。Windows Blender 5.2.3 使用共享锁单进程 `-b -t 1` 生成新 run、精准 SHA、复导、BBox、材质和 S5 回执，然后 Mac 用新 SHA 做三视角 Chrome Browser QA。

针对 19 个没有源 `component_rules` 的模型，我方已给出每个 GLB 实际 mesh/material 侧车清单；后续应从该清单逐一签定几何操作与有意义的材质槽位（不能把所有 Mesh 的材料引用当成已经支持随意换色）。如需**新增实际分段网格或可靠锚点**，才给 Claude 建新工单。原有 34 件的 GLB SHA 在全部新验证前均不进入人工审批池。

**这里没有改变公开九工具 MCP、实时 Viewer、生产 Manifest 或已批准资产库；未授予任何发布权限。**
