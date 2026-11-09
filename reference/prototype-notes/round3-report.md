# 空间 MCP 第三轮：Space item + 形态族 item 验证报告

Windows Blender 5.2.3 LTS，后台 -b，Blender 自带功能及本人编写的 Python；未下载任何外部模型、贴图或付费资源。
所有新文件位于 C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3；round2 和更早的目录未被本轮写入。

## 最终统计

| 检查项 | 结果 |
|---|---|
| Space 外壳、墙段、开口生成 | 4/4 成功 |
| 4个非法输入被拒绝并有修复建议 | 4/4 (100.0%) |
| 16种组件/形态独立建模冒烟测试 | 16/16 (100.0%) |
| 8组组合自动几何校验通过 | 8/8 (100.0%) |
| 8组中的自动调整 | 1/8 (12.5%) |
| 12张Cycles 960×540已验证 | 12/12 (100.0%) |
| 12张Workbench 960×540已验证 | 12/12 (100.0%) |
| 人工几何合理至少4分 | 8/8 (100.0%) |
| 画面好看至少4分 | 4/8 (50.0%) |
| 同意图跨空间差异合理至少4分 | 5/8 (62.5%) |

总览：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\overview.png，2560×1450，4列×3行，上行4空房间，中行4个喝茶场景，下行4个四人吃饭场景。

## 校验范围及诚实边界

- space_schema.json 声明 shell(rect/L/bay/sloped_attic)、ceiling(flat/sloped/beam)、openings、features、surfaces、context。
- space_v3.py 依据CCW轮廓生成真实墙段 wall_A...，附长度、朝向和外向方位角，agent不必提交墙坐标；门窗通过 wall_id+offset 挂载，真实留墙洞。
- 空间校验：外墙闭合、门窗不越界、不沿墙重叠、墙上的柱或固定件不挡门；无效输入返回具体错误及修复建议。
- 布局校验：非矩形楼面内摆放、独立家具3D包围盒、固定特征冲突、当地斜顶高度、门洞内侧60cm入口区域、家具台面/地毯相对宿主关系。
- 60cm是门内局部进入区域而非全房间连续通道；未测试人体工程学、椅子拉出、消防疏散、窗/门开启、真实建筑结构承载。
- JSON Schema是静态合同，Python只实现了本轮必要几何与字段校验，尚未调用完整的 JSON Schema 校验器；polygon自定义外壳尚未实现。
- 镜头切面会为了观察室内临时隐藏遮挡面和屋顶；空间几何仍存在，俯视图保留完整墙和开口。

## 四段文字：忠实度、推断、参数和墙段

### 01_l_living

**文字描述：** 一个 L 型客厅，主体大约 4.5 米 × 3.5 米，右后方伸出一块 2 米 × 1.8 米的区域。南墙有一扇宽窗，入户门在西墙靠北。

**忠实度 4/5。**
- 忠于描述：主体450×350、右后200×180伸出、南墙宽窗、西墙近北的门都准确生成。
- 推断和近似：屋高275cm、屋梁、散热器、材料、门窗精确长宽为推断；相机切面隐藏转角wall_D才能不遮挡主体，物理墙未删除。
- **Space参数完整记录：**

    {"ceiling": {"beams": [{"along": "x", "at": 32, "drop": 19, "width": 18}], "height": 275, "type": "beam"}, "context": {"orientation": "north", "time": "daylight"}, "features": [{"depth": 15, "height": 60, "offset": 322, "type": "radiator", "wall_id": "wall_A", "width": 65}], "openings": [{"height": 118, "offset": 132, "sill": 105, "type": "window", "wall_id": "wall_A", "width": 168}, {"height": 210, "offset": 42, "sill": 0, "type": "door", "wall_id": "wall_F", "width": 88}], "shell": {"arm_depth": 180, "arm_width": 200, "corner": "right", "depth": 350, "type": "L", "width": 450}, "surfaces": {"ceiling": {"color": "#F2E9DB", "material": "plaster"}, "floor": {"color": "#98633C", "material": "oak"}, "wall": {"color": "#D7C8B3", "material": "paint"}}}

- **自动墙段回执（长度cm；朝向；角度）：**
  - wall_A: 450.0cm / south / 180.0°
  - wall_B: 530.0cm / east / 90.0°
  - wall_C: 200.0cm / north / 0.0°
  - wall_D: 180.0cm / west / 270.0°
  - wall_E: 250.0cm / north / 0.0°
  - wall_F: 350.0cm / west / 270.0°
- 外壳闭合=True；占地面积=19.35m²；校验=True。
- 无家具Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_empty_cycles.png；16采样，降噪，渲染4.72s。
- 无家具Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_empty_plan.png；渲染1.31s。

### 02_bay_bedroom

**文字描述：** 带凸窗的卧室，房间大约 3.6 米 × 3.2 米，北墙中间有一个三折面的凸窗，进深 60 厘米、宽 2 米。门在南墙靠东。

**忠实度 4/5。**
- 忠于描述：360×320主区域、北墙中央200宽60深三折面凸窗，南墙近东入户门。
- 推断和近似：三折窗被近似为三幅独立窗；窗台82cm、顶高270cm、西墙浅凹壁龛及材料都是推断；凹槽深度仍只是简化几何。
- **Space参数完整记录：**

    {"ceiling": {"height": 270, "type": "flat"}, "context": {"orientation": "north", "time": "daylight"}, "features": [{"depth": 14, "height": 95, "offset": 80, "type": "niche", "wall_id": "wall_H", "width": 66}], "openings": [{"height": 207, "offset": 269, "sill": 0, "type": "door", "wall_id": "wall_A", "width": 78}, {"height": 133, "offset": 9, "sill": 82, "type": "window", "wall_id": "wall_D", "width": 44}, {"height": 133, "offset": 12, "sill": 82, "type": "window", "wall_id": "wall_E", "width": 112}, {"height": 133, "offset": 9, "sill": 82, "type": "window", "wall_id": "wall_F", "width": 44}], "shell": {"bay_depth": 60, "bay_width": 200, "depth": 320, "side": "north", "type": "bay", "width": 360}, "surfaces": {"ceiling": {"color": "#F1F1ED", "material": "plaster"}, "floor": {"color": "#9F7E56", "material": "oak"}, "wall": {"color": "#C3CBBF", "material": "paint"}}}

- **自动墙段回执（长度cm；朝向；角度）：**
  - wall_A: 360.0cm / south / 180.0°
  - wall_B: 320.0cm / east / 90.0°
  - wall_C: 80.0cm / north / 0.0°
  - wall_D: 68.0cm / north_east / 61.9°
  - wall_E: 136.0cm / north / 0.0°
  - wall_F: 68.0cm / north_west / 298.1°
  - wall_G: 80.0cm / north / 0.0°
  - wall_H: 320.0cm / west / 270.0°
- 外壳闭合=True；占地面积=12.53m²；校验=True。
- 无家具Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_empty_cycles.png；16采样，降噪，渲染4.8s。
- 无家具Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_empty_plan.png；渲染0.12s。

### 03_sloped_attic

**文字描述：** 顶楼的斜顶阁楼，大约 4 米 × 3 米，屋顶从 2.6 米降到 1.4 米（向东降低），西墙有一个小窗，门在北墙。

**忠实度 4/5。**
- 忠于描述：400×300，西屋檐260高向东降低到140，西墙小窗、北墙门；局部屋高按X插值。
- 推断和近似：门在北墙高侧的精确位置、门宽80和窗台120、散热器与木地板属推断；屋面网格生成但为切面渲染被隐藏。
- **Space参数完整记录：**

    {"ceiling": {"height": 260, "high_height": 260, "low_height": 140, "slope_to": "east", "type": "sloped"}, "context": {"orientation": "east", "time": "daylight"}, "features": [{"depth": 13, "height": 53, "offset": 205, "type": "radiator", "wall_id": "wall_D", "width": 52}], "openings": [{"height": 195, "offset": 290, "sill": 0, "type": "door", "wall_id": "wall_C", "width": 80}, {"height": 70, "offset": 100, "sill": 120, "type": "window", "wall_id": "wall_D", "width": 74}], "shell": {"depth": 300, "type": "sloped_attic", "width": 400}, "surfaces": {"ceiling": {"color": "#F2ECDF", "material": "plaster"}, "floor": {"color": "#674733", "material": "walnut"}, "wall": {"color": "#E0D7C8", "material": "paint"}}}

- **自动墙段回执（长度cm；朝向；角度）：**
  - wall_A: 400.0cm / south / 180.0°
  - wall_B: 300.0cm / east / 90.0°
  - wall_C: 400.0cm / north / 0.0°
  - wall_D: 300.0cm / west / 270.0°
- 外壳闭合=True；占地面积=12.0m²；校验=True。
- 无家具Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_empty_cycles.png；16采样，降噪，渲染5.17s。
- 无家具Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_empty_plan.png；渲染0.12s。

### 04_narrow_dining

**文字描述：** 一个窄长的老式餐厅，大约 5 米 × 2.4 米，长边中间靠墙有一根 40 厘米见方的柱子，东端是一扇落地窗，门在西端。

**忠实度 5/5。**
- 忠于描述：500×240窄长矩形；北侧长墙中央40×40柱；东端通高法式窗，西端入户门。
- 推断和近似：层高275、横梁、门窗精确尺寸、暖色墙面与仿老式地板均属推断；未模拟门扇开启。
- **Space参数完整记录：**

    {"ceiling": {"beams": [{"along": "x", "at": 0, "drop": 14, "width": 18}], "height": 275, "type": "beam"}, "context": {"orientation": "north", "time": "daylight"}, "features": [{"depth": 40, "height": 275, "offset": 230, "type": "column", "wall_id": "wall_C", "width": 40}], "openings": [{"height": 226, "offset": 27, "sill": 0, "type": "french_window", "wall_id": "wall_B", "width": 183}, {"height": 210, "offset": 83, "sill": 0, "type": "door", "wall_id": "wall_D", "width": 83}], "shell": {"depth": 240, "type": "rect", "width": 500}, "surfaces": {"ceiling": {"color": "#F0E4D0", "material": "plaster"}, "floor": {"color": "#B78B61", "material": "tile"}, "wall": {"color": "#E7D5B6", "material": "paint"}}}

- **自动墙段回执（长度cm；朝向；角度）：**
  - wall_A: 500.0cm / south / 180.0°
  - wall_B: 240.0cm / east / 90.0°
  - wall_C: 500.0cm / north / 0.0°
  - wall_D: 240.0cm / west / 270.0°
- 外壳闭合=True；占地面积=12.0m²；校验=True。
- 无家具Cycles：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_empty_cycles.png；16采样，降噪，渲染5.55s。
- 无家具Workbench：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_empty_plan.png；渲染0.11s。

## 8组意图组合（完整形态/参数/校验/视觉打分）

### 01_l_living_tea / 温馨晚上两人喝茶

- **自动选型及原因：** L shell -> L_corner sofa hugging southwest exterior corner, round tea table + wall sconce
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 4/5；好看 4/5；同意图跨空间差异合理 5/5。**
- **视觉观察：** 转角沙发贴西南两面外墙，圆茶桌与壁灯形成暖角；L后伸区依旧未使用。
- **关联规则问题：** 形态规则成功；空间分区规划不足。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_B', 'wall_C', 'wall_E', 'wall_D']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - L_Corner_Sofa 形态=L_corner 类别=sofa 参数={"width": 185.0, "depth": 145.0, "seats": 3, "color": "olive"}，mount=floor，锚点=south/west corner; two walls ~8cm; facing room interior，实际bbox=[185.0, 145.0, 77.0]cm
  - Tea_Table 形态=round 类别=table 参数={"width": 94.0, "depth": 88.0, "height": 74.0, "material": "walnut"}，mount=floor，锚点=offset from L sofa front-right, not hard-coded world coords，实际bbox=[94.0, 88.0, 74.0]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 154.0, "depth": 148.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[154.0, 148.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-23.5，实际bbox=[15.84, 18.63, 39.7]cm
  - Warm_table_lamp 形态=drum_shade 类别=table_lamp 参数={"height": 26.0, "warm_temp": 2300.0}，mount=tabletop，锚点=on tabletop local x=23.5，实际bbox=[20.0, 20.0, 26.0]cm
  - Warm_wall_sconce 形态=wall_sconce 类别=lighting 参数={"width": 26, "warm_temp": 2500.0}，mount=wall，锚点=wall_id=wall_F offset=227.5cm，实际bbox=[34.5, 26.0, 22.75]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_tea_cycles.png；6.21s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_tea_plan.png；0.16s；960×540；完整房间及墙段/物件名。

### 01_l_living_dinner4 / 四人白天吃饭

- **自动选型及原因：** L shell -> 4 dining chairs around rect table + attached rug
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 5/5；好看 3/5；同意图跨空间差异合理 3/5。**
- **视觉观察：** 四椅矩形桌+吊灯、南窗和门洞清楚；L伸出部空，和矩形场景差异不大。
- **关联规则问题：** 四人意图未进行分区与区域选择。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_B', 'wall_C', 'wall_E', 'wall_D']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Dinner_Table 形态=rect 类别=table 参数={"width": 154.0, "depth": 80.0, "height": 74.0, "material": "oak"}，mount=floor，锚点=center of main rectangle with front door approach kept clear，实际bbox=[154.0, 80.0, 74.0]cm
  - Dinner_Chair_1 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_2 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_3 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_4 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 214.0, "depth": 140.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[214.0, 140.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-30，实际bbox=[15.84, 18.63, 39.7]cm
  - Dining_pendant 形态=pendant 类别=lighting 参数={"drop": 54.0, "width": 36.0, "warm_temp": 2400.0}，mount=ceiling，锚点=roof underside -7cm to accommodate canopy width and roof slope，实际bbox=[36.0, 36.0, 53.0]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_dinner4_cycles.png；5.81s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\01_l_living_dinner4_plan.png；0.15s；960×540；完整房间及墙段/物件名。

### 02_bay_bedroom_tea / 温馨晚上两人喝茶

- **自动选型及原因：** bay shell -> armchair_with_ottoman at bay center + partner chair + round tea table
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 4/5；好看 4/5；同意图跨空间差异合理 5/5。**
- **视觉观察：** 单人椅+脚凳置凸窗、另配伴座及圆桌；三折窗形成不同形态，但脚凳和桌子略紧。
- **关联规则问题：** bay 专用卡座锚点成功，缺人体工学空间。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_B']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Bay_Armchair_Ottoman 形态=armchair_with_ottoman 类别=sofa 参数={"width": 79.0, "depth": 174, "chair_width": 79.0, "ottoman_width": 65, "color": "ochre"}，mount=floor，锚点=bay face center: ottoman projects south into room，实际bbox=[79.0, 153.5, 84.5]cm
  - Conversation_Chair 形态=upholstered 类别=chair 参数={"seat_height": 45.0, "style": "upholstered", "color": "sage"}，mount=floor，锚点=opposite bay chair; face tea table，实际bbox=[50.55, 47.0, 82.5]cm
  - Conversation_Table 形态=round 类别=table 参数={"width": 82.0, "depth": 80.0, "height": 74.0, "material": "oak"}，mount=floor，锚点=beside bay alcove, within main rectangle，实际bbox=[82.0, 80.0, 74.0]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-20.5，实际bbox=[15.84, 18.63, 39.7]cm
  - Warm_table_lamp 形态=drum_shade 类别=table_lamp 参数={"height": 26.0, "warm_temp": 2300.0}，mount=tabletop，锚点=on tabletop local x=20.5，实际bbox=[20.0, 20.0, 26.0]cm
  - Warm_wall_sconce 形态=wall_sconce 类别=lighting 参数={"width": 26, "warm_temp": 2500.0}，mount=wall，锚点=wall_id=wall_B offset=208.0cm，实际bbox=[34.5, 26.0, 22.75]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_tea_cycles.png；6.88s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_tea_plan.png；0.18s；960×540；完整房间及墙段/物件名。

### 02_bay_bedroom_dinner4 / 四人白天吃饭

- **自动选型及原因：** bay shell -> 4 dining chairs around rect table + attached rug
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 5/5；好看 3/5；同意图跨空间差异合理 2/5。**
- **视觉观察：** 四椅与矩形桌及吊灯摆得开，却把卧室变成餐厅且未利用凸窗，语义不理想。
- **关联规则问题：** 按外壳尺寸选形态，缺卧室功能语义。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_B']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Dinner_Table 形态=rect 类别=table 参数={"width": 128.0, "depth": 80.0, "height": 74.0, "material": "oak"}，mount=floor，锚点=center of main rectangle with front door approach kept clear，实际bbox=[128.0, 80.0, 74.0]cm
  - Dinner_Chair_1 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_2 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_3 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_4 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 188.0, "depth": 140.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[188.0, 140.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-30，实际bbox=[15.84, 18.63, 39.7]cm
  - Dining_pendant 形态=pendant 类别=lighting 参数={"drop": 54.0, "width": 36.0, "warm_temp": 2400.0}，mount=ceiling，锚点=roof underside -7cm to accommodate canopy width and roof slope，实际bbox=[36.0, 36.0, 53.0]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_dinner4_cycles.png；7.49s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\02_bay_bedroom_dinner4_plan.png；0.18s；960×540；完整房间及墙段/物件名。

### 03_sloped_attic_tea / 温馨晚上两人喝茶

- **自动选型及原因：** sloped_attic -> two_seat sofa under low east eaves, drop_leaf toward high west, wall_sconce
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 5/5；好看 4/5；同意图跨空间差异合理 5/5。**
- **视觉观察：** 矮檐侧摆两座矮沙发，折叶茶桌移向高侧，屋顶高低关系与暖灯明显。
- **关联规则问题：** 斜顶局部屋高约束有效。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_B']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Low_Sofa 形态=two_seat 类别=sofa 参数={"width": 142.0, "depth": 75.0, "seats": 2, "color": "olive"}，mount=floor，锚点=low east eaves; seated head below sloped ceiling，实际bbox=[75.0, 142.0, 76.0]cm
  - Tea_DropLeaf 形态=drop_leaf 类别=table 参数={"width": 105.0, "depth": 64.0, "height": 74.0, "leaf_angle_deg": 35.0, "material": "walnut"}，mount=floor，锚点=to high-side west of sofa, clear access path，实际bbox=[105.0, 61.26, 74.0]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 165.0, "depth": 124.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[165.0, 124.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-26.25，实际bbox=[15.84, 18.63, 39.7]cm
  - Warm_table_lamp 形态=drum_shade 类别=table_lamp 参数={"height": 26.0, "warm_temp": 2300.0}，mount=tabletop，锚点=on tabletop local x=26.25，实际bbox=[20.0, 20.0, 26.0]cm
  - Warm_wall_sconce 形态=wall_sconce 类别=lighting 参数={"width": 26, "warm_temp": 2500.0}，mount=wall，锚点=wall_id=wall_D offset=249.0cm，实际bbox=[34.5, 26.0, 22.75]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_tea_cycles.png；6.59s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_tea_plan.png；0.16s；960×540；完整房间及墙段/物件名。

### 03_sloped_attic_dinner4 / 四人白天吃饭

- **自动选型及原因：** sloped_attic shell -> 4 dining chairs around rect table + attached rug
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 4/5；好看 3/5；同意图跨空间差异合理 3/5。**
- **视觉观察：** 四人桌在较高侧，吊灯与斜顶没有几何碰撞；灯罩视觉上偏低，四椅空间略紧。
- **关联规则问题：** 局部屋高净空满足，视觉舒适度尚未建模。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_B']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Dinner_Table 形态=rect 类别=table 参数={"width": 154.0, "depth": 70.0, "height": 74.0, "material": "walnut"}，mount=floor，锚点=center of main rectangle with front door approach kept clear，实际bbox=[154.0, 70.0, 74.0]cm
  - Dinner_Chair_1 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_2 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_3 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Dinner_Chair_4 形态=wood 类别=chair 参数={"seat_height": 45.0, "style": "wood", "color": "sage"}，mount=floor，锚点=two-per-long-side chair; face table，实际bbox=[45.0, 43.5, 87.5]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 214.0, "depth": 130.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[214.0, 130.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-30，实际bbox=[15.84, 18.63, 39.7]cm
  - Dining_pendant 形态=pendant 类别=lighting 参数={"drop": 35.0, "width": 36.0, "warm_temp": 2400.0}，mount=ceiling，锚点=roof underside -7cm to accommodate canopy width and roof slope，实际bbox=[36.0, 36.0, 34.0]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_dinner4_cycles.png；6.61s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\03_sloped_attic_dinner4_plan.png；0.17s；960×540；完整房间及墙段/物件名。

### 04_narrow_dining_tea / 温馨晚上两人喝茶

- **自动选型及原因：** narrow rect + west door + east French window -> drop_leaf with two end chairs; avoid central column
- **校验 AUTO_ADJUSTED**；本轮实现的几何规则未检出错误。
- **看图分数：几何 4/5；好看 3/5；同意图跨空间差异合理 4/5。**
- **视觉观察：** 窄长房间两端对坐折叶桌；因柱子和地毯相交，桌椅连同地毯一起向南移动18cm，实用但拥挤。
- **关联规则问题：** 柱子冲突驱动宿主整体移动。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_D']。
- **自动调整（含原因）：** Shift host furniture+chairs -18cm along room Y: attached rug initially intersected feature_column_wall_C.
- **实际组件和参数/安装/锚点：**
  - Tea_DropLeaf 形态=drop_leaf 类别=table 参数={"width": 124.0, "depth": 57.0, "height": 74.0, "leaf_angle_deg": 48.0, "material": "walnut"}，mount=floor，锚点=along long axis, near east French window, avoiding north central column，实际bbox=[124.0, 53.35, 74.0]cm
  - Tea_Chair_-1 形态=upholstered 类别=chair 参数={"seat_height": 45.0, "style": "upholstered", "color": "sage"}，mount=floor，锚点=at folding table short end; facing its center，实际bbox=[50.55, 47.0, 82.5]cm
  - Tea_Chair_1 形态=upholstered 类别=chair 参数={"seat_height": 45.0, "style": "upholstered", "color": "rust"}，mount=floor，锚点=at folding table short end; facing its center，实际bbox=[50.55, 47.0, 82.5]cm
  - Host_Rug 形态=host_following 类别=rug 参数={"width": 184.0, "depth": 117.0, "extra_each_side": 30, "color": "sand"}，mount=floor，锚点=table center; +30cm each edge (parent transform)，实际bbox=[184.0, 117.0, 0.99]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-30，实际bbox=[15.84, 18.63, 39.7]cm
  - Warm_table_lamp 形态=drum_shade 类别=table_lamp 参数={"height": 26.0, "warm_temp": 2300.0}，mount=tabletop，锚点=on tabletop local x=31，实际bbox=[20.0, 20.0, 26.0]cm
  - Warm_wall_sconce 形态=wall_sconce 类别=lighting 参数={"width": 26, "warm_temp": 2500.0}，mount=wall，锚点=wall_id=wall_A offset=325.0cm，实际bbox=[26.0, 34.5, 22.75]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_tea_cycles.png；7.43s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_tea_plan.png；0.2s；960×540；完整房间及墙段/物件名。

### 04_narrow_dining_dinner4 / 四人白天吃饭

- **自动选型及原因：** long/narrow rectangle with column -> bar_counter + four proper-height bar stools
- **校验 PASS**；本轮实现的几何规则未检出错误。
- **看图分数：几何 5/5；好看 4/5；同意图跨空间差异合理 5/5。**
- **视觉观察：** 按窄长空间选择真正吧台和四把高脚椅，绕过中柱，落地窗未挡，比例最自然。
- **关联规则问题：** 长宽比+柱子约束驱动 bar_counter 和高凳。
- 摄影投影包含完整空间：True，切面中隐藏的墙段：['wall_A', 'wall_D']。
- 自动调整：无。
- **实际组件和参数/安装/锚点：**
  - Window_Bar_Counter 形态=bar_counter 类别=table 参数={"width": 268.0, "depth": 55.0, "height": 92.0, "material": "walnut"}，mount=floor，锚点=parallel to long north wall, back 50cm clear of central column，实际bbox=[268.0, 55.0, 98.5]cm
  - Bar_Stool_1 形态=bar_stool 类别=chair 参数={"seat_height": 68.0, "width": 42, "depth": 43}，mount=floor，锚点=toward counter; +Y faces counter，实际bbox=[39.0, 39.5, 91.5]cm
  - Bar_Stool_2 形态=bar_stool 类别=chair 参数={"seat_height": 68.0, "width": 42, "depth": 43}，mount=floor，锚点=toward counter; +Y faces counter，实际bbox=[39.0, 39.5, 91.5]cm
  - Bar_Stool_3 形态=bar_stool 类别=chair 参数={"seat_height": 68.0, "width": 42, "depth": 43}，mount=floor，锚点=toward counter; +Y faces counter，实际bbox=[39.0, 39.5, 91.5]cm
  - Bar_Stool_4 形态=bar_stool 类别=chair 参数={"seat_height": 68.0, "width": 42, "depth": 43}，mount=floor，锚点=toward counter; +Y faces counter，实际bbox=[39.0, 39.5, 91.5]cm
  - Vase_flowers 形态=ceramic_stems 类别=vase_with_flowers 参数={"height": 19.0, "flowers": 3, "color": "apricot"}，mount=tabletop，锚点=on tabletop local x=-30，实际bbox=[15.84, 18.63, 39.7]cm
  - Dining_pendant 形态=pendant 类别=lighting 参数={"drop": 54.0, "width": 36.0, "warm_temp": 2400.0}，mount=ceiling，锚点=roof underside -7cm to accommodate canopy width and roof slope，实际bbox=[36.0, 36.0, 53.0]cm
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_dinner4_cycles.png；6.89s；960×540；24采样；降噪开启。
- Workbench: C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders\04_narrow_dining_dinner4_plan.png；0.16s；960×540；完整房间及墙段/物件名。

## 结论：Space item + 形态族 哪里好用/哪里不足

**已验证的优点：** 墙段ID与长度/方向由外壳自动求得，门窗和家具只需表达所属/依附关系；凹凸L、凸窗、局部斜顶是不同的空间拓扑。沙发、吧台、折叶桌、脚凳与吊灯不是颜色尺寸变体，而是真实不同的几何家族。圆桌/L转角沙发/凸窗单人椅/低檐矮沙发/窄厅吧台等案例说明按外壳选型可以提供显著不同结果。

**仍不够：** L伸出区没有被分配功能；四人意图在L客厅、卧室、阁楼大多回退普通四椅长桌，卧室尤其不合语义。已通过的AABB与入口60cm并不证明日常行走和椅子拉出后安全；卧室独立可用空间也未顾及床。

**16个形态函数中未被这8个组合选中的形式：** sofa.three_seat、lighting.floor_lamp、lighting.string_lights。这些形式独立生成/元数据测试通过，但不等于已在空间布置中验证。

**渲染耗时（本轮最终12组，单帧墙钟，排除建模时间）：** Cycles 74.15s，平均6.18s；Workbench 3.02s，平均0.25s。

**下一步建议：**
1. 让 Space item 输出 usable_zones（门区/窗区/凹角/低檐/主路线）的拓扑图，agent仅声明意图和禁忌。
2. 改布局为候选位姿+约束优化+失败解释，而不是 shell.type if/else；实现全屋通行连通性、椅子拉出及门窗开启状态。
3. 让家具形态族包括装配关系、变形状态、功能容量、人体工学与支持墙顶锚点，新增明确“不适合此空间/意图”的返回值。
4. 将形态多样性与语义正确度作为独立验收维度，不以“物理能摆下”替代好用。
5. 让可视化 cutaway、墙体凹槽、日照方向、发光光谱/真实照度独立于核心几何求解。

## 输出与复现

- Space实例：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\spaces；schema：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\space_schema.json
- 结构、8场景和形态测试：space_tests.json、layout_smoke.json、family_tests.json。
- 详细机器结果：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\results.json；图像输出：C:\Users\i95i\mcp-workspace\space-mcp-prototype\round3\renders。
- Blender可复现：在 round3 中用上述 Blender 5.2.3 路径，后台 -b -t 8 --python render_v3.py；强制重建调用 rebuild_final.py；总览调用 overview_v3.py，报告调用 finish_report_v3.py。
- 本原型不是 BIM 或建筑法规认证。
