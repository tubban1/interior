# Interior Model Factory V3 · 第 4 批 · 200 个模型任务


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
| 1 | INT-B-101 | 酒店行李金属推车 | hotel_luggage_trolley/bellhop | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 2 | INT-B-102 | 酒店行李储存架 | hotel_luggage_storage_rack/modular | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 3 | INT-B-103 | 房卡制卡终端 | hotel_keycard_encoder/desk | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 4 | INT-B-104 | 酒店客房钥匙格柜 | hotel_front_desk_key_cubby/wall | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 5 | INT-B-105 | 酒店大厅组合沙发 | hotel_lobby_sofa_cluster/modular | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 6 | INT-B-106 | 酒店大厅大茶几 | hotel_lobby_coffee_table/oversized | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 7 | INT-B-107 | 酒店大堂艺术展台 | hotel_lobby_art_display_plinth/stone | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 8 | INT-B-108 | 酒店门廊长凳 | hotel_porte_cochere_bench/covered | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 9 | INT-B-109 | 酒店客房清洁车 | hotel_service_trolley/housekeeping | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 10 | INT-B-110 | 酒店布草推车 | hotel_linen_cart/four_sided | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 11 | INT-B-111 | 酒店布草分类架 | hotel_linen_sorting_shelf/wall | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 12 | INT-B-112 | 客房迷你吧柜 | hotel_guestroom_minibar_cabinet/built_in | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 13 | INT-B-113 | 酒店客房保险箱 | hotel_guestroom_safe/in_cabinet | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 14 | INT-B-114 | 酒店床边控制面板 | hotel_bedside_control_panel/inset | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 15 | INT-B-115 | 酒店套房木格屏风 | hotel_room_divider/timber_screen | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 16 | INT-B-116 | 酒店折叠行李架 | hotel_foldaway_luggage_bench/webbing | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 17 | INT-B-117 | 酒店衣柜行李格 | hotel_wardrobe_luggage_cubby/integrated | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 18 | INT-B-118 | 酒店双台盆悬浮洗漱台 | hotel_bathroom_vanity_double/floating | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 19 | INT-B-119 | 酒店浴巾加热架 | hotel_towel_heater/wall | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 20 | INT-B-120 | 浴袍存取柜 | hotel_spa_robe_station/open_cubby | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 21 | INT-B-121 | 酒店早餐长柜 | hotel_breakfast_counter/buffet | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 22 | INT-B-122 | 酒店会议茶歇移动台 | hotel_conference_coffee_station/mobile | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 23 | INT-B-123 | 礼宾立式接待台 | hotel_concierge_podium/compact | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 24 | INT-B-124 | 客房送餐推车 | hotel_room_service_dining_cart/folding_sides | 酒店 / 民宿 / 会展接待 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 25 | INT-B-125 | 四人共享工位长桌 | office_hotdesk_bench/four_person | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 26 | INT-B-126 | 单人专注办公舱 | office_focus_pod/single_person | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 27 | INT-B-127 | 隔音电话舱 | office_phone_booth/glass_door | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 28 | INT-B-128 | 四人协作卡座 | office_huddle_booth/four_seat | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 29 | INT-B-129 | 六人会议舱 | office_meeting_pod/six_seat | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 30 | INT-B-130 | 主管右侧回转办公桌 | office_manager_desk/return_right | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 31 | INT-B-131 | 办公桌吸音隔板 | office_desk_partition/fabric | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 32 | INT-B-132 | 办公桌线缆管理软脊 | office_cable_spine/flexible | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 33 | INT-B-133 | 桌下穿孔走线槽 | office_underdesk_cable_tray/perforated | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 34 | INT-B-134 | 地面翻盖电源盒 | office_floor_power_box/flip_lid | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 35 | INT-B-135 | 办公室协作磁吸板 | office_wall_collaboration_board/magnetic | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 36 | INT-B-136 | 毛毡公告板 | office_pinboard_felt/wall | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 37 | INT-B-137 | 办公个人锁柜 | office_lockable_personal_storage/stacked | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 38 | INT-B-138 | 办公室邮件格柜 | office_mail_pigeonhole/multi_tier | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 39 | INT-B-139 | 办公打印机岛柜 | office_printer_island/storage | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 40 | INT-B-140 | 会议摄像条 | office_meeting_camera_bar/wall_mount | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 41 | INT-B-141 | 会议桌扬声免提设备 | office_conference_speakerphone/table | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 42 | INT-B-142 | 视频会议双屏支架 | office_video_conference_screen/twin | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 43 | INT-B-143 | 会议室预约门旁屏 | office_touch_booking_panel/door_side | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 44 | INT-B-144 | 双臂显示器支架 | office_desk_monitor_arm_dual/clamp | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 45 | INT-B-145 | 可调高演讲台 | office_height_adjustable_podium/lectern | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 46 | INT-B-146 | 办公室开放协作高桌 | office_breakout_high_table/oval | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 47 | INT-B-147 | 办公弧形休息卡座 | office_soft_seating_nook/curved | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 48 | INT-B-148 | 办公带轮抽屉柜 | office_mobile_storage_pedestal/three_drawer | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 49 | INT-B-149 | 办公吊顶隔音条 | office_acoustic_ceiling_baffle/slat | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 50 | INT-B-150 | 办公楼导览立柱 | office_wayfinding_directory/standing | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 51 | INT-B-151 | 办公挂衣墙 | office_coat_storage_wall/slatted | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 52 | INT-B-152 | 带轮协作高脚凳 | office_collaboration_stool/rolling | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 53 | INT-B-153 | 共享文具领用台 | office_shared_stationery_bar/pegboard | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 54 | INT-B-154 | 办公室前台旋转休闲椅 | office_reception_lounge_chair/swivel | 办公室 / 共享办公 / 会议 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 55 | INT-B-155 | 学生单人课桌 | classroom_student_desk/single | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 56 | INT-B-156 | 可叠放学生椅 | classroom_student_chair/stackable | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 57 | INT-B-157 | 教师讲台 | classroom_teacher_podium/with_storage | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 58 | INT-B-158 | 三层轨道白板 | classroom_whiteboard_wall/triple_track | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 59 | INT-B-159 | 交互教学屏移动推车 | classroom_interactive_panel/trolley | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 60 | INT-B-160 | 教室吊顶投影机支架 | classroom_projector_mount/ceiling | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 61 | INT-B-161 | 儿童低矮书架 | classroom_bookshelf_low/child_height | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 62 | INT-B-162 | 课堂教具推车 | classroom_material_trolley/mobile | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 63 | INT-B-163 | 教室学生开放储物格 | classroom_cubby_bank/open | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 64 | INT-B-164 | 美术作业晾晒架 | classroom_drying_rack/art | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 65 | INT-B-165 | 双面美术画架 | classroom_art_easel/double_sided | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 66 | INT-B-166 | 化学实验室工作台 | classroom_science_lab_bench/water_gas | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 67 | INT-B-167 | 实验室可调高凳 | classroom_lab_stool/height_adjustable | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 68 | INT-B-168 | 实验室紧急洗眼台 | classroom_safety_eyewash/wall | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 69 | INT-B-169 | 教学实验通风柜 | classroom_fume_hood/bench_top | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 70 | INT-B-170 | 创客教室工作台 | classroom_maker_workbench/heavy | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 71 | INT-B-171 | 机器人零件抽屉柜 | classroom_robotics_parts_cabinet/drawer_wall | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 72 | INT-B-172 | 语言课耳机座 | classroom_language_headset_station/tabletop | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 73 | INT-B-173 | 音乐教室乐器架 | classroom_instrument_storage/rack | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 74 | INT-B-174 | 乐谱折叠架 | classroom_music_stand/folding | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 75 | INT-B-175 | 图书馆还书投递口 | library_book_return_slot/wall | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 76 | INT-B-176 | 图书馆推书车 | library_book_trolley/double_sided | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 77 | INT-B-177 | 图书馆独立阅览桌 | library_reading_carrel/single | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 78 | INT-B-178 | 图书检索终端 | library_catalog_kiosk/standing | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 79 | INT-B-179 | 培训模拟场景折叠隔断 | training_roleplay_divider/folding | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 80 | INT-B-180 | 平板电脑充电推车 | education_lockable_device_cart/charging | 教室 / 培训 / 图书馆 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 81 | INT-B-181 | 医疗接诊玻璃隔板 | clinic_reception_barrier/glazed | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 82 | INT-B-182 | 诊所患者自助报到机 | clinic_patient_checkin_kiosk/touchscreen | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 83 | INT-B-183 | 四联排候诊座椅 | clinic_waiting_chair_row/four_seat | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 84 | INT-B-184 | 可调节诊疗床 | clinic_examination_couch/adjustable | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 85 | INT-B-185 | 关节式检查灯 | clinic_examination_lamp/articulated | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 86 | INT-B-186 | 诊室双层器械车 | clinic_instrument_trolley/double_tray | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 87 | INT-B-187 | 医疗感应洗手盆 | clinic_handwash_station/sensor | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 88 | INT-B-188 | 防护用品分配墙柜 | clinic_ppe_dispensing_wall/multi_bin | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 89 | INT-B-189 | 壁挂锐器收集箱 | clinic_sharps_bin_wall_mount/lockable | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 90 | INT-B-190 | 医疗玻璃门药品柜 | clinic_medical_storage_cabinet/glass_door | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 91 | INT-B-191 | 疫苗冷藏柜外观 | clinic_vaccine_refrigerator/single_door | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 92 | INT-B-192 | 三扇患者隐私屏风 | clinic_ambulatory_privacy_screen/three_panel | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 93 | INT-B-193 | 采血护理椅 | clinic_blood_draw_chair/arm_support | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 94 | INT-B-194 | 检验样本传递柜 | clinic_sample_pass_box/two_door | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 95 | INT-B-195 | 医疗实验台 | clinic_lab_bench/chemical_resistant | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 96 | INT-B-196 | 试剂瓶层架 | clinic_lab_reagent_rack/bench_top | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 97 | INT-B-197 | 消毒托盘车 | clinic_sterilization_tray_cart/mobile | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 98 | INT-B-198 | 台式高压灭菌柜外观 | clinic_autoclave_enclosure/countertop | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 99 | INT-B-199 | 牙科诊疗椅 | clinic_dental_chair/articulated | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 100 | INT-B-200 | 牙科悬臂照明灯 | clinic_dental_overhead_light/boom | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 101 | INT-B-201 | 牙科器械收纳柜 | clinic_dental_cabinet/instrument | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 102 | INT-B-202 | 康复治疗床 | clinic_physiotherapy_treatment_table/split | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 103 | INT-B-203 | 物理治疗平行杠 | clinic_physiotherapy_parallel_bars/adjustable | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 104 | INT-B-204 | 步态训练阶梯 | clinic_gait_training_stairs/dual_rail | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 105 | INT-B-205 | 康复滑轮器械 | clinic_rehabilitation_pulley/wall | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 106 | INT-B-206 | 轮椅停放架 | clinic_wheelchair_parking_bay/floor_marked | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 107 | INT-B-207 | 病历锁闭推车 | clinic_patient_records_cart/lockable | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 108 | INT-B-208 | 急救物资储存柜 | clinic_emergency_supply_cabinet/sealed | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 109 | INT-B-209 | 移动超声推车外观 | clinic_mobile_ultrasound_cart/screen | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 110 | INT-B-210 | 四钩输液架 | clinic_infusion_stand/four_hook | 医疗 / 牙科 / 康复 / 实验室 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 111 | INT-B-211 | 美发带灯化妆镜台 | salon_styling_mirror_station/lit | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 112 | INT-B-212 | 美发升降椅 | salon_hairdresser_chair/hydraulic | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 113 | INT-B-213 | 理发躺式洗头台 | salon_shampoo_backwash/reclining | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 114 | INT-B-214 | 落地罩式烘发机 | salon_dryer_hood/floor_stand | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 115 | INT-B-215 | 美发多抽屉推车 | salon_trolley/multi_drawer | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 116 | INT-B-216 | 染发调色工作台 | salon_color_mix_station/counter | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 117 | INT-B-217 | 美发毛巾加热柜 | salon_towel_cabinet/heated | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 118 | INT-B-218 | 美发产品背光展示墙 | salon_product_display_wall/backlit | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 119 | INT-B-219 | 美发候客双人长凳 | salon_waiting_bench/two_seat | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 120 | INT-B-220 | 美发前台弧形柜 | salon_reception_counter/curved | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 121 | INT-B-221 | 美甲带吸尘台 | nail_service_table/dust_extractor | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 122 | INT-B-222 | 美甲技师带轮座椅 | nail_service_chair/rolling | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 123 | INT-B-223 | 指甲油陈列墙 | nail_polish_display/wall_grid | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 124 | INT-B-224 | 美甲弧形固化灯外观 | nail_uv_curing_lamp/arch | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 125 | INT-B-225 | 足疗护理座椅 | pedicure_spa_chair/foot_basin | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 126 | INT-B-226 | 美睫护理床 | lash_extension_bed/flat | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 127 | INT-B-227 | 美容放大照明灯 | beauty_magnifying_lamp/articulated | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 128 | INT-B-228 | SPA可调高按摩床 | spa_massage_table/height_adjustable | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 129 | INT-B-229 | SPA热石加热箱 | spa_stone_heater/countertop | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 130 | INT-B-230 | 精油瓶壁架 | spa_oil_bottle_rack/wall | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 131 | INT-B-231 | SPA休闲躺椅 | spa_relaxation_lounger/reclined | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 132 | INT-B-232 | SPA浴袍开放格柜 | spa_robe_cubby/open | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 133 | INT-B-233 | 蒸汽房阶梯长凳 | spa_steam_room_bench/tiered | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 134 | INT-B-234 | 桑拿炉木围栏 | spa_sauna_heater_guard/wooden | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 135 | INT-B-235 | SPA用品滑门柜 | spa_facility_storage/sliding | 美发 / 美容 / 按摩 / SPA | width_cm, depth_cm, height_cm | Family+Form注册 |
| 136 | INT-B-236 | 商用跑步机 | gym_treadmill_commercial/incline | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 137 | INT-B-237 | 商用椭圆机 | gym_cross_trainer/elliptical | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 138 | INT-B-238 | 商用动感单车 | gym_stationary_bike/upright | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 139 | INT-B-239 | 动感单车课程车 | gym_spin_bike/studio | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 140 | INT-B-240 | 划船训练器 | gym_rowing_machine/air_resistance | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 141 | INT-B-241 | 哑铃分级架 | gym_free_weight_rack/multi_tier | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 142 | INT-B-242 | 成套哑铃 | gym_dumbbell_set/paired_rows | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 143 | INT-B-243 | 杠铃片收纳树 | gym_barbell_plate_tree/vertical | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 144 | INT-B-244 | 四立柱深蹲架 | gym_power_rack/four_post | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 145 | INT-B-245 | 史密斯训练机 | gym_smith_machine/guided | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 146 | INT-B-246 | 可调斜角训练凳 | gym_adjustable_bench/incline | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 147 | INT-B-247 | 双滑轮龙门架 | gym_cable_cross_station/dual_pulley | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 148 | INT-B-248 | 高位下拉训练机 | gym_lat_pulldown_station/seated | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 149 | INT-B-249 | 坐式蹬腿机 | gym_leg_press_machine/seated | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 150 | INT-B-250 | 夹胸训练器 | gym_pec_deck_station/dual_arm | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 151 | INT-B-251 | 壶铃金字塔收纳架 | gym_kettlebell_storage/pyramid | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 152 | INT-B-252 | 战绳固定锚点 | gym_battle_rope_anchor/wall | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 153 | INT-B-253 | 壁挂引体向上架 | gym_pullup_station/wall | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 154 | INT-B-254 | 药球收纳架 | gym_medicine_ball_rack/open | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 155 | INT-B-255 | 泡沫轴收纳架 | gym_recovery_foam_roller_rack/wall | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 156 | INT-B-256 | 瑜伽垫悬挂架 | gym_mat_storage_hanger/wall | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 157 | INT-B-257 | 健身教室整面镜墙 | gym_studio_mirror_wall/seamless | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 158 | INT-B-258 | 双层把杆 | gym_studio_ballet_barre/double_height | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 159 | INT-B-259 | 攀岩练习板 | gym_climbing_training_board/incline | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 160 | INT-B-260 | 更衣室柜凳组合 | gym_bench_locker/integrated | 健身房 / 运动训练 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 161 | INT-B-261 | 仓库横梁托盘货架 | warehouse_pallet_rack/selective | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 162 | INT-B-262 | 单侧悬臂货架 | warehouse_cantilever_rack/single_sided | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 163 | INT-B-263 | 周转箱层架 | warehouse_bin_shelving/multi_tier | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 164 | INT-B-264 | 重力流利式货架 | warehouse_flow_rack/gravity | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 165 | INT-B-265 | 拣货四层推车 | warehouse_pick_cart/four_shelf | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 166 | INT-B-266 | 称重包装台 | warehouse_packing_bench/scale | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 167 | INT-B-267 | 运单打印机工作台 | warehouse_shipping_label_printer/bench | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 168 | INT-B-268 | 直线滚筒输送机 | warehouse_conveyor_straight/roller | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 169 | INT-B-269 | 转角输送带 | warehouse_conveyor_corner/powered | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 170 | INT-B-270 | 包裹分拣滑槽 | warehouse_sortation_chute/gravity | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 171 | INT-B-271 | 手动液压托盘车 | warehouse_pallet_jack/manual | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 172 | INT-B-272 | 双轮手推搬运车 | warehouse_hand_truck/two_wheel | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 173 | INT-B-273 | 仓库移动平台梯 | warehouse_mobile_step_ladder/platform | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 174 | INT-B-274 | 仓库防撞立柱 | warehouse_safety_bollard/steel | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 175 | INT-B-275 | 装卸月台橡胶缓冲垫 | warehouse_loading_dock_bumper/rubber | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 176 | INT-B-276 | 装卸升降搭板 | warehouse_dock_leveler/hinged | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 177 | INT-B-277 | 网笼周转车 | warehouse_roll_cage_trolley/mesh | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 178 | INT-B-278 | 可堆叠周转箱 | warehouse_stackable_tote/lid | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 179 | INT-B-279 | 四向叉车托盘 | warehouse_pallet/four_way | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 180 | INT-B-280 | 薄膜缠绕操作架 | warehouse_stretch_wrap_station/manual | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 181 | INT-B-281 | 仓库区域防护栏 | warehouse_floor_barrier/guardrail | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 182 | INT-B-282 | 仓库地磅平台 | warehouse_warehouse_scale/platform | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 183 | INT-B-283 | 退货分拣柜 | warehouse_return_sorting_bay/multi_bin | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 184 | INT-B-284 | 叉车充电墙站外观 | warehouse_charging_station_forklift/wall | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 185 | INT-B-285 | 货位吊牌标识架 | warehouse_bin_location_sign/overhead | 仓储 / 物流 / 配送中心 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 186 | INT-B-286 | 博物馆独立玻璃展柜 | museum_display_vitrine/freestanding | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 187 | INT-B-287 | 博物馆嵌墙展柜 | museum_display_case_wall/recessed | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 188 | INT-B-288 | 博物馆方形展台 | museum_art_plinth/rectangular | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 189 | INT-B-289 | 展品说明牌立架 | museum_label_stand/angled | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 190 | INT-B-290 | 博物馆展线隔离绳柱 | museum_barrier_rope/stanchion | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 191 | INT-B-291 | 博物馆触摸交互台 | museum_interactive_touch_kiosk/tilted | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 192 | INT-B-292 | 博物馆投影展示幕 | museum_projection_screen/wall | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 193 | INT-B-293 | 美术馆轨道射灯 | gallery_track_spotlight/aimable | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 194 | INT-B-294 | 展厅可拆隔墙板 | gallery_wall_panel/modular | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 195 | INT-B-295 | 版画抽拉展示架 | gallery_print_rack/sliding | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 196 | INT-B-296 | 展览标准展位墙 | expo_modular_booth_wall/slat | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 197 | INT-B-297 | 展位吊装灯箱 | expo_branding_lightbox/overhead | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 198 | INT-B-298 | 展览注册台 | expo_registration_desk/front | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 199 | INT-B-299 | 宣传册旋转架 | expo_leaflet_rack/carousel | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |
| 200 | INT-B-300 | 展会锁闭展示柜 | expo_display_counter/lockable | 展览 / 博物馆 / 活动会场 | width_cm, depth_cm, height_cm | Family+Form注册 |

## 五、200 个逐项制作与出厂审核任务

### Task INT-B-101 · 酒店行李金属推车

- **身份/当前阶段**：Family=hotel_luggage_trolley，Form=bellhop，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店行李金属推车，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 bellhop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-101.json

### Task INT-B-102 · 酒店行李储存架

- **身份/当前阶段**：Family=hotel_luggage_storage_rack，Form=modular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店行李储存架，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-102.json

### Task INT-B-103 · 房卡制卡终端

- **身份/当前阶段**：Family=hotel_keycard_encoder，Form=desk，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：房卡制卡终端，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 desk。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-103.json

### Task INT-B-104 · 酒店客房钥匙格柜

- **身份/当前阶段**：Family=hotel_front_desk_key_cubby，Form=wall，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店客房钥匙格柜，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-104.json

### Task INT-B-105 · 酒店大厅组合沙发

- **身份/当前阶段**：Family=hotel_lobby_sofa_cluster，Form=modular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店大厅组合沙发，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-105.json

### Task INT-B-106 · 酒店大厅大茶几

- **身份/当前阶段**：Family=hotel_lobby_coffee_table，Form=oversized，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店大厅大茶几，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 oversized。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-106.json

### Task INT-B-107 · 酒店大堂艺术展台

- **身份/当前阶段**：Family=hotel_lobby_art_display_plinth，Form=stone，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店大堂艺术展台，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 stone。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-107.json

### Task INT-B-108 · 酒店门廊长凳

- **身份/当前阶段**：Family=hotel_porte_cochere_bench，Form=covered，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店门廊长凳，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 covered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-108.json

### Task INT-B-109 · 酒店客房清洁车

- **身份/当前阶段**：Family=hotel_service_trolley，Form=housekeeping，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店客房清洁车，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 housekeeping。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-109.json

### Task INT-B-110 · 酒店布草推车

- **身份/当前阶段**：Family=hotel_linen_cart，Form=four_sided，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店布草推车，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 four_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-110.json

### Task INT-B-111 · 酒店布草分类架

- **身份/当前阶段**：Family=hotel_linen_sorting_shelf，Form=wall，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店布草分类架，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-111.json

### Task INT-B-112 · 客房迷你吧柜

- **身份/当前阶段**：Family=hotel_guestroom_minibar_cabinet，Form=built_in，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：客房迷你吧柜，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 built_in。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-112.json

### Task INT-B-113 · 酒店客房保险箱

- **身份/当前阶段**：Family=hotel_guestroom_safe，Form=in_cabinet，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店客房保险箱，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 in_cabinet。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-113.json

### Task INT-B-114 · 酒店床边控制面板

- **身份/当前阶段**：Family=hotel_bedside_control_panel，Form=inset，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店床边控制面板，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 inset。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-114.json

### Task INT-B-115 · 酒店套房木格屏风

- **身份/当前阶段**：Family=hotel_room_divider，Form=timber_screen，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店套房木格屏风，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 timber_screen。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-115.json

### Task INT-B-116 · 酒店折叠行李架

- **身份/当前阶段**：Family=hotel_foldaway_luggage_bench，Form=webbing，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店折叠行李架，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 webbing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm, travel_limit_deg, pivot_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-116.json

### Task INT-B-117 · 酒店衣柜行李格

- **身份/当前阶段**：Family=hotel_wardrobe_luggage_cubby，Form=integrated，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店衣柜行李格，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 integrated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-117.json

### Task INT-B-118 · 酒店双台盆悬浮洗漱台

- **身份/当前阶段**：Family=hotel_bathroom_vanity_double，Form=floating，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店双台盆悬浮洗漱台，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 floating。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-118.json

### Task INT-B-119 · 酒店浴巾加热架

- **身份/当前阶段**：Family=hotel_towel_heater，Form=wall，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店浴巾加热架，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-119.json

### Task INT-B-120 · 浴袍存取柜

- **身份/当前阶段**：Family=hotel_spa_robe_station，Form=open_cubby，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：浴袍存取柜，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 open_cubby。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-120.json

### Task INT-B-121 · 酒店早餐长柜

- **身份/当前阶段**：Family=hotel_breakfast_counter，Form=buffet，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店早餐长柜，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 buffet。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-121.json

### Task INT-B-122 · 酒店会议茶歇移动台

- **身份/当前阶段**：Family=hotel_conference_coffee_station，Form=mobile，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：酒店会议茶歇移动台，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 mobile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-122.json

### Task INT-B-123 · 礼宾立式接待台

- **身份/当前阶段**：Family=hotel_concierge_podium，Form=compact，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：礼宾立式接待台，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 compact。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-123.json

### Task INT-B-124 · 客房送餐推车

- **身份/当前阶段**：Family=hotel_room_service_dining_cart，Form=folding_sides，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：客房送餐推车，用于酒店 / 民宿 / 会展接待的独立可参数化模型，目标形态为 folding_sides。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-124.json

### Task INT-B-125 · 四人共享工位长桌

- **身份/当前阶段**：Family=office_hotdesk_bench，Form=four_person，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四人共享工位长桌，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 four_person。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-125.json

### Task INT-B-126 · 单人专注办公舱

- **身份/当前阶段**：Family=office_focus_pod，Form=single_person，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：单人专注办公舱，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 single_person。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-126.json

### Task INT-B-127 · 隔音电话舱

- **身份/当前阶段**：Family=office_phone_booth，Form=glass_door，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：隔音电话舱，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 glass_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-127.json

### Task INT-B-128 · 四人协作卡座

- **身份/当前阶段**：Family=office_huddle_booth，Form=four_seat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四人协作卡座，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 four_seat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-128.json

### Task INT-B-129 · 六人会议舱

- **身份/当前阶段**：Family=office_meeting_pod，Form=six_seat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：六人会议舱，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 six_seat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-129.json

### Task INT-B-130 · 主管右侧回转办公桌

- **身份/当前阶段**：Family=office_manager_desk，Form=return_right，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：主管右侧回转办公桌，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 return_right。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-130.json

### Task INT-B-131 · 办公桌吸音隔板

- **身份/当前阶段**：Family=office_desk_partition，Form=fabric，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公桌吸音隔板，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 fabric。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-131.json

### Task INT-B-132 · 办公桌线缆管理软脊

- **身份/当前阶段**：Family=office_cable_spine，Form=flexible，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公桌线缆管理软脊，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 flexible。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-132.json

### Task INT-B-133 · 桌下穿孔走线槽

- **身份/当前阶段**：Family=office_underdesk_cable_tray，Form=perforated，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：桌下穿孔走线槽，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 perforated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-133.json

### Task INT-B-134 · 地面翻盖电源盒

- **身份/当前阶段**：Family=office_floor_power_box，Form=flip_lid，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：地面翻盖电源盒，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 flip_lid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-134.json

### Task INT-B-135 · 办公室协作磁吸板

- **身份/当前阶段**：Family=office_wall_collaboration_board，Form=magnetic，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公室协作磁吸板，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 magnetic。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-135.json

### Task INT-B-136 · 毛毡公告板

- **身份/当前阶段**：Family=office_pinboard_felt，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：毛毡公告板，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-136.json

### Task INT-B-137 · 办公个人锁柜

- **身份/当前阶段**：Family=office_lockable_personal_storage，Form=stacked，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公个人锁柜，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 stacked。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-137.json

### Task INT-B-138 · 办公室邮件格柜

- **身份/当前阶段**：Family=office_mail_pigeonhole，Form=multi_tier，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公室邮件格柜，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 multi_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-138.json

### Task INT-B-139 · 办公打印机岛柜

- **身份/当前阶段**：Family=office_printer_island，Form=storage，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公打印机岛柜，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 storage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-139.json

### Task INT-B-140 · 会议摄像条

- **身份/当前阶段**：Family=office_meeting_camera_bar，Form=wall_mount，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：会议摄像条，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 wall_mount。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-140.json

### Task INT-B-141 · 会议桌扬声免提设备

- **身份/当前阶段**：Family=office_conference_speakerphone，Form=table，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：会议桌扬声免提设备，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 table。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-141.json

### Task INT-B-142 · 视频会议双屏支架

- **身份/当前阶段**：Family=office_video_conference_screen，Form=twin，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：视频会议双屏支架，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 twin。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-142.json

### Task INT-B-143 · 会议室预约门旁屏

- **身份/当前阶段**：Family=office_touch_booking_panel，Form=door_side，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：会议室预约门旁屏，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 door_side。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-143.json

### Task INT-B-144 · 双臂显示器支架

- **身份/当前阶段**：Family=office_desk_monitor_arm_dual，Form=clamp，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双臂显示器支架，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 clamp。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-144.json

### Task INT-B-145 · 可调高演讲台

- **身份/当前阶段**：Family=office_height_adjustable_podium，Form=lectern，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可调高演讲台，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 lectern。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-145.json

### Task INT-B-146 · 办公室开放协作高桌

- **身份/当前阶段**：Family=office_breakout_high_table，Form=oval，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公室开放协作高桌，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 oval。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-146.json

### Task INT-B-147 · 办公弧形休息卡座

- **身份/当前阶段**：Family=office_soft_seating_nook，Form=curved，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公弧形休息卡座，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 curved。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-147.json

### Task INT-B-148 · 办公带轮抽屉柜

- **身份/当前阶段**：Family=office_mobile_storage_pedestal，Form=three_drawer，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公带轮抽屉柜，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 three_drawer。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-148.json

### Task INT-B-149 · 办公吊顶隔音条

- **身份/当前阶段**：Family=office_acoustic_ceiling_baffle，Form=slat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公吊顶隔音条，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 slat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-149.json

### Task INT-B-150 · 办公楼导览立柱

- **身份/当前阶段**：Family=office_wayfinding_directory，Form=standing，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公楼导览立柱，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 standing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-150.json

### Task INT-B-151 · 办公挂衣墙

- **身份/当前阶段**：Family=office_coat_storage_wall，Form=slatted，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公挂衣墙，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 slatted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-151.json

### Task INT-B-152 · 带轮协作高脚凳

- **身份/当前阶段**：Family=office_collaboration_stool，Form=rolling，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：带轮协作高脚凳，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 rolling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-152.json

### Task INT-B-153 · 共享文具领用台

- **身份/当前阶段**：Family=office_shared_stationery_bar，Form=pegboard，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：共享文具领用台，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 pegboard。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-153.json

### Task INT-B-154 · 办公室前台旋转休闲椅

- **身份/当前阶段**：Family=office_reception_lounge_chair，Form=swivel，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：办公室前台旋转休闲椅，用于办公室 / 共享办公 / 会议的独立可参数化模型，目标形态为 swivel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-154.json

### Task INT-B-155 · 学生单人课桌

- **身份/当前阶段**：Family=classroom_student_desk，Form=single，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：学生单人课桌，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-155.json

### Task INT-B-156 · 可叠放学生椅

- **身份/当前阶段**：Family=classroom_student_chair，Form=stackable，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可叠放学生椅，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 stackable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-156.json

### Task INT-B-157 · 教师讲台

- **身份/当前阶段**：Family=classroom_teacher_podium，Form=with_storage，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：教师讲台，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 with_storage。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, panel_thickness_cm, door_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-157.json

### Task INT-B-158 · 三层轨道白板

- **身份/当前阶段**：Family=classroom_whiteboard_wall，Form=triple_track，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：三层轨道白板，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 triple_track。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-158.json

### Task INT-B-159 · 交互教学屏移动推车

- **身份/当前阶段**：Family=classroom_interactive_panel，Form=trolley，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：交互教学屏移动推车，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 trolley。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-159.json

### Task INT-B-160 · 教室吊顶投影机支架

- **身份/当前阶段**：Family=classroom_projector_mount，Form=ceiling，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：教室吊顶投影机支架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 ceiling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-160.json

### Task INT-B-161 · 儿童低矮书架

- **身份/当前阶段**：Family=classroom_bookshelf_low，Form=child_height，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：儿童低矮书架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 child_height。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-161.json

### Task INT-B-162 · 课堂教具推车

- **身份/当前阶段**：Family=classroom_material_trolley，Form=mobile，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：课堂教具推车，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 mobile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-162.json

### Task INT-B-163 · 教室学生开放储物格

- **身份/当前阶段**：Family=classroom_cubby_bank，Form=open，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：教室学生开放储物格，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-163.json

### Task INT-B-164 · 美术作业晾晒架

- **身份/当前阶段**：Family=classroom_drying_rack，Form=art，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美术作业晾晒架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 art。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-164.json

### Task INT-B-165 · 双面美术画架

- **身份/当前阶段**：Family=classroom_art_easel，Form=double_sided，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双面美术画架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 double_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-165.json

### Task INT-B-166 · 化学实验室工作台

- **身份/当前阶段**：Family=classroom_science_lab_bench，Form=water_gas，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：化学实验室工作台，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 water_gas。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-166.json

### Task INT-B-167 · 实验室可调高凳

- **身份/当前阶段**：Family=classroom_lab_stool，Form=height_adjustable，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：实验室可调高凳，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 height_adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-167.json

### Task INT-B-168 · 实验室紧急洗眼台

- **身份/当前阶段**：Family=classroom_safety_eyewash，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：实验室紧急洗眼台，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-168.json

### Task INT-B-169 · 教学实验通风柜

- **身份/当前阶段**：Family=classroom_fume_hood，Form=bench_top，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：教学实验通风柜，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 bench_top。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-169.json

### Task INT-B-170 · 创客教室工作台

- **身份/当前阶段**：Family=classroom_maker_workbench，Form=heavy，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：创客教室工作台，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 heavy。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-170.json

### Task INT-B-171 · 机器人零件抽屉柜

- **身份/当前阶段**：Family=classroom_robotics_parts_cabinet，Form=drawer_wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：机器人零件抽屉柜，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 drawer_wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-171.json

### Task INT-B-172 · 语言课耳机座

- **身份/当前阶段**：Family=classroom_language_headset_station，Form=tabletop，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：语言课耳机座，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 tabletop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-172.json

### Task INT-B-173 · 音乐教室乐器架

- **身份/当前阶段**：Family=classroom_instrument_storage，Form=rack，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：音乐教室乐器架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 rack。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-173.json

### Task INT-B-174 · 乐谱折叠架

- **身份/当前阶段**：Family=classroom_music_stand，Form=folding，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：乐谱折叠架，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-174.json

### Task INT-B-175 · 图书馆还书投递口

- **身份/当前阶段**：Family=library_book_return_slot，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书馆还书投递口，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-175.json

### Task INT-B-176 · 图书馆推书车

- **身份/当前阶段**：Family=library_book_trolley，Form=double_sided，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书馆推书车，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 double_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-176.json

### Task INT-B-177 · 图书馆独立阅览桌

- **身份/当前阶段**：Family=library_reading_carrel，Form=single，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书馆独立阅览桌，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 single。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-177.json

### Task INT-B-178 · 图书检索终端

- **身份/当前阶段**：Family=library_catalog_kiosk，Form=standing，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：图书检索终端，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 standing。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-178.json

### Task INT-B-179 · 培训模拟场景折叠隔断

- **身份/当前阶段**：Family=training_roleplay_divider，Form=folding，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：培训模拟场景折叠隔断，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 folding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-179.json

### Task INT-B-180 · 平板电脑充电推车

- **身份/当前阶段**：Family=education_lockable_device_cart，Form=charging，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：平板电脑充电推车，用于教室 / 培训 / 图书馆的独立可参数化模型，目标形态为 charging。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-180.json

### Task INT-B-181 · 医疗接诊玻璃隔板

- **身份/当前阶段**：Family=clinic_reception_barrier，Form=glazed，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：医疗接诊玻璃隔板，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 glazed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-181.json

### Task INT-B-182 · 诊所患者自助报到机

- **身份/当前阶段**：Family=clinic_patient_checkin_kiosk，Form=touchscreen，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：诊所患者自助报到机，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 touchscreen。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-182.json

### Task INT-B-183 · 四联排候诊座椅

- **身份/当前阶段**：Family=clinic_waiting_chair_row，Form=four_seat，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四联排候诊座椅，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 four_seat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-183.json

### Task INT-B-184 · 可调节诊疗床

- **身份/当前阶段**：Family=clinic_examination_couch，Form=adjustable，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可调节诊疗床，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-184.json

### Task INT-B-185 · 关节式检查灯

- **身份/当前阶段**：Family=clinic_examination_lamp，Form=articulated，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：关节式检查灯，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 articulated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-185.json

### Task INT-B-186 · 诊室双层器械车

- **身份/当前阶段**：Family=clinic_instrument_trolley，Form=double_tray，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：诊室双层器械车，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 double_tray。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-186.json

### Task INT-B-187 · 医疗感应洗手盆

- **身份/当前阶段**：Family=clinic_handwash_station，Form=sensor，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：医疗感应洗手盆，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 sensor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-187.json

### Task INT-B-188 · 防护用品分配墙柜

- **身份/当前阶段**：Family=clinic_ppe_dispensing_wall，Form=multi_bin，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：防护用品分配墙柜，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 multi_bin。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-188.json

### Task INT-B-189 · 壁挂锐器收集箱

- **身份/当前阶段**：Family=clinic_sharps_bin_wall_mount，Form=lockable，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：壁挂锐器收集箱，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 lockable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-189.json

### Task INT-B-190 · 医疗玻璃门药品柜

- **身份/当前阶段**：Family=clinic_medical_storage_cabinet，Form=glass_door，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：医疗玻璃门药品柜，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 glass_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-190.json

### Task INT-B-191 · 疫苗冷藏柜外观

- **身份/当前阶段**：Family=clinic_vaccine_refrigerator，Form=single_door，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：疫苗冷藏柜外观，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 single_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, glass_transmission。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-191.json

### Task INT-B-192 · 三扇患者隐私屏风

- **身份/当前阶段**：Family=clinic_ambulatory_privacy_screen，Form=three_panel，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：三扇患者隐私屏风，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 three_panel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-192.json

### Task INT-B-193 · 采血护理椅

- **身份/当前阶段**：Family=clinic_blood_draw_chair，Form=arm_support，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：采血护理椅，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 arm_support。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-193.json

### Task INT-B-194 · 检验样本传递柜

- **身份/当前阶段**：Family=clinic_sample_pass_box，Form=two_door，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：检验样本传递柜，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 two_door。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-194.json

### Task INT-B-195 · 医疗实验台

- **身份/当前阶段**：Family=clinic_lab_bench，Form=chemical_resistant，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：医疗实验台，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 chemical_resistant。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-195.json

### Task INT-B-196 · 试剂瓶层架

- **身份/当前阶段**：Family=clinic_lab_reagent_rack，Form=bench_top，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：试剂瓶层架，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 bench_top。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-196.json

### Task INT-B-197 · 消毒托盘车

- **身份/当前阶段**：Family=clinic_sterilization_tray_cart，Form=mobile，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：消毒托盘车，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 mobile。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-197.json

### Task INT-B-198 · 台式高压灭菌柜外观

- **身份/当前阶段**：Family=clinic_autoclave_enclosure，Form=countertop，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：台式高压灭菌柜外观，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-198.json

### Task INT-B-199 · 牙科诊疗椅

- **身份/当前阶段**：Family=clinic_dental_chair，Form=articulated，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：牙科诊疗椅，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 articulated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-199.json

### Task INT-B-200 · 牙科悬臂照明灯

- **身份/当前阶段**：Family=clinic_dental_overhead_light，Form=boom，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：牙科悬臂照明灯，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 boom。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-200.json

### Task INT-B-201 · 牙科器械收纳柜

- **身份/当前阶段**：Family=clinic_dental_cabinet，Form=instrument，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：牙科器械收纳柜，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 instrument。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-201.json

### Task INT-B-202 · 康复治疗床

- **身份/当前阶段**：Family=clinic_physiotherapy_treatment_table，Form=split，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：康复治疗床，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 split。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-202.json

### Task INT-B-203 · 物理治疗平行杠

- **身份/当前阶段**：Family=clinic_physiotherapy_parallel_bars，Form=adjustable，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：物理治疗平行杠，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-203.json

### Task INT-B-204 · 步态训练阶梯

- **身份/当前阶段**：Family=clinic_gait_training_stairs，Form=dual_rail，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：步态训练阶梯，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 dual_rail。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-204.json

### Task INT-B-205 · 康复滑轮器械

- **身份/当前阶段**：Family=clinic_rehabilitation_pulley，Form=wall，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：康复滑轮器械，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-205.json

### Task INT-B-206 · 轮椅停放架

- **身份/当前阶段**：Family=clinic_wheelchair_parking_bay，Form=floor_marked，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：轮椅停放架，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 floor_marked。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-206.json

### Task INT-B-207 · 病历锁闭推车

- **身份/当前阶段**：Family=clinic_patient_records_cart，Form=lockable，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：病历锁闭推车，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 lockable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-207.json

### Task INT-B-208 · 急救物资储存柜

- **身份/当前阶段**：Family=clinic_emergency_supply_cabinet，Form=sealed，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：急救物资储存柜，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 sealed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-208.json

### Task INT-B-209 · 移动超声推车外观

- **身份/当前阶段**：Family=clinic_mobile_ultrasound_cart，Form=screen，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：移动超声推车外观，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 screen。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-209.json

### Task INT-B-210 · 四钩输液架

- **身份/当前阶段**：Family=clinic_infusion_stand，Form=four_hook，类别=appliances；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四钩输液架，用于医疗 / 牙科 / 康复 / 实验室的独立可参数化模型，目标形态为 four_hook。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：外壳、开门盖、按钮/控制面板、格栅、内部可见零件。可识别功能造型、适当接缝、零件分离、门开角度；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, door_opening_deg, body_finish_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、塑料、钢化玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-210.json

### Task INT-B-211 · 美发带灯化妆镜台

- **身份/当前阶段**：Family=salon_styling_mirror_station，Form=lit，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发带灯化妆镜台，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 lit。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-211.json

### Task INT-B-212 · 美发升降椅

- **身份/当前阶段**：Family=salon_hairdresser_chair，Form=hydraulic，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发升降椅，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 hydraulic。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-212.json

### Task INT-B-213 · 理发躺式洗头台

- **身份/当前阶段**：Family=salon_shampoo_backwash，Form=reclining，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：理发躺式洗头台，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 reclining。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-213.json

### Task INT-B-214 · 落地罩式烘发机

- **身份/当前阶段**：Family=salon_dryer_hood，Form=floor_stand，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：落地罩式烘发机，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 floor_stand。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-214.json

### Task INT-B-215 · 美发多抽屉推车

- **身份/当前阶段**：Family=salon_trolley，Form=multi_drawer，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发多抽屉推车，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 multi_drawer。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-215.json

### Task INT-B-216 · 染发调色工作台

- **身份/当前阶段**：Family=salon_color_mix_station，Form=counter，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：染发调色工作台，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 counter。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-216.json

### Task INT-B-217 · 美发毛巾加热柜

- **身份/当前阶段**：Family=salon_towel_cabinet，Form=heated，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发毛巾加热柜，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 heated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-217.json

### Task INT-B-218 · 美发产品背光展示墙

- **身份/当前阶段**：Family=salon_product_display_wall，Form=backlit，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发产品背光展示墙，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 backlit。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-218.json

### Task INT-B-219 · 美发候客双人长凳

- **身份/当前阶段**：Family=salon_waiting_bench，Form=two_seat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发候客双人长凳，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 two_seat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-219.json

### Task INT-B-220 · 美发前台弧形柜

- **身份/当前阶段**：Family=salon_reception_counter，Form=curved，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美发前台弧形柜，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 curved。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-220.json

### Task INT-B-221 · 美甲带吸尘台

- **身份/当前阶段**：Family=nail_service_table，Form=dust_extractor，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美甲带吸尘台，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 dust_extractor。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-221.json

### Task INT-B-222 · 美甲技师带轮座椅

- **身份/当前阶段**：Family=nail_service_chair，Form=rolling，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美甲技师带轮座椅，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 rolling。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-222.json

### Task INT-B-223 · 指甲油陈列墙

- **身份/当前阶段**：Family=nail_polish_display，Form=wall_grid，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：指甲油陈列墙，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 wall_grid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-223.json

### Task INT-B-224 · 美甲弧形固化灯外观

- **身份/当前阶段**：Family=nail_uv_curing_lamp，Form=arch，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美甲弧形固化灯外观，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 arch。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-224.json

### Task INT-B-225 · 足疗护理座椅

- **身份/当前阶段**：Family=pedicure_spa_chair，Form=foot_basin，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：足疗护理座椅，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 foot_basin。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-225.json

### Task INT-B-226 · 美睫护理床

- **身份/当前阶段**：Family=lash_extension_bed，Form=flat，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美睫护理床，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 flat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-226.json

### Task INT-B-227 · 美容放大照明灯

- **身份/当前阶段**：Family=beauty_magnifying_lamp，Form=articulated，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美容放大照明灯，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 articulated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-227.json

### Task INT-B-228 · SPA可调高按摩床

- **身份/当前阶段**：Family=spa_massage_table，Form=height_adjustable，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：SPA可调高按摩床，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 height_adjustable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-228.json

### Task INT-B-229 · SPA热石加热箱

- **身份/当前阶段**：Family=spa_stone_heater，Form=countertop，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：SPA热石加热箱，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 countertop。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-229.json

### Task INT-B-230 · 精油瓶壁架

- **身份/当前阶段**：Family=spa_oil_bottle_rack，Form=wall，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：精油瓶壁架，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-230.json

### Task INT-B-231 · SPA休闲躺椅

- **身份/当前阶段**：Family=spa_relaxation_lounger，Form=reclined，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：SPA休闲躺椅，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 reclined。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-231.json

### Task INT-B-232 · SPA浴袍开放格柜

- **身份/当前阶段**：Family=spa_robe_cubby，Form=open，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：SPA浴袍开放格柜，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-232.json

### Task INT-B-233 · 蒸汽房阶梯长凳

- **身份/当前阶段**：Family=spa_steam_room_bench，Form=tiered，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：蒸汽房阶梯长凳，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 tiered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-233.json

### Task INT-B-234 · 桑拿炉木围栏

- **身份/当前阶段**：Family=spa_sauna_heater_guard，Form=wooden，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：桑拿炉木围栏，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 wooden。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-234.json

### Task INT-B-235 · SPA用品滑门柜

- **身份/当前阶段**：Family=spa_facility_storage，Form=sliding，类别=workstations；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：SPA用品滑门柜，用于美发 / 美容 / 按摩 / SPA的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主台面、支架、走线孔、柜门/抽屉、设备承托件。人机操作高度、腿部/轮椅净空、走线和折叠/翻转运动；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, work_surface_height_cm, surface_finish_ref, cable_management。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木饰面、金属、抗污面材；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-235.json

### Task INT-B-236 · 商用跑步机

- **身份/当前阶段**：Family=gym_treadmill_commercial，Form=incline，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用跑步机，用于健身房 / 运动训练的独立可参数化模型，目标形态为 incline。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-236.json

### Task INT-B-237 · 商用椭圆机

- **身份/当前阶段**：Family=gym_cross_trainer，Form=elliptical，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用椭圆机，用于健身房 / 运动训练的独立可参数化模型，目标形态为 elliptical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-237.json

### Task INT-B-238 · 商用动感单车

- **身份/当前阶段**：Family=gym_stationary_bike，Form=upright，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：商用动感单车，用于健身房 / 运动训练的独立可参数化模型，目标形态为 upright。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-238.json

### Task INT-B-239 · 动感单车课程车

- **身份/当前阶段**：Family=gym_spin_bike，Form=studio，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：动感单车课程车，用于健身房 / 运动训练的独立可参数化模型，目标形态为 studio。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-239.json

### Task INT-B-240 · 划船训练器

- **身份/当前阶段**：Family=gym_rowing_machine，Form=air_resistance，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：划船训练器，用于健身房 / 运动训练的独立可参数化模型，目标形态为 air_resistance。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-240.json

### Task INT-B-241 · 哑铃分级架

- **身份/当前阶段**：Family=gym_free_weight_rack，Form=multi_tier，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：哑铃分级架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 multi_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-241.json

### Task INT-B-242 · 成套哑铃

- **身份/当前阶段**：Family=gym_dumbbell_set，Form=paired_rows，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：成套哑铃，用于健身房 / 运动训练的独立可参数化模型，目标形态为 paired_rows。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-242.json

### Task INT-B-243 · 杠铃片收纳树

- **身份/当前阶段**：Family=gym_barbell_plate_tree，Form=vertical，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：杠铃片收纳树，用于健身房 / 运动训练的独立可参数化模型，目标形态为 vertical。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-243.json

### Task INT-B-244 · 四立柱深蹲架

- **身份/当前阶段**：Family=gym_power_rack，Form=four_post，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四立柱深蹲架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 four_post。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-244.json

### Task INT-B-245 · 史密斯训练机

- **身份/当前阶段**：Family=gym_smith_machine，Form=guided，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：史密斯训练机，用于健身房 / 运动训练的独立可参数化模型，目标形态为 guided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-245.json

### Task INT-B-246 · 可调斜角训练凳

- **身份/当前阶段**：Family=gym_adjustable_bench，Form=incline，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可调斜角训练凳，用于健身房 / 运动训练的独立可参数化模型，目标形态为 incline。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-246.json

### Task INT-B-247 · 双滑轮龙门架

- **身份/当前阶段**：Family=gym_cable_cross_station，Form=dual_pulley，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双滑轮龙门架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 dual_pulley。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-247.json

### Task INT-B-248 · 高位下拉训练机

- **身份/当前阶段**：Family=gym_lat_pulldown_station，Form=seated，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：高位下拉训练机，用于健身房 / 运动训练的独立可参数化模型，目标形态为 seated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-248.json

### Task INT-B-249 · 坐式蹬腿机

- **身份/当前阶段**：Family=gym_leg_press_machine，Form=seated，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：坐式蹬腿机，用于健身房 / 运动训练的独立可参数化模型，目标形态为 seated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-249.json

### Task INT-B-250 · 夹胸训练器

- **身份/当前阶段**：Family=gym_pec_deck_station，Form=dual_arm，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：夹胸训练器，用于健身房 / 运动训练的独立可参数化模型，目标形态为 dual_arm。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-250.json

### Task INT-B-251 · 壶铃金字塔收纳架

- **身份/当前阶段**：Family=gym_kettlebell_storage，Form=pyramid，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：壶铃金字塔收纳架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 pyramid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-251.json

### Task INT-B-252 · 战绳固定锚点

- **身份/当前阶段**：Family=gym_battle_rope_anchor，Form=wall，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：战绳固定锚点，用于健身房 / 运动训练的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-252.json

### Task INT-B-253 · 壁挂引体向上架

- **身份/当前阶段**：Family=gym_pullup_station，Form=wall，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：壁挂引体向上架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-253.json

### Task INT-B-254 · 药球收纳架

- **身份/当前阶段**：Family=gym_medicine_ball_rack，Form=open，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：药球收纳架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 open。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-254.json

### Task INT-B-255 · 泡沫轴收纳架

- **身份/当前阶段**：Family=gym_recovery_foam_roller_rack，Form=wall，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：泡沫轴收纳架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, shelf_count, module_spacing_cm, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-255.json

### Task INT-B-256 · 瑜伽垫悬挂架

- **身份/当前阶段**：Family=gym_mat_storage_hanger，Form=wall，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：瑜伽垫悬挂架，用于健身房 / 运动训练的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-256.json

### Task INT-B-257 · 健身教室整面镜墙

- **身份/当前阶段**：Family=gym_studio_mirror_wall，Form=seamless，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：健身教室整面镜墙，用于健身房 / 运动训练的独立可参数化模型，目标形态为 seamless。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-257.json

### Task INT-B-258 · 双层把杆

- **身份/当前阶段**：Family=gym_studio_ballet_barre，Form=double_height，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双层把杆，用于健身房 / 运动训练的独立可参数化模型，目标形态为 double_height。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-258.json

### Task INT-B-259 · 攀岩练习板

- **身份/当前阶段**：Family=gym_climbing_training_board，Form=incline，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：攀岩练习板，用于健身房 / 运动训练的独立可参数化模型，目标形态为 incline。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-259.json

### Task INT-B-260 · 更衣室柜凳组合

- **身份/当前阶段**：Family=gym_bench_locker，Form=integrated，类别=mobility_recreation；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：更衣室柜凳组合，用于健身房 / 运动训练的独立可参数化模型，目标形态为 integrated。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：主框架、轮/拉绳、握把、运动件、接触面。运动自由度、着地姿态、使用者空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, primary_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：金属、橡胶、塑料；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-260.json

### Task INT-B-261 · 仓库横梁托盘货架

- **身份/当前阶段**：Family=warehouse_pallet_rack，Form=selective，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：仓库横梁托盘货架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 selective。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-261.json

### Task INT-B-262 · 单侧悬臂货架

- **身份/当前阶段**：Family=warehouse_cantilever_rack，Form=single_sided，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：单侧悬臂货架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 single_sided。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-262.json

### Task INT-B-263 · 周转箱层架

- **身份/当前阶段**：Family=warehouse_bin_shelving，Form=multi_tier，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：周转箱层架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 multi_tier。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-263.json

### Task INT-B-264 · 重力流利式货架

- **身份/当前阶段**：Family=warehouse_flow_rack，Form=gravity，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：重力流利式货架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 gravity。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-264.json

### Task INT-B-265 · 拣货四层推车

- **身份/当前阶段**：Family=warehouse_pick_cart，Form=four_shelf，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：拣货四层推车，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 four_shelf。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-265.json

### Task INT-B-266 · 称重包装台

- **身份/当前阶段**：Family=warehouse_packing_bench，Form=scale，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：称重包装台，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 scale。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, seat_height_cm, seat_depth_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：关注座面承托、软包与扶手、坐高和体态；避免座垫悬空与织物纹理过大。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-266.json

### Task INT-B-267 · 运单打印机工作台

- **身份/当前阶段**：Family=warehouse_shipping_label_printer，Form=bench，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：运单打印机工作台，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 bench。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-267.json

### Task INT-B-268 · 直线滚筒输送机

- **身份/当前阶段**：Family=warehouse_conveyor_straight，Form=roller，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：直线滚筒输送机，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 roller。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-268.json

### Task INT-B-269 · 转角输送带

- **身份/当前阶段**：Family=warehouse_conveyor_corner，Form=powered，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：转角输送带，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 powered。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-269.json

### Task INT-B-270 · 包裹分拣滑槽

- **身份/当前阶段**：Family=warehouse_sortation_chute，Form=gravity，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：包裹分拣滑槽，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 gravity。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-270.json

### Task INT-B-271 · 手动液压托盘车

- **身份/当前阶段**：Family=warehouse_pallet_jack，Form=manual，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：手动液压托盘车，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 manual。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-271.json

### Task INT-B-272 · 双轮手推搬运车

- **身份/当前阶段**：Family=warehouse_hand_truck，Form=two_wheel，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：双轮手推搬运车，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 two_wheel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-272.json

### Task INT-B-273 · 仓库移动平台梯

- **身份/当前阶段**：Family=warehouse_mobile_step_ladder，Form=platform，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：仓库移动平台梯，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 platform。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-273.json

### Task INT-B-274 · 仓库防撞立柱

- **身份/当前阶段**：Family=warehouse_safety_bollard，Form=steel，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：仓库防撞立柱，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 steel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-274.json

### Task INT-B-275 · 装卸月台橡胶缓冲垫

- **身份/当前阶段**：Family=warehouse_loading_dock_bumper，Form=rubber，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装卸月台橡胶缓冲垫，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 rubber。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-275.json

### Task INT-B-276 · 装卸升降搭板

- **身份/当前阶段**：Family=warehouse_dock_leveler，Form=hinged，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：装卸升降搭板，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 hinged。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-276.json

### Task INT-B-277 · 网笼周转车

- **身份/当前阶段**：Family=warehouse_roll_cage_trolley，Form=mesh，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：网笼周转车，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 mesh。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, wheel_diameter_cm, wheel_count。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点校验轮轴、悬挂、滚动间隙和四方向旋转后的着地状态。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-277.json

### Task INT-B-278 · 可堆叠周转箱

- **身份/当前阶段**：Family=warehouse_stackable_tote，Form=lid，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：可堆叠周转箱，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 lid。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-278.json

### Task INT-B-279 · 四向叉车托盘

- **身份/当前阶段**：Family=warehouse_pallet，Form=four_way，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：四向叉车托盘，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 four_way。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-279.json

### Task INT-B-280 · 薄膜缠绕操作架

- **身份/当前阶段**：Family=warehouse_stretch_wrap_station，Form=manual，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：薄膜缠绕操作架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 manual。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-280.json

### Task INT-B-281 · 仓库区域防护栏

- **身份/当前阶段**：Family=warehouse_floor_barrier，Form=guardrail，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：仓库区域防护栏，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 guardrail。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-281.json

### Task INT-B-282 · 仓库地磅平台

- **身份/当前阶段**：Family=warehouse_warehouse_scale，Form=platform，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：仓库地磅平台，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 platform。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-282.json

### Task INT-B-283 · 退货分拣柜

- **身份/当前阶段**：Family=warehouse_return_sorting_bay，Form=multi_bin，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：退货分拣柜，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 multi_bin。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-283.json

### Task INT-B-284 · 叉车充电墙站外观

- **身份/当前阶段**：Family=warehouse_charging_station_forklift，Form=wall，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：叉车充电墙站外观，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-284.json

### Task INT-B-285 · 货位吊牌标识架

- **身份/当前阶段**：Family=warehouse_bin_location_sign，Form=overhead，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：货位吊牌标识架，用于仓储 / 物流 / 配送中心的独立可参数化模型，目标形态为 overhead。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-285.json

### Task INT-B-286 · 博物馆独立玻璃展柜

- **身份/当前阶段**：Family=museum_display_vitrine，Form=freestanding，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆独立玻璃展柜，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 freestanding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, glass_transmission, door_opening_deg, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-286.json

### Task INT-B-287 · 博物馆嵌墙展柜

- **身份/当前阶段**：Family=museum_display_case_wall，Form=recessed，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆嵌墙展柜，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 recessed。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, glass_transmission, door_opening_deg, module_spacing_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：近景复验玻璃透射/厚度、门框和层架；修复 glTF 导出白色化与背面法线。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-287.json

### Task INT-B-288 · 博物馆方形展台

- **身份/当前阶段**：Family=museum_art_plinth，Form=rectangular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆方形展台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 rectangular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-288.json

### Task INT-B-289 · 展品说明牌立架

- **身份/当前阶段**：Family=museum_label_stand，Form=angled，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展品说明牌立架，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 angled。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-289.json

### Task INT-B-290 · 博物馆展线隔离绳柱

- **身份/当前阶段**：Family=museum_barrier_rope，Form=stanchion，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆展线隔离绳柱，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 stanchion。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-290.json

### Task INT-B-291 · 博物馆触摸交互台

- **身份/当前阶段**：Family=museum_interactive_touch_kiosk，Form=tilted，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆触摸交互台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 tilted。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-291.json

### Task INT-B-292 · 博物馆投影展示幕

- **身份/当前阶段**：Family=museum_projection_screen，Form=wall，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：博物馆投影展示幕，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 wall。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-292.json

### Task INT-B-293 · 美术馆轨道射灯

- **身份/当前阶段**：Family=gallery_track_spotlight，Form=aimable，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：美术馆轨道射灯，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 aimable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-293.json

### Task INT-B-294 · 展厅可拆隔墙板

- **身份/当前阶段**：Family=gallery_wall_panel，Form=modular，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展厅可拆隔墙板，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 modular。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-294.json

### Task INT-B-295 · 版画抽拉展示架

- **身份/当前阶段**：Family=gallery_print_rack，Form=sliding，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：版画抽拉展示架，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 sliding。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-295.json

### Task INT-B-296 · 展览标准展位墙

- **身份/当前阶段**：Family=expo_modular_booth_wall，Form=slat，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展览标准展位墙，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 slat。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, panel_thickness_cm, door_clearance_cm, mount_type, mount_offset_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：按固定镜头审查关键零件形态、倒角、厚度、真实尺寸、材质与可编辑参数，绝不用渲染技巧掩盖结构错误。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-296.json

### Task INT-B-297 · 展位吊装灯箱

- **身份/当前阶段**：Family=expo_branding_lightbox，Form=overhead，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展位吊装灯箱，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 overhead。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：逐项核实发光体、吊挂位置、色温、灯罩厚度和材质反射。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-297.json

### Task INT-B-298 · 展览注册台

- **身份/当前阶段**：Family=expo_registration_desk，Form=front，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展览注册台，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 front。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-298.json

### Task INT-B-299 · 宣传册旋转架

- **身份/当前阶段**：Family=expo_leaflet_rack，Form=carousel，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：宣传册旋转架，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 carousel。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：重点检查五金、层板、真实抽屉和柜门净空，宽度拉伸后不能改变把手/支脚比例。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-299.json

### Task INT-B-300 · 展会锁闭展示柜

- **身份/当前阶段**：Family=expo_display_counter，Form=lockable，类别=storage；新商业 Family 草案，尚不在正式 Registry。同 Family 当前已发布基线 Form：无。本次目标不得与基线重复。
- **模型用途及关键结构**：展会锁闭展示柜，用于展览 / 博物馆 / 活动会场的独立可参数化模型，目标形态为 lockable。必须体现其专用用途、真实外部轮廓、内部结构和可编辑的功能部件。；必须有如下真实建模部件：柜体、层板、抽屉、柜门、铰链、拉手、脚座。柜门/抽屉开合净空、分缝、层板厚度和实际可用空间；禁止纯方块占位。
- **参数/编辑要求**：width_cm, depth_cm, height_cm, module_count, shelf_count, front_material_ref, module_spacing_cm, work_surface_height_cm, front_clearance_cm。需签收具体默认值、最小最大值/枚举，修改任一尺寸必须有效改变实测 Mesh，材质/动作参数必须有真实物体效果。来源 JSON 是草案，不得直接作为已签合同。
- **材质/视觉**：木、喷漆金属、玻璃；检查分件、PBR、UV、边缝、支撑、纹理物理尺度和 GLB 重导入保真。
- **专用优化策略**：核对操作高度、支撑、走线和人体净空，修改尺寸时重新计算支架与开孔位置。 修改源生成器/参数并固定相机比较 before-after GLB SHA；两次不通过升级另一独立审阅者或人工。
- **验收标准**：几何真实、无反法线/缺件/悬空；尺寸误差不超过 max(1cm,2%)；默认/边界/4 中间档/无效值/4 朝向通过；全部材质与 UV 正常；独立视觉 4 项均 ≥4/5、confidence≥0.85；真实桌面和手机 Viewer 可加载。
- **交付和上线**：交付单个自包含 GLB 2.0 与完整运行时 Form 参数、item.json、材质部件映射、证据图和构建审核记录。只有远端原字节 SHA、七门禁、生产 MCP 添加/修改和回滚全部通过才是 Published；否则继续优化，不算任务完成。
- **独立模型描述文件**：descriptors/INT-B-300.json
