# 空间 MCP 参数化空间积木 — Round 2 验证报告

Windows Blender 5.2.3 LTS，后台 -b。使用 Blender 自带建模、材质、灯光及本人编写的 Python，无外部素材。
单位均为 cm；第一轮 items.py、space.py、arrange.py、report.md 和 renders 未改动。

## 统计与验收

| 项目 | 实测 |
|---|---|
| 自动几何校验通过 | 18/18 (100.0%) |
| 不需改动直接通过 | 7/18 (38.9%) |
| 自动调整后通过 | 11/18 (61.1%) |
| Cycles PNG 800×450 16采样降噪 | 18/18 (100.0%) |
| Workbench PNG 800×450 | 18/18 (100.0%) |
| 人工几何合理 ≥4分 | 15/18 (83.3%) |
| 人工好看 ≥4分 | 6/18 (33.3%) |

18格总览：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\overview.png；尺寸 1740×2580；6行×3列。

## 平面图与布局规则的验收边界

- R1：房间内空间边界，独立家具3D包围盒互不重叠；主要通道是从前入口往室内 60cm 的连续条带，不等同全路径寻路。
- R2：地毯对主家具局部坐标附着，四边各扩30–60cm；花瓶和台灯 parent 于台面；允许地毯与家具正常叠置。
- R3：适应房间缩桌、降椅数和缩地毯；不能安装的吊灯及不能摆下的侧桌明确省略。
- R4：摄影机自动计算家具横向投影50–70%但尚未强制纵向完整入镜；Workbench正交依据房间实际宽深动态取景。
- R5：低环境照明 evening + 自发光灯/实际点光；明亮 daylight 从窗入内；未做光谱测量。
- R6：阳台设计包括矮栏杆和大窗，但栏杆未被镜头规避算法纳入。

## 18组评分矩阵（几何/美观，满分5）

| 空间 | A | B | C |
|---|---|---|---|
| 餐厅角落 small 300×260 | 5/5, 4/5 | 5/5, 3/5 | 5/5, 4/5 |
| 餐厅角落 large 420×340 | 5/5, 3/5 | 4/5, 3/5 | 5/5, 4/5 |
| 客厅一角 small 360×300 | 5/5, 3/5 | 4/5, 3/5 | 5/5, 4/5 |
| 客厅一角 large 480×400 | 5/5, 3/5 | 4/5, 3/5 | 5/5, 4/5 |
| 阳台 narrow 300×150 | 3/5, 3/5 | 3/5, 3/5 | 3/5, 3/5 |
| 阳台 square 240×200 | 4/5, 3/5 | 4/5, 3/5 | 4/5, 4/5 |

## 18个组合详细结果

### dining_small_A — 餐厅角落 small / 两人温馨晚餐 evening

- 空间：300×260×270；门 x=-97 宽=80；B墙窗 x=48 宽=105 高=108 窗台高=98；地面=oak 墙=cream。
- 请求：{"main": "table", "chairs": 2, "width": 116, "depth": 72}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **4/5**。
- 看图发现：暖色圆桌两椅、随动地毯协调；台面装饰偏靠边；问题归因：R2 tabletop offset。
- 自动机位家具横向占幅：55.4%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 116.0, "depth": 72.0, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[116.0, 72.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Host_rug (rug) {"width": 200.0, "depth": 156.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[200.0, 156.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_A_cycles.png；耗时=6.22s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_A_plan.png；耗时=1.28s；OK。

### dining_small_B — 餐厅角落 small / 四人周末聚会 daylight

- 空间：300×260×270；门 x=-97 宽=80；B墙窗 x=48 宽=105 高=108 窗台高=98；地面=oak 墙=cream。
- 请求：{"main": "table", "chairs": 4, "width": 176, "depth": 82}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **3/5**。
- 看图发现：四人意图被降为两椅；浅木与地面色彩缺层次；问题归因：R3 downgrade / R5 contrast。
- 自动机位家具横向占幅：55.6%。
- 自动调整：chair_count: 4 -> 2; the 260cm deep room cannot reserve a 60cm front aisle plus rear wall buffer for four seats.
- 自动调整：table_size: 176x82 -> 132x82 cm to fit the available furniture zone.
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 132.0, "depth": 82.0, "height": 74.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[132.0, 82.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Host_rug (rug) {"width": 216.0, "depth": 166.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[216.0, 166.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_B_cycles.png；耗时=5.32s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_B_plan.png；耗时=0.14s；OK。

### dining_small_C — 餐厅角落 small / 一个人安静看书 evening

- 空间：300×260×270；门 x=-97 宽=80；B墙窗 x=48 宽=105 高=108 窗台高=98；地面=oak 墙=cream。
- 请求：{"main": "sofa", "seats": 2, "width": 148, "depth": 78}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **4/5**。
- 看图发现：两座沙发、边桌与暖灯形成完整阅读角；问题归因：R2 attachments / R5 practicals。
- 自动机位家具横向占幅：53.4%。
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 2, "width": 148.0, "depth": 78.0, "color": "petrol"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[148.0, 78.0, 76.0]cm。
  - Reading_side_table (table) {"width": 80, "depth": 60, "height": 72, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=in front of sofa, table edge 13cm away；实际实体包围尺寸=[80.0, 60.0, 72.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 171.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 171.0]cm。
  - Host_rug (rug) {"width": 208.0, "depth": 138.0, "extra_each_side": 30, "color": "sand"}；安装=floor；关系=centered beneath Reading_sofa; exactly +30cm each edge；实际实体包围尺寸=[208.0, 138.0, 0.99]cm。
  - Table_lamp (table_lamp) {"height": 31.0, "warm_temp": 2400.0}；安装=tabletop；关系=centered on side table；实际实体包围尺寸=[20.0, 20.0, 31.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_C_cycles.png；耗时=5.84s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_small_C_plan.png；耗时=0.13s；OK。

### dining_large_A — 餐厅角落 large / 两人温馨晚餐 evening

- 空间：420×340×280；门 x=-140 宽=85；B墙窗 x=80 宽=155 高=120 窗台高=104；地面=oak 墙=sage。
- 请求：{"main": "table", "chairs": 2, "width": 116, "depth": 72}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **3/5**。
- 看图发现：大房间的双人桌组仍显空旷；调近镜头并不等于布置完整；问题归因：R3 scene density。
- 自动机位家具横向占幅：55.4%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 116.0, "depth": 72.0, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[116.0, 72.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Host_rug (rug) {"width": 200.0, "depth": 156.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[200.0, 156.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_A_cycles.png；耗时=6.28s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_A_plan.png；耗时=0.15s；OK。

### dining_large_B — 餐厅角落 large / 四人周末聚会 daylight

- 空间：420×340×280；门 x=-140 宽=85；B墙窗 x=80 宽=155 高=120 窗台高=104；地面=oak 墙=sage。
- 请求：{"main": "table", "chairs": 4, "width": 176, "depth": 82}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **3/5**。
- 看图发现：四椅围长桌合理，但摄影图前排椅脚被底部截断，平面图未截；问题归因：R4 vertical framing。
- 自动机位家具横向占幅：64.3%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 176.0, "depth": 82.0, "height": 74.0, "top_shape": "rect", "leg_style": "four", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[176.0, 82.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_3 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_4 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Host_rug (rug) {"width": 260.0, "depth": 166.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[260.0, 166.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_B_cycles.png；耗时=7.95s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_B_plan.png；耗时=0.15s；OK。

### dining_large_C — 餐厅角落 large / 一个人安静看书 evening

- 空间：420×340×280；门 x=-140 宽=85；B墙窗 x=80 宽=155 高=120 窗台高=104；地面=oak 墙=sage。
- 请求：{"main": "sofa", "seats": 3, "width": 196, "depth": 78}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **4/5**。
- 看图发现：三座沙发、边桌、地毯和暖灯比例自然；落地灯贴近窗；问题归因：R2 host / R5 window avoidance。
- 自动机位家具横向占幅：52.6%。
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 3, "width": 196.0, "depth": 78.0, "color": "oat"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[196.0, 78.0, 76.0]cm。
  - Reading_side_table (table) {"width": 80, "depth": 60, "height": 72, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=in front of sofa, table edge 13cm away；实际实体包围尺寸=[80.0, 60.0, 72.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 171.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 171.0]cm。
  - Host_rug (rug) {"width": 256.0, "depth": 138.0, "extra_each_side": 30, "color": "sand"}；安装=floor；关系=centered beneath Reading_sofa; exactly +30cm each edge；实际实体包围尺寸=[256.0, 138.0, 0.99]cm。
  - Table_lamp (table_lamp) {"height": 31.0, "warm_temp": 2400.0}；安装=tabletop；关系=centered on side table；实际实体包围尺寸=[20.0, 20.0, 31.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_C_cycles.png；耗时=6.29s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\dining_large_C_plan.png；耗时=0.13s；OK。

### living_small_A — 客厅一角 small / 两人温馨晚餐 evening

- 空间：360×300×265；门 x=-108 宽=78；B墙窗 x=76 宽=128 高=116 窗台高=95；地面=oak 墙=sand。
- 请求：{"main": "table", "chairs": 2, "width": 116, "depth": 72}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **3/5**。
- 看图发现：布置成立但客厅视觉语言仍是餐厅，缺少客厅特征；问题归因：R3 space-aware selection。
- 自动机位家具横向占幅：55.4%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 116.0, "depth": 72.0, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[116.0, 72.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Host_rug (rug) {"width": 200.0, "depth": 156.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[200.0, 156.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_A_cycles.png；耗时=6.84s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_A_plan.png；耗时=0.14s；OK。

### living_small_B — 客厅一角 small / 四人周末聚会 daylight

- 空间：360×300×265；门 x=-108 宽=78；B墙窗 x=76 宽=128 高=116 窗台高=95；地面=oak 墙=sand。
- 请求：{"main": "table", "chairs": 4, "width": 176, "depth": 82}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **3/5**。
- 看图发现：四椅餐桌太浅淡，前排椅靠摄影画面下沿；问题归因：R4 vertical framing / R5 contrast。
- 自动机位家具横向占幅：64.3%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 176.0, "depth": 82.0, "height": 74.0, "top_shape": "rect", "leg_style": "four", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[176.0, 82.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_3 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_4 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Host_rug (rug) {"width": 260.0, "depth": 166.0, "extra_each_side": 42.0, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[260.0, 166.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_B_cycles.png；耗时=7.13s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_B_plan.png；耗时=0.15s；OK。

### living_small_C — 客厅一角 small / 一个人安静看书 evening

- 空间：360×300×265；门 x=-108 宽=78；B墙窗 x=76 宽=128 高=116 窗台高=95；地面=oak 墙=sand。
- 请求：{"main": "sofa", "seats": 2, "width": 148, "depth": 78}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **4/5**。
- 看图发现：沙发、边桌和地毯随动，暖光自然；问题归因：R2 / R5。
- 自动机位家具横向占幅：53.4%。
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 2, "width": 148.0, "depth": 78.0, "color": "oat"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[148.0, 78.0, 76.0]cm。
  - Reading_side_table (table) {"width": 80, "depth": 60, "height": 72, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=in front of sofa, table edge 13cm away；实际实体包围尺寸=[80.0, 60.0, 72.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 171.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 171.0]cm。
  - Host_rug (rug) {"width": 208.0, "depth": 138.0, "extra_each_side": 30, "color": "sand"}；安装=floor；关系=centered beneath Reading_sofa; exactly +30cm each edge；实际实体包围尺寸=[208.0, 138.0, 0.99]cm。
  - Table_lamp (table_lamp) {"height": 31.0, "warm_temp": 2400.0}；安装=tabletop；关系=centered on side table；实际实体包围尺寸=[20.0, 20.0, 31.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_C_cycles.png；耗时=6.87s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_small_C_plan.png；耗时=0.13s；OK。

### living_large_A — 客厅一角 large / 两人温馨晚餐 evening

- 空间：480×400×290；门 x=-150 宽=90；B墙窗 x=90 宽=165 高=134 窗台高=98；地面=walnut 墙=cream。
- 请求：{"main": "table", "chairs": 2, "width": 116, "depth": 72}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **3/5**。
- 看图发现：客厅尺寸大而桌椅组过少，画面稀疏；问题归因：R3 scene density。
- 自动机位家具横向占幅：55.4%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 116.0, "depth": 72.0, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "walnut"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[116.0, 72.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Host_rug (rug) {"width": 200.0, "depth": 156.0, "extra_each_side": 42.0, "color": "slate"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[200.0, 156.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_A_cycles.png；耗时=7.47s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_A_plan.png；耗时=0.16s；OK。

### living_large_B — 客厅一角 large / 四人周末聚会 daylight

- 空间：480×400×290；门 x=-150 宽=90；B墙窗 x=90 宽=165 高=134 窗台高=98；地面=walnut 墙=cream。
- 请求：{"main": "table", "chairs": 4, "width": 176, "depth": 82}。
- 自动几何结果：PASS；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **3/5**。
- 看图发现：大客厅四人聚会仍过于餐厅化，前景椅脚边缘偏紧；问题归因：R3 semantics / R4 vertical framing。
- 自动机位家具横向占幅：64.3%。
- 自动调整：无。
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 176.0, "depth": 82.0, "height": 74.0, "top_shape": "rect", "leg_style": "four", "material": "walnut"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[176.0, 82.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_3 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Chair_4 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[45.0, 43.5, 87.5]cm。
  - Host_rug (rug) {"width": 260.0, "depth": 166.0, "extra_each_side": 42.0, "color": "slate"}；安装=floor；关系=centered beneath Main_table; exactly +42cm each edge；实际实体包围尺寸=[260.0, 166.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 25.0, "flowers": 5, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[17.69, 18.61, 45.7]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_B_cycles.png；耗时=7.58s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_B_plan.png；耗时=0.17s；OK。

### living_large_C — 客厅一角 large / 一个人安静看书 evening

- 空间：480×400×290；门 x=-150 宽=90；B墙窗 x=90 宽=165 高=134 窗台高=98；地面=walnut 墙=cream。
- 请求：{"main": "sofa", "seats": 3, "width": 196, "depth": 78}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **5/5**；好看 **4/5**。
- 看图发现：沙发、桌子与双暖灯形成舒适阅读角；没有书架等阅读标识；问题归因：R2 / R5。
- 自动机位家具横向占幅：52.6%。
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 3, "width": 196.0, "depth": 78.0, "color": "petrol"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[196.0, 78.0, 76.0]cm。
  - Reading_side_table (table) {"width": 80, "depth": 60, "height": 72, "top_shape": "round", "leg_style": "pedestal", "material": "walnut"}；安装=floor；关系=in front of sofa, table edge 13cm away；实际实体包围尺寸=[80.0, 60.0, 72.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 171.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 171.0]cm。
  - Host_rug (rug) {"width": 256.0, "depth": 138.0, "extra_each_side": 30, "color": "slate"}；安装=floor；关系=centered beneath Reading_sofa; exactly +30cm each edge；实际实体包围尺寸=[256.0, 138.0, 0.99]cm。
  - Table_lamp (table_lamp) {"height": 31.0, "warm_temp": 2400.0}；安装=tabletop；关系=centered on side table；实际实体包围尺寸=[20.0, 20.0, 31.0]cm。
  - Warm_wall_string_lights (string_lights) {"length": 225.0, "bulb_count": 7, "sag": 14.0, "warm_temp": 2400.0}；安装=wall；关系=wall A, 7cm inset, along wall center；实际实体包围尺寸=[5.4, 198.18, 18.13]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_C_cycles.png；耗时=8.36s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\living_large_C_plan.png；耗时=0.15s；OK。

### balcony_narrow_A — 阳台 narrow / 两人温馨晚餐 evening

- 空间：300×150×265；门 x=-100 宽=75；B墙窗 x=50 宽=120 高=180 窗台高=45；地面=tile 墙=sand。
- 请求：{"main": "table", "chairs": 2, "width": 100, "depth": 60}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **3/5**；好看 **3/5**。
- 看图发现：阳台适配两椅成功，但前景栏杆从家具前面横穿；问题归因：R4 camera / R6 rail occlusion。
- 自动机位家具横向占幅：55.3%。
- 自动调整：rug omitted: even +30cm each edge crosses the room boundary or 60cm entry corridor.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 100.0, "depth": 60, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[100.0, 60.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Vase_with_flowers (vase) {"height": 20.0, "flowers": 3, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[15.84, 18.63, 40.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_A_cycles.png；耗时=6.19s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_A_plan.png；耗时=0.13s；OK。

### balcony_narrow_B — 阳台 narrow / 四人周末聚会 daylight

- 空间：300×150×265；门 x=-100 宽=75；B墙窗 x=50 宽=120 高=180 窗台高=45；地面=tile 墙=sand。
- 请求：{"main": "table", "chairs": 4, "width": 146, "depth": 60}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **3/5**；好看 **3/5**。
- 看图发现：四人需求降到两椅，栏杆穿过桌面视觉区域；问题归因：R3 downgraded / R6 rail occlusion。
- 自动机位家具横向占幅：55.7%。
- 自动调整：chair_count: 4 -> 2; the 150cm deep room cannot reserve a 60cm front aisle plus rear wall buffer for four seats.
- 自动调整：rug omitted: even +30cm each edge crosses the room boundary or 60cm entry corridor.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 146.0, "depth": 60, "height": 74.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[146.0, 60.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Vase_with_flowers (vase) {"height": 20.0, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[15.84, 18.63, 40.7]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_B_cycles.png；耗时=5.06s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_B_plan.png；耗时=0.13s；OK。

### balcony_narrow_C — 阳台 narrow / 一个人安静看书 evening

- 空间：300×150×265；门 x=-100 宽=75；B墙窗 x=50 宽=120 高=180 窗台高=45；地面=tile 墙=sand。
- 请求：{"main": "sofa", "seats": 2, "width": 118, "depth": 66}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **3/5**；好看 **3/5**。
- 看图发现：两座沙发和落地灯可摆，但缺边桌和地毯，前栏杆遮挡；问题归因：R3 aisle omissions / R6 rail。
- 自动机位家具横向占幅：53.3%。
- 自动调整：side_table/table_lamp: omitted; 60cm entry corridor leaves insufficient front clearance; using floor lamp.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 2, "width": 118.0, "depth": 66.0, "color": "oat"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[118.0, 66.0, 76.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 151.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 151.0]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_C_cycles.png；耗时=7.61s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_narrow_C_plan.png；耗时=0.15s；OK。

### balcony_square_A — 阳台 square / 两人温馨晚餐 evening

- 空间：240×200×265；门 x=-65 宽=70；B墙窗 x=34 宽=113 高=185 窗台高=42；地面=tile 墙=cream。
- 请求：{"main": "table", "chairs": 2, "width": 100, "depth": 60}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **3/5**。
- 看图发现：缩桌和缩地毯合理，栏杆仍分散注意力；问题归因：R3 adaptation / R6 rail。
- 自动机位家具横向占幅：55.1%。
- 自动调整：table_size: 100x60 -> 88x60 cm to fit the available furniture zone.
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 88.0, "depth": 60, "height": 73.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[88.0, 60.0, 73.0]cm。
  - Chair_1 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "sage"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Chair_2 (chair) {"seat_height": 44.0, "style": "upholstered", "color": "rust"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[50.55, 47.0, 81.5]cm。
  - Host_rug (rug) {"width": 148.0, "depth": 120, "extra_each_side": 30, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +30cm each edge；实际实体包围尺寸=[148.0, 120.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 20.0, "flowers": 3, "color": "rose"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[15.84, 18.63, 40.7]cm。
  - Table_lamp (table_lamp) {"height": 27.0, "warm_temp": 2300.0}；安装=tabletop；关系=on table top; offset width/2-15cm；实际实体包围尺寸=[20.0, 20.0, 27.0]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_A_cycles.png；耗时=6.49s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_A_plan.png；耗时=0.2s；OK。

### balcony_square_B — 阳台 square / 四人周末聚会 daylight

- 空间：240×200×265；门 x=-65 宽=70；B墙窗 x=34 宽=113 高=185 窗台高=42；地面=tile 墙=cream。
- 请求：{"main": "table", "chairs": 4, "width": 146, "depth": 60}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **3/5**。
- 看图发现：四椅降两椅且桌面缩小，阳台日光清楚但摆设紧；问题归因：R3 seat and table downgrade。
- 自动机位家具横向占幅：55.3%。
- 自动调整：chair_count: 4 -> 2; the 200cm deep room cannot reserve a 60cm front aisle plus rear wall buffer for four seats.
- 自动调整：table_size: 146x60 -> 88x60 cm to fit the available furniture zone.
- 自动调整：rug extra_each_side reduced: 42 -> 30cm to avoid room edge / main aisle.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Main_table (table) {"width": 88.0, "depth": 60, "height": 74.0, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}；安装=floor；关系=center against back wall B; group shifted to protect entry route；实际实体包围尺寸=[88.0, 60.0, 74.0]cm。
  - Chair_1 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Chair_2 (chair) {"seat_height": 45.0, "style": "wood", "color": "oak"}；安装=floor；关系=table-facing at 14cm edge gap；实际实体包围尺寸=[43.5, 45.0, 87.5]cm。
  - Host_rug (rug) {"width": 148.0, "depth": 120, "extra_each_side": 30, "color": "sand"}；安装=floor；关系=centered beneath Main_table; exactly +30cm each edge；实际实体包围尺寸=[148.0, 120.0, 0.99]cm。
  - Vase_with_flowers (vase) {"height": 20.0, "flowers": 3, "color": "apricot"}；安装=tabletop；关系=on table top; offset -width/2+18cm；实际实体包围尺寸=[15.84, 18.63, 40.7]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_B_cycles.png；耗时=6.21s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_B_plan.png；耗时=0.14s；OK。

### balcony_square_C — 阳台 square / 一个人安静看书 evening

- 空间：240×200×265；门 x=-65 宽=70；B墙窗 x=34 宽=113 高=185 窗台高=42；地面=tile 墙=cream。
- 请求：{"main": "sofa", "seats": 2, "width": 118, "depth": 66}。
- 自动几何结果：AUTO_ADJUSTED；没有检测到碰撞/越界/入口主通道错误。
- 人工评分：几何 **4/5**；好看 **4/5**。
- 看图发现：两座沙发加暖落地灯形成好读书角，但桌面被省略；问题归因：R3 omission / R5 good warm lamp。
- 自动机位家具横向占幅：53.3%。
- 自动调整：side_table/table_lamp: omitted; 60cm entry corridor leaves insufficient front clearance; using floor lamp.
- 自动调整：string_lights: omitted on open balcony; no full-height wall A mounting substrate.
- 实际组件、参数、安装方式、依附：
  - Reading_sofa (sofa) {"seats": 2, "width": 118.0, "depth": 66.0, "color": "petrol"}；安装=floor；关系=back toward wall B, facing entry；实际实体包围尺寸=[118.0, 66.0, 76.0]cm。
  - Reading_floor_lamp (floor_lamp) {"height": 151.0, "warm_temp": 2400.0}；安装=floor；关系=beside sofa right arm +11cm；实际实体包围尺寸=[32.0, 32.0, 151.0]cm。
- Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_C_cycles.png；耗时=7.09s；OK。
- Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2\renders\balcony_square_C_plan.png；耗时=0.14s；OK。

## 失败集中类别

- 严格意义的自动几何 FAIL：0组。小阳台的自动降级不能计作原要求全部满足。
- 美观不足4分按空间：餐厅角落 3/6, 客厅一角 4/6, 阳台 5/6。**阳台最集中**。
- 美观不足4分按意图：四人周末聚会 daylight 6/6, 两人温馨晚餐 evening 5/6, 一个人安静看书 evening 1/6。**四人聚会最集中**。
- 调整事件：减少椅子 3次, 缩小桌子 3次, 调整或省略地毯 8次, 省略灯串 6次, 省略侧桌台灯 2次。
- 核心失败机制：R4/R6栏杆挡镜头；R4只限制横向占幅造成椅脚摄影图裁切；R3大空间布景密度不足且客厅与餐厅选择太像；R5日光下浅木色缺乏对比；R3空间太小造成意图减座。

## 性能与范围限制

- 18张Cycles总纯渲染 120.8s，平均 6.71s/张；18张Workbench总 3.77s，平均 0.21s/张；不包括建模与启动耗时。
- 原始PNG的签名和宽高均检查通过；评分来自实际查看完整总览以及关键单图，属于主观视觉评估而非图像识别模型测评。
- 未实现：全房间路径搜索、建筑栏杆与通道连续性检测、椅子拉出动态模拟、人体工学、与门窗自动避让、灯色温光谱校准。
- 3座沙发支持自动降级为2座，但在这18组空间中未真正触发：该分支仍需独立负面回归。

## 复现

运行目录：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round2
Blender路径：C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe
命令：blender.exe -b -t 8 --python run_batch.py；随后 blender.exe -b -t 8 --python overview.py。
