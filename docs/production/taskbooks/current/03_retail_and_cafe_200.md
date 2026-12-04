# Interior Model Factory V3 · 第 3 批 · 200 个模型任务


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
| 1 | INT-A-401 | 空气芳香机 | air_freshener_machine/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 2 | INT-A-402 | 饮料冰柜 | beverage_cooler/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 3 | INT-A-403 | 面包机 | bread_maker/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 4 | INT-A-404 | 地毯清洗机 | carpet_cleaner/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 5 | INT-A-405 | 胶囊咖啡机 | coffee_capsule_machine/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 6 | INT-A-406 | 电动磨豆机 | coffee_grinder_electric/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 7 | INT-A-407 | 可丽饼机 | crepe_maker/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 8 | INT-A-408 | 电热毯控制器 | electric_blanket_controller/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 9 | INT-A-409 | 煮蛋器 | electric_egg_cooker/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 10 | INT-A-410 | 暖风机 | electric_fan_heater/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 11 | INT-A-411 | 电煎板 | electric_griddle/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 12 | INT-A-412 | 电烤盘 | electric_grill/standard | 电器/设备 | external_bbox_cm, door_swing_cm, vent_gap_cm | Form注册+参数签收 |
| 13 | INT-A-413 | 烧烤炉罩 | bbq_grill_cover/standard | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 14 | INT-A-414 | 烤具挂架 | bbq_tool_hanger/standard | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 15 | INT-A-415 | 瓶罐抽拉架 | bottle_pullout/tabletop | 厨房/餐饮设备 | module_width_cm, module_depth_cm, counter_height_cm | Form注册+参数签收 |
| 16 | INT-A-416 | 炭桶 | charcoal_bin/standard | 厨房/餐饮设备 | appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector | Form注册+参数签收 |
| 17 | INT-A-417 | 搅拌盆 | mixing_bowl/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 18 | INT-A-418 | 饭碗 | rice_bowl/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 19 | INT-A-419 | 沙拉碗 | salad_bowl/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 20 | INT-A-420 | 汤碗 | soup_bowl/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 21 | INT-A-421 | 糖罐 | sugar_bowl/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 22 | INT-A-422 | 防疲劳地垫 | anti_fatigue_mat/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 23 | INT-A-423 | 围裙 | apron/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 24 | INT-A-424 | 浴室地垫 | bath_mat/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 25 | INT-A-425 | 长体枕 | body_pillow/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 26 | INT-A-426 | 长抱枕 | bolster/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 27 | INT-A-427 | 地毯砖 | carpet_tile/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 28 | INT-A-428 | 布餐巾 | cloth_napkin/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 29 | INT-A-429 | 厚棉被 | comforter/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 30 | INT-A-430 | 入户地垫 | doormat/single_panel | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 31 | INT-A-431 | 羽绒被 | duvet/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 32 | INT-A-432 | 被套 | duvet_cover/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 33 | INT-A-433 | 电热毯 | electric_blanket/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 34 | INT-A-434 | 床笠 | fitted_sheet/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 35 | INT-A-435 | 平床单 | flat_sheet/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 36 | INT-A-436 | 枕头 | pillow/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 37 | INT-A-437 | 枕套 | pillowcase/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 38 | INT-A-438 | 绗缝被 | quilt/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 39 | INT-A-439 | 卷帘 | roller_shade/rect | 软装/纺织 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 40 | INT-A-440 | 装饰吸音板 | acoustic_art_panel/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 41 | INT-A-441 | 艺术印刷画 | art_print/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 42 | INT-A-442 | 盘饰墙 | decorative_plate_wall/wall_mount | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 43 | INT-A-443 | 展台 | display_plinth/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 44 | INT-A-444 | 组合相框墙 | gallery_wall_set/wall_mount | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 45 | INT-A-445 | 编绳壁挂 | macrame_wall_hanging/wall_mount | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 46 | INT-A-446 | 照片框 | photo_frame/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 47 | INT-A-447 | 照片陈列架 | photo_ledge/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 48 | INT-A-448 | 海报夹 | poster_hanger/standard | 镜面/艺术 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 49 | INT-A-449 | 灯座 | lamp_socket/single | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 50 | INT-A-450 | 灯开关面板 | light_switch_faceplate/single | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 51 | INT-A-451 | 水槽下水器 | sink_waste_outlet/standard | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 52 | INT-A-452 | 蓄水罐 | water_storage_tank/freestanding | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 53 | INT-A-453 | 门插销 | door_bolt/single_panel | 工具/维修 | length_cm, diameter_cm, thread_pitch_mm | Form注册+参数签收 |
| 54 | INT-A-454 | 染发碗 | hair_dye_bowl/standard | 个人护理 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 55 | INT-A-455 | 手持化妆镜 | hand_mirror_personal/wall_mount | 个人护理 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 56 | INT-A-456 | 理疗烤灯 | infrared_heat_lamp/single | 个人护理 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 57 | INT-A-457 | 照度计 | light_meter/single | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 58 | INT-A-458 | 发光化妆镜 | makeup_mirror_lighted/wall_mount | 个人护理 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 59 | INT-A-459 | 美甲灯 | nail_uv_lamp/single | 个人护理 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 60 | INT-A-460 | 剃须碗 | shaving_bowl/standard | 个人护理 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 61 | INT-A-461 | 工地工作灯 | worksite_led_light/single | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 62 | INT-A-462 | 烘焙烤盘 | baking_sheet/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 63 | INT-A-463 | 啤酒杯 | beer_glass/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 64 | INT-A-464 | 面包篮 | bread_basket/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 65 | INT-A-465 | 面包盒 | bread_box/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 66 | INT-A-466 | 黄油碟 | butter_dish/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 67 | INT-A-467 | 蛋糕罩 | cake_dome/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 68 | INT-A-468 | 蛋糕架 | cake_stand/standard | 桌面/器皿 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 69 | INT-A-469 | 面条碗 | noodle_bowl/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 70 | INT-A-470 | 米饭碗 | rice_bowl_prepared/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 71 | INT-A-471 | 自行车前灯 | bike_light_front/single | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 72 | INT-A-472 | 自行车尾灯 | bike_light_rear/single | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 73 | INT-A-473 | 折叠露营椅 | camping_chair_foldable/standard | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 74 | INT-A-474 | 衣物收纳盒 | clothes_storage_box/freestanding | 服装/鞋靴道具 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 75 | INT-A-475 | 衣物毛絮盒 | lint_storage_box/freestanding | 服装/鞋靴道具 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 76 | INT-A-476 | 行李箱架 | suitcase_storage_rack/freestanding | 服装/鞋靴道具 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 77 | INT-A-477 | 角阀 | angle_valve/standard | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 78 | INT-A-478 | 给水防回流器 | backflow_preventer_plumbing/standard | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 79 | INT-A-479 | 球阀 | ball_valve_plumbing/standard | 建筑机电 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 80 | INT-A-480 | 创可贴盒 | adhesive_bandage_box/standard | 个人护理 | width_cm, height_cm, depth_cm | Form注册+参数签收 |
| 81 | INT-A-481 | 活动扳手 | adjustable_wrench/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 82 | INT-A-482 | 风速计 | air_flow_meter/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 83 | INT-A-483 | 无气喷涂机 | airless_paint_sprayer/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 84 | INT-A-484 | 内六角扳手套装 | allen_key_set/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 85 | INT-A-485 | 角钢支架 | angle_bracket/freestanding | 工具/维修 | length_cm, diameter_cm, thread_pitch_mm | Form注册+参数签收 |
| 86 | INT-A-486 | 角度检测仪 | angle_finder/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 87 | INT-A-487 | 角磨机 | angle_grinder/standard | 工具/维修 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 88 | INT-A-488 | 苹果 | apple/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 89 | INT-A-489 | 杏 | apricot/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 90 | INT-A-490 | 洋蓟 | artichoke/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 91 | INT-A-491 | 芦笋 | asparagus/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 92 | INT-A-492 | 牛油果 | avocado/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 93 | INT-A-493 | 贝果 | bagel/standard | 食品/零售道具 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 94 | INT-A-494 | 运动相机 | action_camera/standard | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 95 | INT-A-495 | 天文望远镜 | astronomical_telescope/standard | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 96 | INT-A-496 | 婴儿自行车拖车 | baby_bike_trailer/standard | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 97 | INT-A-497 | 徒步帐篷 | backpacking_tent/standard | 运动/交通 | length_cm, width_cm, height_cm | Form注册+参数签收 |
| 98 | INT-A-498 | 防护围裙 | apron_clothing/standard | 服装/鞋靴道具 | garment_size_id, chest_circumference_cm, waist_circumference_cm | Form注册+参数签收 |
| 99 | INT-A-499 | 婴儿鞋 | baby_shoes/standard | 服装/鞋靴道具 | footwear_size_id, foot_length_cm, heel_height_cm | Form注册+参数签收 |
| 100 | INT-A-500 | 背包 | backpack/standard | 服装/鞋靴道具 | footwear_size_id, foot_length_cm, heel_height_cm | Form注册+参数签收 |
| 101 | INT-B-001 | 咖啡店点单柜台 | cafe_order_counter/island_dual_pickup | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 102 | INT-B-002 | 收银台 | checkout_counter/assisted_self_service | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 103 | INT-B-003 | 会议桌 | conference_table/folding_modular | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 104 | INT-B-004 | 移动白板架 | mobile_whiteboard_stand/triple_panel | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 105 | INT-B-005 | 办公用品岛柜 | office_supply_island/lockable_drawer_bank | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 106 | INT-B-006 | 前台接待台 | reception_desk/curved_lowered_counter | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 107 | INT-B-007 | 零售中岛货架 | retail_gondola_unit/integrated_endcap | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 108 | INT-B-008 | 零售槽板展示架 | retail_slatwall_bay/corner_return | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 109 | INT-B-009 | 培训翻板桌 | training_fliptop_table/nesting_folding | 商业办公既有 Family 的第二种实体 Form | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 110 | INT-B-010 | 果蔬双面陈列中岛 | produce_display_island/sloped_baskets | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 111 | INT-B-011 | 果蔬雾化靠墙陈列柜 | produce_misting_wall/multi_tier | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 112 | INT-B-012 | 多层开放冷藏展示柜 | refrigerated_multideck_case/open_front | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 113 | INT-B-013 | 玻璃门饮料冷柜组 | glass_door_beverage_bank/three_door | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 114 | INT-B-014 | 双开门冷冻食品岛柜 | frozen_food_island/double_lid | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 115 | INT-B-015 | 面包墙面斜层货架 | bakery_bread_wall_rack/angled_shelves | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 116 | INT-B-016 | 带式收银输送台 | checkout_conveyor_module/belt | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 117 | INT-B-017 | 自助结账终端 | self_checkout_kiosk/single_terminal | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 118 | INT-B-018 | 自助结账装袋台 | self_checkout_bagging_station/dual_platform | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 119 | INT-B-019 | 端头促销展示架 | retail_endcap_promo_stand/double_sided | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 120 | INT-B-020 | 散装食品重力分配柜 | retail_bulk_food_dispenser/gravity_bins | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 121 | INT-B-021 | 购物篮叠放架 | retail_basket_stack_stand/floor | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 122 | INT-B-022 | 购物车集中停靠架 | shopping_cart_bay/nested | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 123 | INT-B-023 | 货架电子价格标签轨 | store_price_label_rail/clip_on | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 124 | INT-B-024 | 商店防盗门立柱 | retail_security_gate_pair/pedestal | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 125 | INT-B-025 | 商店呼叫服务台 | retail_service_bell_station/countertop | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 126 | INT-B-026 | 报刊旋转展示架 | retail_newspaper_spinner/rotating | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 127 | INT-B-027 | 贺卡展示架 | retail_greeting_card_rack/tiers | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 128 | INT-B-028 | 阶梯商品展示台 | retail_display_plinth/stepped | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 129 | INT-B-029 | 美妆试用展示台 | retail_cosmetics_tester_bar/mirror_lit | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 130 | INT-B-030 | 试衣间隔断 | retail_fitting_room_partition/curtained | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 131 | INT-B-031 | 试衣间长凳 | retail_fitting_room_bench/compact | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 132 | INT-B-032 | 鞋类斜托展示墙 | retail_shoe_display_wall/inclined | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 133 | INT-B-033 | 小商品挂钩格栅 | retail_accessory_peg_hooks/grid | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 134 | INT-B-034 | 锁闭式玻璃展示柜 | retail_locked_vitrine/glass_door | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 135 | INT-B-035 | 礼品包装操作台 | retail_gift_wrap_station/table | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 136 | INT-B-036 | 葡萄酒瓶中岛架 | retail_wine_bottle_rack/island | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 137 | INT-B-037 | 冰淇淋冷柜 | retail_ice_cream_chest/sliding_lid | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 138 | INT-B-038 | 顾客排队引导护栏 | retail_customer_queue_rail/modular | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 139 | INT-B-039 | 门店补货手推车 | retail_floor_stock_cart/two_tier | 零售商店 / 便利店 / 超市 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 140 | INT-B-040 | 双冲煮头咖啡机台 | espresso_machine_station/dual_group | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 141 | INT-B-041 | 咖啡研磨机组 | espresso_grinder_module/hopper | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 142 | INT-B-042 | 咖啡渣抽屉箱 | coffee_knock_box_drawer/pullout | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 143 | INT-B-043 | 手冲咖啡操作台 | pour_over_drip_bar/multi_station | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 144 | INT-B-044 | 滤杯和滤纸壁架 | coffee_filter_display/wall | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 145 | INT-B-045 | 咖啡杯保温柜 | coffee_cup_warmer/top_grid | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 146 | INT-B-046 | 风味糖浆瓶展示轨 | syrup_bottle_rail/countertop | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 147 | INT-B-047 | 咖啡师冲洗水槽 | barista_rinse_sink/inset | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 148 | INT-B-048 | 吧台下牛奶冷藏柜 | milk_refrigerator_underbar/glass_door | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 149 | INT-B-049 | 弧形玻璃蛋糕冷柜 | cake_display_refrigerated/curved_glass | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 150 | INT-B-050 | 面包糕点玻璃柜 | bakery_pastry_case/sliding_rear | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 151 | INT-B-051 | 椒盐面包悬挂陈列架 | bakery_pretzel_display/peg_wall | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 152 | INT-B-052 | 面包醒发移动层架 | bakery_bun_proofing_rack/mobile | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 153 | INT-B-053 | 发酵保温柜 | bakery_proofing_cabinet/vertical | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 154 | INT-B-054 | 三层烘焙炉 | bakery_deck_oven/three_deck | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 155 | INT-B-055 | 面团螺旋搅拌机 | bakery_dough_mixer/spiral | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 156 | INT-B-056 | 面团压片机 | bakery_dough_sheeter/countertop | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 157 | INT-B-057 | 咖啡出餐取餐通道 | bar_service_pass_through/open_shelf | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 158 | INT-B-058 | 外卖取餐层架 | cafe_pickup_shelf/two_tier | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 159 | INT-B-059 | 咖啡店点单屏 | cafe_order_screen/counter | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 160 | INT-B-060 | 顾客糖包吸管自助台 | cafe_condiment_island/compact | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 161 | INT-B-061 | 咖啡杯墙面展示架 | cafe_mug_display_wall/peg_rail | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 162 | INT-B-062 | 咖啡厅弧形卡座 | cafe_banquette_curved/semicircle | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 163 | INT-B-063 | 窗边共享高脚吧台 | cafe_shared_bar_counter/window | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 164 | INT-B-064 | 烘焙夹具陈列座 | cafe_pastry_tongs_holder/countertop | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 165 | INT-B-065 | 茶饮冲泡操作台 | tea_brewing_station/drain_tray | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 166 | INT-B-066 | 奶茶封口机 | bubble_tea_sealer/cup_sealer | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 167 | INT-B-067 | 茶饮配料储存台 | bubble_tea_topping_bins/countertop | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 168 | INT-B-068 | 咖啡店交班管理墙 | cafe_staff_handover_station/wall | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 169 | INT-B-069 | 咖啡店室外菜单架 | cafe_outdoor_menu_stand/a_frame | 咖啡厅 / 茶饮 / 烘焙 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 170 | INT-B-070 | 餐厅迎宾领位台 | restaurant_host_stand/lectern | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 171 | INT-B-071 | 餐厅高靠背双面卡座 | restaurant_booth_highback/double_sided | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 172 | INT-B-072 | 圆形宴会折叠桌 | restaurant_round_banquet_table/folding | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 173 | INT-B-073 | 餐厅服务推车 | restaurant_table_service_cart/three_tier | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 174 | INT-B-074 | 六眼商用灶台 | commercial_range_suite/six_burner | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 175 | INT-B-075 | 商用排烟罩 | commercial_ventilation_hood/wall_canopy | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 176 | INT-B-076 | 带水槽备餐工作台 | commercial_prep_table/sink_left | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 177 | INT-B-077 | 商用三槽洗锅台 | commercial_pot_wash_station/three_sink | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 178 | INT-B-078 | 带保温灯出餐台 | commercial_pass_counter/heat_lamp | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 179 | INT-B-079 | 餐盘保温柜 | commercial_plate_warmer/cabinet | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 180 | INT-B-080 | 餐具回收分类台 | commercial_dish_return_station/sorting_bins | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 181 | INT-B-081 | 揭盖式商用洗碗机 | commercial_dishwasher_hood/liftup | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 182 | INT-B-082 | 吧台制冰机 | commercial_ice_machine/under_counter | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 183 | INT-B-083 | 多口饮品分配机 | commercial_beverage_dispenser/multi_tap | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 184 | INT-B-084 | 汽水出液枪台 | commercial_soda_gun_station/bar | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 185 | INT-B-085 | 酒吧双层瓶架 | bar_bottle_speed_rail/two_tier | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 186 | INT-B-086 | 吧台洗杯器 | bar_glass_rinse_station/countertop | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 187 | INT-B-087 | 三头啤酒出液塔 | bar_draught_tap_tower/triple | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 188 | INT-B-088 | 酒吧背光瓶架墙 | bar_backlit_bottle_wall/modular | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 189 | INT-B-089 | 吧台客人脚踏杆 | bar_customer_foot_rail/brass | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 190 | INT-B-090 | 自助餐保温餐炉 | buffet_food_warmer/chafing | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 191 | INT-B-091 | 冰槽沙拉自助台 | buffet_cold_salad_bar/ice_well | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 192 | INT-B-092 | 自助餐防喷罩 | buffet_sneeze_guard/glass | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 193 | INT-B-093 | 冷库保温门 | commercial_walkin_coldroom_door/insulated | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 194 | INT-B-094 | 带轮食材储存桶 | restaurant_ingredient_bin/mobile | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 195 | INT-B-095 | 商用厨房隔油池罩 | restaurant_grease_trap/floor_access | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 196 | INT-B-096 | 双眼商用炒锅灶 | commercial_wok_range/dual_burner | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 197 | INT-B-097 | 平面燃气煎台 | commercial_gas_griddle/flat_top | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 198 | INT-B-098 | 餐厅外卖取餐架 | restaurant_delivery_pickup_rack/numbered | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 199 | INT-B-099 | 餐桌吸声屏风 | restaurant_table_divider/acoustic | 餐厅 / 酒吧 / 商用厨房 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 200 | INT-B-100 | 酒店弧形接待柜台 | hotel_reception_counter/curved | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |

## 五、200 个逐项制作与出厂审核任务

### Task INT-A-401 · 空气芳香机

- **身份/当前阶段**：Family=air_freshener_machine，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：空气芳香机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-401.json

### Task INT-A-402 · 饮料冰柜

- **身份/当前阶段**：Family=beverage_cooler，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：饮料冰柜，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-402.json

### Task INT-A-403 · 面包机

- **身份/当前阶段**：Family=bread_maker，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-403.json

### Task INT-A-404 · 地毯清洗机

- **身份/当前阶段**：Family=carpet_cleaner，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地毯清洗机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-404.json

### Task INT-A-405 · 胶囊咖啡机

- **身份/当前阶段**：Family=coffee_capsule_machine，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：胶囊咖啡机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-405.json

### Task INT-A-406 · 电动磨豆机

- **身份/当前阶段**：Family=coffee_grinder_electric，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电动磨豆机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-406.json

### Task INT-A-407 · 可丽饼机

- **身份/当前阶段**：Family=crepe_maker，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可丽饼机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-407.json

### Task INT-A-408 · 电热毯控制器

- **身份/当前阶段**：Family=electric_blanket_controller，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电热毯控制器，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-408.json

### Task INT-A-409 · 煮蛋器

- **身份/当前阶段**：Family=electric_egg_cooker，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：煮蛋器，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-409.json

### Task INT-A-410 · 暖风机

- **身份/当前阶段**：Family=electric_fan_heater，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：暖风机，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-410.json

### Task INT-A-411 · 电煎板

- **身份/当前阶段**：Family=electric_griddle，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电煎板，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-411.json

### Task INT-A-412 · 电烤盘

- **身份/当前阶段**：Family=electric_grill，Form=standard，类别=appliances；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电烤盘，用于电器/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm, width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-412.json

### Task INT-A-413 · 烧烤炉罩

- **身份/当前阶段**：Family=bbq_grill_cover，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烧烤炉罩，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-413.json

### Task INT-A-414 · 烤具挂架

- **身份/当前阶段**：Family=bbq_tool_hanger，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烤具挂架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-414.json

### Task INT-A-415 · 瓶罐抽拉架

- **身份/当前阶段**：Family=bottle_pullout，Form=tabletop，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：瓶罐抽拉架，用于厨房/餐饮设备的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-415.json

### Task INT-A-416 · 炭桶

- **身份/当前阶段**：Family=charcoal_bin，Form=standard，类别=kitchen_systems；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：炭桶，用于厨房/餐饮设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain, width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-416.json

### Task INT-A-417 · 搅拌盆

- **身份/当前阶段**：Family=mixing_bowl，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：搅拌盆，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-417.json

### Task INT-A-418 · 饭碗

- **身份/当前阶段**：Family=rice_bowl，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：饭碗，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-418.json

### Task INT-A-419 · 沙拉碗

- **身份/当前阶段**：Family=salad_bowl，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：沙拉碗，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-419.json

### Task INT-A-420 · 汤碗

- **身份/当前阶段**：Family=soup_bowl，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：汤碗，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-420.json

### Task INT-A-421 · 糖罐

- **身份/当前阶段**：Family=sugar_bowl，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：糖罐，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-421.json

### Task INT-A-422 · 防疲劳地垫

- **身份/当前阶段**：Family=anti_fatigue_mat，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：防疲劳地垫，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-422.json

### Task INT-A-423 · 围裙

- **身份/当前阶段**：Family=apron，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：围裙，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-423.json

### Task INT-A-424 · 浴室地垫

- **身份/当前阶段**：Family=bath_mat，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：浴室地垫，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-424.json

### Task INT-A-425 · 长体枕

- **身份/当前阶段**：Family=body_pillow，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：长体枕，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-425.json

### Task INT-A-426 · 长抱枕

- **身份/当前阶段**：Family=bolster，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：长抱枕，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-426.json

### Task INT-A-427 · 地毯砖

- **身份/当前阶段**：Family=carpet_tile，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地毯砖，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-427.json

### Task INT-A-428 · 布餐巾

- **身份/当前阶段**：Family=cloth_napkin，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：布餐巾，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-428.json

### Task INT-A-429 · 厚棉被

- **身份/当前阶段**：Family=comforter，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：厚棉被，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-429.json

### Task INT-A-430 · 入户地垫

- **身份/当前阶段**：Family=doormat，Form=single_panel，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：入户地垫，用于软装/纺织的独立可参数化模型，目标形态为 single_panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-430.json

### Task INT-A-431 · 羽绒被

- **身份/当前阶段**：Family=duvet，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：羽绒被，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-431.json

### Task INT-A-432 · 被套

- **身份/当前阶段**：Family=duvet_cover，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：被套，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-432.json

### Task INT-A-433 · 电热毯

- **身份/当前阶段**：Family=electric_blanket，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：电热毯，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-433.json

### Task INT-A-434 · 床笠

- **身份/当前阶段**：Family=fitted_sheet，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：床笠，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-434.json

### Task INT-A-435 · 平床单

- **身份/当前阶段**：Family=flat_sheet，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：平床单，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-435.json

### Task INT-A-436 · 枕头

- **身份/当前阶段**：Family=pillow，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：枕头，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-436.json

### Task INT-A-437 · 枕套

- **身份/当前阶段**：Family=pillowcase，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：枕套，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count, glass_transmission, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-437.json

### Task INT-A-438 · 绗缝被

- **身份/当前阶段**：Family=quilt，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：绗缝被，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-438.json

### Task INT-A-439 · 卷帘

- **身份/当前阶段**：Family=roller_shade，Form=rect，类别=soft_furnishings；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：卷帘，用于软装/纺织的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-439.json

### Task INT-A-440 · 装饰吸音板

- **身份/当前阶段**：Family=acoustic_art_panel，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰吸音板，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-440.json

### Task INT-A-441 · 艺术印刷画

- **身份/当前阶段**：Family=art_print，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：艺术印刷画，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-441.json

### Task INT-A-442 · 盘饰墙

- **身份/当前阶段**：Family=decorative_plate_wall，Form=wall_mount，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：盘饰墙，用于镜面/艺术的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-442.json

### Task INT-A-443 · 展台

- **身份/当前阶段**：Family=display_plinth，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展台，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-443.json

### Task INT-A-444 · 组合相框墙

- **身份/当前阶段**：Family=gallery_wall_set，Form=wall_mount，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：组合相框墙，用于镜面/艺术的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-444.json

### Task INT-A-445 · 编绳壁挂

- **身份/当前阶段**：Family=macrame_wall_hanging，Form=wall_mount，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：编绳壁挂，用于镜面/艺术的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-445.json

### Task INT-A-446 · 照片框

- **身份/当前阶段**：Family=photo_frame，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：照片框，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-446.json

### Task INT-A-447 · 照片陈列架

- **身份/当前阶段**：Family=photo_ledge，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：照片陈列架，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-447.json

### Task INT-A-448 · 海报夹

- **身份/当前阶段**：Family=poster_hanger，Form=standard，类别=mirrors_art；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：海报夹，用于镜面/艺术的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-448.json

### Task INT-A-449 · 灯座

- **身份/当前阶段**：Family=lamp_socket，Form=single，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灯座，用于建筑机电的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, nominal_voltage_v, rated_current_a, power_w, ingress_protection_id, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-449.json

### Task INT-A-450 · 灯开关面板

- **身份/当前阶段**：Family=light_switch_faceplate，Form=single，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灯开关面板，用于建筑机电的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, nominal_voltage_v, rated_current_a, power_w, ingress_protection_id, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-450.json

### Task INT-A-451 · 水槽下水器

- **身份/当前阶段**：Family=sink_waste_outlet，Form=standard，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水槽下水器，用于建筑机电的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, pipe_diameter_cm, connector_size, water_flow_lpm, nominal_pressure_kpa, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-451.json

### Task INT-A-452 · 蓄水罐

- **身份/当前阶段**：Family=water_storage_tank，Form=freestanding，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蓄水罐，用于建筑机电的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, pipe_diameter_cm, connector_size, water_flow_lpm, nominal_pressure_kpa, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-452.json

### Task INT-A-453 · 门插销

- **身份/当前阶段**：Family=door_bolt，Form=single_panel，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：门插销，用于工具/维修的独立可参数化模型，目标形态为 single_panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, diameter_cm, thread_pitch_mm, load_kg, material_family_id, connector_size, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-453.json

### Task INT-A-454 · 染发碗

- **身份/当前阶段**：Family=hair_dye_bowl，Form=standard，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：染发碗，用于个人护理的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, power_w, handle_length_cm, tool_weight_kg, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-454.json

### Task INT-A-455 · 手持化妆镜

- **身份/当前阶段**：Family=hand_mirror_personal，Form=wall_mount，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：手持化妆镜，用于个人护理的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, capacity_ml, quantity, material_family_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-455.json

### Task INT-A-456 · 理疗烤灯

- **身份/当前阶段**：Family=infrared_heat_lamp，Form=single，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：理疗烤灯，用于个人护理的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, power_supply, measurement_unit_id, battery_capacity_wh, display_size_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-456.json

### Task INT-A-457 · 照度计

- **身份/当前阶段**：Family=light_meter，Form=single，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：照度计，用于工具/维修的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, measurement_range_min, measurement_range_max, measurement_unit_id, power_supply, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-457.json

### Task INT-A-458 · 发光化妆镜

- **身份/当前阶段**：Family=makeup_mirror_lighted，Form=wall_mount，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：发光化妆镜，用于个人护理的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, power_w, handle_length_cm, tool_weight_kg, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-458.json

### Task INT-A-459 · 美甲灯

- **身份/当前阶段**：Family=nail_uv_lamp，Form=single，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美甲灯，用于个人护理的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, power_w, handle_length_cm, tool_weight_kg, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-459.json

### Task INT-A-460 · 剃须碗

- **身份/当前阶段**：Family=shaving_bowl，Form=standard，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：剃须碗，用于个人护理的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, power_w, handle_length_cm, tool_weight_kg, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-460.json

### Task INT-A-461 · 工地工作灯

- **身份/当前阶段**：Family=worksite_led_light，Form=single，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：工地工作灯，用于工具/维修的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, tool_length_cm, power_w, nominal_voltage_v, battery_capacity_wh, rotational_speed_rpm, working_area_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-461.json

### Task INT-A-462 · 烘焙烤盘

- **身份/当前阶段**：Family=baking_sheet，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烘焙烤盘，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-462.json

### Task INT-A-463 · 啤酒杯

- **身份/当前阶段**：Family=beer_glass，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：啤酒杯，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-463.json

### Task INT-A-464 · 面包篮

- **身份/当前阶段**：Family=bread_basket，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包篮，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-464.json

### Task INT-A-465 · 面包盒

- **身份/当前阶段**：Family=bread_box，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包盒，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-465.json

### Task INT-A-466 · 黄油碟

- **身份/当前阶段**：Family=butter_dish，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：黄油碟，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-466.json

### Task INT-A-467 · 蛋糕罩

- **身份/当前阶段**：Family=cake_dome，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蛋糕罩，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-467.json

### Task INT-A-468 · 蛋糕架

- **身份/当前阶段**：Family=cake_stand，Form=standard，类别=tabletop；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蛋糕架，用于桌面/器皿的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-468.json

### Task INT-A-469 · 面条碗

- **身份/当前阶段**：Family=noodle_bowl，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面条碗，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, portion_count, food_shape_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-469.json

### Task INT-A-470 · 米饭碗

- **身份/当前阶段**：Family=rice_bowl_prepared，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：米饭碗，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, portion_count, food_shape_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-470.json

### Task INT-A-471 · 自行车前灯

- **身份/当前阶段**：Family=bike_light_front，Form=single，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自行车前灯，用于运动/交通的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, wheel_diameter_cm, power_w, material_family_id, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-471.json

### Task INT-A-472 · 自行车尾灯

- **身份/当前阶段**：Family=bike_light_rear，Form=single，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自行车尾灯，用于运动/交通的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, wheel_diameter_cm, power_w, material_family_id, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-472.json

### Task INT-A-473 · 折叠露营椅

- **身份/当前阶段**：Family=camping_chair_foldable，Form=standard，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：折叠露营椅，用于运动/交通的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, capacity_l, load_kg, weather_exposure, folded_length_cm, depth_cm, primary_material_ref, seat_height_cm, seat_depth_cm, travel_limit_deg 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-473.json

### Task INT-A-474 · 衣物收纳盒

- **身份/当前阶段**：Family=clothes_storage_box，Form=freestanding，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：衣物收纳盒，用于服装/鞋靴道具的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, capacity_l, load_kg, material_family_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-474.json

### Task INT-A-475 · 衣物毛絮盒

- **身份/当前阶段**：Family=lint_storage_box，Form=freestanding，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：衣物毛絮盒，用于服装/鞋靴道具的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, capacity_l, load_kg, material_family_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-475.json

### Task INT-A-476 · 行李箱架

- **身份/当前阶段**：Family=suitcase_storage_rack，Form=freestanding，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：行李箱架，用于服装/鞋靴道具的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, capacity_l, load_kg, material_family_id, primary_material_ref, glass_transmission, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-476.json

### Task INT-A-477 · 角阀

- **身份/当前阶段**：Family=angle_valve，Form=standard，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：角阀，用于建筑机电的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, pipe_diameter_cm, connector_size, water_flow_lpm, nominal_pressure_kpa, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-477.json

### Task INT-A-478 · 给水防回流器

- **身份/当前阶段**：Family=backflow_preventer_plumbing，Form=standard，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：给水防回流器，用于建筑机电的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, pipe_diameter_cm, connector_size, water_flow_lpm, nominal_pressure_kpa, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-478.json

### Task INT-A-479 · 球阀

- **身份/当前阶段**：Family=ball_valve_plumbing，Form=standard，类别=home_infrastructure；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：球阀，用于建筑机电的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：设备主体、连接口、安装座、检修板与紧固件。墙体/地面锚固位置与检修净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, pipe_diameter_cm, connector_size, water_flow_lpm, nominal_pressure_kpa, mount_type, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、混凝土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-479.json

### Task INT-A-480 · 创可贴盒

- **身份/当前阶段**：Family=adhesive_bandage_box，Form=standard，类别=personal_care；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：创可贴盒，用于个人护理的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、接触头、握柄、按钮、外壳接缝。人体尺度与使用朝向；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, depth_cm, power_supply, measurement_unit_id, battery_capacity_wh, display_size_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、陶瓷；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-480.json

### Task INT-A-481 · 活动扳手

- **身份/当前阶段**：Family=adjustable_wrench，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动扳手，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, tool_length_cm, grip_diameter_cm, handle_length_cm, working_head_width_cm, tool_weight_kg, depth_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-481.json

### Task INT-A-482 · 风速计

- **身份/当前阶段**：Family=air_flow_meter，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：风速计，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, measurement_range_min, measurement_range_max, measurement_unit_id, power_supply, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-482.json

### Task INT-A-483 · 无气喷涂机

- **身份/当前阶段**：Family=airless_paint_sprayer，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：无气喷涂机，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, tool_length_cm, power_w, nominal_voltage_v, battery_capacity_wh, rotational_speed_rpm, working_area_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-483.json

### Task INT-A-484 · 内六角扳手套装

- **身份/当前阶段**：Family=allen_key_set，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：内六角扳手套装，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, tool_length_cm, grip_diameter_cm, handle_length_cm, working_head_width_cm, tool_weight_kg, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-484.json

### Task INT-A-485 · 角钢支架

- **身份/当前阶段**：Family=angle_bracket，Form=freestanding，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：角钢支架，用于工具/维修的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, diameter_cm, thread_pitch_mm, load_kg, material_family_id, connector_size, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-485.json

### Task INT-A-486 · 角度检测仪

- **身份/当前阶段**：Family=angle_finder，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：角度检测仪，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, measurement_range_min, measurement_range_max, measurement_unit_id, power_supply, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-486.json

### Task INT-A-487 · 角磨机

- **身份/当前阶段**：Family=angle_grinder，Form=standard，类别=tools_diy；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：角磨机，用于工具/维修的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：操作头、手柄、关节、固定螺件、保护件。部件分离、连接位置和关节约束；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, tool_length_cm, power_w, nominal_voltage_v, battery_capacity_wh, rotational_speed_rpm, working_area_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-487.json

### Task INT-A-488 · 苹果

- **身份/当前阶段**：Family=apple，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：苹果，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, produce_shape_id, ripeness_state_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-488.json

### Task INT-A-489 · 杏

- **身份/当前阶段**：Family=apricot，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：杏，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, produce_shape_id, ripeness_state_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-489.json

### Task INT-A-490 · 洋蓟

- **身份/当前阶段**：Family=artichoke，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：洋蓟，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, produce_shape_id, ripeness_state_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-490.json

### Task INT-A-491 · 芦笋

- **身份/当前阶段**：Family=asparagus，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：芦笋，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, produce_shape_id, ripeness_state_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-491.json

### Task INT-A-492 · 牛油果

- **身份/当前阶段**：Family=avocado，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：牛油果，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, produce_shape_id, ripeness_state_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-492.json

### Task INT-A-493 · 贝果

- **身份/当前阶段**：Family=bagel，Form=standard，类别=food_grocery；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：贝果，用于食品/零售道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：原创建模包装、容器、封口、标签几何与底座。不得复制商品商标、材质符合包装结构；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, portion_count, food_shape_id, quantity, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸/塑、金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-493.json

### Task INT-A-494 · 运动相机

- **身份/当前阶段**：Family=action_camera，Form=standard，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：运动相机，用于运动/交通的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, load_kg, grip_diameter_cm, working_area_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-494.json

### Task INT-A-495 · 天文望远镜

- **身份/当前阶段**：Family=astronomical_telescope，Form=standard，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：天文望远镜，用于运动/交通的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, diameter_cm, load_kg, grip_diameter_cm, working_area_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-495.json

### Task INT-A-496 · 婴儿自行车拖车

- **身份/当前阶段**：Family=baby_bike_trailer，Form=standard，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：婴儿自行车拖车，用于运动/交通的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, load_kg, turning_circle_cm, wheel_diameter_cm, seat_height_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-496.json

### Task INT-A-497 · 徒步帐篷

- **身份/当前阶段**：Family=backpacking_tent，Form=standard，类别=mobility_recreation；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：徒步帐篷，用于运动/交通的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：length_cm, width_cm, height_cm, capacity_l, load_kg, weather_exposure, folded_length_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-497.json

### Task INT-A-498 · 防护围裙

- **身份/当前阶段**：Family=apron_clothing，Form=standard，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：防护围裙，用于服装/鞋靴道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：garment_size_id, chest_circumference_cm, waist_circumference_cm, sleeve_length_cm, inseam_length_cm, fabric_drape_id, fabric_thickness_mm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-498.json

### Task INT-A-499 · 婴儿鞋

- **身份/当前阶段**：Family=baby_shoes，Form=standard，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：婴儿鞋，用于服装/鞋靴道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：footwear_size_id, foot_length_cm, heel_height_cm, length_cm, width_cm, height_cm, material_family_id, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-499.json

### Task INT-A-500 · 背包

- **身份/当前阶段**：Family=backpack，Form=standard，类别=clothing_footwear；原优先任务的未发布目标 Form。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：背包，用于服装/鞋靴道具的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：鞋体/面料、缝线、翻折边、支撑与悬挂件。褶皱/缝线尺度、无穿模与贴图拉伸；禁止纯方块占位。
- **参数/编辑要求**：footwear_size_id, foot_length_cm, heel_height_cm, length_cm, width_cm, height_cm, material_family_id, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：布、革替代、橡胶；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-A-500.json

### Task INT-B-001 · 咖啡店点单柜台

- **身份/当前阶段**：Family=cafe_order_counter，Form=island_dual_pickup，类别=kitchen_systems；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：order_service。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡店点单柜台，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 island_dual_pickup。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-001.json

### Task INT-B-002 · 收银台

- **身份/当前阶段**：Family=checkout_counter，Form=assisted_self_service，类别=workstations；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：staff_return。本次目标不得与基线重复。
- **模型用途及关键结构**：收银台，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 assisted_self_service。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-002.json

### Task INT-B-003 · 会议桌

- **身份/当前阶段**：Family=conference_table，Form=folding_modular，类别=workstations；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：cable_trough。本次目标不得与基线重复。
- **模型用途及关键结构**：会议桌，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 folding_modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-003.json

### Task INT-B-004 · 移动白板架

- **身份/当前阶段**：Family=mobile_whiteboard_stand，Form=triple_panel，类别=workstations；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：double_sided。本次目标不得与基线重复。
- **模型用途及关键结构**：移动白板架，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 triple_panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-004.json

### Task INT-B-005 · 办公用品岛柜

- **身份/当前阶段**：Family=office_supply_island，Form=lockable_drawer_bank，类别=storage；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：multi_cubby。本次目标不得与基线重复。
- **模型用途及关键结构**：办公用品岛柜，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 lockable_drawer_bank。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-005.json

### Task INT-B-006 · 前台接待台

- **身份/当前阶段**：Family=reception_desk，Form=curved_lowered_counter，类别=workstations；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：return_counter。本次目标不得与基线重复。
- **模型用途及关键结构**：前台接待台，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 curved_lowered_counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-006.json

### Task INT-B-007 · 零售中岛货架

- **身份/当前阶段**：Family=retail_gondola_unit，Form=integrated_endcap，类别=storage；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：double_sided。本次目标不得与基线重复。
- **模型用途及关键结构**：零售中岛货架，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 integrated_endcap。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-007.json

### Task INT-B-008 · 零售槽板展示架

- **身份/当前阶段**：Family=retail_slatwall_bay，Form=corner_return，类别=storage；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：t_slot。本次目标不得与基线重复。
- **模型用途及关键结构**：零售槽板展示架，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 corner_return。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-008.json

### Task INT-B-009 · 培训翻板桌

- **身份/当前阶段**：Family=training_fliptop_table，Form=nesting_folding，类别=workstations；已有商业 Family 的新结构 Form。同 Family 当前已发布基线 Form：flip_top。本次目标不得与基线重复。
- **模型用途及关键结构**：培训翻板桌，用于商业办公既有 Family 的第二种实体 Form的独立可参数化模型，目标形态为 nesting_folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm, travel_limit_deg, pivot_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-009.json

### Task INT-B-010 · 果蔬双面陈列中岛

- **身份/当前阶段**：Family=produce_display_island，Form=sloped_baskets，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：果蔬双面陈列中岛，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 sloped_baskets。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-010.json

### Task INT-B-011 · 果蔬雾化靠墙陈列柜

- **身份/当前阶段**：Family=produce_misting_wall，Form=multi_tier，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：果蔬雾化靠墙陈列柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 multi_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-011.json

### Task INT-B-012 · 多层开放冷藏展示柜

- **身份/当前阶段**：Family=refrigerated_multideck_case，Form=open_front，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：多层开放冷藏展示柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 open_front。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, glass_transmission, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-012.json

### Task INT-B-013 · 玻璃门饮料冷柜组

- **身份/当前阶段**：Family=glass_door_beverage_bank，Form=three_door，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：玻璃门饮料冷柜组，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 three_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-013.json

### Task INT-B-014 · 双开门冷冻食品岛柜

- **身份/当前阶段**：Family=frozen_food_island，Form=double_lid，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双开门冷冻食品岛柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 double_lid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-014.json

### Task INT-B-015 · 面包墙面斜层货架

- **身份/当前阶段**：Family=bakery_bread_wall_rack，Form=angled_shelves，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包墙面斜层货架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 angled_shelves。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-015.json

### Task INT-B-016 · 带式收银输送台

- **身份/当前阶段**：Family=checkout_conveyor_module，Form=belt，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：带式收银输送台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 belt。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-016.json

### Task INT-B-017 · 自助结账终端

- **身份/当前阶段**：Family=self_checkout_kiosk，Form=single_terminal，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自助结账终端，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 single_terminal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-017.json

### Task INT-B-018 · 自助结账装袋台

- **身份/当前阶段**：Family=self_checkout_bagging_station，Form=dual_platform，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自助结账装袋台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 dual_platform。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-018.json

### Task INT-B-019 · 端头促销展示架

- **身份/当前阶段**：Family=retail_endcap_promo_stand，Form=double_sided，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：端头促销展示架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 double_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-019.json

### Task INT-B-020 · 散装食品重力分配柜

- **身份/当前阶段**：Family=retail_bulk_food_dispenser，Form=gravity_bins，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：散装食品重力分配柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 gravity_bins。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-020.json

### Task INT-B-021 · 购物篮叠放架

- **身份/当前阶段**：Family=retail_basket_stack_stand，Form=floor，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：购物篮叠放架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 floor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-021.json

### Task INT-B-022 · 购物车集中停靠架

- **身份/当前阶段**：Family=shopping_cart_bay，Form=nested，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：购物车集中停靠架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 nested。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-022.json

### Task INT-B-023 · 货架电子价格标签轨

- **身份/当前阶段**：Family=store_price_label_rail，Form=clip_on，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：货架电子价格标签轨，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 clip_on。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-023.json

### Task INT-B-024 · 商店防盗门立柱

- **身份/当前阶段**：Family=retail_security_gate_pair，Form=pedestal，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商店防盗门立柱，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 pedestal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-024.json

### Task INT-B-025 · 商店呼叫服务台

- **身份/当前阶段**：Family=retail_service_bell_station，Form=countertop，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商店呼叫服务台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-025.json

### Task INT-B-026 · 报刊旋转展示架

- **身份/当前阶段**：Family=retail_newspaper_spinner，Form=rotating，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：报刊旋转展示架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 rotating。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-026.json

### Task INT-B-027 · 贺卡展示架

- **身份/当前阶段**：Family=retail_greeting_card_rack，Form=tiers，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：贺卡展示架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 tiers。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-027.json

### Task INT-B-028 · 阶梯商品展示台

- **身份/当前阶段**：Family=retail_display_plinth，Form=stepped，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：阶梯商品展示台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 stepped。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-028.json

### Task INT-B-029 · 美妆试用展示台

- **身份/当前阶段**：Family=retail_cosmetics_tester_bar，Form=mirror_lit，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美妆试用展示台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 mirror_lit。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-029.json

### Task INT-B-030 · 试衣间隔断

- **身份/当前阶段**：Family=retail_fitting_room_partition，Form=curtained，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：试衣间隔断，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 curtained。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-030.json

### Task INT-B-031 · 试衣间长凳

- **身份/当前阶段**：Family=retail_fitting_room_bench，Form=compact，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：试衣间长凳，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 compact。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-031.json

### Task INT-B-032 · 鞋类斜托展示墙

- **身份/当前阶段**：Family=retail_shoe_display_wall，Form=inclined，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：鞋类斜托展示墙，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 inclined。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-032.json

### Task INT-B-033 · 小商品挂钩格栅

- **身份/当前阶段**：Family=retail_accessory_peg_hooks，Form=grid，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：小商品挂钩格栅，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-033.json

### Task INT-B-034 · 锁闭式玻璃展示柜

- **身份/当前阶段**：Family=retail_locked_vitrine，Form=glass_door，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：锁闭式玻璃展示柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 glass_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, glass_transmission, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-034.json

### Task INT-B-035 · 礼品包装操作台

- **身份/当前阶段**：Family=retail_gift_wrap_station，Form=table，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：礼品包装操作台，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 table。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-035.json

### Task INT-B-036 · 葡萄酒瓶中岛架

- **身份/当前阶段**：Family=retail_wine_bottle_rack，Form=island，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：葡萄酒瓶中岛架，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 island。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-036.json

### Task INT-B-037 · 冰淇淋冷柜

- **身份/当前阶段**：Family=retail_ice_cream_chest，Form=sliding_lid，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：冰淇淋冷柜，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 sliding_lid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-037.json

### Task INT-B-038 · 顾客排队引导护栏

- **身份/当前阶段**：Family=retail_customer_queue_rail，Form=modular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：顾客排队引导护栏，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-038.json

### Task INT-B-039 · 门店补货手推车

- **身份/当前阶段**：Family=retail_floor_stock_cart，Form=two_tier，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：门店补货手推车，用于零售商店 / 便利店 / 超市的独立可参数化模型，目标形态为 two_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-039.json

### Task INT-B-040 · 双冲煮头咖啡机台

- **身份/当前阶段**：Family=espresso_machine_station，Form=dual_group，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双冲煮头咖啡机台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 dual_group。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-040.json

### Task INT-B-041 · 咖啡研磨机组

- **身份/当前阶段**：Family=espresso_grinder_module，Form=hopper，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡研磨机组，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 hopper。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-041.json

### Task INT-B-042 · 咖啡渣抽屉箱

- **身份/当前阶段**：Family=coffee_knock_box_drawer，Form=pullout，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡渣抽屉箱，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 pullout。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-042.json

### Task INT-B-043 · 手冲咖啡操作台

- **身份/当前阶段**：Family=pour_over_drip_bar，Form=multi_station，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：手冲咖啡操作台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 multi_station。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-043.json

### Task INT-B-044 · 滤杯和滤纸壁架

- **身份/当前阶段**：Family=coffee_filter_display，Form=wall，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：滤杯和滤纸壁架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-044.json

### Task INT-B-045 · 咖啡杯保温柜

- **身份/当前阶段**：Family=coffee_cup_warmer，Form=top_grid，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡杯保温柜，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 top_grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-045.json

### Task INT-B-046 · 风味糖浆瓶展示轨

- **身份/当前阶段**：Family=syrup_bottle_rail，Form=countertop，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：风味糖浆瓶展示轨，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-046.json

### Task INT-B-047 · 咖啡师冲洗水槽

- **身份/当前阶段**：Family=barista_rinse_sink，Form=inset，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡师冲洗水槽，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 inset。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-047.json

### Task INT-B-048 · 吧台下牛奶冷藏柜

- **身份/当前阶段**：Family=milk_refrigerator_underbar，Form=glass_door，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吧台下牛奶冷藏柜，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 glass_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-048.json

### Task INT-B-049 · 弧形玻璃蛋糕冷柜

- **身份/当前阶段**：Family=cake_display_refrigerated，Form=curved_glass，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：弧形玻璃蛋糕冷柜，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 curved_glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, glass_transmission, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-049.json

### Task INT-B-050 · 面包糕点玻璃柜

- **身份/当前阶段**：Family=bakery_pastry_case，Form=sliding_rear，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包糕点玻璃柜，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 sliding_rear。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-050.json

### Task INT-B-051 · 椒盐面包悬挂陈列架

- **身份/当前阶段**：Family=bakery_pretzel_display，Form=peg_wall，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：椒盐面包悬挂陈列架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 peg_wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-051.json

### Task INT-B-052 · 面包醒发移动层架

- **身份/当前阶段**：Family=bakery_bun_proofing_rack，Form=mobile，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面包醒发移动层架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 mobile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-052.json

### Task INT-B-053 · 发酵保温柜

- **身份/当前阶段**：Family=bakery_proofing_cabinet，Form=vertical，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：发酵保温柜，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 vertical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-053.json

### Task INT-B-054 · 三层烘焙炉

- **身份/当前阶段**：Family=bakery_deck_oven，Form=three_deck，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：三层烘焙炉，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 three_deck。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-054.json

### Task INT-B-055 · 面团螺旋搅拌机

- **身份/当前阶段**：Family=bakery_dough_mixer，Form=spiral，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面团螺旋搅拌机，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 spiral。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-055.json

### Task INT-B-056 · 面团压片机

- **身份/当前阶段**：Family=bakery_dough_sheeter，Form=countertop，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：面团压片机，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-056.json

### Task INT-B-057 · 咖啡出餐取餐通道

- **身份/当前阶段**：Family=bar_service_pass_through，Form=open_shelf，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡出餐取餐通道，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 open_shelf。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-057.json

### Task INT-B-058 · 外卖取餐层架

- **身份/当前阶段**：Family=cafe_pickup_shelf，Form=two_tier，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：外卖取餐层架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 two_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-058.json

### Task INT-B-059 · 咖啡店点单屏

- **身份/当前阶段**：Family=cafe_order_screen，Form=counter，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡店点单屏，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-059.json

### Task INT-B-060 · 顾客糖包吸管自助台

- **身份/当前阶段**：Family=cafe_condiment_island，Form=compact，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：顾客糖包吸管自助台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 compact。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-060.json

### Task INT-B-061 · 咖啡杯墙面展示架

- **身份/当前阶段**：Family=cafe_mug_display_wall，Form=peg_rail，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡杯墙面展示架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 peg_rail。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-061.json

### Task INT-B-062 · 咖啡厅弧形卡座

- **身份/当前阶段**：Family=cafe_banquette_curved，Form=semicircle，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡厅弧形卡座，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 semicircle。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-062.json

### Task INT-B-063 · 窗边共享高脚吧台

- **身份/当前阶段**：Family=cafe_shared_bar_counter，Form=window，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：窗边共享高脚吧台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 window。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-063.json

### Task INT-B-064 · 烘焙夹具陈列座

- **身份/当前阶段**：Family=cafe_pastry_tongs_holder，Form=countertop，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烘焙夹具陈列座，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-064.json

### Task INT-B-065 · 茶饮冲泡操作台

- **身份/当前阶段**：Family=tea_brewing_station，Form=drain_tray，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：茶饮冲泡操作台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 drain_tray。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-065.json

### Task INT-B-066 · 奶茶封口机

- **身份/当前阶段**：Family=bubble_tea_sealer，Form=cup_sealer，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：奶茶封口机，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 cup_sealer。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-066.json

### Task INT-B-067 · 茶饮配料储存台

- **身份/当前阶段**：Family=bubble_tea_topping_bins，Form=countertop，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：茶饮配料储存台，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-067.json

### Task INT-B-068 · 咖啡店交班管理墙

- **身份/当前阶段**：Family=cafe_staff_handover_station，Form=wall，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡店交班管理墙，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-068.json

### Task INT-B-069 · 咖啡店室外菜单架

- **身份/当前阶段**：Family=cafe_outdoor_menu_stand，Form=a_frame，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：咖啡店室外菜单架，用于咖啡厅 / 茶饮 / 烘焙的独立可参数化模型，目标形态为 a_frame。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-069.json

### Task INT-B-070 · 餐厅迎宾领位台

- **身份/当前阶段**：Family=restaurant_host_stand，Form=lectern，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐厅迎宾领位台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 lectern。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-070.json

### Task INT-B-071 · 餐厅高靠背双面卡座

- **身份/当前阶段**：Family=restaurant_booth_highback，Form=double_sided，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐厅高靠背双面卡座，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 double_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-071.json

### Task INT-B-072 · 圆形宴会折叠桌

- **身份/当前阶段**：Family=restaurant_round_banquet_table，Form=folding，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：圆形宴会折叠桌，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-072.json

### Task INT-B-073 · 餐厅服务推车

- **身份/当前阶段**：Family=restaurant_table_service_cart，Form=three_tier，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐厅服务推车，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 three_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-073.json

### Task INT-B-074 · 六眼商用灶台

- **身份/当前阶段**：Family=commercial_range_suite，Form=six_burner，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：六眼商用灶台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 six_burner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-074.json

### Task INT-B-075 · 商用排烟罩

- **身份/当前阶段**：Family=commercial_ventilation_hood，Form=wall_canopy，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用排烟罩，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 wall_canopy。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-075.json

### Task INT-B-076 · 带水槽备餐工作台

- **身份/当前阶段**：Family=commercial_prep_table，Form=sink_left，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：带水槽备餐工作台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 sink_left。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-076.json

### Task INT-B-077 · 商用三槽洗锅台

- **身份/当前阶段**：Family=commercial_pot_wash_station，Form=three_sink，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用三槽洗锅台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 three_sink。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-077.json

### Task INT-B-078 · 带保温灯出餐台

- **身份/当前阶段**：Family=commercial_pass_counter，Form=heat_lamp，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：带保温灯出餐台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 heat_lamp。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-078.json

### Task INT-B-079 · 餐盘保温柜

- **身份/当前阶段**：Family=commercial_plate_warmer，Form=cabinet，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐盘保温柜，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 cabinet。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-079.json

### Task INT-B-080 · 餐具回收分类台

- **身份/当前阶段**：Family=commercial_dish_return_station，Form=sorting_bins，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐具回收分类台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 sorting_bins。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-080.json

### Task INT-B-081 · 揭盖式商用洗碗机

- **身份/当前阶段**：Family=commercial_dishwasher_hood，Form=liftup，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：揭盖式商用洗碗机，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 liftup。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-081.json

### Task INT-B-082 · 吧台制冰机

- **身份/当前阶段**：Family=commercial_ice_machine，Form=under_counter，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吧台制冰机，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 under_counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-082.json

### Task INT-B-083 · 多口饮品分配机

- **身份/当前阶段**：Family=commercial_beverage_dispenser，Form=multi_tap，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：多口饮品分配机，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 multi_tap。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-083.json

### Task INT-B-084 · 汽水出液枪台

- **身份/当前阶段**：Family=commercial_soda_gun_station，Form=bar，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：汽水出液枪台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 bar。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-084.json

### Task INT-B-085 · 酒吧双层瓶架

- **身份/当前阶段**：Family=bar_bottle_speed_rail，Form=two_tier，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒吧双层瓶架，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 two_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-085.json

### Task INT-B-086 · 吧台洗杯器

- **身份/当前阶段**：Family=bar_glass_rinse_station，Form=countertop，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吧台洗杯器，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-086.json

### Task INT-B-087 · 三头啤酒出液塔

- **身份/当前阶段**：Family=bar_draught_tap_tower，Form=triple，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：三头啤酒出液塔，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 triple。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-087.json

### Task INT-B-088 · 酒吧背光瓶架墙

- **身份/当前阶段**：Family=bar_backlit_bottle_wall，Form=modular，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒吧背光瓶架墙，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-088.json

### Task INT-B-089 · 吧台客人脚踏杆

- **身份/当前阶段**：Family=bar_customer_foot_rail，Form=brass，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：吧台客人脚踏杆，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 brass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-089.json

### Task INT-B-090 · 自助餐保温餐炉

- **身份/当前阶段**：Family=buffet_food_warmer，Form=chafing，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自助餐保温餐炉，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 chafing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-090.json

### Task INT-B-091 · 冰槽沙拉自助台

- **身份/当前阶段**：Family=buffet_cold_salad_bar，Form=ice_well，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：冰槽沙拉自助台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 ice_well。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-091.json

### Task INT-B-092 · 自助餐防喷罩

- **身份/当前阶段**：Family=buffet_sneeze_guard，Form=glass，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：自助餐防喷罩，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-092.json

### Task INT-B-093 · 冷库保温门

- **身份/当前阶段**：Family=commercial_walkin_coldroom_door，Form=insulated，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：冷库保温门，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 insulated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-093.json

### Task INT-B-094 · 带轮食材储存桶

- **身份/当前阶段**：Family=restaurant_ingredient_bin，Form=mobile，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：带轮食材储存桶，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 mobile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-094.json

### Task INT-B-095 · 商用厨房隔油池罩

- **身份/当前阶段**：Family=restaurant_grease_trap，Form=floor_access，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用厨房隔油池罩，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 floor_access。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-095.json

### Task INT-B-096 · 双眼商用炒锅灶

- **身份/当前阶段**：Family=commercial_wok_range，Form=dual_burner，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双眼商用炒锅灶，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 dual_burner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-096.json

### Task INT-B-097 · 平面燃气煎台

- **身份/当前阶段**：Family=commercial_gas_griddle，Form=flat_top，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：平面燃气煎台，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 flat_top。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-097.json

### Task INT-B-098 · 餐厅外卖取餐架

- **身份/当前阶段**：Family=restaurant_delivery_pickup_rack，Form=numbered，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐厅外卖取餐架，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 numbered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-098.json

### Task INT-B-099 · 餐桌吸声屏风

- **身份/当前阶段**：Family=restaurant_table_divider，Form=acoustic，类别=kitchen_systems；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：餐桌吸声屏风，用于餐厅 / 酒吧 / 商用厨房的独立可参数化模型，目标形态为 acoustic。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜台/设备外壳、功能开口、工作台面、门盖、脚架、接口。操作台高度、取放/散热净空、玻璃层次、卫生清理可达性；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_height_cm, finish_ref, door_opening_deg, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：不锈钢、木饰面、石材、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-099.json

### Task INT-B-100 · 酒店弧形接待柜台

- **身份/当前阶段**：Family=hotel_reception_counter，Form=curved，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店弧形接待柜台，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 curved。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-100.json
