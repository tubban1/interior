# Interior Model Factory V3 · 第 5 批 · 200 个模型任务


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
| 1 | INT-B-301 | 展会组合展品台 | expo_modular_stand/product_platform | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 2 | INT-B-302 | 展会绷布隔断 | expo_partition_fabric/tension | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 3 | INT-B-303 | 展会地面过线板 | expo_floor_cable_cover/rubber | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 4 | INT-B-304 | 活动拼装舞台 | event_mobile_stage/modular | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 5 | INT-B-305 | 舞台踏步 | event_stage_steps/four_riser | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 6 | INT-B-306 | 活动演讲台 | event_podium/lectern | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 7 | INT-B-307 | 活动音箱三脚架 | event_sound_speaker_stand/tripod | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 8 | INT-B-308 | 活动灯光桁架 | event_light_truss/straight | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 9 | INT-B-309 | 活动场地人流护栏 | event_crowd_control_barrier/interlock | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 10 | INT-B-310 | 活动检票扫码门 | event_ticket_scan_gate/pedestal | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 11 | INT-B-311 | 公共服务玻璃接待窗口 | public_service_counter/glazed | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 12 | INT-B-312 | 排号自助取号机 | public_number_ticket_kiosk/standing | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 13 | INT-B-313 | 公共排队叫号屏 | public_queue_display_screen/wall | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 14 | INT-B-314 | 大厅五联排等候椅 | public_waiting_chair_bank/five_seat | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 15 | INT-B-315 | 无障碍低位服务台 | public_accessible_service_desk/lowered | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 16 | INT-B-316 | 公共办事立式填写台 | public_document_writing_stand/standing | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 17 | INT-B-317 | 文件投递箱 | public_document_drop_box/lockable | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 18 | INT-B-318 | 公共资料宣传册架 | public_pamphlet_shelf/wall | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 19 | INT-B-319 | 失物招领分类柜 | public_lost_found_cabinet/segmented | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 20 | INT-B-320 | 公共信息自助终端 | public_information_kiosk/touchscreen | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 21 | INT-B-321 | 银行现金柜台窗口 | bank_cashier_window/security | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 22 | INT-B-322 | 银行自助取款机罩 | bank_atm_enclosure/in_wall | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 23 | INT-B-323 | 银行自助存款台 | bank_deposit_counter/recessed | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 24 | INT-B-324 | 银行私密咨询间卡座 | bank_private_consultation_pod/four_person | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 25 | INT-B-325 | 银行排号器立架 | bank_queue_ticket_stand/countertop | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 26 | INT-B-326 | 图书馆自助借还机 | library_self_checkout_machine/single | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 27 | INT-B-327 | 图书消毒柜外观 | library_book_sanitizer/cupboard | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 28 | INT-B-328 | 公共洗手间婴儿护理台 | public_restroom_baby_station/folding | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 29 | INT-B-329 | 公共洗手间感应水龙头 | public_restroom_touchless_faucet/sensor | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 30 | INT-B-330 | 公共场所分类垃圾箱 | public_recycling_bin_bank/multi_stream | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 31 | INT-B-331 | 双面公共指示牌立柱 | public_signage_post/two_sided | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 32 | INT-B-332 | 公共饮水台 | public_drinking_fountain/wall | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 33 | INT-B-333 | 公共衣帽寄存柜台 | public_coat_check_counter/ticketed | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 34 | INT-B-334 | 安检滚筒检查台 | public_security_screening_table/roller | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 35 | INT-B-335 | 公共急救箱壁柜 | public_first_aid_wall_box/sealed | 公共服务 / 交通大厅 / 银行 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 36 | INT-B-336 | 书桌 | desk/L_corner | 商业场景可复用的基础家具/设备 | worktop_width_cm, worktop_depth_cm, work_height_cm | Form注册+参数签收 |
| 37 | INT-B-337 | 打印机 | printer/desktop | 商业场景可复用的基础家具/设备 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 38 | INT-B-338 | 引体向上杠 | pullup_bar/doorway | 商业场景可复用的基础家具/设备 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 39 | INT-B-339 | 划船机 | rowing_machine/foldable | 商业场景可复用的基础家具/设备 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 40 | INT-B-340 | 扫描仪 | scanner/flatbed | 商业场景可复用的基础家具/设备 | device_size_cm, desk_footprint_cm, cable_clearance_cm | Form注册+参数签收 |
| 41 | INT-B-341 | 跑步机 | treadmill/folding | 商业场景可复用的基础家具/设备 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 42 | INT-B-342 | 重量架 | weight_rack/squat | 商业场景可复用的基础家具/设备 | working_area_cm, equipment_bbox_cm, motion_clearance_cm | Form注册+参数签收 |
| 43 | INT-B-343 | 靴子沥水盘 | boot_tray/rubber | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, mounting_height_cm | Form注册+参数签收 |
| 44 | INT-B-344 | 储物柜 | cabinet/display | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 45 | INT-B-345 | 抽屉柜 | chest_of_drawers/wide | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 46 | INT-B-346 | 衣帽架 | coat_rack/wall_hooks | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 47 | INT-B-347 | 搁板架 | shelf/modular | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 48 | INT-B-348 | 收纳篮 | storage_basket/rect | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 49 | INT-B-349 | 衣柜 | wardrobe/corner | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 50 | INT-B-350 | 扶手椅 | armchair/recliner | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 51 | INT-B-351 | 卡座长凳 | banquette/standard | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 52 | INT-B-352 | 长凳 | bench/dining | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 53 | INT-B-353 | 椅子 | chair/standard | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 54 | INT-B-354 | 脚凳 | ottoman/square | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 55 | INT-B-355 | 沙发 | sofa/sleeper | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 56 | INT-B-356 | 凳子 | stool/bar | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 57 | INT-B-357 | 蜡烛 | candle/standard | 商业场景可复用的基础家具/设备 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 58 | INT-B-358 | 灯具 | lamp/wall_sconce | 商业场景可复用的基础家具/设备 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 59 | INT-B-359 | 灯串 | string_lights/festoon | 商业场景可复用的基础家具/设备 | light_position_cm, light_spread_deg, kelvin | Form注册+参数签收 |
| 60 | INT-B-360 | 餐桌 | table/new_rect | 商业场景可复用的基础家具/设备 | top_width_cm, top_depth_cm, table_height_cm | Form注册+参数签收 |
| 61 | INT-B-361 | 冷水瓶 | carafe/glass | 商业场景可复用的基础家具/设备 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 62 | INT-B-362 | 餐具套装 | tableware/place_setting | 商业场景可复用的基础家具/设备 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 63 | INT-B-363 | 托盘 | tray/handled | 商业场景可复用的基础家具/设备 | diameter_cm, height_cm, capacity_ml | Form注册+参数签收 |
| 64 | INT-B-364 | 窗帘 | curtain/pleated | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 65 | INT-B-365 | 靠垫 | cushion/bolster | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 66 | INT-B-366 | 地垫 | floor_mat/bath | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 67 | INT-B-367 | 地毯 | rug/irregular | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 68 | INT-B-368 | 桌布 | tablecloth/runner | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 69 | INT-B-369 | 盖毯 | throw/knitted | 商业场景可复用的基础家具/设备 | width_cm, length_cm, thickness_cm | Form注册+参数签收 |
| 70 | INT-B-370 | 智能温控器 | smart_thermostat/wall | 商业场景可复用的基础家具/设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 71 | INT-B-371 | 太阳能灯笼 | solar_lantern/post | 商业场景可复用的基础家具/设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 72 | INT-B-372 | 光伏板 | solar_panel/roof | 商业场景可复用的基础家具/设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 73 | INT-B-373 | 太阳能水泵 | solar_water_pump/pond | 商业场景可复用的基础家具/设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 74 | INT-B-374 | 低音炮 | subwoofer/cube | 商业场景可复用的基础家具/设备 | screen_width_cm, mount_height_cm, view_distance_cm | Form注册+参数签收 |
| 75 | INT-B-375 | 气象站 | weather_station/roof | 商业场景可复用的基础家具/设备 | power_w, tilt_deg, orientation_deg | Form注册+参数签收 |
| 76 | INT-B-376 | 灭火器 | fire_extinguisher/portable | 商业场景可复用的基础家具/设备 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 77 | INT-B-377 | 泳池盖 | pool_cover/slatted | 商业场景可复用的基础家具/设备 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 78 | INT-B-378 | 安防传感器 | security_sensor/door_window | 商业场景可复用的基础家具/设备 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 79 | INT-B-379 | 烟雾报警器 | smoke_detector/ceiling | 商业场景可复用的基础家具/设备 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 80 | INT-B-380 | 消防喷淋头 | sprinkler_head/ceiling | 商业场景可复用的基础家具/设备 | mount_height_cm, coverage_radius_cm, power_supply | Form注册+参数签收 |
| 81 | INT-B-381 | 大门 | gate/swing | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 82 | INT-B-382 | 凉亭 | gazebo/open | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 83 | INT-B-383 | 玻璃砖墙 | glass_block_wall/straight | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 84 | INT-B-384 | 玻璃隔断 | glass_partition/fixed | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 85 | INT-B-385 | 温室 | greenhouse/lean_to | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 86 | INT-B-386 | 绿篱屏障 | hedge_screen/living | 商业场景可复用的基础家具/设备 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 87 | INT-B-387 | 保温板 | insulation_panel/rigid | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 88 | INT-B-388 | 阁楼检修口 | loft_hatch/hinged | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 89 | INT-B-389 | 信箱立柱 | mailbox_post/single | 商业场景可复用的基础家具/设备 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 90 | INT-B-390 | 装饰线条 | molding/crown | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 91 | INT-B-391 | 户外楼梯 | outdoor_stair/wood | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 92 | INT-B-392 | 隔断屏风 | partition_screen/folding | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 93 | INT-B-393 | 花架廊 | pergola/wood_post | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 94 | INT-B-394 | 隐私墙 | privacy_wall/screen | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 95 | INT-B-395 | 地产围栏 | property_fence/solid | 商业场景可复用的基础家具/设备 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 96 | INT-B-396 | 坡道 | ramp/straight | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 97 | INT-B-397 | 挡土墙 | retaining_wall/block | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 98 | INT-B-398 | 屋顶天窗 | roof_skylight/fixed | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 99 | INT-B-399 | 防撞立柱 | security_bollard/fixed | 商业场景可复用的基础家具/设备 | boundary_length_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 100 | INT-B-400 | 踢脚线 | skirting/straight | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 101 | INT-B-401 | 楼梯扶手栏杆 | stair_rail/glass | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 102 | INT-B-402 | 楼梯 | staircase/straight | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 103 | INT-B-403 | 门槛 | threshold/flush | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 104 | INT-B-404 | 攀爬绿墙 | trellis_wall/lattice | 商业场景可复用的基础家具/设备 | span_cm, height_cm, post_spacing_cm | Form注册+参数签收 |
| 105 | INT-B-405 | 墙面板 | wall_panel/slat | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 106 | INT-B-406 | 墙体构件 | wall_segment/straight | 商业场景可复用的基础家具/设备 | wall_length_cm, thickness_cm, height_cm | Form注册+参数签收 |
| 107 | INT-B-407 | 墙砖 | wall_tile/square | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 108 | INT-B-408 | 墙纸 | wallpaper/roll | 商业场景可复用的基础家具/设备 | surface_length_cm, width_cm, finish_thickness_cm | Form注册+参数签收 |
| 109 | INT-B-409 | 高压清洗机 | pressure_washer/portable | 商业场景可复用的基础家具/设备 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 110 | INT-B-410 | 垃圾回收站 | recycling_station/dual_bin | 商业场景可复用的基础家具/设备 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 111 | INT-B-411 | 垃圾桶 | trash_bin/pedal | 商业场景可复用的基础家具/设备 | bay_width_cm, service_gap_cm, access_clearance_cm | Form注册+参数签收 |
| 112 | INT-B-412 | 垃圾分类箱 | waste_sorting_unit/under_sink | 商业场景可复用的基础家具/设备 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 113 | INT-B-413 | 浇水壶 | watering_can/metal | 商业场景可复用的基础家具/设备 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 114 | INT-B-414 | 干湿两用吸尘机 | wet_vac/compact | 商业场景可复用的基础家具/设备 | tool_length_cm, storage_footprint_cm, maintenance_clearance_cm | Form注册+参数签收 |
| 115 | INT-B-415 | 门槛过渡条 | threshold_transition/flush | 商业场景可复用的基础家具/设备 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 116 | INT-B-416 | 导向标识 | wayfinding_marker/floor | 商业场景可复用的基础家具/设备 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 117 | INT-B-417 | 轮椅坡道 | wheelchair_ramp/straight | 商业场景可复用的基础家具/设备 | passage_clear_cm, turning_circle_cm, ramp_grade | Form注册+参数签收 |
| 118 | INT-B-418 | 柴炉 | wood_stove/freestanding | 商业场景可复用的基础家具/设备 | device_bbox_cm, airflow_vector, duct_diameter_cm | Form注册+参数签收 |
| 119 | INT-B-419 | 花园小径 | garden_path/stepping_stone | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 120 | INT-B-420 | 花园台阶 | garden_steps/slab | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 121 | INT-B-421 | 花园龙头 | garden_tap/wall | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 122 | INT-B-422 | 花园垃圾桶 | garden_waste_bin/round | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 123 | INT-B-423 | 凉亭天幕 | gazebo_canopy/square | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 124 | INT-B-424 | 地面稳定网格 | ground_grid/grass_grid | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 125 | INT-B-425 | 天沟 | gutter/half_round | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 126 | INT-B-426 | 灌溉管道 | irrigation_pipe/drip | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 127 | INT-B-427 | 灌溉阀箱 | irrigation_valve_box/round | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 128 | INT-B-428 | 柴火棚 | log_store/open | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 129 | INT-B-429 | 户外铺垫 | outdoor_matting/tile | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 130 | INT-B-430 | 户外工具架 | outdoor_tool_rack/wall | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 131 | INT-B-431 | 遮阳伞 | parasol/center_pole | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 132 | INT-B-432 | 包裹投递箱 | parcel_drop_box/wall | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 133 | INT-B-433 | 露台铺装 | patio_paving/slab | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 134 | INT-B-434 | 凉亭遮阳顶 | pergola_roof/louvered | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 135 | INT-B-435 | 宠物洗澡站 | pet_washing_station/ground | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 136 | INT-B-436 | 池塘 | pond/lined | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 137 | INT-B-437 | 泳池 | pool/plunge | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 138 | INT-B-438 | 泳池过滤器 | pool_filter/cartridge | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 139 | INT-B-439 | 泳池梯 | pool_ladder/fixed | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 140 | INT-B-440 | 泳池水泵 | pool_pump/above_ground | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 141 | INT-B-441 | 泳池安全盖 | pool_safety_cover/rigid | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 142 | INT-B-442 | 泳池浮渣器 | pool_skimmer/surface | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 143 | INT-B-443 | 户外隐私屏风 | privacy_screen/folding | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 144 | INT-B-444 | 雨水桶 | rain_barrel/round | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 145 | INT-B-445 | 雨链 | rain_chain/cup | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 146 | INT-B-446 | 抬高平台 | raised_terrace/timber | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 147 | INT-B-447 | 伸缩遮阳篷 | retractable_awning/wall | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 148 | INT-B-448 | 屋顶露台支座 | roof_terrace_pedestal/adjustable | 商业场景可复用的基础家具/设备 | surface_area_m2, slope_percent, thickness_cm | Form注册+参数签收 |
| 149 | INT-B-449 | 遮阳帆 | shade_sail/triangular | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 150 | INT-B-450 | 渗水坑 | soakaway/crate | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 151 | INT-B-451 | 水疗池 | spa_tub/inflatable | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 152 | INT-B-452 | 喷灌器 | sprinkler/pop_up | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 153 | INT-B-453 | 日光躺椅 | sun_lounger/adjustable | 商业场景可复用的基础家具/设备 | ground_footprint_cm, weather_exposure, anchor_type | Form注册+参数签收 |
| 154 | INT-B-454 | 遮阳架 | sunshade_frame/free_standing | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 155 | INT-B-455 | 地表排水口 | surface_drain/channel | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 156 | INT-B-456 | 户外垂直卷帘 | vertical_outdoor_blind/roller | 商业场景可复用的基础家具/设备 | span_cm, projection_cm, deploy_angle_deg | Form注册+参数签收 |
| 157 | INT-B-457 | 蓄雨桶 | water_butt/tank | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 158 | INT-B-458 | 水渠 | water_channel/linear | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 159 | INT-B-459 | 浇水定时器 | water_timer/hose | 商业场景可复用的基础家具/设备 | water_flow_lpm, pipe_diameter_cm, run_length_cm | Form注册+参数签收 |
| 160 | INT-B-460 | 瀑布 | waterfall/rock | 商业场景可复用的基础家具/设备 | basin_width_cm, water_depth_cm, capacity_l | Form注册+参数签收 |
| 161 | INT-B-461 | 垃圾桶棚 | wheelie_bin_shelter/single | 商业场景可复用的基础家具/设备 | utility_footprint_cm, service_gap_cm, wind_stability | Form注册+参数签收 |
| 162 | INT-B-462 | 镜子 | mirror/arched | 商业场景可复用的基础家具/设备 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 163 | INT-B-463 | 相框 | picture_frame/round | 商业场景可复用的基础家具/设备 | width_cm, height_cm, frame_width_cm | Form注册+参数签收 |
| 164 | INT-B-464 | 床头柜 | bedside_table/open | 商业场景可复用的基础家具/设备 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 165 | INT-B-465 | 茶几 | coffee_table/lift_top | 商业场景可复用的基础家具/设备 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 166 | INT-B-466 | 玄关条桌 | console_table/drawer | 商业场景可复用的基础家具/设备 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 167 | INT-B-467 | 边几 | side_table/rect | 商业场景可复用的基础家具/设备 | top_width_cm, top_depth_cm, top_height_cm | Form注册+参数签收 |
| 168 | INT-B-468 | 鲜花 | flowers/cut_bundle | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 169 | INT-B-469 | 盆栽植物 | plant/tall_tree | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 170 | INT-B-470 | 花盆 | plant_pot/square | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 171 | INT-B-471 | 玻璃生态瓶 | terrarium/glass_dome | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 172 | INT-B-472 | 修剪造型植物 | topiary/sphere | 商业场景可复用的基础家具/设备 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 173 | INT-B-473 | 树 | tree/deciduous | 商业场景可复用的基础家具/设备 | planting_density, root_depth_cm, canopy_cm | Form注册+参数签收 |
| 174 | INT-B-474 | 攀爬花架 | trellis/fan | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 175 | INT-B-475 | 花瓶 | vase/tabletop | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 176 | INT-B-476 | 垂直花园 | vertical_garden/living_wall | 商业场景可复用的基础家具/设备 | pot_diameter_cm, canopy_width_cm, height_cm | Form注册+参数签收 |
| 177 | INT-B-477 | 书挡 | bookend/single | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 178 | INT-B-478 | 书本 | books/open | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 179 | INT-B-479 | 钟表 | clock/mantel | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 180 | INT-B-480 | 钢琴 | piano/upright | 商业场景可复用的基础家具/设备 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 181 | INT-B-481 | 雕塑 | sculpture/abstract | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 182 | INT-B-482 | 缝纫机 | sewing_machine/tabletop | 商业场景可复用的基础家具/设备 | instrument_bbox_cm, playing_clearance_cm, mount_type | Form注册+参数签收 |
| 183 | INT-B-483 | 雨伞架 | umbrella_stand/round | 商业场景可复用的基础家具/设备 | width_cm, depth_cm, height_cm | Form注册+参数签收 |
| 184 | INT-B-484 | 游戏垫 | play_mat/foam_tile | 商业场景可复用的基础家具/设备 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 185 | INT-B-485 | 游戏小屋 | playhouse/wood | 商业场景可复用的基础家具/设备 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 186 | INT-B-486 | 儿童游戏围栏 | playpen/foldable | 商业场景可复用的基础家具/设备 | reach_height_cm, load_kg, anti_tip | Form注册+参数签收 |
| 187 | INT-B-487 | 沙坑 | sandbox/rect | 商业场景可复用的基础家具/设备 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 188 | INT-B-488 | 滑梯 | slide/freestanding | 商业场景可复用的基础家具/设备 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 189 | INT-B-489 | 秋千架 | swing_set/single | 商业场景可复用的基础家具/设备 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 190 | INT-B-490 | 蹦床 | trampoline/round | 商业场景可复用的基础家具/设备 | play_zone_cm, fall_height_cm, safety_clearance_cm | Form注册+参数签收 |
| 191 | INT-B-491 | 气球 | balloon/arch | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 192 | INT-B-492 | 横幅 | banner/flag | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 193 | INT-B-493 | 床 | bed/storage | 商业场景可复用的基础家具/设备 | sleep_width_cm, sleep_length_cm, frame_width_cm | Form注册+参数签收 |
| 194 | INT-B-494 | 蛋糕 | cake/standard | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 195 | INT-B-495 | 装饰彩带 | garland/foliage | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 196 | INT-B-496 | 礼物盒 | gift_box/cylinder | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 197 | INT-B-497 | 节庆树 | holiday_tree/tabletop | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 198 | INT-B-498 | 灯笼 | lantern/paper | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 199 | INT-B-499 | 挂饰 | ornament/bauble | 商业场景可复用的基础家具/设备 | occupied_width_cm, height_cm, quantity | Form注册+参数签收 |
| 200 | INT-B-500 | 户外节庆灯 | outdoor_festival_lights/festoon | 商业场景可复用的基础家具/设备 | light_clearance_cm, wind_load, anchor_type | Form注册+参数签收 |

## 五、200 个逐项制作与出厂审核任务

### Task INT-B-301 · 展会组合展品台

- **身份/当前阶段**：Family=expo_modular_stand，Form=product_platform，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展会组合展品台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 product_platform。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-301.json

### Task INT-B-302 · 展会绷布隔断

- **身份/当前阶段**：Family=expo_partition_fabric，Form=tension，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展会绷布隔断，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 tension。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-302.json

### Task INT-B-303 · 展会地面过线板

- **身份/当前阶段**：Family=expo_floor_cable_cover，Form=rubber，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展会地面过线板，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 rubber。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-303.json

### Task INT-B-304 · 活动拼装舞台

- **身份/当前阶段**：Family=event_mobile_stage，Form=modular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动拼装舞台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-304.json

### Task INT-B-305 · 舞台踏步

- **身份/当前阶段**：Family=event_stage_steps，Form=four_riser，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：舞台踏步，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 four_riser。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-305.json

### Task INT-B-306 · 活动演讲台

- **身份/当前阶段**：Family=event_podium，Form=lectern，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动演讲台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 lectern。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-306.json

### Task INT-B-307 · 活动音箱三脚架

- **身份/当前阶段**：Family=event_sound_speaker_stand，Form=tripod，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动音箱三脚架，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 tripod。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-307.json

### Task INT-B-308 · 活动灯光桁架

- **身份/当前阶段**：Family=event_light_truss，Form=straight，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动灯光桁架，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-308.json

### Task INT-B-309 · 活动场地人流护栏

- **身份/当前阶段**：Family=event_crowd_control_barrier，Form=interlock，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动场地人流护栏，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 interlock。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-309.json

### Task INT-B-310 · 活动检票扫码门

- **身份/当前阶段**：Family=event_ticket_scan_gate，Form=pedestal，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：活动检票扫码门，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 pedestal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-310.json

### Task INT-B-311 · 公共服务玻璃接待窗口

- **身份/当前阶段**：Family=public_service_counter，Form=glazed，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共服务玻璃接待窗口，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 glazed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-311.json

### Task INT-B-312 · 排号自助取号机

- **身份/当前阶段**：Family=public_number_ticket_kiosk，Form=standing，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：排号自助取号机，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 standing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-312.json

### Task INT-B-313 · 公共排队叫号屏

- **身份/当前阶段**：Family=public_queue_display_screen，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共排队叫号屏，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-313.json

### Task INT-B-314 · 大厅五联排等候椅

- **身份/当前阶段**：Family=public_waiting_chair_bank，Form=five_seat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：大厅五联排等候椅，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 five_seat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-314.json

### Task INT-B-315 · 无障碍低位服务台

- **身份/当前阶段**：Family=public_accessible_service_desk，Form=lowered，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：无障碍低位服务台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 lowered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-315.json

### Task INT-B-316 · 公共办事立式填写台

- **身份/当前阶段**：Family=public_document_writing_stand，Form=standing，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共办事立式填写台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 standing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-316.json

### Task INT-B-317 · 文件投递箱

- **身份/当前阶段**：Family=public_document_drop_box，Form=lockable，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：文件投递箱，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 lockable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-317.json

### Task INT-B-318 · 公共资料宣传册架

- **身份/当前阶段**：Family=public_pamphlet_shelf，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共资料宣传册架，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-318.json

### Task INT-B-319 · 失物招领分类柜

- **身份/当前阶段**：Family=public_lost_found_cabinet，Form=segmented，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：失物招领分类柜，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 segmented。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-319.json

### Task INT-B-320 · 公共信息自助终端

- **身份/当前阶段**：Family=public_information_kiosk，Form=touchscreen，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共信息自助终端，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 touchscreen。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-320.json

### Task INT-B-321 · 银行现金柜台窗口

- **身份/当前阶段**：Family=bank_cashier_window，Form=security，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：银行现金柜台窗口，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 security。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-321.json

### Task INT-B-322 · 银行自助取款机罩

- **身份/当前阶段**：Family=bank_atm_enclosure，Form=in_wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：银行自助取款机罩，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 in_wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-322.json

### Task INT-B-323 · 银行自助存款台

- **身份/当前阶段**：Family=bank_deposit_counter，Form=recessed，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：银行自助存款台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 recessed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-323.json

### Task INT-B-324 · 银行私密咨询间卡座

- **身份/当前阶段**：Family=bank_private_consultation_pod，Form=four_person，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：银行私密咨询间卡座，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 four_person。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-324.json

### Task INT-B-325 · 银行排号器立架

- **身份/当前阶段**：Family=bank_queue_ticket_stand，Form=countertop，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：银行排号器立架，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-325.json

### Task INT-B-326 · 图书馆自助借还机

- **身份/当前阶段**：Family=library_self_checkout_machine，Form=single，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书馆自助借还机，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-326.json

### Task INT-B-327 · 图书消毒柜外观

- **身份/当前阶段**：Family=library_book_sanitizer，Form=cupboard，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书消毒柜外观，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 cupboard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-327.json

### Task INT-B-328 · 公共洗手间婴儿护理台

- **身份/当前阶段**：Family=public_restroom_baby_station，Form=folding，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共洗手间婴儿护理台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-328.json

### Task INT-B-329 · 公共洗手间感应水龙头

- **身份/当前阶段**：Family=public_restroom_touchless_faucet，Form=sensor，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共洗手间感应水龙头，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 sensor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-329.json

### Task INT-B-330 · 公共场所分类垃圾箱

- **身份/当前阶段**：Family=public_recycling_bin_bank，Form=multi_stream，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共场所分类垃圾箱，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 multi_stream。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-330.json

### Task INT-B-331 · 双面公共指示牌立柱

- **身份/当前阶段**：Family=public_signage_post，Form=two_sided，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双面公共指示牌立柱，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 two_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-331.json

### Task INT-B-332 · 公共饮水台

- **身份/当前阶段**：Family=public_drinking_fountain，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共饮水台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-332.json

### Task INT-B-333 · 公共衣帽寄存柜台

- **身份/当前阶段**：Family=public_coat_check_counter，Form=ticketed，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共衣帽寄存柜台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 ticketed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-333.json

### Task INT-B-334 · 安检滚筒检查台

- **身份/当前阶段**：Family=public_security_screening_table，Form=roller，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：安检滚筒检查台，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 roller。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-334.json

### Task INT-B-335 · 公共急救箱壁柜

- **身份/当前阶段**：Family=public_first_aid_wall_box，Form=sealed，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：公共急救箱壁柜，用于公共服务 / 交通大厅 / 银行的独立可参数化模型，目标形态为 sealed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-335.json

### Task INT-B-336 · 书桌

- **身份/当前阶段**：Family=desk，Form=L_corner，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：simple, with_drawers。本次目标不得与基线重复。
- **模型用途及关键结构**：书桌，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 L_corner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-336.json

### Task INT-B-337 · 打印机

- **身份/当前阶段**：Family=printer，Form=desktop，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：打印机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 desktop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-337.json

### Task INT-B-338 · 引体向上杠

- **身份/当前阶段**：Family=pullup_bar，Form=doorway，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：引体向上杠，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 doorway。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-338.json

### Task INT-B-339 · 划船机

- **身份/当前阶段**：Family=rowing_machine，Form=foldable，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：划船机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 foldable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-339.json

### Task INT-B-340 · 扫描仪

- **身份/当前阶段**：Family=scanner，Form=flatbed，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：扫描仪，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 flatbed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-340.json

### Task INT-B-341 · 跑步机

- **身份/当前阶段**：Family=treadmill，Form=folding，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：跑步机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-341.json

### Task INT-B-342 · 重量架

- **身份/当前阶段**：Family=weight_rack，Form=squat，类别=workstations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：重量架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 squat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm, width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-342.json

### Task INT-B-343 · 靴子沥水盘

- **身份/当前阶段**：Family=boot_tray，Form=rubber，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：metal。本次目标不得与基线重复。
- **模型用途及关键结构**：靴子沥水盘，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rubber。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, mounting_height_cm, door_swing_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-343.json

### Task INT-B-344 · 储物柜

- **身份/当前阶段**：Family=cabinet，Form=display，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：nightstand, sideboard, tv_console。本次目标不得与基线重复。
- **模型用途及关键结构**：储物柜，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 display。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-344.json

### Task INT-B-345 · 抽屉柜

- **身份/当前阶段**：Family=chest_of_drawers，Form=wide，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：tall。本次目标不得与基线重复。
- **模型用途及关键结构**：抽屉柜，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wide。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-345.json

### Task INT-B-346 · 衣帽架

- **身份/当前阶段**：Family=coat_rack，Form=wall_hooks，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：floor。本次目标不得与基线重复。
- **模型用途及关键结构**：衣帽架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall_hooks。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-346.json

### Task INT-B-347 · 搁板架

- **身份/当前阶段**：Family=shelf，Form=modular，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：bookcase, wall_shelf。本次目标不得与基线重复。
- **模型用途及关键结构**：搁板架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-347.json

### Task INT-B-348 · 收纳篮

- **身份/当前阶段**：Family=storage_basket，Form=rect，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：收纳篮，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-348.json

### Task INT-B-349 · 衣柜

- **身份/当前阶段**：Family=wardrobe，Form=corner，类别=storage；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：sliding, two_door。本次目标不得与基线重复。
- **模型用途及关键结构**：衣柜，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 corner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-349.json

### Task INT-B-350 · 扶手椅

- **身份/当前阶段**：Family=armchair，Form=recliner，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：lounge, wood_frame。本次目标不得与基线重复。
- **模型用途及关键结构**：扶手椅，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 recliner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-350.json

### Task INT-B-351 · 卡座长凳

- **身份/当前阶段**：Family=banquette，Form=standard，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：L_corner, straight。本次目标不得与基线重复。
- **模型用途及关键结构**：卡座长凳，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-351.json

### Task INT-B-352 · 长凳

- **身份/当前阶段**：Family=bench，Form=dining，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：dining_straight, entry。本次目标不得与基线重复。
- **模型用途及关键结构**：长凳，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 dining。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-352.json

### Task INT-B-353 · 椅子

- **身份/当前阶段**：Family=chair，Form=standard，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：dining_wood, folding, rocking, upholstered。本次目标不得与基线重复。
- **模型用途及关键结构**：椅子，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-353.json

### Task INT-B-354 · 脚凳

- **身份/当前阶段**：Family=ottoman，Form=square，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：脚凳，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-354.json

### Task INT-B-355 · 沙发

- **身份/当前阶段**：Family=sofa，Form=sleeper，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：L_corner, three_seat, two_seat。本次目标不得与基线重复。
- **模型用途及关键结构**：沙发，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 sleeper。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-355.json

### Task INT-B-356 · 凳子

- **身份/当前阶段**：Family=stool，Form=bar，类别=seating；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：backless。本次目标不得与基线重复。
- **模型用途及关键结构**：凳子，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 bar。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：靠背、座垫、扶手、支架、支脚与软包缝线。坐面高度、靠背倾斜、支脚贴地、软包厚度和扶手净空；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm, upholstery_ref, frame_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：织物/皮革替代、木材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-356.json

### Task INT-B-357 · 蜡烛

- **身份/当前阶段**：Family=candle，Form=standard，类别=lighting；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：pillar, taper, tealight。本次目标不得与基线重复。
- **模型用途及关键结构**：蜡烛，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-357.json

### Task INT-B-358 · 灯具

- **身份/当前阶段**：Family=lamp，Form=wall_sconce，类别=lighting；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：floor_arc, floor_tripod, pendant_dome, pendant_globe, table_ceramic。本次目标不得与基线重复。
- **模型用途及关键结构**：灯具，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall_sconce。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-358.json

### Task INT-B-359 · 灯串

- **身份/当前阶段**：Family=string_lights，Form=festoon，类别=lighting；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：wall_drape。本次目标不得与基线重复。
- **模型用途及关键结构**：灯串，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 festoon。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、灯罩、光源、线缆、吊装/墙装机构。光源朝向、安装锚点、色温参数、灯罩厚度；禁止纯方块占位。
- **参数/编辑要求**：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm, width_cm, depth_cm, height_cm, color_temperature_kelvin, mount_type, shade_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、陶瓷、玻璃、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-359.json

### Task INT-B-360 · 餐桌

- **身份/当前阶段**：Family=table，Form=new_rect，类别=dining_tables；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：drop_leaf, extendable, oval, rect, round, square。本次目标不得与基线重复。
- **模型用途及关键结构**：餐桌，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 new_rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：桌面、桌边、支架/桌脚、横撑、连接结构。桌高、腿部容纳空间、桌边倒角、桌面平整度；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石材、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-360.json

### Task INT-B-361 · 冷水瓶

- **身份/当前阶段**：Family=carafe，Form=glass，类别=tabletop；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：ceramic。本次目标不得与基线重复。
- **模型用途及关键结构**：冷水瓶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-361.json

### Task INT-B-362 · 餐具套装

- **身份/当前阶段**：Family=tableware，Form=place_setting，类别=tabletop；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：teapot_set。本次目标不得与基线重复。
- **模型用途及关键结构**：餐具套装，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 place_setting。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-362.json

### Task INT-B-363 · 托盘

- **身份/当前阶段**：Family=tray，Form=handled，类别=tabletop；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：rect, round。本次目标不得与基线重复。
- **模型用途及关键结构**：托盘，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 handled。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：容器、把手、杯口/开口、底面、饰边。壁厚、杯口闭合、微小零件连接和稳定着地；禁止纯方块占位。
- **参数/编辑要求**：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-363.json

### Task INT-B-364 · 窗帘

- **身份/当前阶段**：Family=curtain，Form=pleated，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：straight。本次目标不得与基线重复。
- **模型用途及关键结构**：窗帘，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 pleated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-364.json

### Task INT-B-365 · 靠垫

- **身份/当前阶段**：Family=cushion，Form=bolster，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：lumbar, round, square。本次目标不得与基线重复。
- **模型用途及关键结构**：靠垫，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 bolster。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-365.json

### Task INT-B-366 · 地垫

- **身份/当前阶段**：Family=floor_mat，Form=bath，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：door。本次目标不得与基线重复。
- **模型用途及关键结构**：地垫，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 bath。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-366.json

### Task INT-B-367 · 地毯

- **身份/当前阶段**：Family=rug，Form=irregular，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：rect, round, runner。本次目标不得与基线重复。
- **模型用途及关键结构**：地毯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 irregular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-367.json

### Task INT-B-368 · 桌布

- **身份/当前阶段**：Family=tablecloth，Form=runner，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：fitted_drop。本次目标不得与基线重复。
- **模型用途及关键结构**：桌布，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 runner。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-368.json

### Task INT-B-369 · 盖毯

- **身份/当前阶段**：Family=throw，Form=knitted，类别=soft_furnishings；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：draped, folded。本次目标不得与基线重复。
- **模型用途及关键结构**：盖毯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 knitted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：面料正反层、边缝、褶皱、下垂体、固定连接。真实厚度和垂坠、正确 UV 缝边与真实世界纹理尺度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm, depth_cm, height_cm, fabric_ref, fold_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：亚麻、棉、软包织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-369.json

### Task INT-B-370 · 智能温控器

- **身份/当前阶段**：Family=smart_thermostat，Form=wall，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：智能温控器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-370.json

### Task INT-B-371 · 太阳能灯笼

- **身份/当前阶段**：Family=solar_lantern，Form=post，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：太阳能灯笼，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-371.json

### Task INT-B-372 · 光伏板

- **身份/当前阶段**：Family=solar_panel，Form=roof，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：光伏板，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 roof。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-372.json

### Task INT-B-373 · 太阳能水泵

- **身份/当前阶段**：Family=solar_water_pump，Form=pond，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：太阳能水泵，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 pond。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-373.json

### Task INT-B-374 · 低音炮

- **身份/当前阶段**：Family=subwoofer，Form=cube，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：低音炮，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 cube。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-374.json

### Task INT-B-375 · 气象站

- **身份/当前阶段**：Family=weather_station，Form=roof，类别=media_smart_home；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：气象站，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 roof。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：屏幕/外壳、功能面、接口、旋钮、散热与固定支架。屏幕透亮但不白屏、接口朝向、散热通道与挂载；禁止纯方块占位。
- **参数/编辑要求**：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：深色金属、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-375.json

### Task INT-B-376 · 灭火器

- **身份/当前阶段**：Family=fire_extinguisher，Form=portable，类别=safety_security；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灭火器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-376.json

### Task INT-B-377 · 泳池盖

- **身份/当前阶段**：Family=pool_cover，Form=slatted，类别=safety_security；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池盖，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 slatted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-377.json

### Task INT-B-378 · 安防传感器

- **身份/当前阶段**：Family=security_sensor，Form=door_window，类别=safety_security；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：安防传感器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 door_window。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-378.json

### Task INT-B-379 · 烟雾报警器

- **身份/当前阶段**：Family=smoke_detector，Form=ceiling，类别=safety_security；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：烟雾报警器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 ceiling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-379.json

### Task INT-B-380 · 消防喷淋头

- **身份/当前阶段**：Family=sprinkler_head，Form=ceiling，类别=safety_security；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：消防喷淋头，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 ceiling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：探测区、外壳、镜头/指示灯、底座和固定件。朝向清楚，标明功能为视觉模型而非已验证安全装置；禁止纯方块占位。
- **参数/编辑要求**：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-380.json

### Task INT-B-381 · 大门

- **身份/当前阶段**：Family=gate，Form=swing，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：大门，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 swing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-381.json

### Task INT-B-382 · 凉亭

- **身份/当前阶段**：Family=gazebo，Form=open，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：凉亭，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-382.json

### Task INT-B-383 · 玻璃砖墙

- **身份/当前阶段**：Family=glass_block_wall，Form=straight，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：玻璃砖墙，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-383.json

### Task INT-B-384 · 玻璃隔断

- **身份/当前阶段**：Family=glass_partition，Form=fixed，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：玻璃隔断，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 fixed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-384.json

### Task INT-B-385 · 温室

- **身份/当前阶段**：Family=greenhouse，Form=lean_to，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：温室，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 lean_to。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-385.json

### Task INT-B-386 · 绿篱屏障

- **身份/当前阶段**：Family=hedge_screen，Form=living，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：绿篱屏障，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 living。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-386.json

### Task INT-B-387 · 保温板

- **身份/当前阶段**：Family=insulation_panel，Form=rigid，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：保温板，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rigid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-387.json

### Task INT-B-388 · 阁楼检修口

- **身份/当前阶段**：Family=loft_hatch，Form=hinged，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：阁楼检修口，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 hinged。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-388.json

### Task INT-B-389 · 信箱立柱

- **身份/当前阶段**：Family=mailbox_post，Form=single，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：信箱立柱，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-389.json

### Task INT-B-390 · 装饰线条

- **身份/当前阶段**：Family=molding，Form=crown，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰线条，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 crown。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-390.json

### Task INT-B-391 · 户外楼梯

- **身份/当前阶段**：Family=outdoor_stair，Form=wood，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外楼梯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-391.json

### Task INT-B-392 · 隔断屏风

- **身份/当前阶段**：Family=partition_screen，Form=folding，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：隔断屏风，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-392.json

### Task INT-B-393 · 花架廊

- **身份/当前阶段**：Family=pergola，Form=wood_post，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花架廊，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wood_post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-393.json

### Task INT-B-394 · 隐私墙

- **身份/当前阶段**：Family=privacy_wall，Form=screen，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：隐私墙，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 screen。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-394.json

### Task INT-B-395 · 地产围栏

- **身份/当前阶段**：Family=property_fence，Form=solid，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地产围栏，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 solid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-395.json

### Task INT-B-396 · 坡道

- **身份/当前阶段**：Family=ramp，Form=straight，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：坡道，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-396.json

### Task INT-B-397 · 挡土墙

- **身份/当前阶段**：Family=retaining_wall，Form=block，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：挡土墙，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 block。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-397.json

### Task INT-B-398 · 屋顶天窗

- **身份/当前阶段**：Family=roof_skylight，Form=fixed，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：屋顶天窗，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 fixed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-398.json

### Task INT-B-399 · 防撞立柱

- **身份/当前阶段**：Family=security_bollard，Form=fixed，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：防撞立柱，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 fixed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-399.json

### Task INT-B-400 · 踢脚线

- **身份/当前阶段**：Family=skirting，Form=straight，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：踢脚线，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-400.json

### Task INT-B-401 · 楼梯扶手栏杆

- **身份/当前阶段**：Family=stair_rail，Form=glass，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：楼梯扶手栏杆，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 glass。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-401.json

### Task INT-B-402 · 楼梯

- **身份/当前阶段**：Family=staircase，Form=straight，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：楼梯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type, glass_transmission 等 13 个语义字段。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-402.json

### Task INT-B-403 · 门槛

- **身份/当前阶段**：Family=threshold，Form=flush，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：门槛，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 flush。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-403.json

### Task INT-B-404 · 攀爬绿墙

- **身份/当前阶段**：Family=trellis_wall，Form=lattice，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：攀爬绿墙，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 lattice。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-404.json

### Task INT-B-405 · 墙面板

- **身份/当前阶段**：Family=wall_panel，Form=slat，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：墙面板，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 slat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-405.json

### Task INT-B-406 · 墙体构件

- **身份/当前阶段**：Family=wall_segment，Form=straight，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：墙体构件，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context, width_cm, depth_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-406.json

### Task INT-B-407 · 墙砖

- **身份/当前阶段**：Family=wall_tile，Form=square，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：墙砖，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-407.json

### Task INT-B-408 · 墙纸

- **身份/当前阶段**：Family=wallpaper，Form=roll，类别=architectural_shell；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：墙纸，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 roll。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：板材/墙身、结构框、洞口、五金、挂载件。准确安装面、与墙体开口吻合、内外侧朝向；禁止纯方块占位。
- **参数/编辑要求**：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition, depth_cm, height_cm, panel_thickness_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：墙漆、玻璃、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-408.json

### Task INT-B-409 · 高压清洗机

- **身份/当前阶段**：Family=pressure_washer，Form=portable，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：高压清洗机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 portable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-409.json

### Task INT-B-410 · 垃圾回收站

- **身份/当前阶段**：Family=recycling_station，Form=dual_bin，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：垃圾回收站，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 dual_bin。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-410.json

### Task INT-B-411 · 垃圾桶

- **身份/当前阶段**：Family=trash_bin，Form=pedal，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：垃圾桶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 pedal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-411.json

### Task INT-B-412 · 垃圾分类箱

- **身份/当前阶段**：Family=waste_sorting_unit，Form=under_sink，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：垃圾分类箱，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 under_sink。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-412.json

### Task INT-B-413 · 浇水壶

- **身份/当前阶段**：Family=watering_can，Form=metal，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：浇水壶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 metal。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-413.json

### Task INT-B-414 · 干湿两用吸尘机

- **身份/当前阶段**：Family=wet_vac，Form=compact，类别=laundry_utility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：干湿两用吸尘机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 compact。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：支架、清洁容器、滑轮、手柄、上盖和层板。取放/推拉净空、转轮真实铰接与操作位；禁止纯方块占位。
- **参数/编辑要求**：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-414.json

### Task INT-B-415 · 门槛过渡条

- **身份/当前阶段**：Family=threshold_transition，Form=flush，类别=circulation_accessibility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：门槛过渡条，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 flush。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-415.json

### Task INT-B-416 · 导向标识

- **身份/当前阶段**：Family=wayfinding_marker，Form=floor，类别=circulation_accessibility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：导向标识，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 floor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-416.json

### Task INT-B-417 · 轮椅坡道

- **身份/当前阶段**：Family=wheelchair_ramp，Form=straight，类别=circulation_accessibility；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：轮椅坡道，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 straight。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：栏杆、坡面、转角、固定底座、手握部与连接件。净宽、障碍回避、倒角；功能安全性需另行认证；禁止纯方块占位。
- **参数/编辑要求**：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm, width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、石材、木；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-417.json

### Task INT-B-418 · 柴炉

- **身份/当前阶段**：Family=wood_stove，Form=freestanding，类别=climate_air；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：柴炉，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主机、回风/出风格栅、滤网、固定耳和面板。风口无遮挡、进风方向、可拆卸组件；禁止纯方块占位。
- **参数/编辑要求**：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：塑料、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-418.json

### Task INT-B-419 · 花园小径

- **身份/当前阶段**：Family=garden_path，Form=stepping_stone，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园小径，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 stepping_stone。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-419.json

### Task INT-B-420 · 花园台阶

- **身份/当前阶段**：Family=garden_steps，Form=slab，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园台阶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 slab。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-420.json

### Task INT-B-421 · 花园龙头

- **身份/当前阶段**：Family=garden_tap，Form=wall，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园龙头，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-421.json

### Task INT-B-422 · 花园垃圾桶

- **身份/当前阶段**：Family=garden_waste_bin，Form=round，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：花园垃圾桶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-422.json

### Task INT-B-423 · 凉亭天幕

- **身份/当前阶段**：Family=gazebo_canopy，Form=square，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：凉亭天幕，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-423.json

### Task INT-B-424 · 地面稳定网格

- **身份/当前阶段**：Family=ground_grid，Form=grass_grid，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地面稳定网格，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 grass_grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-424.json

### Task INT-B-425 · 天沟

- **身份/当前阶段**：Family=gutter，Form=half_round，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：天沟，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 half_round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-425.json

### Task INT-B-426 · 灌溉管道

- **身份/当前阶段**：Family=irrigation_pipe，Form=drip，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灌溉管道，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 drip。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-426.json

### Task INT-B-427 · 灌溉阀箱

- **身份/当前阶段**：Family=irrigation_valve_box，Form=round，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灌溉阀箱，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-427.json

### Task INT-B-428 · 柴火棚

- **身份/当前阶段**：Family=log_store，Form=open，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：柴火棚，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-428.json

### Task INT-B-429 · 户外铺垫

- **身份/当前阶段**：Family=outdoor_matting，Form=tile，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外铺垫，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-429.json

### Task INT-B-430 · 户外工具架

- **身份/当前阶段**：Family=outdoor_tool_rack，Form=wall，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外工具架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-430.json

### Task INT-B-431 · 遮阳伞

- **身份/当前阶段**：Family=parasol，Form=center_pole，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：遮阳伞，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 center_pole。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-431.json

### Task INT-B-432 · 包裹投递箱

- **身份/当前阶段**：Family=parcel_drop_box，Form=wall，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：包裹投递箱，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-432.json

### Task INT-B-433 · 露台铺装

- **身份/当前阶段**：Family=patio_paving，Form=slab，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：露台铺装，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 slab。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-433.json

### Task INT-B-434 · 凉亭遮阳顶

- **身份/当前阶段**：Family=pergola_roof，Form=louvered，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：凉亭遮阳顶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 louvered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-434.json

### Task INT-B-435 · 宠物洗澡站

- **身份/当前阶段**：Family=pet_washing_station，Form=ground，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：宠物洗澡站，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 ground。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-435.json

### Task INT-B-436 · 池塘

- **身份/当前阶段**：Family=pond，Form=lined，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：池塘，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 lined。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-436.json

### Task INT-B-437 · 泳池

- **身份/当前阶段**：Family=pool，Form=plunge，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 plunge。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-437.json

### Task INT-B-438 · 泳池过滤器

- **身份/当前阶段**：Family=pool_filter，Form=cartridge，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池过滤器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 cartridge。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-438.json

### Task INT-B-439 · 泳池梯

- **身份/当前阶段**：Family=pool_ladder，Form=fixed，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池梯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 fixed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-439.json

### Task INT-B-440 · 泳池水泵

- **身份/当前阶段**：Family=pool_pump，Form=above_ground，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池水泵，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 above_ground。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-440.json

### Task INT-B-441 · 泳池安全盖

- **身份/当前阶段**：Family=pool_safety_cover，Form=rigid，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池安全盖，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rigid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-441.json

### Task INT-B-442 · 泳池浮渣器

- **身份/当前阶段**：Family=pool_skimmer，Form=surface，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泳池浮渣器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 surface。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-442.json

### Task INT-B-443 · 户外隐私屏风

- **身份/当前阶段**：Family=privacy_screen，Form=folding，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外隐私屏风，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-443.json

### Task INT-B-444 · 雨水桶

- **身份/当前阶段**：Family=rain_barrel，Form=round，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：雨水桶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-444.json

### Task INT-B-445 · 雨链

- **身份/当前阶段**：Family=rain_chain，Form=cup，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：雨链，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 cup。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-445.json

### Task INT-B-446 · 抬高平台

- **身份/当前阶段**：Family=raised_terrace，Form=timber，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：抬高平台，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 timber。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-446.json

### Task INT-B-447 · 伸缩遮阳篷

- **身份/当前阶段**：Family=retractable_awning，Form=wall，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：伸缩遮阳篷，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-447.json

### Task INT-B-448 · 屋顶露台支座

- **身份/当前阶段**：Family=roof_terrace_pedestal，Form=adjustable，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：屋顶露台支座，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-448.json

### Task INT-B-449 · 遮阳帆

- **身份/当前阶段**：Family=shade_sail，Form=triangular，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：遮阳帆，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 triangular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-449.json

### Task INT-B-450 · 渗水坑

- **身份/当前阶段**：Family=soakaway，Form=crate，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：渗水坑，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 crate。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-450.json

### Task INT-B-451 · 水疗池

- **身份/当前阶段**：Family=spa_tub，Form=inflatable，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水疗池，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 inflatable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-451.json

### Task INT-B-452 · 喷灌器

- **身份/当前阶段**：Family=sprinkler，Form=pop_up，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：喷灌器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 pop_up。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-452.json

### Task INT-B-453 · 日光躺椅

- **身份/当前阶段**：Family=sun_lounger，Form=adjustable，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：日光躺椅，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-453.json

### Task INT-B-454 · 遮阳架

- **身份/当前阶段**：Family=sunshade_frame，Form=free_standing，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：遮阳架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 free_standing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-454.json

### Task INT-B-455 · 地表排水口

- **身份/当前阶段**：Family=surface_drain，Form=channel，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地表排水口，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 channel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-455.json

### Task INT-B-456 · 户外垂直卷帘

- **身份/当前阶段**：Family=vertical_outdoor_blind，Form=roller，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外垂直卷帘，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 roller。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查铰链/滑轨、开合轨迹、壁面朝向和墙体切割净空。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-456.json

### Task INT-B-457 · 蓄雨桶

- **身份/当前阶段**：Family=water_butt，Form=tank，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蓄雨桶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tank。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-457.json

### Task INT-B-458 · 水渠

- **身份/当前阶段**：Family=water_channel，Form=linear，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：水渠，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 linear。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-458.json

### Task INT-B-459 · 浇水定时器

- **身份/当前阶段**：Family=water_timer，Form=hose，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：浇水定时器，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 hose。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-459.json

### Task INT-B-460 · 瀑布

- **身份/当前阶段**：Family=waterfall，Form=rock，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：瀑布，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rock。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-460.json

### Task INT-B-461 · 垃圾桶棚

- **身份/当前阶段**：Family=wheelie_bin_shelter，Form=single，类别=outdoor_garden；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：垃圾桶棚，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、支座、排水点、连接件及户外接触部。接地、排水/朝向和适当户外材质；禁止纯方块占位。
- **参数/编辑要求**：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：防腐木、金属、石材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-461.json

### Task INT-B-462 · 镜子

- **身份/当前阶段**：Family=mirror，Form=arched，类别=mirrors_art；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：floor_standing, round_wall。本次目标不得与基线重复。
- **模型用途及关键结构**：镜子，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 arched。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-462.json

### Task INT-B-463 · 相框

- **身份/当前阶段**：Family=picture_frame，Form=round，类别=mirrors_art；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：rect。本次目标不得与基线重复。
- **模型用途及关键结构**：相框，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：镜面/画面、边框、背板、安装点。镜面反射、框条比例、墙装锚点和版权；禁止纯方块占位。
- **参数/编辑要求**：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：镜面、玻璃、木/金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-463.json

### Task INT-B-464 · 床头柜

- **身份/当前阶段**：Family=bedside_table，Form=open，类别=occasional_tables；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：drawer。本次目标不得与基线重复。
- **模型用途及关键结构**：床头柜，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-464.json

### Task INT-B-465 · 茶几

- **身份/当前阶段**：Family=coffee_table，Form=lift_top，类别=occasional_tables；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：nesting, rect, round。本次目标不得与基线重复。
- **模型用途及关键结构**：茶几，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 lift_top。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-465.json

### Task INT-B-466 · 玄关条桌

- **身份/当前阶段**：Family=console_table，Form=drawer，类别=occasional_tables；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：narrow。本次目标不得与基线重复。
- **模型用途及关键结构**：玄关条桌，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 drawer。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-466.json

### Task INT-B-467 · 边几

- **身份/当前阶段**：Family=side_table，Form=rect，类别=occasional_tables；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：c_shape, round_pedestal。本次目标不得与基线重复。
- **模型用途及关键结构**：边几，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：台面、支柱、底座、开合或套叠件。接触支撑、台面水平、底座受力路径；禁止纯方块占位。
- **参数/编辑要求**：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、石、玻璃、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-467.json

### Task INT-B-468 · 鲜花

- **身份/当前阶段**：Family=flowers，Form=cut_bundle，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：bouquet_in_vase。本次目标不得与基线重复。
- **模型用途及关键结构**：鲜花，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 cut_bundle。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-468.json

### Task INT-B-469 · 盆栽植物

- **身份/当前阶段**：Family=plant，Form=tall_tree，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：floor_pot, hanging, tabletop。本次目标不得与基线重复。
- **模型用途及关键结构**：盆栽植物，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tall_tree。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-469.json

### Task INT-B-470 · 花盆

- **身份/当前阶段**：Family=plant_pot，Form=square，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：round。本次目标不得与基线重复。
- **模型用途及关键结构**：花盆，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 square。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-470.json

### Task INT-B-471 · 玻璃生态瓶

- **身份/当前阶段**：Family=terrarium，Form=glass_dome，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：玻璃生态瓶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 glass_dome。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-471.json

### Task INT-B-472 · 修剪造型植物

- **身份/当前阶段**：Family=topiary，Form=sphere，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：修剪造型植物，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 sphere。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-472.json

### Task INT-B-473 · 树

- **身份/当前阶段**：Family=tree，Form=deciduous，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：树，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 deciduous。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need, width_cm, depth_cm, height_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-473.json

### Task INT-B-474 · 攀爬花架

- **身份/当前阶段**：Family=trellis，Form=fan，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：攀爬花架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 fan。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-474.json

### Task INT-B-475 · 花瓶

- **身份/当前阶段**：Family=vase，Form=tabletop，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：bottle, bud, cylinder。本次目标不得与基线重复。
- **模型用途及关键结构**：花瓶，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-475.json

### Task INT-B-476 · 垂直花园

- **身份/当前阶段**：Family=vertical_garden，Form=living_wall，类别=plants_floral；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：垂直花园，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 living_wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：盆体、盆口、土面、枝干、叶瓣/花瓣和分叉。叶片不大量互穿、层次自然、根部支撑真实；禁止纯方块占位。
- **参数/编辑要求**：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space, width_cm, depth_cm, species, leaf_count, pot_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：植物表面、木枝、陶瓷/陶土；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-476.json

### Task INT-B-477 · 书挡

- **身份/当前阶段**：Family=bookend，Form=single，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：pair。本次目标不得与基线重复。
- **模型用途及关键结构**：书挡，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-477.json

### Task INT-B-478 · 书本

- **身份/当前阶段**：Family=books，Form=open，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：row, stack。本次目标不得与基线重复。
- **模型用途及关键结构**：书本，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-478.json

### Task INT-B-479 · 钟表

- **身份/当前阶段**：Family=clock，Form=mantel，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：desk。本次目标不得与基线重复。
- **模型用途及关键结构**：钟表，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 mantel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-479.json

### Task INT-B-480 · 钢琴

- **身份/当前阶段**：Family=piano，Form=upright，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：钢琴，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 upright。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-480.json

### Task INT-B-481 · 雕塑

- **身份/当前阶段**：Family=sculpture，Form=abstract，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：雕塑，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 abstract。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-481.json

### Task INT-B-482 · 缝纫机

- **身份/当前阶段**：Family=sewing_machine，Form=tabletop，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：缝纫机，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-482.json

### Task INT-B-483 · 雨伞架

- **身份/当前阶段**：Family=umbrella_stand，Form=round，类别=accessories；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：雨伞架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、装饰面、支脚/吊点、零件分缝。非占位符外形、真实体积和支撑位置；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, quantity, host_surface_id, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：陶瓷、木、金属；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-483.json

### Task INT-B-484 · 游戏垫

- **身份/当前阶段**：Family=play_mat，Form=foam_tile，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：游戏垫，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 foam_tile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-484.json

### Task INT-B-485 · 游戏小屋

- **身份/当前阶段**：Family=playhouse，Form=wood，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：游戏小屋，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 wood。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-485.json

### Task INT-B-486 · 儿童游戏围栏

- **身份/当前阶段**：Family=playpen，Form=foldable，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童游戏围栏，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 foldable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-486.json

### Task INT-B-487 · 沙坑

- **身份/当前阶段**：Family=sandbox，Form=rect，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：沙坑，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 rect。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-487.json

### Task INT-B-488 · 滑梯

- **身份/当前阶段**：Family=slide，Form=freestanding，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：滑梯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-488.json

### Task INT-B-489 · 秋千架

- **身份/当前阶段**：Family=swing_set，Form=single，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：秋千架，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-489.json

### Task INT-B-490 · 蹦床

- **身份/当前阶段**：Family=trampoline，Form=round，类别=children_pets；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蹦床，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 round。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主体、缓冲边、支撑、护栏、锁扣和柔性垫层。无尖锐可见边、开口比例、可达性；不冒称安全认证；禁止纯方块占位。
- **参数/编辑要求**：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、塑料、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-490.json

### Task INT-B-491 · 气球

- **身份/当前阶段**：Family=balloon，Form=arch，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：cluster, single。本次目标不得与基线重复。
- **模型用途及关键结构**：气球，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 arch。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-491.json

### Task INT-B-492 · 横幅

- **身份/当前阶段**：Family=banner，Form=flag，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：bunting。本次目标不得与基线重复。
- **模型用途及关键结构**：横幅，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 flag。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-492.json

### Task INT-B-493 · 床

- **身份/当前阶段**：Family=bed，Form=storage，类别=sleeping；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：platform, slatted_wood, upholstered。本次目标不得与基线重复。
- **模型用途及关键结构**：床，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 storage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：床架、床头、支撑、床面、床垫层或软包。床面尺寸、靠背体积、床底支撑和床头落点；禁止纯方块占位。
- **参数/编辑要求**：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、金属、织物；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-493.json

### Task INT-B-494 · 蛋糕

- **身份/当前阶段**：Family=cake，Form=standard，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：round_single, round_tiered。本次目标不得与基线重复。
- **模型用途及关键结构**：蛋糕，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 standard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-494.json

### Task INT-B-495 · 装饰彩带

- **身份/当前阶段**：Family=garland，Form=foliage，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装饰彩带，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 foliage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-495.json

### Task INT-B-496 · 礼物盒

- **身份/当前阶段**：Family=gift_box，Form=cylinder，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：cube, flat。本次目标不得与基线重复。
- **模型用途及关键结构**：礼物盒，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 cylinder。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-496.json

### Task INT-B-497 · 节庆树

- **身份/当前阶段**：Family=holiday_tree，Form=tabletop，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：节庆树，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-497.json

### Task INT-B-498 · 灯笼

- **身份/当前阶段**：Family=lantern，Form=paper，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：灯笼，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 paper。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-498.json

### Task INT-B-499 · 挂饰

- **身份/当前阶段**：Family=ornament，Form=bauble，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：挂饰，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 bauble。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm, width_cm, depth_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-499.json

### Task INT-B-500 · 户外节庆灯

- **身份/当前阶段**：Family=outdoor_festival_lights，Form=festoon，类别=celebrations；既有 Family 的商业跨场景使用。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：户外节庆灯，用于商业场景可复用的基础家具/设备的独立可参数化模型，目标形态为 festoon。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：装饰件、支撑、连接线、挂载件和必要光源。摆放稳固，细节不穿插、悬挂逻辑合理；禁止纯方块占位。
- **参数/编辑要求**：light_clearance_cm, wind_load, anchor_type, seasonal_installation, width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：纸、布、玻璃、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-500.json
