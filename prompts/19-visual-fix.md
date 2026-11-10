请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task19：场景视觉修复（路线图 B2 返工 + 场景接入灯光 + 卡座品类）。**这个任务和 task18（MCP 服务层）同时进行，先读 `prompts\parallel-rules-3.md`，严格遵守里面的文件归属、`scene_cli` 契约和防超时规则。**

## 先阅读

- README.md、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md 和 ref_01.png ～ ref_08.png
- prompts\parallel-rules-3.md、prompts\wrapup-common.md
- output\task17\report.md（全部，尤其第 5、6、8、9 节）和 output\task17\overview.png、comparisons\
- output\task16\report.md（第 5、7 节：场景语义缺口）和 output\task16\overview.png
- 代码：`interior_engine\render\lighting.py`、`interior_engine\scene\preview.py`、`tools\scene_cli.py`、`tools\lighting_lab.py`、`interior_engine\materials\pbr.py`；参考一个现有品类文件的写法（例如 `interior_engine\catalog\items\sofa.py`、`chair.py`，只读）

## Claude 看 task17 图发现的问题（按优先级）

1. **窗户过曝成大白块**：几乎每张图里窗户都是一块纯白的椭圆或异形，非常扎眼（例如 overview 里 02_bay_bedroom 全行、04_narrow_dining 的窗）。查清原因：是窗面光源本身被相机看到、玻璃材质过亮，还是曝光问题。窗户应该看起来像窗：有窗框，窗外是有层次的天空或渐变，亮但不是一片死白。窗面光源对相机不可见（`visible_camera=False` 一类设置）。
2. **墙面颗粒噪点**：01_l_living、02_bay_bedroom 的墙上有明显的颗粒。调 EEVEE 采样数、光线追踪降噪、阴影柔化，在 10 秒预算内尽量消除。
3. **凸窗卧室机位**：贴着墙拍，看不到床。机位选择要保证主要家具（床、沙发、餐桌）在画面里，并且占画面合理的比例。
4. **清晨预设首张图 55–60 秒**：查清是 shader 编译还是别的原因；能缓解就缓解（例如统一材质、预热），不能就如实写。
5. **玻璃和镜子**：目标从 2.5/5 提升到 ≥ 3.5/5。

## 要做的事

### 一、修灯光和机位（`render\lighting.py`）

修上面 1–5。每改一项，用 `tools\lighting_lab.py` 重渲对应几张，自己看图确认。

### 二、场景接入灯光（`scene\preview.py`、`tools\scene_cli.py`）

- 按 `parallel-rules-3.md` 的契约给 `scene_cli.py` 新增可选参数 `--quality preview|eevee`（默认 `preview`，保持现在的 Workbench 输出不变）、`--preset`、`--views`。
- `--quality eevee` 时：调用 `apply_preset` / `apply_camera`，用场景求解结果里的灯具位置、空间的窗户和朝向组装 `ctx`，出 `interior.png`（以及可选的 `eye_level.png`）。
- 不改变 `scene.glb`、`scene.json`、`dimensions.json` 的内容：同一个场景在 `--quality preview` 和 `--quality eevee` 下这三个文件的 sha256 必须一样。

### 三、新增卡座品类 `interior_engine\catalog\items\banquette.py`

- 至少 2 个形态：`straight`（靠墙直排卡座）和 `L_corner`（L 型转角卡座）。参数：长度、深度、座高、靠背高、软包颜色、木作/底座材质。
- 按现有品类的规范写元数据：bbox、mount=floor、support_surfaces（座面）、clearance、layout_rules（应该靠墙）。
- 用 `item_cli.py --dest output\task19\items` 生成，默认参数 + 2 组非默认参数；默认参数 3 次确定性；出一张“形态 × 3 组参数”目录图到 `output\task19\catalog\banquette.png`（不要覆盖 `output\catalog\`）。

### 四、补齐场景语义（`cases\scenes\`）

- `04_narrow_dining_tea` 和 `04_narrow_dining_dinner4`：用新的卡座替代现在的椅子，靠墙放，对照原型 round4 和 ref_04。
- `02_bay_bedroom_dinner4`、`03_sloped_attic_dinner4`：现在只部分满足四人用餐（task16 报告第 5 节）。想办法真正放下 4 个餐位（例如卧室改用小圆桌 + 凸窗座位、阁楼把餐桌放到高侧并调整沙发），校验无错误；实在放不下就如实写原因。
- `01_l_living_tea`：茶几离沙发太远，改成在沙发前方合理距离（40–50 cm）。
- 每个改过的场景：`scene_cli.py` 跑 3 次 glb 和 json 的 sha256 一致；`python tests\verify_scene.py` 仍然全部通过（这个测试文件不归你改，如果因为场景内容变化而失败，写进报告说明）。

### 五、出图和评分

- 8 个场景都用 `--quality eevee` 出图，按场景 `intent` 的光线预设，输出到 `output\task19\scenes\`。
- 拼总览 `output\task19\overview.png`（8 行：平面图、EEVEE 室内图），和 task16、task17 的总览对照。
- 选 4 张和参考图同类的场景（客厅傍晚对 ref_01、卧室白天对 ref_02、阁楼傍晚对 ref_03、餐厅白天对 ref_04），并排出图，按 visual_standard 评分（满分 100），和 task17 的 65/54/65/55 对比。
- 记录每张 EEVEE 图的渲染时间。

### 六、回归

- 改了 pbr.py 就跑 30 个品类（加上 banquette 共 31 个）默认形态的生成回归（`item_cli.py --dest output\task19\items`），再挑 5 个形态做 3 次确定性。
- `tests\verify_lighting.py` 仍然通过（可以更新它，它归你）。

## 汇报 `output\task19\report.md`

- 5 个视觉问题各修了什么、前后对比图路径；
- scene_cli 的新参数和兼容性验证结果；
- banquette 品类的形态、参数、目录图、确定性；
- 改过的场景、能否放下 4 个餐位、校验结果；
- 8 个场景的 EEVEE 总览、4 组参考图对比和评分、渲染时间；
- 回归和确定性结果；没做到的事；需要合并的改动；下一步建议。

完成后告诉我 report.md 和 overview.png 的路径。如实汇报，做不到就写做不到。
