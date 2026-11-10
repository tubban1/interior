# 夜间批量任务清单（2026-11-10 01:00–10:00）

每个任务先读 `prompts/night-common.md` 并照做。下面只写每个任务的具体内容。报告写到 `output/<任务编号>/report.md`。

---

## task02（01:00）基础整理 + 床

**先做基础整理**（这是唯一允许大改共享文件的任务）：
- `registry.load_builtin()` 现在把品类名写死成 `("table","chair","sofa")`，违反“新增品类不改引擎其他代码”。改成自动发现 `catalog/items/` 下所有带 `install` 的模块（按文件名排序，保证确定性）。
- `tools/catalog_sheet.py` 的标注按 sofa / chair / table 写了特例。改成通用写法：每列显示形态名，每格显示该变体里 2–3 个最重要的数字参数和 1 个枚举参数（可以在 spec 里加可选字段 `catalog_label_params`，前提是 `schema/item.v1.json` 也同步加上并写说明）。
- 改完后重新生成 table / chair / sofa 三张目录图，确认和原来一致或更好。

**品类 bed**（`items/bed.py`）：
- `platform`：低矮木床架，床垫和床品分层（床垫、被子、2–4 个枕头），被子有垂落和褶皱。
- `upholstered`：软包床头板，有缝线或分格。
- `slatted_wood`：木条床头板。
- 参数：床垫尺寸（单人 / 1.2 / 1.5 / 1.8 m 等，用枚举或范围）、床头高度、木色、床品颜色。metadata：贴墙（床头靠墙）、两侧和床尾通道净空。

## task03（02:00）灯具

**品类 lamp**（`items/lamp.py`）：
- `pendant_dome`：吊灯，金属或陶瓷灯罩，吊线长度可调，`mount: ceiling`。
- `pendant_globe`：玻璃球吊灯。
- `floor_tripod`：三脚落地灯，布灯罩。
- `floor_arc`：弧形落地灯（可选）。
- `table_ceramic`：陶瓷底座台灯，`mount: surface`。
- 每个灯有发光部分（独立命名的子对象，比如 `bulb` / `shade_glow`），并在 item.json 的 metadata 里写出光源位置、色温（默认 2700 K）和功率，方便以后做傍晚 / 夜晚预设。预览里灯可以不亮，但要能看出灯泡和灯罩的结构。
- layout_rules：吊灯在餐桌正上方、台灯放在边几或床头柜上、落地灯在沙发一侧。

## task04（03:00）储物家具

- **品类 cabinet**（`items/cabinet.py`）：`sideboard`（餐边柜，门 / 抽屉有缝和把手）、`tv_console`（矮柜）、`nightstand`（床头柜，带抽屉）。
- **品类 shelf**（`items/shelf.py`）：`bookcase`（落地书架，层板数量可调）、`wall_shelf`（挂墙搁板，`mount: wall`）。
- 所有台面和层板写进 `support_surfaces`（高度、可用尺寸），以后放书和摆件要用。

## task05（04:00）茶几、边几、地毯

- **品类 coffee_table**：`round`、`rect`、`nesting`（两只套几）。
- **品类 side_table**：`round_pedestal`、`c_shape`（可选）。
- **品类 rug**：`rect`、`round`、`runner`。地毯有厚度、边缘收口，材质用亚麻 / 羊毛感织物（需要的话在 pbr.py 加 `wool_rug`）。layout_rules 写明“跟随主家具”（`attach_to`），参数含每边外扩量。
- 茶几和边几的台面写进 `support_surfaces`。

## task06（05:00）装饰物（一）：书、绿植、花瓶

- **品类 books**：`stack`（平放一叠，3–7 本，书脊颜色有变化）、`row`（立着一排，可带书挡）。数量用整数参数；颜色变化用种子参数，保证确定性。
- **品类 plant**：`floor_pot`（落地大盆栽）、`tabletop`（桌面小盆栽）、`hanging`（吊盆，可选）。叶片用程序生成，有大小和角度的变化，不要所有叶子一样。花盆用陶土或陶瓷材质。
- **品类 vase**：`cylinder`、`bottle`、`bud`（小花瓶）。陶瓷或玻璃可选。
- 都是 `mount: surface` 或 `floor`，metadata 写占用面积，用于装饰密度统计（visual_standard 第 D 节）。

## task07（06:00）装饰物（二）：靠垫、毯子、餐具

- **品类 cushion**：`square`、`lumbar`、`round`（可选）。有鼓起的体积、边缘缝线、中间轻微凹陷。
- **品类 throw**：`folded`（叠好放着）、`draped`（搭在扶手或床尾上，用形状参数近似，不要求物理模拟）。
- **品类 tableware**：`place_setting`（一套餐位：盘子、碗、刀叉、杯子、餐巾，作为一个 item）、`glass`（透明玻璃杯，壁厚 2–5 mm）、`teapot_set`（茶壶加两个杯子，可选）。
- 餐具尺寸按真实尺寸（餐盘直径约 26–28 cm）。

## task08（07:00）节庆物件（生日 / 两人晚餐）

- **品类 cake**：`round_single`、`round_tiered`。参数：直径、层数、奶油颜色、是否有蜡烛。
- **品类 candle**：`pillar`、`taper`（带烛台）、`tealight`。火焰是独立命名的发光子对象，metadata 写色温约 1900 K。
- **品类 gift_box**：`cube`、`flat`。有丝带和蝴蝶结。
- **品类 string_lights**：`wall_drape`（挂墙下垂的灯串，长度、下垂量、灯泡数量可调）。
- **品类 flowers**：`bouquet_in_vase`（占位用，形态简单但看得出是花，metadata 注明“以后接 Bloomroom 目录”）。

## task09（08:00）餐桌布置和派对小件

- **品类 tablecloth**：`fitted_drop`（按桌子尺寸下垂，参数含桌面尺寸和下垂长度；只要求形状近似，有褶边）、`runner`（桌旗）。layout_rules 写明依附在 table 上。
- **品类 balloon**：`single`、`cluster`（3–5 个），绳子到地面或桌面。
- **品类 banner**：`bunting`（三角旗串，挂墙）。不要文字。
- **品类 tray**：`round`、`rect`（托盘，放茶具或蜡烛）。
- 用 task07、task08 的物件做一张“两人晚餐 / 生日”桌面组合预览：只是把单个 item 摆在一张桌子上的示意图，坐标可以手写在一个测试脚本里，输出到 `output/task09/tabletop_demo.png`。这不是正式的场景求解，只用于检查比例和风格是否协调。

## task10（09:00）客厅和卧室常用品类（C2）

- **品类 armchair**：`lounge`（休闲单椅，软包）、`wood_frame`（木框加坐垫）。
- **品类 desk**：`simple`、`with_drawers`。
- **品类 wardrobe**：`two_door`、`sliding`（可选）。
- **品类 mirror**：`round_wall`、`floor_standing`。镜面用高反射材质。
- **品类 curtain**：`straight`（帘杆加布帘，有竖向褶皱，宽度、高度、拉开程度可调，`mount: wall`）。

## task11（10:00）收尾：全目录检查和总报告

- 不再新建品类。
- 对所有已注册品类：重新生成全部目录图，跑全量确定性测试（每个形态默认参数 3 次）和 glb 节点检查。
- 修复夜间各任务报告里列出的、半小时内能修好的问题（优先：生成失败、确定性失败、明显穿插或悬空、比例错误）。
- 生成一张总览图 `output/task11/catalog_overview.png`：每个品类取默认形态的预览，拼成网格，标出品类名。
- 写 `output/task11/report.md`：
  - 所有品类和形态的清单（品类 / 形态 / 参数数量 / 安装方式 / 评分）；
  - task02–task10 每个任务做到和没做到的汇总；
  - 全量确定性和回归测试结果；
  - 按 ROADMAP 线 B、线 C，现在到了哪一步；下一步建议，按优先级排列。
