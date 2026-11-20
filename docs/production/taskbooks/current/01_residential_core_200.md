# Interior Model Factory V3 · 第 1 批 · 200 个模型任务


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
| 1 | INT-A-001 | 床架底座 | bed_base/slatted | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 2 | INT-A-002 | 床侧栏 | bed_rail/safety | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 3 | INT-A-003 | 落地座椅 | floor_chair/meditation | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 4 | INT-A-004 | 吊床椅 | hammock_chair/stand | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 5 | INT-A-005 | 床头板 | headboard/panel | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 6 | INT-A-006 | 沙发床 | sofa_bed/clickclack | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 7 | INT-A-007 | 吧台桌 | bar_table/round | 餐桌 | top_width_cm, top_depth_cm, table_height_cm | Form注册+参数签收 |
| 8 | INT-A-008 | 高位餐桌 | counter_table/island | 餐桌 | top_width_cm, top_depth_cm, table_height_cm | Form注册+参数签收 |
| 9 | INT-A-009 | 野餐桌 | picnic_table/folding | 餐桌 | top_width_cm, top_depth_cm, table_height_cm | Form注册+参数签收 |
| 10 | INT-A-010 | 植物摆台 | plant_table/tiered | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 11 | INT-A-011 | 托盘桌 | tray_table/folding | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 12 | INT-A-012 | 车库储物柜 | garage_cabinet/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 13 | INT-A-013 | 泳池灯 | pool_light/submersible | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 14 | INT-A-014 | 鞋柜 | shoe_cabinet/tilt | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 15 | INT-A-015 | 滑雪装备架 | ski_storage/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 16 | INT-A-016 | 台阶灯 | step_light/surface | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 17 | INT-A-017 | 收纳长凳 | storage_bench/outdoor | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 18 | INT-A-018 | 方格收纳柜 | storage_cube/grid | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 19 | INT-A-019 | 架空储物平台 | storage_loft/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 20 | INT-A-020 | 线性灯带 | strip_light/linear | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 21 | INT-A-021 | 雨伞柜 | umbrella_cabinet/slim | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 22 | INT-A-022 | 洗碗机 | dishwasher/integrated | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 23 | INT-A-023 | 烤箱 | oven/built_in | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 24 | INT-A-024 | 冰箱 | refrigerator/built_in | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 25 | INT-A-025 | 懒人沙发 | beanbag/pear | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 26 | INT-A-026 | 贵妃榻 | chaise_longue/daybed | 座椅/软包 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 27 | INT-A-027 | 折叠床 | cot/folding | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 28 | INT-A-028 | 婴儿床 | crib/slatted | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 29 | INT-A-029 | 日间榻 | daybed/trundle | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 30 | INT-A-030 | 床垫 | mattress/double | 睡眠家具 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 31 | INT-A-031 | 早餐角卡座桌 | breakfast_nook/folding | 餐桌 | top_width_cm, top_depth_cm, table_height_cm | Form注册+参数签收 |
| 32 | INT-A-032 | 餐饮推车 | serving_cart/wheeled | 茶几/边几 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 33 | INT-A-033 | 自行车架 | bike_rack/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 34 | INT-A-034 | 天花射灯 | ceiling_spot/track | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 35 | INT-A-035 | 车库充电墙盒 | charging_wallbox/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 36 | INT-A-036 | 衣帽间系统 | closet_system/walk_in | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 37 | INT-A-037 | 书桌上柜 | desk_hutch/wall | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 38 | INT-A-038 | 书桌台灯 | desk_lamp/rigid | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 39 | INT-A-039 | 绘图桌 | drawing_table/tilting | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 40 | INT-A-040 | 门厅地垫系统 | entry_mat_system/surface | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 41 | INT-A-041 | 玄关组合柜 | entryway_unit/cabinet_mirror | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 42 | INT-A-042 | 健身凳 | fitness_bench/flat | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 43 | INT-A-043 | 庭院矮柱灯 | garden_bollard/tall | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 44 | INT-A-044 | 门厅条桌 | hallway_console/slim | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 45 | INT-A-045 | 梯子架 | ladder_rack/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 46 | INT-A-046 | 储物更衣柜 | locker/multi | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 47 | INT-A-047 | 邮件分拣架 | mail_sorter/wall | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 48 | INT-A-048 | 电视柜 | media_console/wall_unit | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 49 | INT-A-049 | 办公椅 | office_chair/task | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 50 | INT-A-050 | 停车止挡 | parking_stop/rubber | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 51 | INT-A-051 | 工具孔板 | pegboard/wall | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 52 | INT-A-052 | 鞋架 | shoe_rack/slanted | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 53 | INT-A-053 | 轮胎架 | tire_rack/stack | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 54 | INT-A-054 | 工具箱柜 | tool_chest/stacked | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 55 | INT-A-055 | 家务推车 | utility_cart/wheeled | 收纳/柜体 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 56 | INT-A-056 | 简易车辆遮棚 | vehicle_shelter/garage | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 57 | INT-A-057 | 墙面钥匙板 | wall_key_panel/tray | 收纳/柜体 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 58 | INT-A-058 | 洗墙灯 | wall_washer/spot | 照明 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 59 | INT-A-059 | 工作台 | workbench/wood | 收纳/柜体 | tool_load_kg, storage_clearance_cm, vehicle_clearance_cm | Form注册+参数签收 |
| 60 | INT-A-060 | 办公工作台 | workbench_desk/portable | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 61 | INT-A-061 | 床品织物 | bed_linen/duvet_cover | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 62 | INT-A-062 | 户外靠垫 | outdoor_cushion/bench | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 63 | INT-A-063 | 空气炸锅 | air_fryer/oven_style | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 64 | INT-A-064 | 空气净化器 | air_purifier/tower | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 65 | INT-A-065 | 清洁刷架 | brush_storage/wall | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 66 | INT-A-066 | 咖啡机 | coffee_machine/espresso | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 67 | INT-A-067 | 灶具 | cooktop/induction | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 68 | INT-A-068 | 除湿器 | dehumidifier/portable | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 69 | INT-A-069 | 洗涤剂架 | detergent_shelf/wall | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 70 | INT-A-070 | 烘干机 | dryer/heat_pump | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 71 | INT-A-071 | 电风扇 | fan/tower | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 72 | INT-A-072 | 冷冻柜 | freezer/upright | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 73 | INT-A-073 | 加湿器 | humidifier/ultrasonic | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 74 | INT-A-074 | 电热水壶 | kettle/stovetop | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 75 | INT-A-075 | 洗衣房柜 | laundry_cabinet/tall | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 76 | INT-A-076 | 微波炉 | microwave/counter | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 77 | INT-A-077 | 烤面包机 | toaster/two_slot | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 78 | INT-A-078 | 家务层架 | utility_shelf/modular | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 79 | INT-A-079 | 吸尘器 | vacuum/stick | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 80 | INT-A-080 | 洗衣机 | washing_machine/top_load | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 81 | INT-A-081 | 家务洗涤盆 | washing_utility_sink/wall | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 82 | INT-A-082 | 饮水机 | water_dispenser/counter | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 83 | INT-A-083 | 电视 | tv/stand | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 84 | INT-A-084 | 阳台架 | balcony_shelf/wall | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 85 | INT-A-085 | 阳台桌 | balcony_table/half_round | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 86 | INT-A-086 | 花园长凳 | garden_bench/backrest | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 87 | INT-A-087 | 户外椅 | garden_chair/folding | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 88 | INT-A-088 | 花园火盆 | garden_fire_bowl/round | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 89 | INT-A-089 | 花园种植箱 | garden_planter/round | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 90 | INT-A-090 | 户外沙发 | garden_sofa/modular | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 91 | INT-A-091 | 户外储物箱 | garden_storage_box/large | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 92 | INT-A-092 | 户外桌 | garden_table/bistro | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 93 | INT-A-093 | 水管收纳柜 | hose_cabinet/wall | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 94 | INT-A-094 | 户外地毯 | outdoor_rug/round | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 95 | INT-A-095 | 室外淋浴 | outdoor_shower/wall | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 96 | INT-A-096 | 户外收纳柜 | outdoor_storage/cabinet | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 97 | INT-A-097 | 植物架 | plant_stand/tiered | 绿植/花艺 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 98 | INT-A-098 | 种植箱 | planter/raised_bed | 绿植/花艺 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 99 | INT-A-099 | 绘画桌 | art_table/paint | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 100 | INT-A-100 | 桌游桌 | board_game_table/folding | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 101 | INT-A-101 | 婴儿换尿布台 | changing_table/foldaway | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 102 | INT-A-102 | 儿童床 | child_bed/toddler | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 103 | INT-A-103 | 儿童书桌 | children_desk/play | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 104 | INT-A-104 | 装饰碗 | decorative_bowl/shallow | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 105 | INT-A-105 | 电竞椅 | gaming_chair/racing | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 106 | INT-A-106 | 宠物床 | pet_bed/round | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 107 | INT-A-107 | 宠物门 | pet_door/door | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 108 | INT-A-108 | 缝纫柜 | sewing_cabinet/storage | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 109 | INT-A-109 | 收纳整理器 | storage_organizer/stackable | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 110 | INT-A-110 | 玩具收纳架 | toy_storage/modular | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 111 | INT-A-111 | 水果碗 | fruit_bowl/pedestal | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 112 | INT-A-112 | 桌面花瓶 | vase_table/centerpiece | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 113 | INT-A-113 | 平衡球 | balance_ball/half | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 114 | INT-A-114 | 拳击沙袋 | boxing_bag/stand | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 115 | INT-A-115 | 电脑键盘 | computer_keyboard/full | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 116 | INT-A-116 | 电脑工位 | computer_station/dual_monitor | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 117 | INT-A-117 | 电脑机箱 | cpu_tower/mini | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 118 | INT-A-118 | 文件托盘 | document_tray/stacked | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 119 | INT-A-119 | 哑铃架 | dumbbell_rack/vertical | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 120 | INT-A-120 | 健身车 | exercise_bike/upright | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 121 | INT-A-121 | 健身垫 | exercise_mat/yoga | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 122 | INT-A-122 | 家庭攀岩墙 | home_climbing_wall/hold_grid | 办公/工作台 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 123 | INT-A-123 | 键盘托架 | keyboard_tray/sliding | 办公/工作台 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 124 | INT-A-124 | 显示器 | monitor/flat | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 125 | INT-A-125 | 显示器臂架 | monitor_arm/dual | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 126 | INT-A-126 | 鼠标垫 | mouse_pad/large | 办公/工作台 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 127 | INT-A-127 | 窗帘百叶 | blind/venetian | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 128 | INT-A-128 | 天幕织物 | canopy_fabric/shade_sail | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 129 | INT-A-129 | 蚊帐 | mosquito_net/bed | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 130 | INT-A-130 | 软隔断布 | screen_fabric/zip_track | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 131 | INT-A-131 | 家具软包罩 | upholstery_cover/sofa | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 132 | INT-A-132 | 空气压缩机 | air_compressor/trolley | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 133 | INT-A-133 | 水桶 | bucket/round | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 134 | INT-A-134 | 清洁柜 | cleaning_closet/utility | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 135 | INT-A-135 | 晾衣架 | drying_rack/folding | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 136 | INT-A-136 | 折叠梯 | folding_ladder/multi | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 137 | INT-A-137 | 衣物折叠台 | folding_station/drop_leaf | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 138 | INT-A-138 | 水管卷盘 | hose_reel/wheeled | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 139 | INT-A-139 | 熨衣板 | ironing_board/pullout | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 140 | INT-A-140 | 洗衣篮 | laundry_basket/round | 家政/清洁 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 141 | INT-A-141 | 拖把挂架 | mop_holder/wall | 家政/清洁 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 142 | INT-A-142 | 监控摄像头 | camera_security/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 143 | INT-A-143 | 画布装饰画 | canvas_art/panoramic | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 144 | INT-A-144 | 充电站 | charging_station/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 145 | INT-A-145 | 装饰屏风 | decorative_screen/folding | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 146 | INT-A-146 | 家庭音箱 | home_speaker/bookshelf | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 147 | INT-A-147 | 对讲机 | intercom/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 148 | INT-A-148 | 网络机柜 | network_rack/tall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 149 | INT-A-149 | 软木公告板 | pinboard/fabric | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 150 | INT-A-150 | 投影机 | projector/tabletop | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 151 | INT-A-151 | 投影幕布 | projector_screen/motorized | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 152 | INT-A-152 | 路由器 | router/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 153 | INT-A-153 | 智能家庭中枢 | smart_hub/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 154 | INT-A-154 | 智能开关 | smart_switch/wall | 影音/智能设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 155 | INT-A-155 | 挂钟 | wall_clock/square | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 156 | INT-A-156 | 墙面雕塑 | wall_sculpture/wood | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 157 | INT-A-157 | 墙面挂毯 | wall_tapestry/woven | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 158 | INT-A-158 | 白板 | whiteboard/wall | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 159 | INT-A-159 | 自行车棚 | bicycle_shelter/large | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 160 | INT-A-160 | 晾衣绳 | clothesline/wall_retractable | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 161 | INT-A-161 | 堆肥箱 | compost_bin/tumbler | 户外/园林 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 162 | INT-A-162 | 园艺推车 | garden_cart/wheelbarrow | 户外/园林 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 163 | INT-A-163 | 吊篮 | hanging_basket/round | 绿植/花艺 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 164 | INT-A-164 | 育苗盘 | seedling_tray/mini_greenhouse | 绿植/花艺 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 165 | INT-A-165 | 门锁 | door_lock/mechanical | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 166 | INT-A-166 | 应急照明 | emergency_light/wall | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 167 | INT-A-167 | 急救柜 | first_aid_cabinet/wall | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 168 | INT-A-168 | 窗户防护栏 | window_guard/removable | 安防 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 169 | INT-A-169 | 儿童安全门 | baby_gate/stair | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 170 | INT-A-170 | 篮球架 | basketball_hoop/wall | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 171 | INT-A-171 | 猫爬架 | cat_tree/post | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 172 | INT-A-172 | 衣钩 | coat_hook/rail | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 173 | INT-A-173 | 手工推车 | craft_cart/stacked | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 174 | INT-A-174 | 装饰收纳盒 | decorative_box/round | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 175 | INT-A-175 | 香薰机 | diffuser/reed | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 176 | INT-A-176 | 犬舍 | dog_house/insulated | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 177 | INT-A-177 | 架子鼓 | drum_kit/electric | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 178 | INT-A-178 | 画架 | easel/table | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 179 | INT-A-179 | 装饰摆件 | figurine/small | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 180 | INT-A-180 | 足球门 | football_goal/portable | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 181 | INT-A-181 | 花园游戏器具 | garden_game/giant_chess | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 182 | INT-A-182 | 吉他架 | guitar_stand/wall | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 183 | INT-A-183 | 儿童高脚餐椅 | highchair/convertible | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 184 | INT-A-184 | 香炉 | incense_holder/metal | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 185 | INT-A-185 | 钥匙挂架 | key_holder/wall | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 186 | INT-A-186 | 键盘乐器架 | keyboard_stand/Z_frame | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 187 | INT-A-187 | 杂志架 | magazine_rack/wall | 陈设/配件 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 188 | INT-A-188 | 模型展示柜 | model_display/shelf | 陈设/配件 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 189 | INT-A-189 | 户外攀爬架 | outdoor_climbing_frame/wood | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 190 | INT-A-190 | 室外乒乓球桌 | outdoor_pingpong/foldable | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 191 | INT-A-191 | 宠物箱 | pet_crate/wire | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 192 | INT-A-192 | 宠物喂食器 | pet_feeder/double | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 193 | INT-A-193 | 猫砂盆 | pet_litter_box/covered | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 194 | INT-A-194 | 宠物坡道 | pet_ramp/folding | 儿童/宠物 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 195 | INT-A-195 | 宠物活动围栏 | pet_run/enclosed | 儿童/宠物 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 196 | INT-A-196 | 杯垫 | coaster/square | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 197 | INT-A-197 | 法压壶 | coffee_press/french_press | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 198 | INT-A-198 | 刀叉餐具套装 | cutlery_set/serving | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 199 | INT-A-199 | 刀座 | knife_block/wood | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 200 | INT-A-200 | 餐巾架 | napkin_holder/stand | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |

## 五、200 个逐项制作与出厂审核任务

### Task INT-A-001 · 床架底座

- **V3 专项验收**：床架底座重点：床板条数量、单根宽与净距、中梁和支脚、床头板是否另一个 Family、每种床长床宽变体的承托面结构都要实测。明确其 slatted Form 与已发布 adjustable Form 的几何差异。
**新增床架专项硬条件**：先注册 bed_base/slatted；说明床头板是集成部件还是独立 Family；实测排骨条数量和净距、中央梁、支脚和参数变化后的承托面。不满足 BLOCKED_NO_BUILD。

- **身份/当前阶段**：Family=bed_base，Form=slatted，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：adjustable。本次目标不得与基线重复。
- **模型用途及关键结构**：床架底座，用于睡眠家具的独立可参数化模型，目标形态为 slatted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-001.json

### Task INT-A-002 · 床侧栏

- **V3 专项验收**：床侧栏重点：只有数字可视化用途且未经认证不得冒充真实防跌落保护；必须声明适用床型/人群、完整宿主安装、相对位置、所有开口/床体接口净距，特别复核上传样本约 19.15cm 的两处间距。风险审核需独立完成。
**新增床侧栏专项硬条件**：先注册 bed_rail/safety；提交 risk_profile.json，明确用途、适用用户和床型、安装宿主锚点、护栏所有开口与床边组合净距；约 19.15 cm 样本间距需要复测。不能以 GLB 外观证明真实安全认证。不满足 BLOCKED_NO_BUILD。

- **身份/当前阶段**：Family=bed_rail，Form=safety，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：decorative。本次目标不得与基线重复。
- **模型用途及关键结构**：床侧栏，用于睡眠家具的独立可参数化模型，目标形态为 safety。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-002.json

### Task INT-A-003 · 落地座椅

- **身份/当前阶段**：Family=floor_chair，Form=meditation，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：foldable。本次目标不得与基线重复。
- **模型用途及关键结构**：落地座椅，用于座椅/软包的独立可参数化模型，目标形态为 meditation。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-003.json

### Task INT-A-004 · 吊床椅

- **身份/当前阶段**：Family=hammock_chair，Form=stand，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吊床椅，用于座椅/软包的独立可参数化模型，目标形态为 stand。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-004.json

### Task INT-A-005 · 床头板

- **身份/当前阶段**：Family=headboard，Form=panel，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：床头板，用于睡眠家具的独立可参数化模型，目标形态为 panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-005.json

### Task INT-A-006 · 沙发床

- **身份/当前阶段**：Family=sofa_bed，Form=clickclack，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：沙发床，用于睡眠家具的独立可参数化模型，目标形态为 clickclack。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-006.json

### Task INT-A-007 · 吧台桌

- **身份/当前阶段**：Family=bar_table，Form=round，类别=dining_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：吧台桌，用于餐桌的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：桌面、桌边、支架/桌脚、横撑、连接结构。桌高、腿部容纳空间、桌边倒角、桌面平整度；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-007.json

### Task INT-A-008 · 高位餐桌

- **身份/当前阶段**：Family=counter_table，Form=island，类别=dining_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：straight。本次目标不得与基线重复。
- **模型用途及关键结构**：高位餐桌，用于餐桌的独立可参数化模型，目标形态为 island。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：桌面、桌边、支架/桌脚、横撑、连接结构。桌高、腿部容纳空间、桌边倒角、桌面平整度；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-008.json

### Task INT-A-009 · 野餐桌

- **身份/当前阶段**：Family=picnic_table，Form=folding，类别=dining_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：integrated_bench。本次目标不得与基线重复。
- **模型用途及关键结构**：野餐桌，用于餐桌的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：桌面、桌边、支架/桌脚、横撑、连接结构。桌高、腿部容纳空间、桌边倒角、桌面平整度；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-009.json

### Task INT-A-010 · 植物摆台

- **身份/当前阶段**：Family=plant_table，Form=tiered，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：植物摆台，用于茶几/边几的独立可参数化模型，目标形态为 tiered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-010.json

### Task INT-A-011 · 托盘桌

- **身份/当前阶段**：Family=tray_table，Form=folding，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：removable_tray。本次目标不得与基线重复。
- **模型用途及关键结构**：托盘桌，用于茶几/边几的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-011.json

### Task INT-A-012 · 车库储物柜

- **身份/当前阶段**：Family=garage_cabinet，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：tall。本次目标不得与基线重复。
- **模型用途及关键结构**：车库储物柜，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-012.json

### Task INT-A-013 · 泳池灯

- **身份/当前阶段**：Family=pool_light，Form=submersible，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：recessed。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池灯，用于照明的独立可参数化模型，目标形态为 submersible。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-013.json

### Task INT-A-014 · 鞋柜

- **身份/当前阶段**：Family=shoe_cabinet，Form=tilt，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：bench。本次目标不得与基线重复。
- **模型用途及关键结构**：鞋柜，用于收纳/柜体的独立可参数化模型，目标形态为 tilt。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-014.json

### Task INT-A-015 · 滑雪装备架

- **身份/当前阶段**：Family=ski_storage，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rack。本次目标不得与基线重复。
- **模型用途及关键结构**：滑雪装备架，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-015.json

### Task INT-A-016 · 台阶灯

- **身份/当前阶段**：Family=step_light，Form=surface，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：recessed。本次目标不得与基线重复。
- **模型用途及关键结构**：台阶灯，用于照明的独立可参数化模型，目标形态为 surface。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-016.json

### Task INT-A-017 · 收纳长凳

- **身份/当前阶段**：Family=storage_bench，Form=outdoor，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：entry。本次目标不得与基线重复。
- **模型用途及关键结构**：收纳长凳，用于收纳/柜体的独立可参数化模型，目标形态为 outdoor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-017.json

### Task INT-A-018 · 方格收纳柜

- **身份/当前阶段**：Family=storage_cube，Form=grid，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：方格收纳柜，用于收纳/柜体的独立可参数化模型，目标形态为 grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-018.json

### Task INT-A-019 · 架空储物平台

- **身份/当前阶段**：Family=storage_loft，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：架空储物平台，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-019.json

### Task INT-A-020 · 线性灯带

- **身份/当前阶段**：Family=strip_light，Form=linear，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cove。本次目标不得与基线重复。
- **模型用途及关键结构**：线性灯带，用于照明的独立可参数化模型，目标形态为 linear。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-020.json

### Task INT-A-021 · 雨伞柜

- **身份/当前阶段**：Family=umbrella_cabinet，Form=slim，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：open。本次目标不得与基线重复。
- **模型用途及关键结构**：雨伞柜，用于收纳/柜体的独立可参数化模型，目标形态为 slim。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-021.json

### Task INT-A-022 · 洗碗机

- **身份/当前阶段**：Family=dishwasher，Form=integrated，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：洗碗机，用于电器/设备的独立可参数化模型，目标形态为 integrated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-022.json

### Task INT-A-023 · 烤箱

- **身份/当前阶段**：Family=oven，Form=built_in，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：烤箱，用于电器/设备的独立可参数化模型，目标形态为 built_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-023.json

### Task INT-A-024 · 冰箱

- **身份/当前阶段**：Family=refrigerator，Form=built_in，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：冰箱，用于电器/设备的独立可参数化模型，目标形态为 built_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-024.json

### Task INT-A-025 · 懒人沙发

- **身份/当前阶段**：Family=beanbag，Form=pear，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：懒人沙发，用于座椅/软包的独立可参数化模型，目标形态为 pear。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-025.json

### Task INT-A-026 · 贵妃榻

- **身份/当前阶段**：Family=chaise_longue，Form=daybed，类别=seating；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：贵妃榻，用于座椅/软包的独立可参数化模型，目标形态为 daybed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-026.json

### Task INT-A-027 · 折叠床

- **身份/当前阶段**：Family=cot，Form=folding，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：camp。本次目标不得与基线重复。
- **模型用途及关键结构**：折叠床，用于睡眠家具的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-027.json

### Task INT-A-028 · 婴儿床

- **身份/当前阶段**：Family=crib，Form=slatted，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：convertible。本次目标不得与基线重复。
- **模型用途及关键结构**：婴儿床，用于睡眠家具的独立可参数化模型，目标形态为 slatted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-028.json

### Task INT-A-029 · 日间榻

- **身份/当前阶段**：Family=daybed，Form=trundle，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：日间榻，用于睡眠家具的独立可参数化模型，目标形态为 trundle。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-029.json

### Task INT-A-030 · 床垫

- **身份/当前阶段**：Family=mattress，Form=double，类别=sleeping；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：床垫，用于睡眠家具的独立可参数化模型，目标形态为 double。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-030.json

### Task INT-A-031 · 早餐角卡座桌

- **身份/当前阶段**：Family=breakfast_nook，Form=folding，类别=dining_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：早餐角卡座桌，用于餐桌的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：桌面、桌边、支架/桌脚、横撑、连接结构。桌高、腿部容纳空间、桌边倒角、桌面平整度；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-031.json

### Task INT-A-032 · 餐饮推车

- **身份/当前阶段**：Family=serving_cart，Form=wheeled，类别=occasional_tables；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：two_tier。本次目标不得与基线重复。
- **模型用途及关键结构**：餐饮推车，用于茶几/边几的独立可参数化模型，目标形态为 wheeled。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-032.json

### Task INT-A-033 · 自行车架

- **身份/当前阶段**：Family=bike_rack，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：自行车架，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-033.json

### Task INT-A-034 · 天花射灯

- **身份/当前阶段**：Family=ceiling_spot，Form=track，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：天花射灯，用于照明的独立可参数化模型，目标形态为 track。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-034.json

### Task INT-A-035 · 车库充电墙盒

- **身份/当前阶段**：Family=charging_wallbox，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：pedestal。本次目标不得与基线重复。
- **模型用途及关键结构**：车库充电墙盒，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-035.json

### Task INT-A-036 · 衣帽间系统

- **身份/当前阶段**：Family=closet_system，Form=walk_in，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rail_shelf。本次目标不得与基线重复。
- **模型用途及关键结构**：衣帽间系统，用于收纳/柜体的独立可参数化模型，目标形态为 walk_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-036.json

### Task INT-A-037 · 书桌上柜

- **身份/当前阶段**：Family=desk_hutch，Form=wall，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：shelf。本次目标不得与基线重复。
- **模型用途及关键结构**：书桌上柜，用于办公/工作台的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-037.json

### Task INT-A-038 · 书桌台灯

- **身份/当前阶段**：Family=desk_lamp，Form=rigid，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：gooseneck。本次目标不得与基线重复。
- **模型用途及关键结构**：书桌台灯，用于办公/工作台的独立可参数化模型，目标形态为 rigid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-038.json

### Task INT-A-039 · 绘图桌

- **身份/当前阶段**：Family=drawing_table，Form=tilting，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：绘图桌，用于办公/工作台的独立可参数化模型，目标形态为 tilting。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-039.json

### Task INT-A-040 · 门厅地垫系统

- **身份/当前阶段**：Family=entry_mat_system，Form=surface，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：recessed。本次目标不得与基线重复。
- **模型用途及关键结构**：门厅地垫系统，用于收纳/柜体的独立可参数化模型，目标形态为 surface。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-040.json

### Task INT-A-041 · 玄关组合柜

- **身份/当前阶段**：Family=entryway_unit，Form=cabinet_mirror，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：bench_hooks。本次目标不得与基线重复。
- **模型用途及关键结构**：玄关组合柜，用于收纳/柜体的独立可参数化模型，目标形态为 cabinet_mirror。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-041.json

### Task INT-A-042 · 健身凳

- **身份/当前阶段**：Family=fitness_bench，Form=flat，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：adjustable。本次目标不得与基线重复。
- **模型用途及关键结构**：健身凳，用于办公/工作台的独立可参数化模型，目标形态为 flat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-042.json

### Task INT-A-043 · 庭院矮柱灯

- **身份/当前阶段**：Family=garden_bollard，Form=tall，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：short。本次目标不得与基线重复。
- **模型用途及关键结构**：庭院矮柱灯，用于照明的独立可参数化模型，目标形态为 tall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-043.json

### Task INT-A-044 · 门厅条桌

- **身份/当前阶段**：Family=hallway_console，Form=slim，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floating。本次目标不得与基线重复。
- **模型用途及关键结构**：门厅条桌，用于收纳/柜体的独立可参数化模型，目标形态为 slim。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-044.json

### Task INT-A-045 · 梯子架

- **身份/当前阶段**：Family=ladder_rack，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：梯子架，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-045.json

### Task INT-A-046 · 储物更衣柜

- **身份/当前阶段**：Family=locker，Form=multi，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：储物更衣柜，用于收纳/柜体的独立可参数化模型，目标形态为 multi。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-046.json

### Task INT-A-047 · 邮件分拣架

- **身份/当前阶段**：Family=mail_sorter，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：tabletop。本次目标不得与基线重复。
- **模型用途及关键结构**：邮件分拣架，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-047.json

### Task INT-A-048 · 电视柜

- **身份/当前阶段**：Family=media_console，Form=wall_unit，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：low。本次目标不得与基线重复。
- **模型用途及关键结构**：电视柜，用于收纳/柜体的独立可参数化模型，目标形态为 wall_unit。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-048.json

### Task INT-A-049 · 办公椅

- **身份/当前阶段**：Family=office_chair，Form=task，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ergonomic。本次目标不得与基线重复。
- **模型用途及关键结构**：办公椅，用于办公/工作台的独立可参数化模型，目标形态为 task。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-049.json

### Task INT-A-050 · 停车止挡

- **身份/当前阶段**：Family=parking_stop，Form=rubber，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：concrete。本次目标不得与基线重复。
- **模型用途及关键结构**：停车止挡，用于收纳/柜体的独立可参数化模型，目标形态为 rubber。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-050.json

### Task INT-A-051 · 工具孔板

- **身份/当前阶段**：Family=pegboard，Form=wall，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：工具孔板，用于收纳/柜体的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-051.json

### Task INT-A-052 · 鞋架

- **身份/当前阶段**：Family=shoe_rack，Form=slanted，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：shelf。本次目标不得与基线重复。
- **模型用途及关键结构**：鞋架，用于收纳/柜体的独立可参数化模型，目标形态为 slanted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-052.json

### Task INT-A-053 · 轮胎架

- **身份/当前阶段**：Family=tire_rack，Form=stack，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：four_wheel。本次目标不得与基线重复。
- **模型用途及关键结构**：轮胎架，用于收纳/柜体的独立可参数化模型，目标形态为 stack。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-053.json

### Task INT-A-054 · 工具箱柜

- **身份/当前阶段**：Family=tool_chest，Form=stacked，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：roller。本次目标不得与基线重复。
- **模型用途及关键结构**：工具箱柜，用于收纳/柜体的独立可参数化模型，目标形态为 stacked。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-054.json

### Task INT-A-055 · 家务推车

- **身份/当前阶段**：Family=utility_cart，Form=wheeled，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：three_tier。本次目标不得与基线重复。
- **模型用途及关键结构**：家务推车，用于收纳/柜体的独立可参数化模型，目标形态为 wheeled。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-055.json

### Task INT-A-056 · 简易车辆遮棚

- **身份/当前阶段**：Family=vehicle_shelter，Form=garage，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：carport。本次目标不得与基线重复。
- **模型用途及关键结构**：简易车辆遮棚，用于收纳/柜体的独立可参数化模型，目标形态为 garage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-056.json

### Task INT-A-057 · 墙面钥匙板

- **身份/当前阶段**：Family=wall_key_panel，Form=tray，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：hooks。本次目标不得与基线重复。
- **模型用途及关键结构**：墙面钥匙板，用于收纳/柜体的独立可参数化模型，目标形态为 tray。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-057.json

### Task INT-A-058 · 洗墙灯

- **身份/当前阶段**：Family=wall_washer，Form=spot，类别=lighting；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：linear。本次目标不得与基线重复。
- **模型用途及关键结构**：洗墙灯，用于照明的独立可参数化模型，目标形态为 spot。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-058.json

### Task INT-A-059 · 工作台

- **身份/当前阶段**：Family=workbench，Form=wood，类别=storage；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：metal。本次目标不得与基线重复。
- **模型用途及关键结构**：工作台，用于收纳/柜体的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm, width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-059.json

### Task INT-A-060 · 办公工作台

- **身份/当前阶段**：Family=workbench_desk，Form=portable，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：办公工作台，用于办公/工作台的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm 等 14 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-060.json

### Task INT-A-061 · 床品织物

- **身份/当前阶段**：Family=bed_linen，Form=duvet_cover，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床品织物，用于软装/纺织的独立可参数化模型，目标形态为 duvet_cover。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-061.json

### Task INT-A-062 · 户外靠垫

- **身份/当前阶段**：Family=outdoor_cushion，Form=bench，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外靠垫，用于软装/纺织的独立可参数化模型，目标形态为 bench。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-062.json

### Task INT-A-063 · 空气炸锅

- **身份/当前阶段**：Family=air_fryer，Form=oven_style，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：basket。本次目标不得与基线重复。
- **模型用途及关键结构**：空气炸锅，用于电器/设备的独立可参数化模型，目标形态为 oven_style。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-063.json

### Task INT-A-064 · 空气净化器

- **身份/当前阶段**：Family=air_purifier，Form=tower，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：box。本次目标不得与基线重复。
- **模型用途及关键结构**：空气净化器，用于电器/设备的独立可参数化模型，目标形态为 tower。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-064.json

### Task INT-A-065 · 清洁刷架

- **身份/当前阶段**：Family=brush_storage，Form=wall，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cart。本次目标不得与基线重复。
- **模型用途及关键结构**：清洁刷架，用于家政/清洁的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-065.json

### Task INT-A-066 · 咖啡机

- **身份/当前阶段**：Family=coffee_machine，Form=espresso，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：drip。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡机，用于电器/设备的独立可参数化模型，目标形态为 espresso。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-066.json

### Task INT-A-067 · 灶具

- **身份/当前阶段**：Family=cooktop，Form=induction，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：electric。本次目标不得与基线重复。
- **模型用途及关键结构**：灶具，用于电器/设备的独立可参数化模型，目标形态为 induction。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-067.json

### Task INT-A-068 · 除湿器

- **身份/当前阶段**：Family=dehumidifier，Form=portable，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ducted。本次目标不得与基线重复。
- **模型用途及关键结构**：除湿器，用于电器/设备的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-068.json

### Task INT-A-069 · 洗涤剂架

- **身份/当前阶段**：Family=detergent_shelf，Form=wall，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：under_sink。本次目标不得与基线重复。
- **模型用途及关键结构**：洗涤剂架，用于家政/清洁的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-069.json

### Task INT-A-070 · 烘干机

- **身份/当前阶段**：Family=dryer，Form=heat_pump，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：front_load。本次目标不得与基线重复。
- **模型用途及关键结构**：烘干机，用于电器/设备的独立可参数化模型，目标形态为 heat_pump。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-070.json

### Task INT-A-071 · 电风扇

- **身份/当前阶段**：Family=fan，Form=tower，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：电风扇，用于电器/设备的独立可参数化模型，目标形态为 tower。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-071.json

### Task INT-A-072 · 冷冻柜

- **身份/当前阶段**：Family=freezer，Form=upright，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：chest。本次目标不得与基线重复。
- **模型用途及关键结构**：冷冻柜，用于电器/设备的独立可参数化模型，目标形态为 upright。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-072.json

### Task INT-A-073 · 加湿器

- **身份/当前阶段**：Family=humidifier，Form=ultrasonic，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：evaporative。本次目标不得与基线重复。
- **模型用途及关键结构**：加湿器，用于电器/设备的独立可参数化模型，目标形态为 ultrasonic。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-073.json

### Task INT-A-074 · 电热水壶

- **身份/当前阶段**：Family=kettle，Form=stovetop，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：electric。本次目标不得与基线重复。
- **模型用途及关键结构**：电热水壶，用于电器/设备的独立可参数化模型，目标形态为 stovetop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-074.json

### Task INT-A-075 · 洗衣房柜

- **身份/当前阶段**：Family=laundry_cabinet，Form=tall，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：base。本次目标不得与基线重复。
- **模型用途及关键结构**：洗衣房柜，用于家政/清洁的独立可参数化模型，目标形态为 tall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-075.json

### Task INT-A-076 · 微波炉

- **身份/当前阶段**：Family=microwave，Form=counter，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：built_in。本次目标不得与基线重复。
- **模型用途及关键结构**：微波炉，用于电器/设备的独立可参数化模型，目标形态为 counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-076.json

### Task INT-A-077 · 烤面包机

- **身份/当前阶段**：Family=toaster，Form=two_slot，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：four_slot。本次目标不得与基线重复。
- **模型用途及关键结构**：烤面包机，用于电器/设备的独立可参数化模型，目标形态为 two_slot。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-077.json

### Task INT-A-078 · 家务层架

- **身份/当前阶段**：Family=utility_shelf，Form=modular，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：heavy_duty。本次目标不得与基线重复。
- **模型用途及关键结构**：家务层架，用于家政/清洁的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-078.json

### Task INT-A-079 · 吸尘器

- **身份/当前阶段**：Family=vacuum，Form=stick，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cylinder。本次目标不得与基线重复。
- **模型用途及关键结构**：吸尘器，用于电器/设备的独立可参数化模型，目标形态为 stick。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-079.json

### Task INT-A-080 · 洗衣机

- **身份/当前阶段**：Family=washing_machine，Form=top_load，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：front_load。本次目标不得与基线重复。
- **模型用途及关键结构**：洗衣机，用于电器/设备的独立可参数化模型，目标形态为 top_load。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-080.json

### Task INT-A-081 · 家务洗涤盆

- **身份/当前阶段**：Family=washing_utility_sink，Form=wall，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：家务洗涤盆，用于家政/清洁的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-081.json

### Task INT-A-082 · 饮水机

- **身份/当前阶段**：Family=water_dispenser，Form=counter，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：饮水机，用于电器/设备的独立可参数化模型，目标形态为 counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-082.json

### Task INT-A-083 · 电视

- **身份/当前阶段**：Family=tv，Form=stand，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：wall_mount。本次目标不得与基线重复。
- **模型用途及关键结构**：电视，用于影音/智能设备的独立可参数化模型，目标形态为 stand。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-083.json

### Task INT-A-084 · 阳台架

- **身份/当前阶段**：Family=balcony_shelf，Form=wall，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：free。本次目标不得与基线重复。
- **模型用途及关键结构**：阳台架，用于户外/园林的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-084.json

### Task INT-A-085 · 阳台桌

- **身份/当前阶段**：Family=balcony_table，Form=half_round，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：folding_rail。本次目标不得与基线重复。
- **模型用途及关键结构**：阳台桌，用于户外/园林的独立可参数化模型，目标形态为 half_round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-085.json

### Task INT-A-086 · 花园长凳

- **身份/当前阶段**：Family=garden_bench，Form=backrest，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：backless。本次目标不得与基线重复。
- **模型用途及关键结构**：花园长凳，用于户外/园林的独立可参数化模型，目标形态为 backrest。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-086.json

### Task INT-A-087 · 户外椅

- **身份/当前阶段**：Family=garden_chair，Form=folding，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：dining。本次目标不得与基线重复。
- **模型用途及关键结构**：户外椅，用于户外/园林的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-087.json

### Task INT-A-088 · 花园火盆

- **身份/当前阶段**：Family=garden_fire_bowl，Form=round，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：花园火盆，用于户外/园林的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-088.json

### Task INT-A-089 · 花园种植箱

- **身份/当前阶段**：Family=garden_planter，Form=round，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：花园种植箱，用于户外/园林的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-089.json

### Task INT-A-090 · 户外沙发

- **身份/当前阶段**：Family=garden_sofa，Form=modular，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：straight。本次目标不得与基线重复。
- **模型用途及关键结构**：户外沙发，用于户外/园林的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-090.json

### Task INT-A-091 · 户外储物箱

- **身份/当前阶段**：Family=garden_storage_box，Form=large，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：small。本次目标不得与基线重复。
- **模型用途及关键结构**：户外储物箱，用于户外/园林的独立可参数化模型，目标形态为 large。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-091.json

### Task INT-A-092 · 户外桌

- **身份/当前阶段**：Family=garden_table，Form=bistro，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：dining。本次目标不得与基线重复。
- **模型用途及关键结构**：户外桌，用于户外/园林的独立可参数化模型，目标形态为 bistro。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-092.json

### Task INT-A-093 · 水管收纳柜

- **身份/当前阶段**：Family=hose_cabinet，Form=wall，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ground。本次目标不得与基线重复。
- **模型用途及关键结构**：水管收纳柜，用于户外/园林的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-093.json

### Task INT-A-094 · 户外地毯

- **身份/当前阶段**：Family=outdoor_rug，Form=round，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：户外地毯，用于户外/园林的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-094.json

### Task INT-A-095 · 室外淋浴

- **身份/当前阶段**：Family=outdoor_shower，Form=wall，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：free_standing。本次目标不得与基线重复。
- **模型用途及关键结构**：室外淋浴，用于户外/园林的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-095.json

### Task INT-A-096 · 户外收纳柜

- **身份/当前阶段**：Family=outdoor_storage，Form=cabinet，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：box。本次目标不得与基线重复。
- **模型用途及关键结构**：户外收纳柜，用于户外/园林的独立可参数化模型，目标形态为 cabinet。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-096.json

### Task INT-A-097 · 植物架

- **身份/当前阶段**：Family=plant_stand，Form=tiered，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：植物架，用于绿植/花艺的独立可参数化模型，目标形态为 tiered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-097.json

### Task INT-A-098 · 种植箱

- **身份/当前阶段**：Family=planter，Form=raised_bed，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：long_box。本次目标不得与基线重复。
- **模型用途及关键结构**：种植箱，用于绿植/花艺的独立可参数化模型，目标形态为 raised_bed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-098.json

### Task INT-A-099 · 绘画桌

- **身份/当前阶段**：Family=art_table，Form=paint，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：drafting。本次目标不得与基线重复。
- **模型用途及关键结构**：绘画桌，用于陈设/配件的独立可参数化模型，目标形态为 paint。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-099.json

### Task INT-A-100 · 桌游桌

- **身份/当前阶段**：Family=board_game_table，Form=folding，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：桌游桌，用于陈设/配件的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-100.json

### Task INT-A-101 · 婴儿换尿布台

- **身份/当前阶段**：Family=changing_table，Form=foldaway，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：dresser。本次目标不得与基线重复。
- **模型用途及关键结构**：婴儿换尿布台，用于儿童/宠物的独立可参数化模型，目标形态为 foldaway。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-101.json

### Task INT-A-102 · 儿童床

- **身份/当前阶段**：Family=child_bed，Form=toddler，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：low。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童床，用于儿童/宠物的独立可参数化模型，目标形态为 toddler。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-102.json

### Task INT-A-103 · 儿童书桌

- **身份/当前阶段**：Family=children_desk，Form=play，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：adjustable。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童书桌，用于儿童/宠物的独立可参数化模型，目标形态为 play。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-103.json

### Task INT-A-104 · 装饰碗

- **身份/当前阶段**：Family=decorative_bowl，Form=shallow，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：deep。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰碗，用于陈设/配件的独立可参数化模型，目标形态为 shallow。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-104.json

### Task INT-A-105 · 电竞椅

- **身份/当前阶段**：Family=gaming_chair，Form=racing，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：office。本次目标不得与基线重复。
- **模型用途及关键结构**：电竞椅，用于陈设/配件的独立可参数化模型，目标形态为 racing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-105.json

### Task INT-A-106 · 宠物床

- **身份/当前阶段**：Family=pet_bed，Form=round，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物床，用于儿童/宠物的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-106.json

### Task INT-A-107 · 宠物门

- **身份/当前阶段**：Family=pet_door，Form=door，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物门，用于儿童/宠物的独立可参数化模型，目标形态为 door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-107.json

### Task INT-A-108 · 缝纫柜

- **身份/当前阶段**：Family=sewing_cabinet，Form=storage，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：drop_leaf。本次目标不得与基线重复。
- **模型用途及关键结构**：缝纫柜，用于陈设/配件的独立可参数化模型，目标形态为 storage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-108.json

### Task INT-A-109 · 收纳整理器

- **身份/当前阶段**：Family=storage_organizer，Form=stackable，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：compartments。本次目标不得与基线重复。
- **模型用途及关键结构**：收纳整理器，用于陈设/配件的独立可参数化模型，目标形态为 stackable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-109.json

### Task INT-A-110 · 玩具收纳架

- **身份/当前阶段**：Family=toy_storage，Form=modular，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：open_bin。本次目标不得与基线重复。
- **模型用途及关键结构**：玩具收纳架，用于儿童/宠物的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-110.json

### Task INT-A-111 · 水果碗

- **身份/当前阶段**：Family=fruit_bowl，Form=pedestal，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：水果碗，用于桌面/器皿的独立可参数化模型，目标形态为 pedestal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-111.json

### Task INT-A-112 · 桌面花瓶

- **身份/当前阶段**：Family=vase_table，Form=centerpiece，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：small。本次目标不得与基线重复。
- **模型用途及关键结构**：桌面花瓶，用于桌面/器皿的独立可参数化模型，目标形态为 centerpiece。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-112.json

### Task INT-A-113 · 平衡球

- **身份/当前阶段**：Family=balance_ball，Form=half，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：平衡球，用于办公/工作台的独立可参数化模型，目标形态为 half。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-113.json

### Task INT-A-114 · 拳击沙袋

- **身份/当前阶段**：Family=boxing_bag，Form=stand，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：hanging。本次目标不得与基线重复。
- **模型用途及关键结构**：拳击沙袋，用于办公/工作台的独立可参数化模型，目标形态为 stand。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-114.json

### Task INT-A-115 · 电脑键盘

- **身份/当前阶段**：Family=computer_keyboard，Form=full，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：compact。本次目标不得与基线重复。
- **模型用途及关键结构**：电脑键盘，用于办公/工作台的独立可参数化模型，目标形态为 full。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-115.json

### Task INT-A-116 · 电脑工位

- **身份/当前阶段**：Family=computer_station，Form=dual_monitor，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cabinet。本次目标不得与基线重复。
- **模型用途及关键结构**：电脑工位，用于办公/工作台的独立可参数化模型，目标形态为 dual_monitor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-116.json

### Task INT-A-117 · 电脑机箱

- **身份/当前阶段**：Family=cpu_tower，Form=mini，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：full。本次目标不得与基线重复。
- **模型用途及关键结构**：电脑机箱，用于办公/工作台的独立可参数化模型，目标形态为 mini。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-117.json

### Task INT-A-118 · 文件托盘

- **身份/当前阶段**：Family=document_tray，Form=stacked，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：desktop。本次目标不得与基线重复。
- **模型用途及关键结构**：文件托盘，用于办公/工作台的独立可参数化模型，目标形态为 stacked。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-118.json

### Task INT-A-119 · 哑铃架

- **身份/当前阶段**：Family=dumbbell_rack，Form=vertical，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：horizontal。本次目标不得与基线重复。
- **模型用途及关键结构**：哑铃架，用于办公/工作台的独立可参数化模型，目标形态为 vertical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-119.json

### Task INT-A-120 · 健身车

- **身份/当前阶段**：Family=exercise_bike，Form=upright，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：recumbent。本次目标不得与基线重复。
- **模型用途及关键结构**：健身车，用于办公/工作台的独立可参数化模型，目标形态为 upright。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-120.json

### Task INT-A-121 · 健身垫

- **身份/当前阶段**：Family=exercise_mat，Form=yoga，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fitness。本次目标不得与基线重复。
- **模型用途及关键结构**：健身垫，用于办公/工作台的独立可参数化模型，目标形态为 yoga。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-121.json

### Task INT-A-122 · 家庭攀岩墙

- **身份/当前阶段**：Family=home_climbing_wall，Form=hold_grid，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：panel。本次目标不得与基线重复。
- **模型用途及关键结构**：家庭攀岩墙，用于办公/工作台的独立可参数化模型，目标形态为 hold_grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-122.json

### Task INT-A-123 · 键盘托架

- **身份/当前阶段**：Family=keyboard_tray，Form=sliding，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：foldaway。本次目标不得与基线重复。
- **模型用途及关键结构**：键盘托架，用于办公/工作台的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-123.json

### Task INT-A-124 · 显示器

- **身份/当前阶段**：Family=monitor，Form=flat，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：curved。本次目标不得与基线重复。
- **模型用途及关键结构**：显示器，用于办公/工作台的独立可参数化模型，目标形态为 flat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-124.json

### Task INT-A-125 · 显示器臂架

- **身份/当前阶段**：Family=monitor_arm，Form=dual，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：显示器臂架，用于办公/工作台的独立可参数化模型，目标形态为 dual。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-125.json

### Task INT-A-126 · 鼠标垫

- **身份/当前阶段**：Family=mouse_pad，Form=large，类别=workstations；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：standard。本次目标不得与基线重复。
- **模型用途及关键结构**：鼠标垫，用于办公/工作台的独立可参数化模型，目标形态为 large。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-126.json

### Task INT-A-127 · 窗帘百叶

- **身份/当前阶段**：Family=blind，Form=venetian，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：roller。本次目标不得与基线重复。
- **模型用途及关键结构**：窗帘百叶，用于软装/纺织的独立可参数化模型，目标形态为 venetian。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-127.json

### Task INT-A-128 · 天幕织物

- **身份/当前阶段**：Family=canopy_fabric，Form=shade_sail，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：天幕织物，用于软装/纺织的独立可参数化模型，目标形态为 shade_sail。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-128.json

### Task INT-A-129 · 蚊帐

- **身份/当前阶段**：Family=mosquito_net，Form=bed，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：door。本次目标不得与基线重复。
- **模型用途及关键结构**：蚊帐，用于软装/纺织的独立可参数化模型，目标形态为 bed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-129.json

### Task INT-A-130 · 软隔断布

- **身份/当前阶段**：Family=screen_fabric，Form=zip_track，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：roller。本次目标不得与基线重复。
- **模型用途及关键结构**：软隔断布，用于软装/纺织的独立可参数化模型，目标形态为 zip_track。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-130.json

### Task INT-A-131 · 家具软包罩

- **身份/当前阶段**：Family=upholstery_cover，Form=sofa，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：armchair。本次目标不得与基线重复。
- **模型用途及关键结构**：家具软包罩，用于软装/纺织的独立可参数化模型，目标形态为 sofa。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-131.json

### Task INT-A-132 · 空气压缩机

- **身份/当前阶段**：Family=air_compressor，Form=trolley，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：small。本次目标不得与基线重复。
- **模型用途及关键结构**：空气压缩机，用于家政/清洁的独立可参数化模型，目标形态为 trolley。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-132.json

### Task INT-A-133 · 水桶

- **身份/当前阶段**：Family=bucket，Form=round，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：水桶，用于家政/清洁的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-133.json

### Task INT-A-134 · 清洁柜

- **身份/当前阶段**：Family=cleaning_closet，Form=utility，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：broom。本次目标不得与基线重复。
- **模型用途及关键结构**：清洁柜，用于家政/清洁的独立可参数化模型，目标形态为 utility。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-134.json

### Task INT-A-135 · 晾衣架

- **身份/当前阶段**：Family=drying_rack，Form=folding，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：晾衣架，用于家政/清洁的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-135.json

### Task INT-A-136 · 折叠梯

- **身份/当前阶段**：Family=folding_ladder，Form=multi，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：two_step。本次目标不得与基线重复。
- **模型用途及关键结构**：折叠梯，用于家政/清洁的独立可参数化模型，目标形态为 multi。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, travel_limit_deg, pivot_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-136.json

### Task INT-A-137 · 衣物折叠台

- **身份/当前阶段**：Family=folding_station，Form=drop_leaf，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：counter。本次目标不得与基线重复。
- **模型用途及关键结构**：衣物折叠台，用于家政/清洁的独立可参数化模型，目标形态为 drop_leaf。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm, travel_limit_deg, pivot_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-137.json

### Task INT-A-138 · 水管卷盘

- **身份/当前阶段**：Family=hose_reel，Form=wheeled，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：wall。本次目标不得与基线重复。
- **模型用途及关键结构**：水管卷盘，用于家政/清洁的独立可参数化模型，目标形态为 wheeled。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-138.json

### Task INT-A-139 · 熨衣板

- **身份/当前阶段**：Family=ironing_board，Form=pullout，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：foldable。本次目标不得与基线重复。
- **模型用途及关键结构**：熨衣板，用于家政/清洁的独立可参数化模型，目标形态为 pullout。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-139.json

### Task INT-A-140 · 洗衣篮

- **身份/当前阶段**：Family=laundry_basket，Form=round，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：洗衣篮，用于家政/清洁的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-140.json

### Task INT-A-141 · 拖把挂架

- **身份/当前阶段**：Family=mop_holder，Form=wall，类别=laundry_utility；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：拖把挂架，用于家政/清洁的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-141.json

### Task INT-A-142 · 监控摄像头

- **身份/当前阶段**：Family=camera_security，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：监控摄像头，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-142.json

### Task INT-A-143 · 画布装饰画

- **身份/当前阶段**：Family=canvas_art，Form=panoramic，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：画布装饰画，用于镜面/艺术的独立可参数化模型，目标形态为 panoramic。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-143.json

### Task INT-A-144 · 充电站

- **身份/当前阶段**：Family=charging_station，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：desk。本次目标不得与基线重复。
- **模型用途及关键结构**：充电站，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-144.json

### Task INT-A-145 · 装饰屏风

- **身份/当前阶段**：Family=decorative_screen，Form=folding，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：slatted。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰屏风，用于镜面/艺术的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-145.json

### Task INT-A-146 · 家庭音箱

- **身份/当前阶段**：Family=home_speaker，Form=bookshelf，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：家庭音箱，用于影音/智能设备的独立可参数化模型，目标形态为 bookshelf。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-146.json

### Task INT-A-147 · 对讲机

- **身份/当前阶段**：Family=intercom，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：doorbell。本次目标不得与基线重复。
- **模型用途及关键结构**：对讲机，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-147.json

### Task INT-A-148 · 网络机柜

- **身份/当前阶段**：Family=network_rack，Form=tall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：mini。本次目标不得与基线重复。
- **模型用途及关键结构**：网络机柜，用于影音/智能设备的独立可参数化模型，目标形态为 tall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-148.json

### Task INT-A-149 · 软木公告板

- **身份/当前阶段**：Family=pinboard，Form=fabric，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cork。本次目标不得与基线重复。
- **模型用途及关键结构**：软木公告板，用于镜面/艺术的独立可参数化模型，目标形态为 fabric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-149.json

### Task INT-A-150 · 投影机

- **身份/当前阶段**：Family=projector，Form=tabletop，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：投影机，用于影音/智能设备的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-150.json

### Task INT-A-151 · 投影幕布

- **身份/当前阶段**：Family=projector_screen，Form=motorized，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：投影幕布，用于影音/智能设备的独立可参数化模型，目标形态为 motorized。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-151.json

### Task INT-A-152 · 路由器

- **身份/当前阶段**：Family=router，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：tabletop。本次目标不得与基线重复。
- **模型用途及关键结构**：路由器，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-152.json

### Task INT-A-153 · 智能家庭中枢

- **身份/当前阶段**：Family=smart_hub，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：tabletop。本次目标不得与基线重复。
- **模型用途及关键结构**：智能家庭中枢，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-153.json

### Task INT-A-154 · 智能开关

- **身份/当前阶段**：Family=smart_switch，Form=wall，类别=media_smart_home；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：flush。本次目标不得与基线重复。
- **模型用途及关键结构**：智能开关，用于影音/智能设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-154.json

### Task INT-A-155 · 挂钟

- **身份/当前阶段**：Family=wall_clock，Form=square，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：挂钟，用于镜面/艺术的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-155.json

### Task INT-A-156 · 墙面雕塑

- **身份/当前阶段**：Family=wall_sculpture，Form=wood，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：metal。本次目标不得与基线重复。
- **模型用途及关键结构**：墙面雕塑，用于镜面/艺术的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-156.json

### Task INT-A-157 · 墙面挂毯

- **身份/当前阶段**：Family=wall_tapestry，Form=woven，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：macrame。本次目标不得与基线重复。
- **模型用途及关键结构**：墙面挂毯，用于镜面/艺术的独立可参数化模型，目标形态为 woven。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-157.json

### Task INT-A-158 · 白板

- **身份/当前阶段**：Family=whiteboard，Form=wall，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rolling。本次目标不得与基线重复。
- **模型用途及关键结构**：白板，用于镜面/艺术的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-158.json

### Task INT-A-159 · 自行车棚

- **身份/当前阶段**：Family=bicycle_shelter，Form=large，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：small。本次目标不得与基线重复。
- **模型用途及关键结构**：自行车棚，用于户外/园林的独立可参数化模型，目标形态为 large。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-159.json

### Task INT-A-160 · 晾衣绳

- **身份/当前阶段**：Family=clothesline，Form=wall_retractable，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rotary。本次目标不得与基线重复。
- **模型用途及关键结构**：晾衣绳，用于户外/园林的独立可参数化模型，目标形态为 wall_retractable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-160.json

### Task INT-A-161 · 堆肥箱

- **身份/当前阶段**：Family=compost_bin，Form=tumbler，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：open。本次目标不得与基线重复。
- **模型用途及关键结构**：堆肥箱，用于户外/园林的独立可参数化模型，目标形态为 tumbler。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-161.json

### Task INT-A-162 · 园艺推车

- **身份/当前阶段**：Family=garden_cart，Form=wheelbarrow，类别=outdoor_garden；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：utility。本次目标不得与基线重复。
- **模型用途及关键结构**：园艺推车，用于户外/园林的独立可参数化模型，目标形态为 wheelbarrow。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-162.json

### Task INT-A-163 · 吊篮

- **身份/当前阶段**：Family=hanging_basket，Form=round，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：吊篮，用于绿植/花艺的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-163.json

### Task INT-A-164 · 育苗盘

- **身份/当前阶段**：Family=seedling_tray，Form=mini_greenhouse，类别=plants_floral；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cell_grid。本次目标不得与基线重复。
- **模型用途及关键结构**：育苗盘，用于绿植/花艺的独立可参数化模型，目标形态为 mini_greenhouse。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-164.json

### Task INT-A-165 · 门锁

- **身份/当前阶段**：Family=door_lock，Form=mechanical，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：electronic。本次目标不得与基线重复。
- **模型用途及关键结构**：门锁，用于安防的独立可参数化模型，目标形态为 mechanical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-165.json

### Task INT-A-166 · 应急照明

- **身份/当前阶段**：Family=emergency_light，Form=wall，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceiling。本次目标不得与基线重复。
- **模型用途及关键结构**：应急照明，用于安防的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-166.json

### Task INT-A-167 · 急救柜

- **身份/当前阶段**：Family=first_aid_cabinet，Form=wall，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：portable。本次目标不得与基线重复。
- **模型用途及关键结构**：急救柜，用于安防的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-167.json

### Task INT-A-168 · 窗户防护栏

- **身份/当前阶段**：Family=window_guard，Form=removable，类别=safety_security；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：窗户防护栏，用于安防的独立可参数化模型，目标形态为 removable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-168.json

### Task INT-A-169 · 儿童安全门

- **身份/当前阶段**：Family=baby_gate，Form=stair，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：doorway。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童安全门，用于儿童/宠物的独立可参数化模型，目标形态为 stair。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-169.json

### Task INT-A-170 · 篮球架

- **身份/当前阶段**：Family=basketball_hoop，Form=wall，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：freestanding。本次目标不得与基线重复。
- **模型用途及关键结构**：篮球架，用于儿童/宠物的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-170.json

### Task INT-A-171 · 猫爬架

- **身份/当前阶段**：Family=cat_tree，Form=post，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：multi_level。本次目标不得与基线重复。
- **模型用途及关键结构**：猫爬架，用于儿童/宠物的独立可参数化模型，目标形态为 post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-171.json

### Task INT-A-172 · 衣钩

- **身份/当前阶段**：Family=coat_hook，Form=rail，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：衣钩，用于陈设/配件的独立可参数化模型，目标形态为 rail。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-172.json

### Task INT-A-173 · 手工推车

- **身份/当前阶段**：Family=craft_cart，Form=stacked，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rolling。本次目标不得与基线重复。
- **模型用途及关键结构**：手工推车，用于陈设/配件的独立可参数化模型，目标形态为 stacked。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-173.json

### Task INT-A-174 · 装饰收纳盒

- **身份/当前阶段**：Family=decorative_box，Form=round，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰收纳盒，用于陈设/配件的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-174.json

### Task INT-A-175 · 香薰机

- **身份/当前阶段**：Family=diffuser，Form=reed，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：electric。本次目标不得与基线重复。
- **模型用途及关键结构**：香薰机，用于陈设/配件的独立可参数化模型，目标形态为 reed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-175.json

### Task INT-A-176 · 犬舍

- **身份/当前阶段**：Family=dog_house，Form=insulated，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：standard。本次目标不得与基线重复。
- **模型用途及关键结构**：犬舍，用于儿童/宠物的独立可参数化模型，目标形态为 insulated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-176.json

### Task INT-A-177 · 架子鼓

- **身份/当前阶段**：Family=drum_kit，Form=electric，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：acoustic。本次目标不得与基线重复。
- **模型用途及关键结构**：架子鼓，用于陈设/配件的独立可参数化模型，目标形态为 electric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-177.json

### Task INT-A-178 · 画架

- **身份/当前阶段**：Family=easel，Form=table，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：studio。本次目标不得与基线重复。
- **模型用途及关键结构**：画架，用于陈设/配件的独立可参数化模型，目标形态为 table。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-178.json

### Task INT-A-179 · 装饰摆件

- **身份/当前阶段**：Family=figurine，Form=small，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰摆件，用于陈设/配件的独立可参数化模型，目标形态为 small。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-179.json

### Task INT-A-180 · 足球门

- **身份/当前阶段**：Family=football_goal，Form=portable，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：足球门，用于儿童/宠物的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-180.json

### Task INT-A-181 · 花园游戏器具

- **身份/当前阶段**：Family=garden_game，Form=giant_chess，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cornhole。本次目标不得与基线重复。
- **模型用途及关键结构**：花园游戏器具，用于儿童/宠物的独立可参数化模型，目标形态为 giant_chess。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-181.json

### Task INT-A-182 · 吉他架

- **身份/当前阶段**：Family=guitar_stand，Form=wall，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：吉他架，用于陈设/配件的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-182.json

### Task INT-A-183 · 儿童高脚餐椅

- **身份/当前阶段**：Family=highchair，Form=convertible，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：baby。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童高脚餐椅，用于儿童/宠物的独立可参数化模型，目标形态为 convertible。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-183.json

### Task INT-A-184 · 香炉

- **身份/当前阶段**：Family=incense_holder，Form=metal，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：ceramic。本次目标不得与基线重复。
- **模型用途及关键结构**：香炉，用于陈设/配件的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-184.json

### Task INT-A-185 · 钥匙挂架

- **身份/当前阶段**：Family=key_holder，Form=wall，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：tabletop。本次目标不得与基线重复。
- **模型用途及关键结构**：钥匙挂架，用于陈设/配件的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-185.json

### Task INT-A-186 · 键盘乐器架

- **身份/当前阶段**：Family=keyboard_stand，Form=Z_frame，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：X_frame。本次目标不得与基线重复。
- **模型用途及关键结构**：键盘乐器架，用于陈设/配件的独立可参数化模型，目标形态为 Z_frame。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-186.json

### Task INT-A-187 · 杂志架

- **身份/当前阶段**：Family=magazine_rack，Form=wall，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：杂志架，用于陈设/配件的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-187.json

### Task INT-A-188 · 模型展示柜

- **身份/当前阶段**：Family=model_display，Form=shelf，类别=accessories；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：cabinet。本次目标不得与基线重复。
- **模型用途及关键结构**：模型展示柜，用于陈设/配件的独立可参数化模型，目标形态为 shelf。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-188.json

### Task INT-A-189 · 户外攀爬架

- **身份/当前阶段**：Family=outdoor_climbing_frame，Form=wood，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：metal。本次目标不得与基线重复。
- **模型用途及关键结构**：户外攀爬架，用于儿童/宠物的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-189.json

### Task INT-A-190 · 室外乒乓球桌

- **身份/当前阶段**：Family=outdoor_pingpong，Form=foldable，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：室外乒乓球桌，用于儿童/宠物的独立可参数化模型，目标形态为 foldable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-190.json

### Task INT-A-191 · 宠物箱

- **身份/当前阶段**：Family=pet_crate，Form=wire，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：soft。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物箱，用于儿童/宠物的独立可参数化模型，目标形态为 wire。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-191.json

### Task INT-A-192 · 宠物喂食器

- **身份/当前阶段**：Family=pet_feeder，Form=double，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：single。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物喂食器，用于儿童/宠物的独立可参数化模型，目标形态为 double。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-192.json

### Task INT-A-193 · 猫砂盆

- **身份/当前阶段**：Family=pet_litter_box，Form=covered，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：open。本次目标不得与基线重复。
- **模型用途及关键结构**：猫砂盆，用于儿童/宠物的独立可参数化模型，目标形态为 covered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-193.json

### Task INT-A-194 · 宠物坡道

- **身份/当前阶段**：Family=pet_ramp，Form=folding，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fixed。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物坡道，用于儿童/宠物的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-194.json

### Task INT-A-195 · 宠物活动围栏

- **身份/当前阶段**：Family=pet_run，Form=enclosed，类别=children_pets；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：open。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物活动围栏，用于儿童/宠物的独立可参数化模型，目标形态为 enclosed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-195.json

### Task INT-A-196 · 杯垫

- **身份/当前阶段**：Family=coaster，Form=square，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：杯垫，用于桌面/器皿的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-196.json

### Task INT-A-197 · 法压壶

- **身份/当前阶段**：Family=coffee_press，Form=french_press，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：filter_drip。本次目标不得与基线重复。
- **模型用途及关键结构**：法压壶，用于桌面/器皿的独立可参数化模型，目标形态为 french_press。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-197.json

### Task INT-A-198 · 刀叉餐具套装

- **身份/当前阶段**：Family=cutlery_set，Form=serving，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：fork_knife_spoon。本次目标不得与基线重复。
- **模型用途及关键结构**：刀叉餐具套装，用于桌面/器皿的独立可参数化模型，目标形态为 serving。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-198.json

### Task INT-A-199 · 刀座

- **身份/当前阶段**：Family=knife_block，Form=wood，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：magnetic。本次目标不得与基线重复。
- **模型用途及关键结构**：刀座，用于桌面/器皿的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-199.json

### Task INT-A-200 · 餐巾架

- **身份/当前阶段**：Family=napkin_holder，Form=stand，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：box。本次目标不得与基线重复。
- **模型用途及关键结构**：餐巾架，用于桌面/器皿的独立可参数化模型，目标形态为 stand。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-200.json
