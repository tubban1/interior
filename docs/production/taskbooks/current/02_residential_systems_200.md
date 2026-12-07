# Interior Model Factory V3 · 第 2 批 · 200 个模型任务


## 当前唯一执行协议

此任务书仅支持 V3，旧版的兼容性指令、旧验收口径和多余索引均已删除。请先阅读包内 CURRENT_EXECUTION_RULES_V3.txt；用 `tools/validate_model_submission.py` 做 preflight 和 handoff。没有当前 Registry 的准确 Form、参数具体默认值与签收，不允许开始 Blender 正式生产。HANDOFF_OK_NOT_PUBLISHED 不等于上线。每项最终必须完成独立视觉审核、七项发布门禁及运行时证据。

## 一、正式目标与范围

本文件每个任务必须最终交付真实的、可直接加载至 Interior Studio 的 GLB 2.0，配有完整的可编辑 Form 参数、参数化 Blender 生成器、准确元数据、QA、权属、云端二进制和 MCP 生产验证。任务是制造计划而不是已发布资产；发布状态只依据实际不可变二进制 SHA、Admission Receipt、Manifest 和运行时回读判定。

最新现有发现目录：2,982 个 Family（2,973 基础家庭及通用 Family + 9 个已注册的商业办公 Family）。本计划另外提议 326 个商业专用 Family（尚未注册，不属于当前 2,982），覆盖零售、便利店、咖啡、烘焙、商厨、酒店、共享办公、教学、诊所、SPA、健身、仓储、会展与公共服务。整个包共 1000 个唯一目标，分为 500 个原优先 Family 的新 Form，及 500 个商业专项/跨场景模型，其中 326 个新增商业 Family 提案、9 个已注册商业 Family 的新 Form、165 个既有通用 Family 的未发布 Form。所有目标都不得与基线已发布的相同 Family/Form 重复生产。

**硬规则**：只有当前发布清单及远端验证能够证明 Published。候选模型、参数表或某个 Git PR 已合并，并不等于已上线。已上线资产不能被覆写，采用语义版本及 SHA 地址的不可变新版本。

## 二、标准生产工作流程：每项必经五阶段

### 第 1 阶段：Family、Form、参数合同签收

1. 核对来源 Family 是否在现有 Registry 和发现目录；尚未存在的商业 Family 先审核其品类、用途、与旧模型的独立性，再注册。新 Form 必须具有结构和功能件差异，不能只修改颜色或命名。此处描述文件的 Form 和参数是草案，未经正式签收不可交付 Blender。
2. 每个 Form 完整定义可由 Agent 读取、检索并修改的参数：name、type、description、unit、default、min/max 或 enum、受影响的几何/材质部件、依赖与冲突规则。Family 层只复用语义，Form 层确定具体合法值；禁止把草案 JSON 的空值直接提交为 runtime schema。
3. 单位外部为厘米，Blender 和 GLB 使用米。真实 BBox、清空距离、摆放关系、墙/地/顶/桌面挂载、support surface、pivot/锚点和所有子部件的 material_slots 必须可查询。Agent 不应需要计算世界坐标就能添加或编辑物体。
4. 参数测试：默认、上下限、至少四个中间点、两参数联动、四方向旋转、种子确定性和负面测试。宽度等尺寸参数必须真正改变几何及实测 BBox；材质参数必须改变导出的材质。非法枚举、负尺寸、NaN、未知字段和越界输入必须拒绝，不能静默夹紧或忽略。

### 第 2 阶段：Blender 原生程序化生产

1. 使用已有的 Blender 5.2.3 LTS 与 Python bpy，生成器只放在 interior_engine/catalog/items 中，禁止引入 Sand3D 和未经授权的外部模型/材质。每个 Agent 使用隔离 Git worktree/PR，不操作别人未提交的目录。Windows 共享 Blender 锁，单实例、后台单线程。
2. 物体真实几何必须完整：各连接部件、厚度、边缘倒角、结构细节、开合件、软垫褶缝、五金和稳定支脚。禁止用简单立方体冒充完整柜体、冷藏柜、办公座椅或医疗设备。
3. 所有材质以真实 PBR、UV、纹理真实尺度呈现；金属、木纹、布、玻璃、陶瓷、镜面符合参考视觉标准。GLB 必须自包含、glTF 2.0 规范，不能引用本地贴图或未上传的文件。
4. 初始资源目标：小陈设不超过 15k 三角面、一般家具不超过 40k、复杂商业设备不超过 100k、GLB 不超过 25MiB；超出要提供真实移动端性能报告并获得明确例外批准，不能牺牲轮廓质量。

### 第 3 阶段：自动 QA、重导入和场景复验

1. 执行现有工作流的 build/verify/qa-render，核对网格合法性、法线、UV、PBR、零件数量、数据完整性、尺寸 BBox、材质导出和 Blender 重导入；发现 Traceback 不因退出码 0 而误判 PASS。
2. 默认尺寸公差为 max(1cm, 声明尺寸的 2%)；严格装配、嵌入墙面、功能连接件需要另外记录更严依据。测试最小/默认/最大、四个中间值、非法输入、4 种朝向、相对摆放关系与碰撞，保留结构化证据。
3. 渲染等距、正面、背面、侧面、俯视及材质近景；在真实房间场景试装。不得靠相机/光照隐藏几何穿插、UV 拉伸、掉色或浮空。文件 SHA 必须与证据一致。机器失败只记 Candidate，绝对不能上云。

### 第 4 阶段：独立审核、优化与重新审核

1. 由不是生产者的具名视觉 Agent 或异常情况下人工，审查精确绑定当前 GLB SHA 的多角度预览和真实 Studio 截图。四项评分 proportions、material_fidelity、style_fit、visible_geometry 各至少 4/5，审阅 confidence 至少 0.85，未解决严重缺陷为零。
2. 审核结果应具备 reviewer、producer_agent、每张图 SHA、精确 GLB SHA 和结构化缺陷；视觉模型不得替代权属审核、真实网络 SHA 和浏览器设备检查。所有 6 项 QA 事实：geometry、dimensions、materials、visual、studio、rights 都需真实通过。
3. 失败按证据优化源码：形态错误修几何零件；尺寸漂移修 Form 参数和 stretch zone；UV/PBR 失真修导出、纹理尺度与节点；布料、软包、玻璃重点近景重审；开门穿墙与错朝向修轴心和布局关系；性能差优化细分/不可见面与资源。每次用固定机位进行修改前后对比；两轮失败升级独立复核，不得伪造通过。Ready SHA 锁定不可覆写。

### 第 5 阶段：真正上线并完成运行时验收

1. 有独立 Ready 证据后才允许版本化发布，GLB 存入不可变对象存储路径；远端 HTTPS GET 取回原始字节、重新计算 SHA256 并与本地 SHA 完全相同。
2. 真实 desktop/mobile Chrome Studio/Viewer 加载：材质/玻璃/比例正常、旋转/放置/编辑无错、照片留证。服务端 MCP 能通过 get_capabilities、create_design、add_furniture、refine_design、get_scene 检索该 Family/Form，正确处理参数编辑与非法输入/越权/碰撞的负面案例。
3. Admission Receipt 绑定 family/form/version/SHA8，七大出版门禁 geometry、visual、rights、studio、devices、staging、rollback 各具真凭据及文件哈希。通过 production_release_guard.py、GitHub PR/CI、Manifest/部署后生产回读和回滚验证，才可标记 Published。
4. 每项交付一份真实可编辑参数系统加一个可直接发布的 GLB 二进制。尚未 Ready、远端未校验、丢设备证据者任务不结项；不能只交预览图或源码。

## 三、逐任务出厂产物清单与质量标准

每项最终产出 item.glb、item.json（实测 BBox、挂载、子部件、材质与布局规则）、parameter_form.json（具备真实边界/默认值的可运行 schema）、material_slots.json、preview.png、等距/正/侧/背/俯视/材质近景、build.json、import_check.json、inspection.json、visual_review.json、rights_evidence.json、studio_desktop.png、studio_mobile.png、release_receipt.json、remote_sha_get.json、manifest_entry.json、live_mcp_smoke.json 和 rollback_receipt.json。描述文件 descriptors/任务ID.json 则是派工草案，不是假冒可运行的参数文件。

| 缺陷 | 自动/人工退回条件 | 优化方法 |
|---|---|---|
| Form 不对 | 与已上线旧 Form 只有颜色差别、缺关键结构件 | 重建结构差异并锁定新 Form |
| 几何破损 | 断裂、洞、反法线、悬浮、门穿墙 | 修正生成器零件与锚点、重导入 |
| 参数无效 | 无合法边界、参数变但尺寸不变 | 重写派生尺寸与单变量影响测试 |
| 材质失真 | 白模、UV 错、玻璃不透、布料像塑料 | 调整 PBR/UV/材质导出，再比对近景 |
| 性能/设备 | 手机加载崩溃、体积过大 | 优化面数、纹理、资源并再测 |
| 许可/发布 | 版权不明、远端 SHA 错、无浏览器证据 | 直接阻断并重做七门禁 |

## 四、本文件 200 项模型索引

| 序号 | 任务 ID | 名称 | Family / Form | 场景 | 关键可编辑参数 | 派工阻塞 |
|---:|---|---|---|---|---|---|
| 1 | INT-A-201 | 锅具套装 | pan_set/skillet | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 2 | INT-A-202 | 餐垫 | placemat/round | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 3 | INT-A-203 | 摆盘木板 | serving_board/wood | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 4 | INT-A-204 | 茶壶 | teapot/glass | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 5 | INT-A-205 | 水壶 | water_jug/glass | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 6 | INT-A-206 | 一氧化碳报警器 | co_alarm/wall | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 7 | INT-A-207 | 围栏门锁扣 | fence_gate_latch/self_closing | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 8 | INT-A-208 | 灭火毯 | fire_blanket/pouch | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 9 | INT-A-209 | 桌面中心花饰 | table_centerpiece/floral | 活动/节庆 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 10 | INT-A-210 | 柜门板 | cabinet_front/shaker | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 11 | INT-A-211 | 厨房地柜 | kitchen_base/drawer | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 12 | INT-A-212 | 厨房水龙头 | kitchen_faucet/single_lever | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 13 | INT-A-213 | 厨房中岛 | kitchen_island/storage | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 14 | INT-A-214 | 厨房水槽 | kitchen_sink/double_bowl | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 15 | INT-A-215 | 厨房高柜 | kitchen_tall/pantry | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 16 | INT-A-216 | 厨房吊柜 | kitchen_wall/double_door | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 17 | INT-A-217 | 户外厨房 | outdoor_kitchen/island | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 18 | INT-A-218 | 户外冰箱 | outdoor_refrigerator/portable | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 19 | INT-A-219 | 户外水槽 | outdoor_sink/single | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 20 | INT-A-220 | 披萨烤炉 | pizza_oven/gas | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 21 | INT-A-221 | 浴缸 | bathtub/built_in | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 22 | INT-A-222 | 按摩台 | massage_table/fixed | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 23 | INT-A-223 | 医药柜 | medicine_cabinet/mirror | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 24 | INT-A-224 | 镜柜 | mirror_cabinet/double | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 25 | INT-A-225 | 淋浴 | shower/walk_in | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 26 | INT-A-226 | 花洒头 | shower_head/rain | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 27 | INT-A-227 | 淋浴隔断 | shower_screen/sliding | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 28 | INT-A-228 | 蒸汽淋浴 | shower_steam/enclosed | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 29 | INT-A-229 | 水疗长凳 | spa_bench/stone | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 30 | INT-A-230 | 马桶 | toilet/wall_hung | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 31 | INT-A-231 | 厕纸架 | toilet_paper_holder/wall | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 32 | INT-A-232 | 储能电池柜 | battery_cabinet/floor | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 33 | INT-A-233 | 覆盖物花坛 | mulch_bed/bark | 户外/园林 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 34 | INT-A-234 | 花坛 | flower_bed/annual | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 35 | INT-A-235 | 菜畦 | vegetable_bed/ground | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 36 | INT-A-236 | 挡水墙板 | backsplash/tile | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 37 | INT-A-237 | 烧烤炉 | barbecue_grill/charcoal | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 38 | INT-A-238 | 早餐吧台 | breakfast_bar/peninsula | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 39 | INT-A-239 | 台面 | countertop/L_corner | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 40 | INT-A-240 | 餐具沥水架 | dish_rack/wall | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 41 | INT-A-241 | 篝火坑 | fire_pit/gas | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 42 | INT-A-242 | 食品加工台 | food_prep_station/steel | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 43 | INT-A-243 | 烧烤推车 | grill_trolley/cart | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 44 | INT-A-244 | 户外料理台 | outdoor_counter/steel | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 45 | INT-A-245 | 储藏柜抽拉架 | pantry_pullout/tall | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 46 | INT-A-246 | 抽油烟机 | range_hood/integrated | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 47 | INT-A-247 | 侧炉 | side_burner/single | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 48 | INT-A-248 | 熏炉 | smoker/offset | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 49 | INT-A-249 | 门 | door/swing | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 50 | INT-A-250 | 窗 | window/casement | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 51 | INT-A-251 | 坐浴盆 | bidet/integrated | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 52 | INT-A-252 | 冷水浴池 | cold_plunge/barrel | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 53 | INT-A-253 | 按摩浴缸 | hot_tub/round | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 54 | INT-A-254 | 桑拿房 | sauna/barrel | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 55 | INT-A-255 | 桑拿炉 | sauna_stove/electric | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 56 | INT-A-256 | 香皂架 | soap_holder/wall | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 57 | INT-A-257 | 蒸汽房 | steam_cabin/single | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 58 | INT-A-258 | 水龙头 | tap/two_handle | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 59 | INT-A-259 | 毛巾架 | towel_rail/heated | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 60 | INT-A-260 | 浴室柜 | vanity/double | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 61 | INT-A-261 | 洗手盆 | washbasin/wall_hung | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 62 | INT-A-262 | 电动车充电器 | ev_charger/pedestal | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 63 | INT-A-263 | 花园电缆 | garden_cable/buried | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 64 | INT-A-264 | 逆变器 | inverter/freestanding | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 65 | INT-A-265 | 庭院照明变压器 | landscape_transformer/low_voltage | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 66 | INT-A-266 | 户外插座 | outdoor_socket/post | 影音/智能设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 67 | INT-A-267 | 沙滩伞 | beach_umbrella/small | 户外/园林 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 68 | INT-A-268 | 鸟浴盆 | birdbath/ground | 户外/园林 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 69 | INT-A-269 | 露台地板 | decking/composite | 户外/园林 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 70 | INT-A-270 | 落水管 | downpipe/round | 户外/园林 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 71 | INT-A-271 | 排水明沟 | drainage_channel/grate | 户外/园林 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 72 | INT-A-272 | 滴头 | drip_emitter/single | 户外/园林 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 73 | INT-A-273 | 车道铺装 | driveway_surface/block | 户外/园林 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 74 | INT-A-274 | 路缘边条 | edging/metal | 户外/园林 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 75 | INT-A-275 | 喷泉 | fountain/freestanding | 户外/园林 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 76 | INT-A-276 | 法式盲沟 | french_drain/gravel | 户外/园林 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 77 | INT-A-277 | 暖气片 | radiator/vertical | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 78 | INT-A-278 | 攀爬藤蔓 | climbing_vine/arch | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 79 | INT-A-279 | 堆肥土 | compost_soil/bag | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 80 | INT-A-280 | 绿色屋顶 | green_roof/meadow | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 81 | INT-A-281 | 地被植物 | groundcover/creeping | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 82 | INT-A-282 | 树篱 | hedge/clipped | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 83 | INT-A-283 | 香草园 | herb_garden/bed | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 84 | INT-A-284 | 草坪 | lawn/artificial | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 85 | INT-A-285 | 岩石花园 | rock_garden/alpine | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 86 | INT-A-286 | 灌木 | shrub/rounded | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 87 | INT-A-287 | 多肉花园 | succulent_garden/pot | 绿植/花艺 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 88 | INT-A-288 | 吸声板 | acoustic_panel/slat | 建筑结构 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 89 | INT-A-289 | 门牌 | address_sign/freestanding | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 90 | INT-A-290 | 阳台护栏 | balcony_guardrail/glass | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 91 | INT-A-291 | 阳台屏风 | balcony_screen/fabric | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 92 | INT-A-292 | 梁 | beam/boxed | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 93 | INT-A-293 | 嵌入式壁龛 | built_in_niche/arch | 建筑结构 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 94 | INT-A-294 | 车棚 | carport/single | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 95 | INT-A-295 | 天花板 | ceiling_panel/flat | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 96 | INT-A-296 | 天花砖 | ceiling_tile/grid | 建筑结构 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 97 | INT-A-297 | 柱 | column/rect | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 98 | INT-A-298 | 露台栏杆 | deck_railing/glass | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 99 | INT-A-299 | 车道大门 | driveway_gate/sliding | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 100 | INT-A-300 | 围栏 | fence/mesh | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 101 | INT-A-301 | 地面饰面 | floor_finish/plank | 建筑结构 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 102 | INT-A-302 | 地面过渡条 | floor_transition_strip/metal | 建筑结构 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 103 | INT-A-303 | 石笼 | gabion/rect | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 104 | INT-A-304 | 花园拱架 | garden_arch/metal | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 105 | INT-A-305 | 花园门 | garden_gate/double | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 106 | INT-A-306 | 花园工具棚 | garden_shed/panel | 建筑结构 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 107 | INT-A-307 | 庭院墙 | garden_wall/masonry | 建筑结构 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 108 | INT-A-308 | 空调 | air_conditioner/split_wall | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 109 | INT-A-309 | 空气换热器 | air_exchanger/ceiling | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 110 | INT-A-310 | 吊扇 | ceiling_fan/five_blade | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 111 | INT-A-311 | 烟囱 | chimney/flue | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 112 | INT-A-312 | 自动开门器 | door_automation/sliding | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 113 | INT-A-313 | 闭门器 | door_closer/concealed | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 114 | INT-A-314 | 风管 | duct/rect | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 115 | INT-A-315 | 壁炉 | fireplace/electric | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 116 | INT-A-316 | 热泵 | heat_pump/indoor | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 117 | INT-A-317 | 温控器 | thermostat/wall | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 118 | INT-A-318 | 地暖系统 | underfloor_heating/heating_zone | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 119 | INT-A-319 | 通风格栅 | vent_grille/round | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 120 | INT-A-320 | 出风口 | vent_register/floor | 环境/空气 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 121 | INT-A-321 | 户外坐垫罩 | outdoor_cushion_cover/single | 活动/节庆 | light_clearance_cm, wind_load, anchor_type | Form注册+参数签收 |
| 122 | INT-A-322 | 无障碍标识 | accessibility_sign/floor | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 123 | INT-A-323 | 安全抓杆 | grab_bar/straight | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 124 | INT-A-324 | 扶手 | handrail/guard | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 125 | INT-A-325 | 平台升降机 | platform_lift/incline | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 126 | INT-A-326 | 楼梯升降机 | stair_lift/platform | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 127 | INT-A-327 | 楼梯防滑踏鼻 | stair_nosing/straight | 出入/无障碍 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 128 | INT-A-328 | 风铃 | decorative_wind_chime/metal | 活动/节庆 | light_clearance_cm, wind_load, anchor_type | Form注册+参数签收 |
| 129 | INT-A-329 | 花园旗帜 | garden_flag/post | 活动/节庆 | light_clearance_cm, wind_load, anchor_type | Form注册+参数签收 |
| 130 | INT-A-330 | 花园雕塑 | garden_sculpture/metal | 活动/节庆 | light_clearance_cm, wind_load, anchor_type | Form注册+参数签收 |
| 131 | INT-A-331 | 电动升降床 | adjustable_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 132 | INT-A-332 | 床裙 | bed_skirt/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 133 | INT-A-333 | 床帐篷 | bed_tent/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 134 | INT-A-334 | 折叠行军床 | camp_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 135 | INT-A-335 | 切斯特菲尔德沙发 | chesterfield_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 136 | INT-A-336 | 落地沙发 | floor_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 137 | INT-A-337 | 折叠客床 | folding_guest_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 138 | INT-A-338 | 四柱床 | four_poster_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 139 | INT-A-339 | 日式蒲团沙发 | futon_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 140 | INT-A-340 | 游戏沙发 | gaming_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 141 | INT-A-341 | 壁床 | murphy_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 142 | INT-A-342 | 电动躺椅沙发 | reclining_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 143 | INT-A-343 | 组合转角沙发 | sectional_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 144 | INT-A-344 | 榻榻米床 | tatami_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 145 | INT-A-345 | 抽拉子床 | trundle_bed/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 146 | INT-A-346 | 直臂沙发 | tuxedo_sofa/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 147 | INT-A-347 | 膝上桌 | lap_desk/rect | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 148 | INT-A-348 | 小型临时书桌 | occasional_desk/rect | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 149 | INT-A-349 | 建筑线性灯 | architectural_linear_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 150 | INT-A-350 | 书柜 | bookcase/standard | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 151 | INT-A-351 | 线形吸顶灯 | ceiling_light_bar/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 152 | INT-A-352 | 顶棚储物平台 | ceiling_storage_platform/freestanding | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 153 | INT-A-353 | 衣柜抽屉内胆 | closet_drawer_insert/standard | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 154 | INT-A-354 | 玄关高柜 | entryway_storage_tower/freestanding | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 155 | INT-A-355 | 吸顶灯 | flush_mount_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 156 | INT-A-356 | 车库门电机 | garage_door_opener/single_panel | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 157 | INT-A-357 | 走廊地毯 | hallway_rug/standard | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 158 | INT-A-358 | 灯泡 | light_bulb/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 159 | INT-A-359 | 药品储物盒 | medicine_storage/freestanding | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 160 | INT-A-360 | 组合储物墙 | modular_storage_wall/wall_mount | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 161 | INT-A-361 | 感应灯 | motion_sensor_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 162 | INT-A-362 | 小夜灯 | night_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 163 | INT-A-363 | 车库吊架 | overhead_storage_rack/freestanding | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 164 | INT-A-364 | 吊灯 | pendant_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 165 | INT-A-365 | 画灯 | picture_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 166 | INT-A-366 | 抽拉收纳柜 | pullout_drawer_unit/standard | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 167 | INT-A-367 | 阅读灯 | reading_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 168 | INT-A-368 | 灯带绳灯 | rope_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 169 | INT-A-369 | 半吸顶灯 | semi_flush_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 170 | INT-A-370 | 太阳能步道灯 | solar_path_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 171 | INT-A-371 | 便携作业照明灯 | task_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 172 | INT-A-372 | 轨道灯 | track_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 173 | INT-A-373 | 橱柜底灯 | under_cabinet_light/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 174 | INT-A-374 | 蒸烤一体机 | combi_oven/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 175 | INT-A-375 | 蒸箱 | steam_oven/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 176 | INT-A-376 | 餐具抽屉 | cutlery_drawer/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 177 | INT-A-377 | 抽屉分隔件 | drawer_divider/straight | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 178 | INT-A-378 | 厨余收集桶 | kitchen_compost_caddy/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 179 | INT-A-379 | 厨房底座 | kitchen_plinth/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 180 | INT-A-380 | 吊锅架 | kitchen_pot_rack/freestanding | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 181 | INT-A-381 | 厨房挂杆 | kitchen_rail/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 182 | INT-A-382 | 刀具抽屉内衬 | knife_drawer_insert/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 183 | INT-A-383 | 水槽下整理架 | under_sink_organizer/standard | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 184 | INT-A-384 | 床边收纳袋 | bedside_caddy/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 185 | INT-A-385 | 床侧护栏 | bedside_rail/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 186 | INT-A-386 | 弹簧床底 | box_spring/standard | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 187 | INT-A-387 | 长排座椅 | church_pew/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 188 | INT-A-388 | 双人小沙发 | loveseat/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 189 | INT-A-389 | 双人长靠椅 | settee/standard | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 190 | INT-A-390 | 桑拿香薰碗 | aromatherapy_sauna_bowl/standard | 卫浴/水暖 | hot_clearance_cm, ventilation_flow, wet_zone | Form注册+参数签收 |
| 191 | INT-A-391 | 浴室镜灯 | bathroom_mirror_light/wall_mount | 卫浴/水暖 | fixture_width_cm, fixture_depth_cm, mount_height_cm | Form注册+参数签收 |
| 192 | INT-A-392 | 套叠边几 | nesting_tables/rect | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 193 | INT-A-393 | 枝形吊灯 | chandelier/standard | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 194 | INT-A-394 | 应急手电 | emergency_torch/standard | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 195 | INT-A-395 | 落地上照灯 | floor_uplighter/single | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 196 | INT-A-396 | LED平板灯 | led_panel/standard | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 197 | INT-A-397 | LED灯管 | led_tube/standard | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 198 | INT-A-398 | 床幔 | bed_canopy/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 199 | INT-A-399 | 隔热手套 | oven_mitt/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 200 | INT-A-400 | 沙发套 | sofa_slipcover/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |

## 五、200 个逐项制作与出厂审核任务

### Task INT-A-201 · 锅具套装

- **身份/当前阶段**：Family=pan_set，Form=skillet，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：saucepan。本次目标不得与基线重复。
- **模型用途及关键结构**：锅具套装，用于桌面/器皿的独立可参数化模型，目标形态为 skillet。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-201.json

### Task INT-A-202 · 餐垫

- **身份/当前阶段**：Family=placemat，Form=round，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：餐垫，用于桌面/器皿的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-202.json

### Task INT-A-203 · 摆盘木板

- **身份/当前阶段**：Family=serving_board，Form=wood，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：stone。本次目标不得与基线重复。
- **模型用途及关键结构**：摆盘木板，用于桌面/器皿的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-203.json

### Task INT-A-204 · 茶壶

- **身份/当前阶段**：Family=teapot，Form=glass，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceramic。本次目标不得与基线重复。
- **模型用途及关键结构**：茶壶，用于桌面/器皿的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-204.json

### Task INT-A-205 · 水壶

- **身份/当前阶段**：Family=water_jug，Form=glass，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水壶，用于桌面/器皿的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-205.json

### Task INT-A-206 · 一氧化碳报警器

- **身份/当前阶段**：Family=co_alarm，Form=wall，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：一氧化碳报警器，用于安防的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-206.json

### Task INT-A-207 · 围栏门锁扣

- **身份/当前阶段**：Family=fence_gate_latch，Form=self_closing，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：manual。本次目标不得与基线重复。
- **模型用途及关键结构**：围栏门锁扣，用于安防的独立可参数化模型，目标形态为 self_closing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-207.json

### Task INT-A-208 · 灭火毯

- **身份/当前阶段**：Family=fire_blanket，Form=pouch，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：case。本次目标不得与基线重复。
- **模型用途及关键结构**：灭火毯，用于安防的独立可参数化模型，目标形态为 pouch。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-208.json

### Task INT-A-209 · 桌面中心花饰

- **身份/当前阶段**：Family=table_centerpiece，Form=floral，类别=celebrations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：candle。本次目标不得与基线重复。
- **模型用途及关键结构**：桌面中心花饰，用于活动/节庆的独立可参数化模型，目标形态为 floral。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-209.json

### Task INT-A-210 · 柜门板

- **身份/当前阶段**：Family=cabinet_front，Form=shaker，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：flat。本次目标不得与基线重复。
- **模型用途及关键结构**：柜门板，用于厨房/餐饮设备的独立可参数化模型，目标形态为 shaker。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-210.json

### Task INT-A-211 · 厨房地柜

- **身份/当前阶段**：Family=kitchen_base，Form=drawer，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：door。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房地柜，用于厨房/餐饮设备的独立可参数化模型，目标形态为 drawer。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-211.json

### Task INT-A-212 · 厨房水龙头

- **身份/当前阶段**：Family=kitchen_faucet，Form=single_lever，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：pullout。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房水龙头，用于厨房/餐饮设备的独立可参数化模型，目标形态为 single_lever。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-212.json

### Task INT-A-213 · 厨房中岛

- **身份/当前阶段**：Family=kitchen_island，Form=storage，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cooktop。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房中岛，用于厨房/餐饮设备的独立可参数化模型，目标形态为 storage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-213.json

### Task INT-A-214 · 厨房水槽

- **身份/当前阶段**：Family=kitchen_sink，Form=double_bowl，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single_bowl。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房水槽，用于厨房/餐饮设备的独立可参数化模型，目标形态为 double_bowl。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-214.json

### Task INT-A-215 · 厨房高柜

- **身份/当前阶段**：Family=kitchen_tall，Form=pantry，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：appliance。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房高柜，用于厨房/餐饮设备的独立可参数化模型，目标形态为 pantry。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-215.json

### Task INT-A-216 · 厨房吊柜

- **身份/当前阶段**：Family=kitchen_wall，Form=double_door，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single_door。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房吊柜，用于厨房/餐饮设备的独立可参数化模型，目标形态为 double_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-216.json

### Task INT-A-217 · 户外厨房

- **身份/当前阶段**：Family=outdoor_kitchen，Form=island，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外厨房，用于厨房/餐饮设备的独立可参数化模型，目标形态为 island。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-217.json

### Task INT-A-218 · 户外冰箱

- **身份/当前阶段**：Family=outdoor_refrigerator，Form=portable，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外冰箱，用于厨房/餐饮设备的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-218.json

### Task INT-A-219 · 户外水槽

- **身份/当前阶段**：Family=outdoor_sink，Form=single，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外水槽，用于厨房/餐饮设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-219.json

### Task INT-A-220 · 披萨烤炉

- **身份/当前阶段**：Family=pizza_oven，Form=gas，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：披萨烤炉，用于厨房/餐饮设备的独立可参数化模型，目标形态为 gas。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-220.json

### Task INT-A-221 · 浴缸

- **身份/当前阶段**：Family=bathtub，Form=built_in，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：浴缸，用于卫浴/水暖的独立可参数化模型，目标形态为 built_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-221.json

### Task INT-A-222 · 按摩台

- **身份/当前阶段**：Family=massage_table，Form=fixed，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：按摩台，用于卫浴/水暖的独立可参数化模型，目标形态为 fixed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-222.json

### Task INT-A-223 · 医药柜

- **身份/当前阶段**：Family=medicine_cabinet，Form=mirror，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：plain。本次目标不得与基线重复。
- **模型用途及关键结构**：医药柜，用于卫浴/水暖的独立可参数化模型，目标形态为 mirror。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-223.json

### Task INT-A-224 · 镜柜

- **身份/当前阶段**：Family=mirror_cabinet，Form=double，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：镜柜，用于卫浴/水暖的独立可参数化模型，目标形态为 double。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-224.json

### Task INT-A-225 · 淋浴

- **身份/当前阶段**：Family=shower，Form=walk_in，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：enclosed。本次目标不得与基线重复。
- **模型用途及关键结构**：淋浴，用于卫浴/水暖的独立可参数化模型，目标形态为 walk_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-225.json

### Task INT-A-226 · 花洒头

- **身份/当前阶段**：Family=shower_head，Form=rain，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：handheld。本次目标不得与基线重复。
- **模型用途及关键结构**：花洒头，用于卫浴/水暖的独立可参数化模型，目标形态为 rain。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-226.json

### Task INT-A-227 · 淋浴隔断

- **身份/当前阶段**：Family=shower_screen，Form=sliding，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：淋浴隔断，用于卫浴/水暖的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-227.json

### Task INT-A-228 · 蒸汽淋浴

- **身份/当前阶段**：Family=shower_steam，Form=enclosed，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蒸汽淋浴，用于卫浴/水暖的独立可参数化模型，目标形态为 enclosed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-228.json

### Task INT-A-229 · 水疗长凳

- **身份/当前阶段**：Family=spa_bench，Form=stone，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水疗长凳，用于卫浴/水暖的独立可参数化模型，目标形态为 stone。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-229.json

### Task INT-A-230 · 马桶

- **身份/当前阶段**：Family=toilet，Form=wall_hung，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor_compact。本次目标不得与基线重复。
- **模型用途及关键结构**：马桶，用于卫浴/水暖的独立可参数化模型，目标形态为 wall_hung。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-230.json

### Task INT-A-231 · 厕纸架

- **身份/当前阶段**：Family=toilet_paper_holder，Form=wall，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：stand。本次目标不得与基线重复。
- **模型用途及关键结构**：厕纸架，用于卫浴/水暖的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-231.json

### Task INT-A-232 · 储能电池柜

- **身份/当前阶段**：Family=battery_cabinet，Form=floor，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：储能电池柜，用于影音/智能设备的独立可参数化模型，目标形态为 floor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-232.json

### Task INT-A-233 · 覆盖物花坛

- **身份/当前阶段**：Family=mulch_bed，Form=bark，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：覆盖物花坛，用于户外/园林的独立可参数化模型，目标形态为 bark。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-233.json

### Task INT-A-234 · 花坛

- **身份/当前阶段**：Family=flower_bed，Form=annual，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花坛，用于绿植/花艺的独立可参数化模型，目标形态为 annual。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-234.json

### Task INT-A-235 · 菜畦

- **身份/当前阶段**：Family=vegetable_bed，Form=ground，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：菜畦，用于绿植/花艺的独立可参数化模型，目标形态为 ground。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-235.json

### Task INT-A-236 · 挡水墙板

- **身份/当前阶段**：Family=backsplash，Form=tile，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：glass。本次目标不得与基线重复。
- **模型用途及关键结构**：挡水墙板，用于厨房/餐饮设备的独立可参数化模型，目标形态为 tile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-236.json

### Task INT-A-237 · 烧烤炉

- **身份/当前阶段**：Family=barbecue_grill，Form=charcoal，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烧烤炉，用于厨房/餐饮设备的独立可参数化模型，目标形态为 charcoal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-237.json

### Task INT-A-238 · 早餐吧台

- **身份/当前阶段**：Family=breakfast_bar，Form=peninsula，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：island。本次目标不得与基线重复。
- **模型用途及关键结构**：早餐吧台，用于厨房/餐饮设备的独立可参数化模型，目标形态为 peninsula。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-238.json

### Task INT-A-239 · 台面

- **身份/当前阶段**：Family=countertop，Form=L_corner，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：straight。本次目标不得与基线重复。
- **模型用途及关键结构**：台面，用于厨房/餐饮设备的独立可参数化模型，目标形态为 L_corner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-239.json

### Task INT-A-240 · 餐具沥水架

- **身份/当前阶段**：Family=dish_rack，Form=wall，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：countertop。本次目标不得与基线重复。
- **模型用途及关键结构**：餐具沥水架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-240.json

### Task INT-A-241 · 篝火坑

- **身份/当前阶段**：Family=fire_pit，Form=gas，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：篝火坑，用于厨房/餐饮设备的独立可参数化模型，目标形态为 gas。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-241.json

### Task INT-A-242 · 食品加工台

- **身份/当前阶段**：Family=food_prep_station，Form=steel，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：butcher_block。本次目标不得与基线重复。
- **模型用途及关键结构**：食品加工台，用于厨房/餐饮设备的独立可参数化模型，目标形态为 steel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-242.json

### Task INT-A-243 · 烧烤推车

- **身份/当前阶段**：Family=grill_trolley，Form=cart，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烧烤推车，用于厨房/餐饮设备的独立可参数化模型，目标形态为 cart。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, wheel_diameter_cm 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-243.json

### Task INT-A-244 · 户外料理台

- **身份/当前阶段**：Family=outdoor_counter，Form=steel，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外料理台，用于厨房/餐饮设备的独立可参数化模型，目标形态为 steel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-244.json

### Task INT-A-245 · 储藏柜抽拉架

- **身份/当前阶段**：Family=pantry_pullout，Form=tall，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：narrow。本次目标不得与基线重复。
- **模型用途及关键结构**：储藏柜抽拉架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 tall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-245.json

### Task INT-A-246 · 抽油烟机

- **身份/当前阶段**：Family=range_hood，Form=integrated，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：抽油烟机，用于厨房/餐饮设备的独立可参数化模型，目标形态为 integrated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-246.json

### Task INT-A-247 · 侧炉

- **身份/当前阶段**：Family=side_burner，Form=single，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：侧炉，用于厨房/餐饮设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-247.json

### Task INT-A-248 · 熏炉

- **身份/当前阶段**：Family=smoker，Form=offset，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：熏炉，用于厨房/餐饮设备的独立可参数化模型，目标形态为 offset。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-248.json

### Task INT-A-249 · 门

- **身份/当前阶段**：Family=door，Form=swing，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：flush。本次目标不得与基线重复。
- **模型用途及关键结构**：门，用于建筑结构的独立可参数化模型，目标形态为 swing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-249.json

### Task INT-A-250 · 窗

- **身份/当前阶段**：Family=window，Form=casement，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：窗，用于建筑结构的独立可参数化模型，目标形态为 casement。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-250.json

### Task INT-A-251 · 坐浴盆

- **身份/当前阶段**：Family=bidet，Form=integrated，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：坐浴盆，用于卫浴/水暖的独立可参数化模型，目标形态为 integrated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-251.json

### Task INT-A-252 · 冷水浴池

- **身份/当前阶段**：Family=cold_plunge，Form=barrel，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：冷水浴池，用于卫浴/水暖的独立可参数化模型，目标形态为 barrel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-252.json

### Task INT-A-253 · 按摩浴缸

- **身份/当前阶段**：Family=hot_tub，Form=round，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：按摩浴缸，用于卫浴/水暖的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-253.json

### Task INT-A-254 · 桑拿房

- **身份/当前阶段**：Family=sauna，Form=barrel，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：桑拿房，用于卫浴/水暖的独立可参数化模型，目标形态为 barrel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-254.json

### Task INT-A-255 · 桑拿炉

- **身份/当前阶段**：Family=sauna_stove，Form=electric，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：桑拿炉，用于卫浴/水暖的独立可参数化模型，目标形态为 electric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-255.json

### Task INT-A-256 · 香皂架

- **身份/当前阶段**：Family=soap_holder，Form=wall，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：香皂架，用于卫浴/水暖的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-256.json

### Task INT-A-257 · 蒸汽房

- **身份/当前阶段**：Family=steam_cabin，Form=single，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蒸汽房，用于卫浴/水暖的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-257.json

### Task INT-A-258 · 水龙头

- **身份/当前阶段**：Family=tap，Form=two_handle，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single_lever。本次目标不得与基线重复。
- **模型用途及关键结构**：水龙头，用于卫浴/水暖的独立可参数化模型，目标形态为 two_handle。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-258.json

### Task INT-A-259 · 毛巾架

- **身份/当前阶段**：Family=towel_rail，Form=heated，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：bar。本次目标不得与基线重复。
- **模型用途及关键结构**：毛巾架，用于卫浴/水暖的独立可参数化模型，目标形态为 heated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-259.json

### Task INT-A-260 · 浴室柜

- **身份/当前阶段**：Family=vanity，Form=double，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：浴室柜，用于卫浴/水暖的独立可参数化模型，目标形态为 double。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-260.json

### Task INT-A-261 · 洗手盆

- **身份/当前阶段**：Family=washbasin，Form=wall_hung，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：pedestal。本次目标不得与基线重复。
- **模型用途及关键结构**：洗手盆，用于卫浴/水暖的独立可参数化模型，目标形态为 wall_hung。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-261.json

### Task INT-A-262 · 电动车充电器

- **身份/当前阶段**：Family=ev_charger，Form=pedestal，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电动车充电器，用于影音/智能设备的独立可参数化模型，目标形态为 pedestal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-262.json

### Task INT-A-263 · 花园电缆

- **身份/当前阶段**：Family=garden_cable，Form=buried，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园电缆，用于影音/智能设备的独立可参数化模型，目标形态为 buried。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-263.json

### Task INT-A-264 · 逆变器

- **身份/当前阶段**：Family=inverter，Form=freestanding，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：逆变器，用于影音/智能设备的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-264.json

### Task INT-A-265 · 庭院照明变压器

- **身份/当前阶段**：Family=landscape_transformer，Form=low_voltage，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：庭院照明变压器，用于影音/智能设备的独立可参数化模型，目标形态为 low_voltage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-265.json

### Task INT-A-266 · 户外插座

- **身份/当前阶段**：Family=outdoor_socket，Form=post，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外插座，用于影音/智能设备的独立可参数化模型，目标形态为 post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-266.json

### Task INT-A-267 · 沙滩伞

- **身份/当前阶段**：Family=beach_umbrella，Form=small，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：沙滩伞，用于户外/园林的独立可参数化模型，目标形态为 small。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-267.json

### Task INT-A-268 · 鸟浴盆

- **身份/当前阶段**：Family=birdbath，Form=ground，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：鸟浴盆，用于户外/园林的独立可参数化模型，目标形态为 ground。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-268.json

### Task INT-A-269 · 露台地板

- **身份/当前阶段**：Family=decking，Form=composite，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：露台地板，用于户外/园林的独立可参数化模型，目标形态为 composite。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-269.json

### Task INT-A-270 · 落水管

- **身份/当前阶段**：Family=downpipe，Form=round，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：落水管，用于户外/园林的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-270.json

### Task INT-A-271 · 排水明沟

- **身份/当前阶段**：Family=drainage_channel，Form=grate，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：排水明沟，用于户外/园林的独立可参数化模型，目标形态为 grate。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-271.json

### Task INT-A-272 · 滴头

- **身份/当前阶段**：Family=drip_emitter，Form=single，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：滴头，用于户外/园林的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-272.json

### Task INT-A-273 · 车道铺装

- **身份/当前阶段**：Family=driveway_surface，Form=block，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：车道铺装，用于户外/园林的独立可参数化模型，目标形态为 block。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-273.json

### Task INT-A-274 · 路缘边条

- **身份/当前阶段**：Family=edging，Form=metal，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：路缘边条，用于户外/园林的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-274.json

### Task INT-A-275 · 喷泉

- **身份/当前阶段**：Family=fountain，Form=freestanding，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：喷泉，用于户外/园林的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-275.json

### Task INT-A-276 · 法式盲沟

- **身份/当前阶段**：Family=french_drain，Form=gravel，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：法式盲沟，用于户外/园林的独立可参数化模型，目标形态为 gravel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-276.json

### Task INT-A-277 · 暖气片

- **身份/当前阶段**：Family=radiator，Form=vertical，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：panel。本次目标不得与基线重复。
- **模型用途及关键结构**：暖气片，用于环境/空气的独立可参数化模型，目标形态为 vertical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-277.json

### Task INT-A-278 · 攀爬藤蔓

- **身份/当前阶段**：Family=climbing_vine，Form=arch，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：攀爬藤蔓，用于绿植/花艺的独立可参数化模型，目标形态为 arch。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-278.json

### Task INT-A-279 · 堆肥土

- **身份/当前阶段**：Family=compost_soil，Form=bag，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：堆肥土，用于绿植/花艺的独立可参数化模型，目标形态为 bag。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-279.json

### Task INT-A-280 · 绿色屋顶

- **身份/当前阶段**：Family=green_roof，Form=meadow，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：绿色屋顶，用于绿植/花艺的独立可参数化模型，目标形态为 meadow。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-280.json

### Task INT-A-281 · 地被植物

- **身份/当前阶段**：Family=groundcover，Form=creeping，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地被植物，用于绿植/花艺的独立可参数化模型，目标形态为 creeping。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-281.json

### Task INT-A-282 · 树篱

- **身份/当前阶段**：Family=hedge，Form=clipped，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：树篱，用于绿植/花艺的独立可参数化模型，目标形态为 clipped。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-282.json

### Task INT-A-283 · 香草园

- **身份/当前阶段**：Family=herb_garden，Form=bed，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：香草园，用于绿植/花艺的独立可参数化模型，目标形态为 bed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-283.json

### Task INT-A-284 · 草坪

- **身份/当前阶段**：Family=lawn，Form=artificial，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：草坪，用于绿植/花艺的独立可参数化模型，目标形态为 artificial。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-284.json

### Task INT-A-285 · 岩石花园

- **身份/当前阶段**：Family=rock_garden，Form=alpine，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：岩石花园，用于绿植/花艺的独立可参数化模型，目标形态为 alpine。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-285.json

### Task INT-A-286 · 灌木

- **身份/当前阶段**：Family=shrub，Form=rounded，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灌木，用于绿植/花艺的独立可参数化模型，目标形态为 rounded。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-286.json

### Task INT-A-287 · 多肉花园

- **身份/当前阶段**：Family=succulent_garden，Form=pot，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：多肉花园，用于绿植/花艺的独立可参数化模型，目标形态为 pot。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-287.json

### Task INT-A-288 · 吸声板

- **身份/当前阶段**：Family=acoustic_panel，Form=slat，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：felt。本次目标不得与基线重复。
- **模型用途及关键结构**：吸声板，用于建筑结构的独立可参数化模型，目标形态为 slat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-288.json

### Task INT-A-289 · 门牌

- **身份/当前阶段**：Family=address_sign，Form=freestanding，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：门牌，用于建筑结构的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-289.json

### Task INT-A-290 · 阳台护栏

- **身份/当前阶段**：Family=balcony_guardrail，Form=glass，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：阳台护栏，用于建筑结构的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-290.json

### Task INT-A-291 · 阳台屏风

- **身份/当前阶段**：Family=balcony_screen，Form=fabric，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：阳台屏风，用于建筑结构的独立可参数化模型，目标形态为 fabric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-291.json

### Task INT-A-292 · 梁

- **身份/当前阶段**：Family=beam，Form=boxed，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：梁，用于建筑结构的独立可参数化模型，目标形态为 boxed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-292.json

### Task INT-A-293 · 嵌入式壁龛

- **身份/当前阶段**：Family=built_in_niche，Form=arch，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：嵌入式壁龛，用于建筑结构的独立可参数化模型，目标形态为 arch。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-293.json

### Task INT-A-294 · 车棚

- **身份/当前阶段**：Family=carport，Form=single，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：车棚，用于建筑结构的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-294.json

### Task INT-A-295 · 天花板

- **身份/当前阶段**：Family=ceiling_panel，Form=flat，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：acoustic。本次目标不得与基线重复。
- **模型用途及关键结构**：天花板，用于建筑结构的独立可参数化模型，目标形态为 flat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-295.json

### Task INT-A-296 · 天花砖

- **身份/当前阶段**：Family=ceiling_tile，Form=grid，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：天花砖，用于建筑结构的独立可参数化模型，目标形态为 grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-296.json

### Task INT-A-297 · 柱

- **身份/当前阶段**：Family=column，Form=rect，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：柱，用于建筑结构的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-297.json

### Task INT-A-298 · 露台栏杆

- **身份/当前阶段**：Family=deck_railing，Form=glass，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：露台栏杆，用于建筑结构的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-298.json

### Task INT-A-299 · 车道大门

- **身份/当前阶段**：Family=driveway_gate，Form=sliding，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：车道大门，用于建筑结构的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-299.json

### Task INT-A-300 · 围栏

- **身份/当前阶段**：Family=fence，Form=mesh，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：围栏，用于建筑结构的独立可参数化模型，目标形态为 mesh。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-300.json

### Task INT-A-301 · 地面饰面

- **身份/当前阶段**：Family=floor_finish，Form=plank，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：carpet。本次目标不得与基线重复。
- **模型用途及关键结构**：地面饰面，用于建筑结构的独立可参数化模型，目标形态为 plank。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-301.json

### Task INT-A-302 · 地面过渡条

- **身份/当前阶段**：Family=floor_transition_strip，Form=metal，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地面过渡条，用于建筑结构的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-302.json

### Task INT-A-303 · 石笼

- **身份/当前阶段**：Family=gabion，Form=rect，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：石笼，用于建筑结构的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-303.json

### Task INT-A-304 · 花园拱架

- **身份/当前阶段**：Family=garden_arch，Form=metal，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园拱架，用于建筑结构的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-304.json

### Task INT-A-305 · 花园门

- **身份/当前阶段**：Family=garden_gate，Form=double，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园门，用于建筑结构的独立可参数化模型，目标形态为 double。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-305.json

### Task INT-A-306 · 花园工具棚

- **身份/当前阶段**：Family=garden_shed，Form=panel，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园工具棚，用于建筑结构的独立可参数化模型，目标形态为 panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-306.json

### Task INT-A-307 · 庭院墙

- **身份/当前阶段**：Family=garden_wall，Form=masonry，类别=architectural_shell；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：庭院墙，用于建筑结构的独立可参数化模型，目标形态为 masonry。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-307.json

### Task INT-A-308 · 空调

- **身份/当前阶段**：Family=air_conditioner，Form=split_wall，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling_cassette。本次目标不得与基线重复。
- **模型用途及关键结构**：空调，用于环境/空气的独立可参数化模型，目标形态为 split_wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-308.json

### Task INT-A-309 · 空气换热器

- **身份/当前阶段**：Family=air_exchanger，Form=ceiling，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：空气换热器，用于环境/空气的独立可参数化模型，目标形态为 ceiling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-309.json

### Task INT-A-310 · 吊扇

- **身份/当前阶段**：Family=ceiling_fan，Form=five_blade，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吊扇，用于环境/空气的独立可参数化模型，目标形态为 five_blade。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-310.json

### Task INT-A-311 · 烟囱

- **身份/当前阶段**：Family=chimney，Form=flue，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烟囱，用于环境/空气的独立可参数化模型，目标形态为 flue。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-311.json

### Task INT-A-312 · 自动开门器

- **身份/当前阶段**：Family=door_automation，Form=sliding，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自动开门器，用于出入/无障碍的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-312.json

### Task INT-A-313 · 闭门器

- **身份/当前阶段**：Family=door_closer，Form=concealed，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：闭门器，用于出入/无障碍的独立可参数化模型，目标形态为 concealed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-313.json

### Task INT-A-314 · 风管

- **身份/当前阶段**：Family=duct，Form=rect，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：风管，用于环境/空气的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-314.json

### Task INT-A-315 · 壁炉

- **身份/当前阶段**：Family=fireplace，Form=electric，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：壁炉，用于环境/空气的独立可参数化模型，目标形态为 electric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-315.json

### Task INT-A-316 · 热泵

- **身份/当前阶段**：Family=heat_pump，Form=indoor，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：热泵，用于环境/空气的独立可参数化模型，目标形态为 indoor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-316.json

### Task INT-A-317 · 温控器

- **身份/当前阶段**：Family=thermostat，Form=wall，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：surface。本次目标不得与基线重复。
- **模型用途及关键结构**：温控器，用于环境/空气的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-317.json

### Task INT-A-318 · 地暖系统

- **身份/当前阶段**：Family=underfloor_heating，Form=heating_zone，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地暖系统，用于环境/空气的独立可参数化模型，目标形态为 heating_zone。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-318.json

### Task INT-A-319 · 通风格栅

- **身份/当前阶段**：Family=vent_grille，Form=round，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：通风格栅，用于环境/空气的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-319.json

### Task INT-A-320 · 出风口

- **身份/当前阶段**：Family=vent_register，Form=floor，类别=climate_air；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：出风口，用于环境/空气的独立可参数化模型，目标形态为 floor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-320.json

### Task INT-A-321 · 户外坐垫罩

- **身份/当前阶段**：Family=outdoor_cushion_cover，Form=single，类别=celebrations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外坐垫罩，用于活动/节庆的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：light_clearance_cm, wind_load, anchor_type, seasonal_installation, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-321.json

### Task INT-A-322 · 无障碍标识

- **身份/当前阶段**：Family=accessibility_sign，Form=floor，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：无障碍标识，用于出入/无障碍的独立可参数化模型，目标形态为 floor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-322.json

### Task INT-A-323 · 安全抓杆

- **身份/当前阶段**：Family=grab_bar，Form=straight，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：安全抓杆，用于出入/无障碍的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-323.json

### Task INT-A-324 · 扶手

- **身份/当前阶段**：Family=handrail，Form=guard，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：扶手，用于出入/无障碍的独立可参数化模型，目标形态为 guard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-324.json

### Task INT-A-325 · 平台升降机

- **身份/当前阶段**：Family=platform_lift，Form=incline，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：平台升降机，用于出入/无障碍的独立可参数化模型，目标形态为 incline。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-325.json

### Task INT-A-326 · 楼梯升降机

- **身份/当前阶段**：Family=stair_lift，Form=platform，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：楼梯升降机，用于出入/无障碍的独立可参数化模型，目标形态为 platform。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-326.json

### Task INT-A-327 · 楼梯防滑踏鼻

- **身份/当前阶段**：Family=stair_nosing，Form=straight，类别=circulation_accessibility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：楼梯防滑踏鼻，用于出入/无障碍的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-327.json

### Task INT-A-328 · 风铃

- **身份/当前阶段**：Family=decorative_wind_chime，Form=metal，类别=celebrations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：风铃，用于活动/节庆的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：light_clearance_cm, wind_load, anchor_type, seasonal_installation, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-328.json

### Task INT-A-329 · 花园旗帜

- **身份/当前阶段**：Family=garden_flag，Form=post，类别=celebrations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园旗帜，用于活动/节庆的独立可参数化模型，目标形态为 post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：light_clearance_cm, wind_load, anchor_type, seasonal_installation, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-329.json

### Task INT-A-330 · 花园雕塑

- **身份/当前阶段**：Family=garden_sculpture，Form=metal，类别=celebrations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园雕塑，用于活动/节庆的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：light_clearance_cm, wind_load, anchor_type, seasonal_installation, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-330.json

### Task INT-A-331 · 电动升降床

- **身份/当前阶段**：Family=adjustable_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电动升降床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-331.json

### Task INT-A-332 · 床裙

- **身份/当前阶段**：Family=bed_skirt，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床裙，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-332.json

### Task INT-A-333 · 床帐篷

- **身份/当前阶段**：Family=bed_tent，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床帐篷，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-333.json

### Task INT-A-334 · 折叠行军床

- **身份/当前阶段**：Family=camp_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：折叠行军床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-334.json

### Task INT-A-335 · 切斯特菲尔德沙发

- **身份/当前阶段**：Family=chesterfield_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：切斯特菲尔德沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-335.json

### Task INT-A-336 · 落地沙发

- **身份/当前阶段**：Family=floor_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：落地沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-336.json

### Task INT-A-337 · 折叠客床

- **身份/当前阶段**：Family=folding_guest_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：折叠客床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, travel_limit_deg, pivot_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-337.json

### Task INT-A-338 · 四柱床

- **身份/当前阶段**：Family=four_poster_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四柱床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-338.json

### Task INT-A-339 · 日式蒲团沙发

- **身份/当前阶段**：Family=futon_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：日式蒲团沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-339.json

### Task INT-A-340 · 游戏沙发

- **身份/当前阶段**：Family=gaming_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：游戏沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-340.json

### Task INT-A-341 · 壁床

- **身份/当前阶段**：Family=murphy_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：壁床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-341.json

### Task INT-A-342 · 电动躺椅沙发

- **身份/当前阶段**：Family=reclining_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电动躺椅沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-342.json

### Task INT-A-343 · 组合转角沙发

- **身份/当前阶段**：Family=sectional_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：组合转角沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-343.json

### Task INT-A-344 · 榻榻米床

- **身份/当前阶段**：Family=tatami_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：榻榻米床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-344.json

### Task INT-A-345 · 抽拉子床

- **身份/当前阶段**：Family=trundle_bed，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：抽拉子床，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-345.json

### Task INT-A-346 · 直臂沙发

- **身份/当前阶段**：Family=tuxedo_sofa，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：直臂沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-346.json

### Task INT-A-347 · 膝上桌

- **身份/当前阶段**：Family=lap_desk，Form=rect，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：膝上桌，用于茶几/边几的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-347.json

### Task INT-A-348 · 小型临时书桌

- **身份/当前阶段**：Family=occasional_desk，Form=rect，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：小型临时书桌，用于茶几/边几的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-348.json

### Task INT-A-349 · 建筑线性灯

- **身份/当前阶段**：Family=architectural_linear_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：建筑线性灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-349.json

### Task INT-A-350 · 书柜

- **身份/当前阶段**：Family=bookcase，Form=standard，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：书柜，用于收纳/柜体的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, glass_transmission, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-350.json

### Task INT-A-351 · 线形吸顶灯

- **身份/当前阶段**：Family=ceiling_light_bar，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：线形吸顶灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-351.json

### Task INT-A-352 · 顶棚储物平台

- **身份/当前阶段**：Family=ceiling_storage_platform，Form=freestanding，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：顶棚储物平台，用于收纳/柜体的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-352.json

### Task INT-A-353 · 衣柜抽屉内胆

- **身份/当前阶段**：Family=closet_drawer_insert，Form=standard，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：衣柜抽屉内胆，用于收纳/柜体的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-353.json

### Task INT-A-354 · 玄关高柜

- **身份/当前阶段**：Family=entryway_storage_tower，Form=freestanding，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：玄关高柜，用于收纳/柜体的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-354.json

### Task INT-A-355 · 吸顶灯

- **身份/当前阶段**：Family=flush_mount_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吸顶灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-355.json

### Task INT-A-356 · 车库门电机

- **身份/当前阶段**：Family=garage_door_opener，Form=single_panel，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：车库门电机，用于收纳/柜体的独立可参数化模型，目标形态为 single_panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-356.json

### Task INT-A-357 · 走廊地毯

- **身份/当前阶段**：Family=hallway_rug，Form=standard，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：走廊地毯，用于收纳/柜体的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-357.json

### Task INT-A-358 · 灯泡

- **身份/当前阶段**：Family=light_bulb，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灯泡，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-358.json

### Task INT-A-359 · 药品储物盒

- **身份/当前阶段**：Family=medicine_storage，Form=freestanding，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：药品储物盒，用于收纳/柜体的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-359.json

### Task INT-A-360 · 组合储物墙

- **身份/当前阶段**：Family=modular_storage_wall，Form=wall_mount，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：组合储物墙，用于收纳/柜体的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-360.json

### Task INT-A-361 · 感应灯

- **身份/当前阶段**：Family=motion_sensor_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：感应灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-361.json

### Task INT-A-362 · 小夜灯

- **身份/当前阶段**：Family=night_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：小夜灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-362.json

### Task INT-A-363 · 车库吊架

- **身份/当前阶段**：Family=overhead_storage_rack，Form=freestanding，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：车库吊架，用于收纳/柜体的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-363.json

### Task INT-A-364 · 吊灯

- **身份/当前阶段**：Family=pendant_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吊灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-364.json

### Task INT-A-365 · 画灯

- **身份/当前阶段**：Family=picture_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：画灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-365.json

### Task INT-A-366 · 抽拉收纳柜

- **身份/当前阶段**：Family=pullout_drawer_unit，Form=standard，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：抽拉收纳柜，用于收纳/柜体的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-366.json

### Task INT-A-367 · 阅读灯

- **身份/当前阶段**：Family=reading_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：阅读灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-367.json

### Task INT-A-368 · 灯带绳灯

- **身份/当前阶段**：Family=rope_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灯带绳灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-368.json

### Task INT-A-369 · 半吸顶灯

- **身份/当前阶段**：Family=semi_flush_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：半吸顶灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-369.json

### Task INT-A-370 · 太阳能步道灯

- **身份/当前阶段**：Family=solar_path_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：太阳能步道灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-370.json

### Task INT-A-371 · 便携作业照明灯

- **身份/当前阶段**：Family=task_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：便携作业照明灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-371.json

### Task INT-A-372 · 轨道灯

- **身份/当前阶段**：Family=track_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：轨道灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-372.json

### Task INT-A-373 · 橱柜底灯

- **身份/当前阶段**：Family=under_cabinet_light，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：橱柜底灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-373.json

### Task INT-A-374 · 蒸烤一体机

- **身份/当前阶段**：Family=combi_oven，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蒸烤一体机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-374.json

### Task INT-A-375 · 蒸箱

- **身份/当前阶段**：Family=steam_oven，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蒸箱，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-375.json

### Task INT-A-376 · 餐具抽屉

- **身份/当前阶段**：Family=cutlery_drawer，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐具抽屉，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-376.json

### Task INT-A-377 · 抽屉分隔件

- **身份/当前阶段**：Family=drawer_divider，Form=straight，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：抽屉分隔件，用于厨房/餐饮设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-377.json

### Task INT-A-378 · 厨余收集桶

- **身份/当前阶段**：Family=kitchen_compost_caddy，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：厨余收集桶，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-378.json

### Task INT-A-379 · 厨房底座

- **身份/当前阶段**：Family=kitchen_plinth，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房底座，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-379.json

### Task INT-A-380 · 吊锅架

- **身份/当前阶段**：Family=kitchen_pot_rack，Form=freestanding，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吊锅架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-380.json

### Task INT-A-381 · 厨房挂杆

- **身份/当前阶段**：Family=kitchen_rail，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：厨房挂杆，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-381.json

### Task INT-A-382 · 刀具抽屉内衬

- **身份/当前阶段**：Family=knife_drawer_insert，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：刀具抽屉内衬，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-382.json

### Task INT-A-383 · 水槽下整理架

- **身份/当前阶段**：Family=under_sink_organizer，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水槽下整理架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-383.json

### Task INT-A-384 · 床边收纳袋

- **身份/当前阶段**：Family=bedside_caddy，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床边收纳袋，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-384.json

### Task INT-A-385 · 床侧护栏

- **身份/当前阶段**：Family=bedside_rail，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床侧护栏，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-385.json

### Task INT-A-386 · 弹簧床底

- **身份/当前阶段**：Family=box_spring，Form=standard，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：弹簧床底，用于睡眠家具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-386.json

### Task INT-A-387 · 长排座椅

- **身份/当前阶段**：Family=church_pew，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：长排座椅，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-387.json

### Task INT-A-388 · 双人小沙发

- **身份/当前阶段**：Family=loveseat，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双人小沙发，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-388.json

### Task INT-A-389 · 双人长靠椅

- **身份/当前阶段**：Family=settee，Form=standard，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双人长靠椅，用于座椅/软包的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-389.json

### Task INT-A-390 · 桑拿香薰碗

- **身份/当前阶段**：Family=aromatherapy_sauna_bowl，Form=standard，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：桑拿香薰碗，用于卫浴/水暖的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-390.json

### Task INT-A-391 · 浴室镜灯

- **身份/当前阶段**：Family=bathroom_mirror_light，Form=wall_mount，类别=bath_plumbing；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：浴室镜灯，用于卫浴/水暖的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：陶瓷/金属主体、进出水口、活动把手和必要密封。真实壁厚、排水方向、支撑面/墙面锚点；禁止纯方块占位。
- **参数/编辑要求**：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm, width_cm, depth_cm, height_cm, fixture_finish_ref, plumbing_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、拉丝金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-391.json

### Task INT-A-392 · 套叠边几

- **身份/当前阶段**：Family=nesting_tables，Form=rect，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：套叠边几，用于茶几/边几的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-392.json

### Task INT-A-393 · 枝形吊灯

- **身份/当前阶段**：Family=chandelier，Form=standard，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：枝形吊灯，用于照明的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-393.json

### Task INT-A-394 · 应急手电

- **身份/当前阶段**：Family=emergency_torch，Form=standard，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：应急手电，用于照明的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-394.json

### Task INT-A-395 · 落地上照灯

- **身份/当前阶段**：Family=floor_uplighter，Form=single，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：落地上照灯，用于照明的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-395.json

### Task INT-A-396 · LED平板灯

- **身份/当前阶段**：Family=led_panel，Form=standard，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：LED平板灯，用于照明的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-396.json

### Task INT-A-397 · LED灯管

- **身份/当前阶段**：Family=led_tube，Form=standard，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：LED灯管，用于照明的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-397.json

### Task INT-A-398 · 床幔

- **身份/当前阶段**：Family=bed_canopy，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床幔，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-398.json

### Task INT-A-399 · 隔热手套

- **身份/当前阶段**：Family=oven_mitt，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：隔热手套，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-399.json

### Task INT-A-400 · 沙发套

- **身份/当前阶段**：Family=sofa_slipcover，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：沙发套，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-400.json
