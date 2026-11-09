# Space MCP — 第四轮测试报告：Room Function + Zones

运行地点：Windows PC；Blender 5.2.3 LTS，后台 -b；Blender 原生生成与项目内 Python，无外部模型、贴图或下载。
全部新建或更改内容只在 C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4。round3 及更早目录仅用于只读导入和读取对比 PNG/评分。

## 一、最终结果与验证口径

| 指标 | 结果 |
|---|---:|
| 自动分区多边形完整覆盖对应 Space 楼面 | 8/8 (100.0%) |
| 房间必备组件全部保留 | 8/8 (100.0%) |
| 几何校验无错误 | 8/8 (100.0%) |
| 意图完整实现 | 7/8 (87.5%) |
| 明确标记不适合、只提供部分替代 | 1/8 (12.5%) |
| Cycles 全景 960×540，24采样、降噪 | 8/8 (100.0%) |
| Cycles 主体近景 960×540，24采样、降噪 | 8/8 (100.0%) |
| Workbench 分区平面图 960×540 | 8/8 (100.0%) |
| 全景完整框住空间 | 8/8 (100.0%) |
| 主体近景占画面宽度50–70%且投影完整 | 8/8 (100.0%) |
| 第三轮同组合原图真实存在 | 8/8 (100.0%) |
| 人工几何分数≥4 | 8/8 (100.0%) |
| 人工好看分数≥4 | 4/8 (50.0%) |
| 人工跨空间差异合理≥4 | 8/8 (100.0%) |
| 人工尊重房间功能≥4 | 8/8 (100.0%) |

对比总览：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\overview.png；2800×3500；8行×4列（第三轮原图 / 第四轮全景 / 第四轮近景 / 分区平面）。

第三轮三项分数直接读取 round3/scored_results.json；第三轮没有房间功能分数，故本报告中该列是对第三轮实图的追溯人工评分，不是伪称第三轮当时记录的数据。

## 二、房间功能与分区系统

- room_functions.json 规定：卧室必须保床；客厅必须保沙发；阁楼书房必须有低座或书桌；餐厅必须保正常餐桌和椅/卡座。优先附属物也在规则文件中。
- space_schema_v4.json 在原 Space 接口上新增 room_function 必填枚举；四个 Space JSON 仅在 round4/spaces 中增加相应字段，不改原来尺寸/门窗。
- zones_v4.py 从 shell 参数解析分区的楼面多边形、平方米、局部屋面最低/最高净高及接近的门窗，不让 agent 输入世界坐标。
- 布置引擎先分配 zone ID，再依据房间功能和意图选不同形态及宿主关系；全部空间坐标依据 zone 边界和包围盒求出。
- 必备组件不因冲突被删除；卧室四人吃饭明确返回 PARTIAL_UNSUITABLE，实为2人凸窗茶座而非4人餐桌。
- 仍沿用第三轮的3D AABB、非矩形边界、屋顶净空、固定柱和门内60cm局部通道校验。新转角卡座采用两个占据矩形的 narrow-phase 检查修正整体 AABB 的误报。
- **校验限制：** 不是完整全屋连通性寻路，不模拟椅子拉出、门窗扇转动、4人实际就座人体工学、结构承重或建筑法规。4人卡座仅在静态模型上表示容量，不等于现场测量通过。

## 三、每组合四项评分对比（1–5分）

| 组合 | 几何 R3→R4 | 好看 R3→R4 | 跨空间差异 R3→R4 | 房间功能 R3追评→R4 |
|---|---|---|---|---|
| 01_l_living_tea | 4→4 (+0) | 4→3 (-1) | 5→5 (+0) | 4→5 (+1) |
| 02_bay_bedroom_tea | 4→4 (+0) | 4→4 (+0) | 5→5 (+0) | 1→5 (+4) |
| 03_sloped_attic_tea | 5→5 (+0) | 4→3 (-1) | 5→5 (+0) | 4→4 (+0) |
| 04_narrow_dining_tea | 4→4 (+0) | 3→3 (+0) | 4→4 (+0) | 5→5 (+0) |
| 01_l_living_dinner4 | 5→4 (-1) | 3→4 (+1) | 3→5 (+2) | 1→5 (+4) |
| 02_bay_bedroom_dinner4 | 5→4 (-1) | 3→4 (+1) | 2→5 (+3) | 1→5 (+4) |
| 03_sloped_attic_dinner4 | 4→4 (+0) | 3→3 (+0) | 3→4 (+1) | 2→4 (+2) |
| 04_narrow_dining_dinner4 | 5→5 (+0) | 4→4 (+0) | 5→5 (+0) | 2→5 (+3) |

## 四、分场景结果及图像实测

### 01_l_living_tea — L型客厅 / 两个人温馨晚上喝茶聊天（evening）

- **room_function：** living。必备组件满足：True。
- **意图分区分配：** zone_main。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_main / 主体生活区；role=living_main；15.75m²；可用屋面高275.0–275.0cm；近邻门窗：window @wall_A (相距0cm), door @wall_F (相距0cm)。
  - zone_arm / L形伸出区；role=dining_nook；3.6m²；可用屋面高275.0–275.0cm；近邻门窗：无85cm范围内开口。
- **选型及原因：** living/tea: mandatory L_corner sofa in zone_main; round tea table + warm practicals。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=0。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Mandatory_L_Corner_Sofa — sofa/L_corner；参数={"width": 181.0, "depth": 145.0, "seats": 3, "color": "olive"}；安装=floor；关系=two-wall main corner, 8cm off outer walls；3D bbox=[181.0, 145.0, 77.0]cm。
  - Round_Tea_Table — table/round；参数={"width": 90.0, "depth": 88.0, "height": 74.0, "material": "walnut"}；安装=floor；关系=offset from sofa bbox right/front；3D bbox=[90.0, 88.0, 74.0]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Warm_Table_Lamp — table_lamp/drum_shade；参数={"height": 25.0, "warm_temp": 2300.0}；安装=tabletop；关系=host-relative；3D bbox=[20.0, 20.0, 25.0]cm。
  - Warm_Floor_Lamp — lighting/floor_lamp；参数={"height": 160.0, "warm_temp": 2350.0}；安装=floor；关系=warm floor lamp next to outer sofa arm；3D bbox=[32.0, 32.0, 160.0]cm。
- **几何合理：** R3 4/5 → R4 4/5（+0）。
- **画面好看：** R3 4/5 → R4 3/5（-1）。
- **同意图跨空间差异合理：** R3 5/5 → R4 5/5（+0）。
- **尊重房间功能：** R3 4/5 → R4 5/5（+1）。
- **看图复核：** Corner sofa and tea table retained, warm floor lamp added. Close camera still shows a foreground radiator/structural block and part of the sofa back; this looks worse than the round3 broad camera.
- **具体改善/退步来源：** Room-function enforcement gained, but close camera occlusion and lighting composition did not improve.
- **镜头：** 全景包含整房=True；近景主体横向占幅=60.6%，纵向范围=[0.26, 0.74]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_tea_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_tea_panorama.png；实测5.46秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_tea_close.png；实测9.99秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_tea_plan.png；实测1.41秒，显示分区背景、墙段和物件。

### 02_bay_bedroom_tea — 凸窗卧室 / 两个人温馨晚上喝茶聊天（evening）

- **room_function：** bedroom。必备组件满足：True。
- **意图分区分配：** zone_main, zone_bay。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_main / 卧室主体区；role=sleeping；11.52m²；可用屋面高270.0–270.0cm；近邻门窗：door @wall_A (相距0cm), window @wall_D (相距27.4cm), window @wall_E (相距60.0cm), window @wall_F (相距32.6cm)。
  - zone_bay / 三折凸窗区；role=bay_seating；1.008m²；可用屋面高270.0–270.0cm；近邻门窗：window @wall_D (相距0cm), window @wall_E (相距0cm), window @wall_F (相距0cm)。
- **选型及原因：** bedroom/tea: daybed in sleeping zone + bay armchair/ottoman + round tea table; two people can chat。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=2。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Required_Bed_daybed — bed/daybed；参数={"width": 98.0, "depth": 192.0, "height": 95, "form": "daybed", "nightstand": true, "overall_width": 134.0}；安装=floor；关系=headboard toward north, bed west of south-east entry；3D bbox=[136.5, 192.5, 93.0]cm。
  - Bay_Conversation_Armchair — sofa/armchair_with_ottoman；参数={"width": 79.0, "depth": 174, "chair_width": 79.0, "ottoman_width": 65, "color": "ochre"}；安装=floor；关系=bay center, chair back toward three glass facets；3D bbox=[79.0, 153.5, 84.5]cm。
  - Bay_Tea_Round_Table — table/round；参数={"width": 80, "depth": 80.0, "height": 74.0, "material": "oak"}；安装=floor；关系=east side of bay while preserving western bed；3D bbox=[80.0, 80.0, 74.0]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Warm_Table_Lamp — table_lamp/drum_shade；参数={"height": 25.0, "warm_temp": 2300.0}；安装=tabletop；关系=host-relative；3D bbox=[20.0, 20.0, 25.0]cm。
  - Warm_Floor_Lamp — lighting/floor_lamp；参数={"height": 160.0, "warm_temp": 2350.0}；安装=floor；关系=near bay lounge in evening；3D bbox=[32.0, 32.0, 160.0]cm。
- **几何合理：** R3 4/5 → R4 4/5（+0）。
- **画面好看：** R3 4/5 → R4 4/5（+0）。
- **同意图跨空间差异合理：** R3 5/5 → R4 5/5（+0）。
- **尊重房间功能：** R3 1/5 → R4 5/5（+4）。
- **看图复核：** True daybed/headboard and nightstand now occupy bedroom west; bay chair, ottoman and round tea table remain. Close photo is more intimate; bedroom reads as a bedroom.
- **具体改善/退步来源：** Bedroom requirement successfully enforced; bed/daybed and bay seat geometry still need ergonomic accessibility.
- **镜头：** 全景包含整房=True；近景主体横向占幅=53.0%，纵向范围=[0.031, 0.969]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_tea_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_tea_panorama.png；实测6.28秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_tea_close.png；实测14.22秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_tea_plan.png；实测0.19秒，显示分区背景、墙段和物件。

### 03_sloped_attic_tea — 斜顶阁楼书房 / 两个人温馨晚上喝茶聊天（evening）

- **room_function：** attic_study。必备组件满足：True。
- **意图分区分配：** zone_low, zone_high。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_high / 西侧高净空区；role=study_meal；6.0m²；可用屋面高200.0–260.0cm；近邻门窗：door @wall_C (相距0cm), window @wall_D (相距0cm)。
  - zone_low / 东侧低檐区；role=low_seating；6.0m²；可用屋面高140.0–200.0cm；近邻门窗：无85cm范围内开口。
- **选型及原因：** attic/tea: low sofa under east eaves, drop-leaf tea table at high/low transition。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=0。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Mandatory_Low_Seating — sofa/two_seat；参数={"width": 140.0, "depth": 75.0, "seats": 2, "color": "olive"}；安装=floor；关系=low east eaves with local roof clearance；3D bbox=[75.0, 140.0, 76.0]cm。
  - Folded_Study_Tea_Table — table/drop_leaf；参数={"width": 103.0, "depth": 65.0, "height": 74.0, "leaf_angle_deg": 38.0, "material": "walnut"}；安装=floor；关系=at zone boundary to remain reachable from low seating；3D bbox=[103.0, 61.4, 74.0]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Warm_Table_Lamp — table_lamp/drum_shade；参数={"height": 25.0, "warm_temp": 2300.0}；安装=tabletop；关系=host-relative；3D bbox=[20.0, 20.0, 25.0]cm。
- **几何合理：** R3 5/5 → R4 5/5（+0）。
- **画面好看：** R3 4/5 → R4 3/5（-1）。
- **同意图跨空间差异合理：** R3 5/5 → R4 5/5（+0）。
- **尊重房间功能：** R3 4/5 → R4 4/5（+0）。
- **看图复核：** Low east-side sofa and high-side folding tea table still obey roof height; fewer accessories and darker room make the panorama more empty than round3.
- **具体改善/退步来源：** Low-height zoning works, but lighting/art direction was not improved and no actual desk was added.
- **镜头：** 全景包含整房=True；近景主体横向占幅=59.7%，纵向范围=[0.063, 0.937]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_tea_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_tea_panorama.png；实测6.57秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_tea_close.png；实测11.48秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_tea_plan.png；实测0.22秒，显示分区背景、墙段和物件。

### 04_narrow_dining_tea — 窄长餐厅 / 两个人温馨晚上喝茶聊天（evening）

- **room_function：** dining。必备组件满足：True。
- **意图分区分配：** zone_east。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_west / 西端入口区；role=entry；4.08m²；可用屋面高275.0–275.0cm；近邻门窗：door @wall_D (相距0cm)。
  - zone_passage / 中段柱旁通道；role=passage；3.84m²；可用屋面高275.0–275.0cm；近邻门窗：无85cm范围内开口。
  - zone_east / 东端靠窗就餐区；role=dining；4.08m²；可用屋面高275.0–275.0cm；近邻门窗：french_window @wall_B (相距0cm)。
- **选型及原因：** dining/tea: proper two-chair drop-leaf dining table by east window; middle remains circulation space。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=2。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Tea_DropLeaf_Real_Table — table/drop_leaf；参数={"width": 118.0, "depth": 65.0, "height": 74.0, "leaf_angle_deg": 12.0, "material": "walnut"}；安装=floor；关系=east window area while leaving central corridor empty；3D bbox=[118.0, 65.08, 74.0]cm。
  - Dinner_Chair_Tea_1 — chair/upholstered；参数={"seat_height": 45.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=facing dining table from north/south；3D bbox=[47.0, 50.55, 82.5]cm。
  - Dinner_Chair_Tea_2 — chair/upholstered；参数={"seat_height": 45.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=facing dining table from north/south；3D bbox=[47.0, 50.55, 82.5]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Warm_Table_Lamp — table_lamp/drum_shade；参数={"height": 25.0, "warm_temp": 2300.0}；安装=tabletop；关系=host-relative；3D bbox=[20.0, 20.0, 25.0]cm。
- **几何合理：** R3 4/5 → R4 4/5（+0）。
- **画面好看：** R3 3/5 → R4 3/5（+0）。
- **同意图跨空间差异合理：** R3 4/5 → R4 4/5（+0）。
- **尊重房间功能：** R3 5/5 → R4 5/5（+0）。
- **看图复核：** Table and two chairs moved to east/window zone, central passage visibly free; panorama looks much emptier while closeup reads more warmly.
- **具体改善/退步来源：** Passage allocation works, but west end lacks secondary function and dinner-like dining-height forms stayed.
- **镜头：** 全景包含整房=True；近景主体横向占幅=53.0%，纵向范围=[0.012, 0.988]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_tea_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_tea_panorama.png；实测7.77秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_tea_close.png；实测16.65秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_tea_plan.png；实测0.2秒，显示分区背景、墙段和物件。

### 01_l_living_dinner4 — L型客厅 / 四个人吃饭（daylight）

- **room_function：** living。必备组件满足：True。
- **意图分区分配：** zone_main, zone_arm。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_main / 主体生活区；role=living_main；15.75m²；可用屋面高275.0–275.0cm；近邻门窗：window @wall_A (相距0cm), door @wall_F (相距0cm)。
  - zone_arm / L形伸出区；role=dining_nook；3.6m²；可用屋面高275.0–275.0cm；近邻门窗：无85cm范围内开口。
- **选型及原因：** living/dinner4: preserve sofa in zone_main; assign 3-seat corner banquette+table+one chair (4 seats) to zone_arm。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=4。
- **错误：** 无本轮几何规则错误。
- **凸凹卡座碰撞窄相检查：** AABB false positive cleared for Arm_Compact_Dining_Table; L banquette occupied segments separate from furniture.
- **凸凹卡座碰撞窄相检查：** AABB false positive cleared for Fourth_Diner_Chair; L banquette occupied segments separate from furniture.
- **实际生成形态、参数、角色和锚点：**
  - Mandatory_Living_Sofa — sofa/two_seat；参数={"width": 138.0, "depth": 78.0, "seats": 2, "color": "oat"}；安装=floor；关系=main room west/south, independent of dining zone；3D bbox=[138.0, 78.0, 76.0]cm。
  - Arm_3_Seat_Corner_Banquette — banquette/corner_banquette；参数={"width": 148.0, "depth": 42.0, "capacity": 3, "form": "corner_banquette", "return_depth": 92.0}；安装=floor；关系=banquette back against extension north and east walls；3D bbox=[148.0, 134.0, 77.0]cm。
  - Arm_Compact_Dining_Table — table/rect；参数={"width": 96.0, "depth": 62.0, "height": 74.0, "material": "oak"}；安装=floor；关系=extension center-south, 9cm from banquette east return and north back；3D bbox=[96.0, 62.0, 74.0]cm。
  - Fourth_Diner_Chair — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=faces north toward arm dining table；3D bbox=[45.0, 43.5, 87.5]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Dining_pendant — lighting/pendant；参数={"drop": 48.0, "width": 36.0, "warm_temp": 2400.0}；安装=ceiling；关系=roof underside -7cm to accommodate canopy width and roof slope；3D bbox=[36.0, 36.0, 47.0]cm。
- **几何合理：** R3 5/5 → R4 4/5（-1）。
- **画面好看：** R3 3/5 → R4 4/5（+1）。
- **同意图跨空间差异合理：** R3 3/5 → R4 5/5（+2）。
- **尊重房间功能：** R3 1/5 → R4 5/5（+4）。
- **看图复核：** Real 3-seat L banquette + one chair + compact 74-cm dining table occupy extension; main area still has required sofa. 4 diners can sit but knee/pull-out clearance remains untested and nook is tight.
- **具体改善/退步来源：** Strong topology/zoning and function gain; lower geometry score because the smaller extension is more constrained.
- **镜头：** 全景包含整房=True；近景主体横向占幅=55.5%，纵向范围=[0.14, 0.86]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_dinner4_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_dinner4_panorama.png；实测5.25秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_dinner4_close.png；实测9.48秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\01_l_living_dinner4_plan.png；实测0.23秒，显示分区背景、墙段和物件。

### 02_bay_bedroom_dinner4 — 凸窗卧室 / 四个人吃饭（daylight）

- **room_function：** bedroom。必备组件满足：True。
- **意图分区分配：** zone_main, zone_bay。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_main / 卧室主体区；role=sleeping；11.52m²；可用屋面高270.0–270.0cm；近邻门窗：door @wall_A (相距0cm), window @wall_D (相距27.4cm), window @wall_E (相距60.0cm), window @wall_F (相距32.6cm)。
  - zone_bay / 三折凸窗区；role=bay_seating；1.008m²；可用屋面高270.0–270.0cm；近邻门窗：window @wall_D (相距0cm), window @wall_E (相距0cm), window @wall_F (相距0cm)。
- **选型及原因：** bedroom/dinner4: mandatory single bed preserved; no 4-chair dining suite; bay nook can host two people, recommend a dining room for four。
- **校验：** PARTIAL_UNSUITABLE；几何=PASS；意图完整满足=False；所选用餐/茶座容量（本轮近似）=2。
- **错误：** 无本轮几何规则错误。
- **自动调整/冲突说明：** INTENT_CONFLICT: bedroom must retain bed. Four-person dining is unsuitable; provide only 2-person bay nook instead (PARTIAL_UNSUITABLE).
- **不适合原因：** Only 2 usable bay-nook seats, four-person meal is incompatible with preserving bedroom bed.
- **修复建议：** Use the dedicated dining room or move the group meal to another room.
- **实际生成形态、参数、角色和锚点：**
  - Required_Bed_single — bed/single；参数={"width": 98.0, "depth": 192.0, "height": 95, "form": "single", "nightstand": true, "overall_width": 134.0}；安装=floor；关系=headboard toward north, bed west of south-east entry；3D bbox=[136.5, 192.5, 93.0]cm。
  - Bay_Conversation_Armchair — sofa/armchair_with_ottoman；参数={"width": 79.0, "depth": 174, "chair_width": 79.0, "ottoman_width": 65, "color": "ochre"}；安装=floor；关系=bay center, chair back toward three glass facets；3D bbox=[79.0, 153.5, 84.5]cm。
  - Bay_Tea_Round_Table — table/round；参数={"width": 80, "depth": 80.0, "height": 74.0, "material": "oak"}；安装=floor；关系=east side of bay while preserving western bed；3D bbox=[80.0, 80.0, 74.0]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Second_Bay_Chair — chair/upholstered；参数={"seat_height": 45.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=opposite bay nook table, separate from door；3D bbox=[47.0, 50.55, 82.5]cm。
- **几何合理：** R3 5/5 → R4 4/5（-1）。
- **画面好看：** R3 3/5 → R4 4/5（+1）。
- **同意图跨空间差异合理：** R3 2/5 → R4 5/5（+3）。
- **尊重房间功能：** R3 1/5 → R4 5/5（+4）。
- **看图复核：** The former four-chair dining suite is gone. A real single bed and small 2-seat bay conversation nook remain; result is functionally a bedroom, but cannot serve four diners.
- **具体改善/退步来源：** This is a deliberate PARTIAL_UNSUITABLE with explicit refusal of the full meal intent, not a successful four-person dinner.
- **镜头：** 全景包含整房=True；近景主体横向占幅=53.0%，纵向范围=[0.031, 0.969]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_dinner4_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_dinner4_panorama.png；实测6.24秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_dinner4_close.png；实测13.96秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\02_bay_bedroom_dinner4_plan.png；实测0.22秒，显示分区背景、墙段和物件。

### 03_sloped_attic_dinner4 — 斜顶阁楼书房 / 四个人吃饭（daylight）

- **room_function：** attic_study。必备组件满足：True。
- **意图分区分配：** zone_low, zone_high。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_high / 西侧高净空区；role=study_meal；6.0m²；可用屋面高200.0–260.0cm；近邻门窗：door @wall_C (相距0cm), window @wall_D (相距0cm)。
  - zone_low / 东侧低檐区；role=low_seating；6.0m²；可用屋面高140.0–200.0cm；近邻门窗：无85cm范围内开口。
- **选型及原因：** attic/dinner4: required low sofa stays in low zone; four-seat open drop-leaf table in high roof zone。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=4。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Mandatory_Low_Seating — sofa/two_seat；参数={"width": 140.0, "depth": 75.0, "seats": 2, "color": "olive"}；安装=floor；关系=low east eaves with local roof clearance；3D bbox=[75.0, 140.0, 76.0]cm。
  - Expanded_Four_Seat_DropLeaf — table/drop_leaf；参数={"width": 149.0, "depth": 71.0, "height": 74.0, "leaf_angle_deg": 0.0, "material": "walnut"}；安装=floor；关系=west high zone, headroom under sloping roof；3D bbox=[149.0, 71.0, 74.0]cm。
  - Study_Diner_1 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=table side chair facing table；3D bbox=[45.0, 43.5, 87.5]cm。
  - Study_Diner_2 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=table side chair facing table；3D bbox=[45.0, 43.5, 87.5]cm。
  - Study_Diner_3 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=table side chair facing table；3D bbox=[45.0, 43.5, 87.5]cm。
  - Study_Diner_4 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=table side chair facing table；3D bbox=[45.0, 43.5, 87.5]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Dining_pendant — lighting/pendant；参数={"drop": 48.0, "width": 36.0, "warm_temp": 2400.0}；安装=ceiling；关系=roof underside -7cm to accommodate canopy width and roof slope；3D bbox=[36.0, 36.0, 47.0]cm。
- **几何合理：** R3 4/5 → R4 4/5（+0）。
- **画面好看：** R3 3/5 → R4 3/5（+0）。
- **同意图跨空间差异合理：** R3 3/5 → R4 4/5（+1）。
- **尊重房间功能：** R3 2/5 → R4 4/5（+2）。
- **看图复核：** Four ordinary dining chairs around an expanded drop-leaf table remain under high west roof; a two-seat sofa now occupies the low east region. It is still an odd dining setup for a study, and the pendant is visually tight.
- **具体改善/退步来源：** Required low seating is preserved and high/low zones are used; study semantically still lacks working desk/storage.
- **镜头：** 全景包含整房=True；近景主体横向占幅=53.7%，纵向范围=[0.116, 0.884]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_dinner4_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_dinner4_panorama.png；实测7.15秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_dinner4_close.png；实测14.18秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\03_sloped_attic_dinner4_plan.png；实测0.2秒，显示分区背景、墙段和物件。

### 04_narrow_dining_dinner4 — 窄长餐厅 / 四个人吃饭（daylight）

- **room_function：** dining。必备组件满足：True。
- **意图分区分配：** zone_east。
- **所有空间分区（面积、净高、附近门窗）：**
  - zone_west / 西端入口区；role=entry；4.08m²；可用屋面高275.0–275.0cm；近邻门窗：door @wall_D (相距0cm)。
  - zone_passage / 中段柱旁通道；role=passage；3.84m²；可用屋面高275.0–275.0cm；近邻门窗：无85cm范围内开口。
  - zone_east / 东端靠窗就餐区；role=dining；4.08m²；可用屋面高275.0–275.0cm；近邻门窗：french_window @wall_B (相距0cm)。
- **选型及原因：** dining/dinner4: four ordinary seated dining places (2 north banquette +2 south chairs), 74cm drop-leaf table, no bar stools。
- **校验：** PASS；几何=PASS；意图完整满足=True；所选用餐/茶座容量（本轮近似）=4。
- **错误：** 无本轮几何规则错误。
- **实际生成形态、参数、角色和锚点：**
  - Four_Person_Unfolded_DropLeaf — table/drop_leaf；参数={"width": 136.0, "depth": 66.0, "height": 74.0, "leaf_angle_deg": 0.0, "material": "oak"}；安装=floor；关系=east dining zone, northern wall-side banquette frees southern 60cm corridor；3D bbox=[136.0, 66.0, 74.0]cm。
  - Two_Seat_North_Banquette — banquette/straight；参数={"width": 136.0, "depth": 42.0, "capacity": 2, "form": "straight"}；安装=floor；关系=north wall depth 42cm; gives two comfortable seats；3D bbox=[136.0, 42.0, 77.0]cm。
  - Window_Dinner_Chair_1 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=chair faces north; leaves south aisle；3D bbox=[45.0, 43.5, 87.5]cm。
  - Window_Dinner_Chair_2 — chair/wood；参数={"seat_height": 45.0, "style": "wood", "color": "sage"}；安装=floor；关系=chair faces north; leaves south aisle；3D bbox=[45.0, 43.5, 87.5]cm。
  - Tea_or_Dining_Flowers — vase_with_flowers/ceramic_stems；参数={"height": 18, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=host-relative；3D bbox=[15.84, 18.63, 38.7]cm。
  - Dining_pendant — lighting/pendant；参数={"drop": 48.0, "width": 36.0, "warm_temp": 2400.0}；安装=ceiling；关系=roof underside -7cm to accommodate canopy width and roof slope；3D bbox=[36.0, 36.0, 47.0]cm。
- **几何合理：** R3 5/5 → R4 5/5（+0）。
- **画面好看：** R3 4/5 → R4 4/5（+0）。
- **同意图跨空间差异合理：** R3 5/5 → R4 5/5（+0）。
- **尊重房间功能：** R3 2/5 → R4 5/5（+3）。
- **看图复核：** Replaced the bar counter and high stools with an ordinary-height expanded leaf table, two-seat north wall banquette and two normal chairs. Four real seats, middle passage open, pillar avoided.
- **具体改善/退步来源：** Fixed inappropriate round3 dinner-height choice; close photo better communicates seated dining.
- **镜头：** 全景包含整房=True；近景主体横向占幅=53.7%，纵向范围=[0.108, 0.892]；摄影 cutaway 并不删除真实墙体。
- **第三轮对比图：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_dinner4_cycles.png
- **第四轮 Cycles 全景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_dinner4_panorama.png；实测7.79秒，24采样，降噪。
- **第四轮 Cycles 近景：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_dinner4_close.png；实测16.45秒，24采样，降噪。
- **第四轮 Workbench：** C:\Users\i95i\mcp-workspace\space-mcp-prototype\round4\renders\04_narrow_dining_dinner4_plan.png；实测0.22秒，显示分区背景、墙段和物件。

## 五、统计、是否解决第三轮问题、下一步

- **L型伸出区：解决使用问题。** 四人用餐改在 zone_arm：3人转角卡座 +1人椅 +96cm紧凑桌，主体区留沙发；但2×1.8m凹室人体工学及动态净空未验证，不应按完全成熟的真实四人餐厅推广。
- **卧室缺床/乱放四人餐桌：已解决房间功能冲突。** 两种意图都保床；四人吃饭不再谎称实现，而是两人茶座 PARTIAL_UNSUITABLE，建议换餐厅。
- **阁楼：部分解决。** 低檐 zone_low 保留低沙发；四人用餐移高区用折叶桌并保低座。但作为书房缺实际办公桌和储物语义，画面仍偏拥挤。
- **窄餐厅：解决吧台高度问题。** 餐桌高度74cm、折叶桌展开、北墙双人卡座与两把标准椅，柱旁走道单独成区；是否容许两椅拉出后保持60cm完整通道尚未验证。
- **镜头过远：解决“主体近景”交付。** 8张近景投影宽度53.0–60.6%；全景同时保留空间轮廓，近景负责主体细节。部分近景仍受暖气片/墙面前景遮挡或纵向边缘紧张。
- **主观美观没有全面提升。** R4好看≥4分为4/8 (50.0%)；R3同8组合好看≥4分为4/8 (50.0%)。功能与区域显著改善，不应把美观当作自动随之改善。
- **跨空间差异改善。** R4≥4分 8/8 (100.0%)；R3≥4分 5/8 (62.5%)。来自保留房间必备件和不同区位/桌椅形态，而不是只换颜色。
- **房间功能遵守改善。** R4≥4分 8/8 (100.0%)；R3追评≥4分 3/8 (37.5%).

实际单帧渲染累计：全景Cycles 52.51秒、近景Cycles 106.41秒、Workbench 2.89秒。时间不包括启动、建模、第三轮回溯、对比合成。

**下一轮重点建议：** 先做动态人体与通道约束（椅子拉出、坐下、转身、门扇开启，分区连接图）；其次做符合真实房间功能的 secondary zones（卧室睡眠/阅读、书房办公/休息）；再提升近景摄影避障与材质/照明审美。目前布局仍主要靠按 room_function + shell.type 选预定义候选与 zone 锚点，尚非通用优化求解器。

## 六、文件与重现

room_functions.json / space_schema_v4.json / zones_v4.py / components_v4.py / arrange_v4.py / render_v4.py
round4/spaces/*.json: 与round3同几何，增加room_function。
smoke_results.json、focus_tests.json、results.json、scored_results.json: 分别保留预检、镜头、渲染、评分的机器证据。
round4/renders 24张真实场景 PNG；round4/overview.png 8行4列对比总览。
Windows Blender命令：blender.exe -b -t 8 --python render_v4.py；近景校正：blender.exe -b -t 8 --python rebuild_close_v4.py；总览：blender.exe -b -t 8 --python overview_v4.py。
报告：blender.exe -b -t 4 --python finish_report_v4.py。
真实世界安全、建筑与物理尺寸认证尚未完成；缺失或未运行步骤不能算通过。
