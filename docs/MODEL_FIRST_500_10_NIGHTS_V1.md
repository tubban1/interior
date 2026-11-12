# Interior 500 个新模型：从 2,973 个 Family 中优先选型

**规划日期：2026-11-12。此清单是待授权的 S1 生产计划，没有启动模型生产，也没有提交 OpenAI。**

## 统计与数量口径

- 全部 **2,973 个 Family 候选都已评分并排名**，另用覆盖约束选择 500 个首批新模型。
- 本轮 **500 个是新增的独立首个参考 Form 模型目标**；已有 88 个 Blender 注册 Form 不重新生产。理想源码总量为 588，但不能将其等同于已验收或已发布资产。
- 500 个当中，**209 个有已枚举 Form 且没有已知几何阻断**，121 个需补高级几何能力，170 个新 Family 还需要确定首个 Form。
- 413 个近名重叠待核对 Family 已从这 500 个候选中排除；名字/同义词复核记录见 catalog/home_inventory_name_collisions.v4.json。
- 生产速度 50/夜是计划目标，**不是已经验证的 50 个合格资产/夜**。实际模型要经过 S4 构建、S5 技术验收、S6 视觉验收和发布审核。

## 10 晚生产计划（从 MCP 实际提交后的第一个合格生产夜起算）

| 夜晚 | 目标新增 | 目前有 Form | 无已知几何阻断 | 需先解阻 | 状态 |
|---:|---:|---:|---:|---:|---|
| 1 | 50 | 50 | 50 | 0 | 未派发 |
| 2 | 50 | 50 | 50 | 0 | 未派发 |
| 3 | 50 | 50 | 50 | 0 | 未派发 |
| 4 | 50 | 50 | 50 | 0 | 未派发 |
| 5 | 50 | 50 | 9 | 41 | 未派发 |
| 6 | 50 | 50 | 0 | 50 | 未派发 |
| 7 | 50 | 30 | 0 | 50 | 未派发 |
| 8 | 50 | 0 | 0 | 50 | 未派发 |
| 9 | 50 | 0 | 0 | 50 | 未派发 |
| 10 | 50 | 0 | 0 | 50 | 未派发 |

**注意：第 5 晚起按当前证据会出现依赖阻断。** 为达 50/夜，必须同时由源码作者补齐缺少的几何引擎和首个 Form 身份，经过独立校验后才能领取；无法解阻的槽位不得使用假模型或重复尺寸变体填数。

## 30 个 Category 首批新增模型配额

覆盖额度体现家居设计使用场景，而不是官方商品数量或用户行为统计；下一版可以按真实客户需求数据再排序。

| Category | 新增模型目标 |
|---|---:|
| kitchen_systems | 36 |
| storage | 36 |
| appliances | 32 |
| outdoor_garden | 28 |
| soft_furnishings | 28 |
| lighting | 26 |
| bath_plumbing | 24 |
| tabletop | 24 |
| architectural_shell | 22 |
| children_pets | 20 |
| sleeping | 20 |
| workstations | 20 |
| accessories | 19 |
| media_smart_home | 17 |
| mirrors_art | 16 |
| plants_floral | 16 |
| laundry_utility | 15 |
| seating | 14 |
| climate_air | 12 |
| tools_diy | 10 |
| circulation_accessibility | 8 |
| food_grocery | 8 |
| home_infrastructure | 7 |
| mobility_recreation | 7 |
| personal_care | 7 |
| safety_security | 7 |
| clothing_footwear | 6 |
| occasional_tables | 6 |
| celebrations | 5 |
| dining_tables | 4 |

## 500 个模型逐项清单

同一个 Family 在本批只选择一个待建参考 Form。已有 S0 Form 指向原始定义；新 Family 的 Form 不编造，明确标成待定义。

| 顺序 | 夜晚 | Category | 中文名 | Family ID | Form ID | 开工状态 |
|---:|---:|---|---|---|---|---|
| 1 | 1 | sleeping | 床架底座 | bed_base | adjustable | 源码可预检 |
| 2 | 1 | sleeping | 床侧栏 | bed_rail | decorative | 源码可预检 |
| 3 | 1 | seating | 落地座椅 | floor_chair | foldable | 源码可预检 |
| 4 | 1 | seating | 吊床椅 | hammock_chair | stand | 源码可预检 |
| 5 | 1 | sleeping | 床头板 | headboard | freestanding | 源码可预检 |
| 6 | 1 | sleeping | 沙发床 | sofa_bed | clickclack | 源码可预检 |
| 7 | 1 | dining_tables | 吧台桌 | bar_table | rect | 源码可预检 |
| 8 | 1 | dining_tables | 高位餐桌 | counter_table | straight | 源码可预检 |
| 9 | 1 | dining_tables | 野餐桌 | picnic_table | integrated_bench | 源码可预检 |
| 10 | 1 | occasional_tables | 植物摆台 | plant_table | round | 源码可预检 |
| 11 | 1 | occasional_tables | 托盘桌 | tray_table | removable_tray | 源码可预检 |
| 12 | 1 | storage | 车库储物柜 | garage_cabinet | tall | 源码可预检 |
| 13 | 1 | lighting | 泳池灯 | pool_light | recessed | 源码可预检 |
| 14 | 1 | storage | 鞋柜 | shoe_cabinet | bench | 源码可预检 |
| 15 | 1 | storage | 滑雪装备架 | ski_storage | rack | 源码可预检 |
| 16 | 1 | lighting | 台阶灯 | step_light | recessed | 源码可预检 |
| 17 | 1 | storage | 收纳长凳 | storage_bench | entry | 源码可预检 |
| 18 | 1 | storage | 方格收纳柜 | storage_cube | single | 源码可预检 |
| 19 | 1 | storage | 架空储物平台 | storage_loft | ceiling | 源码可预检 |
| 20 | 1 | lighting | 线性灯带 | strip_light | cove | 源码可预检 |
| 21 | 1 | storage | 雨伞柜 | umbrella_cabinet | open | 源码可预检 |
| 22 | 1 | appliances | 洗碗机 | dishwasher | freestanding | 源码可预检 |
| 23 | 1 | appliances | 烤箱 | oven | freestanding | 源码可预检 |
| 24 | 1 | appliances | 冰箱 | refrigerator | freestanding | 源码可预检 |
| 25 | 1 | seating | 懒人沙发 | beanbag | round | 源码可预检 |
| 26 | 1 | seating | 贵妃榻 | chaise_longue | single | 源码可预检 |
| 27 | 1 | sleeping | 折叠床 | cot | camp | 源码可预检 |
| 28 | 1 | sleeping | 婴儿床 | crib | convertible | 源码可预检 |
| 29 | 1 | sleeping | 日间榻 | daybed | single | 源码可预检 |
| 30 | 1 | sleeping | 床垫 | mattress | single | 源码可预检 |
| 31 | 1 | dining_tables | 早餐角卡座桌 | breakfast_nook | fixed | 源码可预检 |
| 32 | 1 | occasional_tables | 餐饮推车 | serving_cart | two_tier | 源码可预检 |
| 33 | 1 | storage | 自行车架 | bike_rack | floor | 源码可预检 |
| 34 | 1 | lighting | 天花射灯 | ceiling_spot | single | 源码可预检 |
| 35 | 1 | storage | 车库充电墙盒 | charging_wallbox | pedestal | 源码可预检 |
| 36 | 1 | storage | 衣帽间系统 | closet_system | rail_shelf | 源码可预检 |
| 37 | 1 | workstations | 书桌上柜 | desk_hutch | shelf | 源码可预检 |
| 38 | 1 | workstations | 书桌台灯 | desk_lamp | gooseneck | 源码可预检 |
| 39 | 1 | workstations | 绘图桌 | drawing_table | fixed | 源码可预检 |
| 40 | 1 | storage | 门厅地垫系统 | entry_mat_system | recessed | 源码可预检 |
| 41 | 1 | storage | 玄关组合柜 | entryway_unit | bench_hooks | 源码可预检 |
| 42 | 1 | workstations | 健身凳 | fitness_bench | adjustable | 源码可预检 |
| 43 | 1 | lighting | 庭院矮柱灯 | garden_bollard | short | 源码可预检 |
| 44 | 1 | storage | 门厅条桌 | hallway_console | floating | 源码可预检 |
| 45 | 1 | storage | 梯子架 | ladder_rack | ceiling | 源码可预检 |
| 46 | 1 | storage | 储物更衣柜 | locker | single | 源码可预检 |
| 47 | 1 | storage | 邮件分拣架 | mail_sorter | tabletop | 源码可预检 |
| 48 | 1 | storage | 电视柜 | media_console | low | 源码可预检 |
| 49 | 1 | workstations | 办公椅 | office_chair | ergonomic | 源码可预检 |
| 50 | 1 | storage | 停车止挡 | parking_stop | concrete | 源码可预检 |
| 51 | 2 | storage | 工具孔板 | pegboard | freestanding | 源码可预检 |
| 52 | 2 | storage | 鞋架 | shoe_rack | shelf | 源码可预检 |
| 53 | 2 | storage | 轮胎架 | tire_rack | four_wheel | 源码可预检 |
| 54 | 2 | storage | 工具箱柜 | tool_chest | roller | 源码可预检 |
| 55 | 2 | storage | 家务推车 | utility_cart | three_tier | 源码可预检 |
| 56 | 2 | storage | 简易车辆遮棚 | vehicle_shelter | carport | 源码可预检 |
| 57 | 2 | storage | 墙面钥匙板 | wall_key_panel | hooks | 源码可预检 |
| 58 | 2 | lighting | 洗墙灯 | wall_washer | linear | 源码可预检 |
| 59 | 2 | storage | 工作台 | workbench | metal | 源码可预检 |
| 60 | 2 | workstations | 办公工作台 | workbench_desk | fixed | 源码可预检 |
| 61 | 2 | soft_furnishings | 床品织物 | bed_linen | duvet_cover | 源码可预检 |
| 62 | 2 | soft_furnishings | 户外靠垫 | outdoor_cushion | bench | 源码可预检 |
| 63 | 2 | appliances | 空气炸锅 | air_fryer | basket | 源码可预检 |
| 64 | 2 | appliances | 空气净化器 | air_purifier | box | 源码可预检 |
| 65 | 2 | laundry_utility | 清洁刷架 | brush_storage | cart | 源码可预检 |
| 66 | 2 | appliances | 咖啡机 | coffee_machine | drip | 源码可预检 |
| 67 | 2 | appliances | 灶具 | cooktop | electric | 源码可预检 |
| 68 | 2 | appliances | 除湿器 | dehumidifier | ducted | 源码可预检 |
| 69 | 2 | laundry_utility | 洗涤剂架 | detergent_shelf | under_sink | 源码可预检 |
| 70 | 2 | appliances | 烘干机 | dryer | front_load | 源码可预检 |
| 71 | 2 | appliances | 电风扇 | fan | ceiling | 源码可预检 |
| 72 | 2 | appliances | 冷冻柜 | freezer | chest | 源码可预检 |
| 73 | 2 | appliances | 加湿器 | humidifier | evaporative | 源码可预检 |
| 74 | 2 | appliances | 电热水壶 | kettle | electric | 源码可预检 |
| 75 | 2 | laundry_utility | 洗衣房柜 | laundry_cabinet | base | 源码可预检 |
| 76 | 2 | appliances | 微波炉 | microwave | built_in | 源码可预检 |
| 77 | 2 | appliances | 烤面包机 | toaster | four_slot | 源码可预检 |
| 78 | 2 | laundry_utility | 家务层架 | utility_shelf | heavy_duty | 源码可预检 |
| 79 | 2 | appliances | 吸尘器 | vacuum | cylinder | 源码可预检 |
| 80 | 2 | appliances | 洗衣机 | washing_machine | front_load | 源码可预检 |
| 81 | 2 | laundry_utility | 家务洗涤盆 | washing_utility_sink | floor | 源码可预检 |
| 82 | 2 | appliances | 饮水机 | water_dispenser | floor | 源码可预检 |
| 83 | 2 | media_smart_home | 电视 | tv | wall_mount | 源码可预检 |
| 84 | 2 | outdoor_garden | 阳台架 | balcony_shelf | free | 源码可预检 |
| 85 | 2 | outdoor_garden | 阳台桌 | balcony_table | folding_rail | 源码可预检 |
| 86 | 2 | outdoor_garden | 花园长凳 | garden_bench | backless | 源码可预检 |
| 87 | 2 | outdoor_garden | 户外椅 | garden_chair | dining | 源码可预检 |
| 88 | 2 | outdoor_garden | 花园火盆 | garden_fire_bowl | rect | 源码可预检 |
| 89 | 2 | outdoor_garden | 花园种植箱 | garden_planter | rect | 源码可预检 |
| 90 | 2 | outdoor_garden | 户外沙发 | garden_sofa | straight | 源码可预检 |
| 91 | 2 | outdoor_garden | 户外储物箱 | garden_storage_box | small | 源码可预检 |
| 92 | 2 | outdoor_garden | 户外桌 | garden_table | dining | 源码可预检 |
| 93 | 2 | outdoor_garden | 水管收纳柜 | hose_cabinet | ground | 源码可预检 |
| 94 | 2 | outdoor_garden | 户外地毯 | outdoor_rug | rect | 源码可预检 |
| 95 | 2 | outdoor_garden | 室外淋浴 | outdoor_shower | free_standing | 源码可预检 |
| 96 | 2 | outdoor_garden | 户外收纳柜 | outdoor_storage | box | 源码可预检 |
| 97 | 2 | plants_floral | 植物架 | plant_stand | single | 源码可预检 |
| 98 | 2 | plants_floral | 种植箱 | planter | long_box | 源码可预检 |
| 99 | 2 | accessories | 绘画桌 | art_table | drafting | 源码可预检 |
| 100 | 2 | accessories | 桌游桌 | board_game_table | rect | 源码可预检 |
| 101 | 3 | children_pets | 婴儿换尿布台 | changing_table | dresser | 源码可预检 |
| 102 | 3 | children_pets | 儿童床 | child_bed | low | 源码可预检 |
| 103 | 3 | children_pets | 儿童书桌 | children_desk | adjustable | 源码可预检 |
| 104 | 3 | accessories | 装饰碗 | decorative_bowl | deep | 源码可预检 |
| 105 | 3 | accessories | 电竞椅 | gaming_chair | office | 源码可预检 |
| 106 | 3 | children_pets | 宠物床 | pet_bed | rect | 源码可预检 |
| 107 | 3 | children_pets | 宠物门 | pet_door | door | 源码可预检 |
| 108 | 3 | accessories | 缝纫柜 | sewing_cabinet | drop_leaf | 源码可预检 |
| 109 | 3 | accessories | 收纳整理器 | storage_organizer | compartments | 源码可预检 |
| 110 | 3 | children_pets | 玩具收纳架 | toy_storage | open_bin | 源码可预检 |
| 111 | 3 | tabletop | 水果碗 | fruit_bowl | round | 源码可预检 |
| 112 | 3 | tabletop | 桌面花瓶 | vase_table | small | 源码可预检 |
| 113 | 3 | workstations | 平衡球 | balance_ball | round | 源码可预检 |
| 114 | 3 | workstations | 拳击沙袋 | boxing_bag | hanging | 源码可预检 |
| 115 | 3 | workstations | 电脑键盘 | computer_keyboard | compact | 源码可预检 |
| 116 | 3 | workstations | 电脑工位 | computer_station | cabinet | 源码可预检 |
| 117 | 3 | workstations | 电脑机箱 | cpu_tower | full | 源码可预检 |
| 118 | 3 | workstations | 文件托盘 | document_tray | desktop | 源码可预检 |
| 119 | 3 | workstations | 哑铃架 | dumbbell_rack | horizontal | 源码可预检 |
| 120 | 3 | workstations | 健身车 | exercise_bike | recumbent | 源码可预检 |
| 121 | 3 | workstations | 健身垫 | exercise_mat | fitness | 源码可预检 |
| 122 | 3 | workstations | 家庭攀岩墙 | home_climbing_wall | panel | 源码可预检 |
| 123 | 3 | workstations | 键盘托架 | keyboard_tray | foldaway | 源码可预检 |
| 124 | 3 | workstations | 显示器 | monitor | curved | 源码可预检 |
| 125 | 3 | workstations | 显示器臂架 | monitor_arm | single | 源码可预检 |
| 126 | 3 | workstations | 鼠标垫 | mouse_pad | standard | 源码可预检 |
| 127 | 3 | soft_furnishings | 窗帘百叶 | blind | roller | 源码可预检 |
| 128 | 3 | soft_furnishings | 天幕织物 | canopy_fabric | shade_sail | 源码可预检 |
| 129 | 3 | soft_furnishings | 蚊帐 | mosquito_net | door | 源码可预检 |
| 130 | 3 | soft_furnishings | 软隔断布 | screen_fabric | roller | 源码可预检 |
| 131 | 3 | soft_furnishings | 家具软包罩 | upholstery_cover | armchair | 源码可预检 |
| 132 | 3 | laundry_utility | 空气压缩机 | air_compressor | small | 源码可预检 |
| 133 | 3 | laundry_utility | 水桶 | bucket | rect | 源码可预检 |
| 134 | 3 | laundry_utility | 清洁柜 | cleaning_closet | broom | 源码可预检 |
| 135 | 3 | laundry_utility | 晾衣架 | drying_rack | freestanding | 源码可预检 |
| 136 | 3 | laundry_utility | 折叠梯 | folding_ladder | two_step | 源码可预检 |
| 137 | 3 | laundry_utility | 衣物折叠台 | folding_station | counter | 源码可预检 |
| 138 | 3 | laundry_utility | 水管卷盘 | hose_reel | wall | 源码可预检 |
| 139 | 3 | laundry_utility | 熨衣板 | ironing_board | foldable | 源码可预检 |
| 140 | 3 | laundry_utility | 洗衣篮 | laundry_basket | rect | 源码可预检 |
| 141 | 3 | laundry_utility | 拖把挂架 | mop_holder | freestanding | 源码可预检 |
| 142 | 3 | media_smart_home | 监控摄像头 | camera_security | ceiling | 源码可预检 |
| 143 | 3 | mirrors_art | 画布装饰画 | canvas_art | rect | 源码可预检 |
| 144 | 3 | media_smart_home | 充电站 | charging_station | desk | 源码可预检 |
| 145 | 3 | mirrors_art | 装饰屏风 | decorative_screen | slatted | 源码可预检 |
| 146 | 3 | media_smart_home | 家庭音箱 | home_speaker | floor | 源码可预检 |
| 147 | 3 | media_smart_home | 对讲机 | intercom | doorbell | 源码可预检 |
| 148 | 3 | media_smart_home | 网络机柜 | network_rack | mini | 源码可预检 |
| 149 | 3 | mirrors_art | 软木公告板 | pinboard | cork | 源码可预检 |
| 150 | 3 | media_smart_home | 投影机 | projector | ceiling | 源码可预检 |
| 151 | 4 | media_smart_home | 投影幕布 | projector_screen | fixed | 源码可预检 |
| 152 | 4 | media_smart_home | 路由器 | router | tabletop | 源码可预检 |
| 153 | 4 | media_smart_home | 智能家庭中枢 | smart_hub | tabletop | 源码可预检 |
| 154 | 4 | media_smart_home | 智能开关 | smart_switch | flush | 源码可预检 |
| 155 | 4 | mirrors_art | 挂钟 | wall_clock | round | 源码可预检 |
| 156 | 4 | mirrors_art | 墙面雕塑 | wall_sculpture | metal | 源码可预检 |
| 157 | 4 | mirrors_art | 墙面挂毯 | wall_tapestry | macrame | 源码可预检 |
| 158 | 4 | mirrors_art | 白板 | whiteboard | rolling | 源码可预检 |
| 159 | 4 | outdoor_garden | 自行车棚 | bicycle_shelter | small | 源码可预检 |
| 160 | 4 | outdoor_garden | 晾衣绳 | clothesline | rotary | 源码可预检 |
| 161 | 4 | outdoor_garden | 堆肥箱 | compost_bin | open | 源码可预检 |
| 162 | 4 | outdoor_garden | 园艺推车 | garden_cart | utility | 源码可预检 |
| 163 | 4 | plants_floral | 吊篮 | hanging_basket | rect | 源码可预检 |
| 164 | 4 | plants_floral | 育苗盘 | seedling_tray | cell_grid | 源码可预检 |
| 165 | 4 | safety_security | 门锁 | door_lock | electronic | 源码可预检 |
| 166 | 4 | safety_security | 应急照明 | emergency_light | ceiling | 源码可预检 |
| 167 | 4 | safety_security | 急救柜 | first_aid_cabinet | portable | 源码可预检 |
| 168 | 4 | safety_security | 窗户防护栏 | window_guard | fixed | 源码可预检 |
| 169 | 4 | children_pets | 儿童安全门 | baby_gate | doorway | 源码可预检 |
| 170 | 4 | children_pets | 篮球架 | basketball_hoop | freestanding | 源码可预检 |
| 171 | 4 | children_pets | 猫爬架 | cat_tree | multi_level | 源码可预检 |
| 172 | 4 | accessories | 衣钩 | coat_hook | single | 源码可预检 |
| 173 | 4 | accessories | 手工推车 | craft_cart | rolling | 源码可预检 |
| 174 | 4 | accessories | 装饰收纳盒 | decorative_box | rect | 源码可预检 |
| 175 | 4 | accessories | 香薰机 | diffuser | electric | 源码可预检 |
| 176 | 4 | children_pets | 犬舍 | dog_house | standard | 源码可预检 |
| 177 | 4 | accessories | 架子鼓 | drum_kit | acoustic | 源码可预检 |
| 178 | 4 | accessories | 画架 | easel | studio | 源码可预检 |
| 179 | 4 | accessories | 装饰摆件 | figurine | small | 源码可预检 |
| 180 | 4 | children_pets | 足球门 | football_goal | fixed | 源码可预检 |
| 181 | 4 | children_pets | 花园游戏器具 | garden_game | cornhole | 源码可预检 |
| 182 | 4 | accessories | 吉他架 | guitar_stand | single | 源码可预检 |
| 183 | 4 | children_pets | 儿童高脚餐椅 | highchair | baby | 源码可预检 |
| 184 | 4 | accessories | 香炉 | incense_holder | ceramic | 源码可预检 |
| 185 | 4 | accessories | 钥匙挂架 | key_holder | tabletop | 源码可预检 |
| 186 | 4 | accessories | 键盘乐器架 | keyboard_stand | X_frame | 源码可预检 |
| 187 | 4 | accessories | 杂志架 | magazine_rack | floor | 源码可预检 |
| 188 | 4 | accessories | 模型展示柜 | model_display | cabinet | 源码可预检 |
| 189 | 4 | children_pets | 户外攀爬架 | outdoor_climbing_frame | metal | 源码可预检 |
| 190 | 4 | children_pets | 室外乒乓球桌 | outdoor_pingpong | fixed | 源码可预检 |
| 191 | 4 | children_pets | 宠物箱 | pet_crate | soft | 源码可预检 |
| 192 | 4 | children_pets | 宠物喂食器 | pet_feeder | single | 源码可预检 |
| 193 | 4 | children_pets | 猫砂盆 | pet_litter_box | open | 源码可预检 |
| 194 | 4 | children_pets | 宠物坡道 | pet_ramp | fixed | 源码可预检 |
| 195 | 4 | children_pets | 宠物活动围栏 | pet_run | open | 源码可预检 |
| 196 | 4 | tabletop | 杯垫 | coaster | round | 源码可预检 |
| 197 | 4 | tabletop | 法压壶 | coffee_press | filter_drip | 源码可预检 |
| 198 | 4 | tabletop | 刀叉餐具套装 | cutlery_set | fork_knife_spoon | 源码可预检 |
| 199 | 4 | tabletop | 刀座 | knife_block | magnetic | 源码可预检 |
| 200 | 4 | tabletop | 餐巾架 | napkin_holder | box | 源码可预检 |
| 201 | 5 | tabletop | 锅具套装 | pan_set | saucepan | 源码可预检 |
| 202 | 5 | tabletop | 餐垫 | placemat | rect | 源码可预检 |
| 203 | 5 | tabletop | 摆盘木板 | serving_board | stone | 源码可预检 |
| 204 | 5 | tabletop | 茶壶 | teapot | ceramic | 源码可预检 |
| 205 | 5 | tabletop | 水壶 | water_jug | glass | 源码可预检 |
| 206 | 5 | safety_security | 一氧化碳报警器 | co_alarm | ceiling | 源码可预检 |
| 207 | 5 | safety_security | 围栏门锁扣 | fence_gate_latch | manual | 源码可预检 |
| 208 | 5 | safety_security | 灭火毯 | fire_blanket | case | 源码可预检 |
| 209 | 5 | celebrations | 桌面中心花饰 | table_centerpiece | candle | 源码可预检 |
| 210 | 5 | kitchen_systems | 柜门板 | cabinet_front | flat | 几何基础未完成 |
| 211 | 5 | kitchen_systems | 厨房地柜 | kitchen_base | door | 几何基础未完成 |
| 212 | 5 | kitchen_systems | 厨房水龙头 | kitchen_faucet | pullout | 几何基础未完成 |
| 213 | 5 | kitchen_systems | 厨房中岛 | kitchen_island | cooktop | 几何基础未完成 |
| 214 | 5 | kitchen_systems | 厨房水槽 | kitchen_sink | single_bowl | 几何基础未完成 |
| 215 | 5 | kitchen_systems | 厨房高柜 | kitchen_tall | appliance | 几何基础未完成 |
| 216 | 5 | kitchen_systems | 厨房吊柜 | kitchen_wall | single_door | 几何基础未完成 |
| 217 | 5 | kitchen_systems | 户外厨房 | outdoor_kitchen | island | 几何基础未完成 |
| 218 | 5 | kitchen_systems | 户外冰箱 | outdoor_refrigerator | portable | 几何基础未完成 |
| 219 | 5 | kitchen_systems | 户外水槽 | outdoor_sink | single | 几何基础未完成 |
| 220 | 5 | kitchen_systems | 披萨烤炉 | pizza_oven | gas | 几何基础未完成 |
| 221 | 5 | bath_plumbing | 浴缸 | bathtub | freestanding | 几何基础未完成 |
| 222 | 5 | bath_plumbing | 按摩台 | massage_table | fixed | 几何基础未完成 |
| 223 | 5 | bath_plumbing | 医药柜 | medicine_cabinet | plain | 几何基础未完成 |
| 224 | 5 | bath_plumbing | 镜柜 | mirror_cabinet | single | 几何基础未完成 |
| 225 | 5 | bath_plumbing | 淋浴 | shower | enclosed | 几何基础未完成 |
| 226 | 5 | bath_plumbing | 花洒头 | shower_head | handheld | 几何基础未完成 |
| 227 | 5 | bath_plumbing | 淋浴隔断 | shower_screen | fixed | 几何基础未完成 |
| 228 | 5 | bath_plumbing | 蒸汽淋浴 | shower_steam | enclosed | 几何基础未完成 |
| 229 | 5 | bath_plumbing | 水疗长凳 | spa_bench | stone | 几何基础未完成 |
| 230 | 5 | bath_plumbing | 马桶 | toilet | floor_compact | 几何基础未完成 |
| 231 | 5 | bath_plumbing | 厕纸架 | toilet_paper_holder | stand | 几何基础未完成 |
| 232 | 5 | media_smart_home | 储能电池柜 | battery_cabinet | floor | 几何基础未完成 |
| 233 | 5 | outdoor_garden | 覆盖物花坛 | mulch_bed | bark | 几何基础未完成 |
| 234 | 5 | plants_floral | 花坛 | flower_bed | annual | 几何基础未完成 |
| 235 | 5 | plants_floral | 菜畦 | vegetable_bed | ground | 几何基础未完成 |
| 236 | 5 | kitchen_systems | 挡水墙板 | backsplash | glass | 几何基础未完成 |
| 237 | 5 | kitchen_systems | 烧烤炉 | barbecue_grill | charcoal | 几何基础未完成 |
| 238 | 5 | kitchen_systems | 早餐吧台 | breakfast_bar | island | 几何基础未完成 |
| 239 | 5 | kitchen_systems | 台面 | countertop | straight | 几何基础未完成 |
| 240 | 5 | kitchen_systems | 餐具沥水架 | dish_rack | countertop | 几何基础未完成 |
| 241 | 5 | kitchen_systems | 篝火坑 | fire_pit | gas | 几何基础未完成 |
| 242 | 5 | kitchen_systems | 食品加工台 | food_prep_station | butcher_block | 几何基础未完成 |
| 243 | 5 | kitchen_systems | 烧烤推车 | grill_trolley | cart | 几何基础未完成 |
| 244 | 5 | kitchen_systems | 户外料理台 | outdoor_counter | steel | 几何基础未完成 |
| 245 | 5 | kitchen_systems | 储藏柜抽拉架 | pantry_pullout | narrow | 几何基础未完成 |
| 246 | 5 | kitchen_systems | 抽油烟机 | range_hood | integrated | 几何基础未完成 |
| 247 | 5 | kitchen_systems | 侧炉 | side_burner | single | 几何基础未完成 |
| 248 | 5 | kitchen_systems | 熏炉 | smoker | offset | 几何基础未完成 |
| 249 | 5 | architectural_shell | 门 | door | flush | 几何基础未完成 |
| 250 | 5 | architectural_shell | 窗 | window | fixed | 几何基础未完成 |
| 251 | 6 | bath_plumbing | 坐浴盆 | bidet | integrated | 几何基础未完成 |
| 252 | 6 | bath_plumbing | 冷水浴池 | cold_plunge | barrel | 几何基础未完成 |
| 253 | 6 | bath_plumbing | 按摩浴缸 | hot_tub | round | 几何基础未完成 |
| 254 | 6 | bath_plumbing | 桑拿房 | sauna | barrel | 几何基础未完成 |
| 255 | 6 | bath_plumbing | 桑拿炉 | sauna_stove | electric | 几何基础未完成 |
| 256 | 6 | bath_plumbing | 香皂架 | soap_holder | freestanding | 几何基础未完成 |
| 257 | 6 | bath_plumbing | 蒸汽房 | steam_cabin | single | 几何基础未完成 |
| 258 | 6 | bath_plumbing | 水龙头 | tap | single_lever | 几何基础未完成 |
| 259 | 6 | bath_plumbing | 毛巾架 | towel_rail | bar | 几何基础未完成 |
| 260 | 6 | bath_plumbing | 浴室柜 | vanity | single | 几何基础未完成 |
| 261 | 6 | bath_plumbing | 洗手盆 | washbasin | pedestal | 几何基础未完成 |
| 262 | 6 | media_smart_home | 电动车充电器 | ev_charger | pedestal | 几何基础未完成 |
| 263 | 6 | media_smart_home | 花园电缆 | garden_cable | buried | 几何基础未完成 |
| 264 | 6 | media_smart_home | 逆变器 | inverter | freestanding | 几何基础未完成 |
| 265 | 6 | media_smart_home | 庭院照明变压器 | landscape_transformer | low_voltage | 几何基础未完成 |
| 266 | 6 | media_smart_home | 户外插座 | outdoor_socket | post | 几何基础未完成 |
| 267 | 6 | outdoor_garden | 沙滩伞 | beach_umbrella | small | 几何基础未完成 |
| 268 | 6 | outdoor_garden | 鸟浴盆 | birdbath | ground | 几何基础未完成 |
| 269 | 6 | outdoor_garden | 露台地板 | decking | composite | 几何基础未完成 |
| 270 | 6 | outdoor_garden | 落水管 | downpipe | round | 几何基础未完成 |
| 271 | 6 | outdoor_garden | 排水明沟 | drainage_channel | grate | 几何基础未完成 |
| 272 | 6 | outdoor_garden | 滴头 | drip_emitter | single | 几何基础未完成 |
| 273 | 6 | outdoor_garden | 车道铺装 | driveway_surface | block | 几何基础未完成 |
| 274 | 6 | outdoor_garden | 路缘边条 | edging | metal | 几何基础未完成 |
| 275 | 6 | outdoor_garden | 喷泉 | fountain | freestanding | 几何基础未完成 |
| 276 | 6 | outdoor_garden | 法式盲沟 | french_drain | gravel | 几何基础未完成 |
| 277 | 6 | climate_air | 暖气片 | radiator | panel | 几何基础未完成 |
| 278 | 6 | plants_floral | 攀爬藤蔓 | climbing_vine | arch | 几何基础未完成 |
| 279 | 6 | plants_floral | 堆肥土 | compost_soil | bag | 几何基础未完成 |
| 280 | 6 | plants_floral | 绿色屋顶 | green_roof | meadow | 几何基础未完成 |
| 281 | 6 | plants_floral | 地被植物 | groundcover | creeping | 几何基础未完成 |
| 282 | 6 | plants_floral | 树篱 | hedge | clipped | 几何基础未完成 |
| 283 | 6 | plants_floral | 香草园 | herb_garden | bed | 几何基础未完成 |
| 284 | 6 | plants_floral | 草坪 | lawn | artificial | 几何基础未完成 |
| 285 | 6 | plants_floral | 岩石花园 | rock_garden | alpine | 几何基础未完成 |
| 286 | 6 | plants_floral | 灌木 | shrub | rounded | 几何基础未完成 |
| 287 | 6 | plants_floral | 多肉花园 | succulent_garden | pot | 几何基础未完成 |
| 288 | 6 | architectural_shell | 吸声板 | acoustic_panel | felt | 几何基础未完成 |
| 289 | 6 | architectural_shell | 门牌 | address_sign | freestanding | 几何基础未完成 |
| 290 | 6 | architectural_shell | 阳台护栏 | balcony_guardrail | glass | 几何基础未完成 |
| 291 | 6 | architectural_shell | 阳台屏风 | balcony_screen | fabric | 几何基础未完成 |
| 292 | 6 | architectural_shell | 梁 | beam | boxed | 几何基础未完成 |
| 293 | 6 | architectural_shell | 嵌入式壁龛 | built_in_niche | rect | 几何基础未完成 |
| 294 | 6 | architectural_shell | 车棚 | carport | single | 几何基础未完成 |
| 295 | 6 | architectural_shell | 天花板 | ceiling_panel | acoustic | 几何基础未完成 |
| 296 | 6 | architectural_shell | 天花砖 | ceiling_tile | grid | 几何基础未完成 |
| 297 | 6 | architectural_shell | 柱 | column | rect | 几何基础未完成 |
| 298 | 6 | architectural_shell | 露台栏杆 | deck_railing | glass | 几何基础未完成 |
| 299 | 6 | architectural_shell | 车道大门 | driveway_gate | sliding | 几何基础未完成 |
| 300 | 6 | architectural_shell | 围栏 | fence | mesh | 几何基础未完成 |
| 301 | 7 | architectural_shell | 地面饰面 | floor_finish | carpet | 几何基础未完成 |
| 302 | 7 | architectural_shell | 地面过渡条 | floor_transition_strip | metal | 几何基础未完成 |
| 303 | 7 | architectural_shell | 石笼 | gabion | rect | 几何基础未完成 |
| 304 | 7 | architectural_shell | 花园拱架 | garden_arch | metal | 几何基础未完成 |
| 305 | 7 | architectural_shell | 花园门 | garden_gate | double | 几何基础未完成 |
| 306 | 7 | architectural_shell | 花园工具棚 | garden_shed | panel | 几何基础未完成 |
| 307 | 7 | architectural_shell | 庭院墙 | garden_wall | masonry | 几何基础未完成 |
| 308 | 7 | climate_air | 空调 | air_conditioner | ceiling_cassette | 几何基础未完成 |
| 309 | 7 | climate_air | 空气换热器 | air_exchanger | ceiling | 几何基础未完成 |
| 310 | 7 | climate_air | 吊扇 | ceiling_fan | five_blade | 几何基础未完成 |
| 311 | 7 | climate_air | 烟囱 | chimney | flue | 几何基础未完成 |
| 312 | 7 | circulation_accessibility | 自动开门器 | door_automation | sliding | 几何基础未完成 |
| 313 | 7 | circulation_accessibility | 闭门器 | door_closer | concealed | 几何基础未完成 |
| 314 | 7 | climate_air | 风管 | duct | rect | 几何基础未完成 |
| 315 | 7 | climate_air | 壁炉 | fireplace | electric | 几何基础未完成 |
| 316 | 7 | climate_air | 热泵 | heat_pump | indoor | 几何基础未完成 |
| 317 | 7 | climate_air | 温控器 | thermostat | surface | 几何基础未完成 |
| 318 | 7 | climate_air | 地暖系统 | underfloor_heating | heating_zone | 几何基础未完成 |
| 319 | 7 | climate_air | 通风格栅 | vent_grille | round | 几何基础未完成 |
| 320 | 7 | climate_air | 出风口 | vent_register | floor | 几何基础未完成 |
| 321 | 7 | celebrations | 户外坐垫罩 | outdoor_cushion_cover | single | 几何基础未完成 |
| 322 | 7 | circulation_accessibility | 无障碍标识 | accessibility_sign | floor | 几何基础未完成 |
| 323 | 7 | circulation_accessibility | 安全抓杆 | grab_bar | straight | 几何基础未完成 |
| 324 | 7 | circulation_accessibility | 扶手 | handrail | guard | 几何基础未完成 |
| 325 | 7 | circulation_accessibility | 平台升降机 | platform_lift | incline | 几何基础未完成 |
| 326 | 7 | circulation_accessibility | 楼梯升降机 | stair_lift | platform | 几何基础未完成 |
| 327 | 7 | circulation_accessibility | 楼梯防滑踏鼻 | stair_nosing | straight | 几何基础未完成 |
| 328 | 7 | celebrations | 风铃 | decorative_wind_chime | metal | 几何基础未完成 |
| 329 | 7 | celebrations | 花园旗帜 | garden_flag | post | 几何基础未完成 |
| 330 | 7 | celebrations | 花园雕塑 | garden_sculpture | metal | 几何基础未完成 |
| 331 | 7 | sleeping | 电动升降床 | adjustable_bed | 待定义 | Form 待定义 |
| 332 | 7 | sleeping | 床裙 | bed_skirt | 待定义 | Form 待定义 |
| 333 | 7 | sleeping | 床帐篷 | bed_tent | 待定义 | Form 待定义 |
| 334 | 7 | sleeping | 折叠行军床 | camp_bed | 待定义 | Form 待定义 |
| 335 | 7 | seating | 切斯特菲尔德沙发 | chesterfield_sofa | 待定义 | Form 待定义 |
| 336 | 7 | seating | 落地沙发 | floor_sofa | 待定义 | Form 待定义 |
| 337 | 7 | sleeping | 折叠客床 | folding_guest_bed | 待定义 | Form 待定义 |
| 338 | 7 | sleeping | 四柱床 | four_poster_bed | 待定义 | Form 待定义 |
| 339 | 7 | seating | 日式蒲团沙发 | futon_sofa | 待定义 | Form 待定义 |
| 340 | 7 | seating | 游戏沙发 | gaming_sofa | 待定义 | Form 待定义 |
| 341 | 7 | sleeping | 壁床 | murphy_bed | 待定义 | Form 待定义 |
| 342 | 7 | seating | 电动躺椅沙发 | reclining_sofa | 待定义 | Form 待定义 |
| 343 | 7 | seating | 组合转角沙发 | sectional_sofa | 待定义 | Form 待定义 |
| 344 | 7 | sleeping | 榻榻米床 | tatami_bed | 待定义 | Form 待定义 |
| 345 | 7 | sleeping | 抽拉子床 | trundle_bed | 待定义 | Form 待定义 |
| 346 | 7 | seating | 直臂沙发 | tuxedo_sofa | 待定义 | Form 待定义 |
| 347 | 7 | occasional_tables | 膝上桌 | lap_desk | 待定义 | Form 待定义 |
| 348 | 7 | occasional_tables | 小型临时书桌 | occasional_desk | 待定义 | Form 待定义 |
| 349 | 7 | lighting | 建筑线性灯 | architectural_linear_light | 待定义 | Form 待定义 |
| 350 | 7 | storage | 书柜 | bookcase | 待定义 | Form 待定义 |
| 351 | 8 | lighting | 线形吸顶灯 | ceiling_light_bar | 待定义 | Form 待定义 |
| 352 | 8 | storage | 顶棚储物平台 | ceiling_storage_platform | 待定义 | Form 待定义 |
| 353 | 8 | storage | 衣柜抽屉内胆 | closet_drawer_insert | 待定义 | Form 待定义 |
| 354 | 8 | storage | 玄关高柜 | entryway_storage_tower | 待定义 | Form 待定义 |
| 355 | 8 | lighting | 吸顶灯 | flush_mount_light | 待定义 | Form 待定义 |
| 356 | 8 | storage | 车库门电机 | garage_door_opener | 待定义 | Form 待定义 |
| 357 | 8 | storage | 走廊地毯 | hallway_rug | 待定义 | Form 待定义 |
| 358 | 8 | lighting | 灯泡 | light_bulb | 待定义 | Form 待定义 |
| 359 | 8 | storage | 药品储物盒 | medicine_storage | 待定义 | Form 待定义 |
| 360 | 8 | storage | 组合储物墙 | modular_storage_wall | 待定义 | Form 待定义 |
| 361 | 8 | lighting | 感应灯 | motion_sensor_light | 待定义 | Form 待定义 |
| 362 | 8 | lighting | 小夜灯 | night_light | 待定义 | Form 待定义 |
| 363 | 8 | storage | 车库吊架 | overhead_storage_rack | 待定义 | Form 待定义 |
| 364 | 8 | lighting | 吊灯 | pendant_light | 待定义 | Form 待定义 |
| 365 | 8 | lighting | 画灯 | picture_light | 待定义 | Form 待定义 |
| 366 | 8 | storage | 抽拉收纳柜 | pullout_drawer_unit | 待定义 | Form 待定义 |
| 367 | 8 | lighting | 阅读灯 | reading_light | 待定义 | Form 待定义 |
| 368 | 8 | lighting | 灯带绳灯 | rope_light | 待定义 | Form 待定义 |
| 369 | 8 | lighting | 半吸顶灯 | semi_flush_light | 待定义 | Form 待定义 |
| 370 | 8 | lighting | 太阳能步道灯 | solar_path_light | 待定义 | Form 待定义 |
| 371 | 8 | lighting | 便携作业照明灯 | task_light | 待定义 | Form 待定义 |
| 372 | 8 | lighting | 轨道灯 | track_light | 待定义 | Form 待定义 |
| 373 | 8 | lighting | 橱柜底灯 | under_cabinet_light | 待定义 | Form 待定义 |
| 374 | 8 | appliances | 蒸烤一体机 | combi_oven | 待定义 | Form 待定义 |
| 375 | 8 | appliances | 蒸箱 | steam_oven | 待定义 | Form 待定义 |
| 376 | 8 | kitchen_systems | 餐具抽屉 | cutlery_drawer | 待定义 | Form 待定义 |
| 377 | 8 | kitchen_systems | 抽屉分隔件 | drawer_divider | 待定义 | Form 待定义 |
| 378 | 8 | kitchen_systems | 厨余收集桶 | kitchen_compost_caddy | 待定义 | Form 待定义 |
| 379 | 8 | kitchen_systems | 厨房底座 | kitchen_plinth | 待定义 | Form 待定义 |
| 380 | 8 | kitchen_systems | 吊锅架 | kitchen_pot_rack | 待定义 | Form 待定义 |
| 381 | 8 | kitchen_systems | 厨房挂杆 | kitchen_rail | 待定义 | Form 待定义 |
| 382 | 8 | kitchen_systems | 刀具抽屉内衬 | knife_drawer_insert | 待定义 | Form 待定义 |
| 383 | 8 | kitchen_systems | 水槽下整理架 | under_sink_organizer | 待定义 | Form 待定义 |
| 384 | 8 | sleeping | 床边收纳袋 | bedside_caddy | 待定义 | Form 待定义 |
| 385 | 8 | sleeping | 床侧护栏 | bedside_rail | 待定义 | Form 待定义 |
| 386 | 8 | sleeping | 弹簧床底 | box_spring | 待定义 | Form 待定义 |
| 387 | 8 | seating | 长排座椅 | church_pew | 待定义 | Form 待定义 |
| 388 | 8 | seating | 双人小沙发 | loveseat | 待定义 | Form 待定义 |
| 389 | 8 | seating | 双人长靠椅 | settee | 待定义 | Form 待定义 |
| 390 | 8 | bath_plumbing | 桑拿香薰碗 | aromatherapy_sauna_bowl | 待定义 | Form 待定义 |
| 391 | 8 | bath_plumbing | 浴室镜灯 | bathroom_mirror_light | 待定义 | Form 待定义 |
| 392 | 8 | occasional_tables | 套叠边几 | nesting_tables | 待定义 | Form 待定义 |
| 393 | 8 | lighting | 枝形吊灯 | chandelier | 待定义 | Form 待定义 |
| 394 | 8 | lighting | 应急手电 | emergency_torch | 待定义 | Form 待定义 |
| 395 | 8 | lighting | 落地上照灯 | floor_uplighter | 待定义 | Form 待定义 |
| 396 | 8 | lighting | LED平板灯 | led_panel | 待定义 | Form 待定义 |
| 397 | 8 | lighting | LED灯管 | led_tube | 待定义 | Form 待定义 |
| 398 | 8 | soft_furnishings | 床幔 | bed_canopy | 待定义 | Form 待定义 |
| 399 | 8 | soft_furnishings | 隔热手套 | oven_mitt | 待定义 | Form 待定义 |
| 400 | 8 | soft_furnishings | 沙发套 | sofa_slipcover | 待定义 | Form 待定义 |
| 401 | 9 | appliances | 空气芳香机 | air_freshener_machine | 待定义 | Form 待定义 |
| 402 | 9 | appliances | 饮料冰柜 | beverage_cooler | 待定义 | Form 待定义 |
| 403 | 9 | appliances | 面包机 | bread_maker | 待定义 | Form 待定义 |
| 404 | 9 | appliances | 地毯清洗机 | carpet_cleaner | 待定义 | Form 待定义 |
| 405 | 9 | appliances | 胶囊咖啡机 | coffee_capsule_machine | 待定义 | Form 待定义 |
| 406 | 9 | appliances | 电动磨豆机 | coffee_grinder_electric | 待定义 | Form 待定义 |
| 407 | 9 | appliances | 可丽饼机 | crepe_maker | 待定义 | Form 待定义 |
| 408 | 9 | appliances | 电热毯控制器 | electric_blanket_controller | 待定义 | Form 待定义 |
| 409 | 9 | appliances | 煮蛋器 | electric_egg_cooker | 待定义 | Form 待定义 |
| 410 | 9 | appliances | 暖风机 | electric_fan_heater | 待定义 | Form 待定义 |
| 411 | 9 | appliances | 电煎板 | electric_griddle | 待定义 | Form 待定义 |
| 412 | 9 | appliances | 电烤盘 | electric_grill | 待定义 | Form 待定义 |
| 413 | 9 | kitchen_systems | 烧烤炉罩 | bbq_grill_cover | 待定义 | Form 待定义 |
| 414 | 9 | kitchen_systems | 烤具挂架 | bbq_tool_hanger | 待定义 | Form 待定义 |
| 415 | 9 | kitchen_systems | 瓶罐抽拉架 | bottle_pullout | 待定义 | Form 待定义 |
| 416 | 9 | kitchen_systems | 炭桶 | charcoal_bin | 待定义 | Form 待定义 |
| 417 | 9 | tabletop | 搅拌盆 | mixing_bowl | 待定义 | Form 待定义 |
| 418 | 9 | tabletop | 饭碗 | rice_bowl | 待定义 | Form 待定义 |
| 419 | 9 | tabletop | 沙拉碗 | salad_bowl | 待定义 | Form 待定义 |
| 420 | 9 | tabletop | 汤碗 | soup_bowl | 待定义 | Form 待定义 |
| 421 | 9 | tabletop | 糖罐 | sugar_bowl | 待定义 | Form 待定义 |
| 422 | 9 | soft_furnishings | 防疲劳地垫 | anti_fatigue_mat | 待定义 | Form 待定义 |
| 423 | 9 | soft_furnishings | 围裙 | apron | 待定义 | Form 待定义 |
| 424 | 9 | soft_furnishings | 浴室地垫 | bath_mat | 待定义 | Form 待定义 |
| 425 | 9 | soft_furnishings | 长体枕 | body_pillow | 待定义 | Form 待定义 |
| 426 | 9 | soft_furnishings | 长抱枕 | bolster | 待定义 | Form 待定义 |
| 427 | 9 | soft_furnishings | 地毯砖 | carpet_tile | 待定义 | Form 待定义 |
| 428 | 9 | soft_furnishings | 布餐巾 | cloth_napkin | 待定义 | Form 待定义 |
| 429 | 9 | soft_furnishings | 厚棉被 | comforter | 待定义 | Form 待定义 |
| 430 | 9 | soft_furnishings | 入户地垫 | doormat | 待定义 | Form 待定义 |
| 431 | 9 | soft_furnishings | 羽绒被 | duvet | 待定义 | Form 待定义 |
| 432 | 9 | soft_furnishings | 被套 | duvet_cover | 待定义 | Form 待定义 |
| 433 | 9 | soft_furnishings | 电热毯 | electric_blanket | 待定义 | Form 待定义 |
| 434 | 9 | soft_furnishings | 床笠 | fitted_sheet | 待定义 | Form 待定义 |
| 435 | 9 | soft_furnishings | 平床单 | flat_sheet | 待定义 | Form 待定义 |
| 436 | 9 | soft_furnishings | 枕头 | pillow | 待定义 | Form 待定义 |
| 437 | 9 | soft_furnishings | 枕套 | pillowcase | 待定义 | Form 待定义 |
| 438 | 9 | soft_furnishings | 绗缝被 | quilt | 待定义 | Form 待定义 |
| 439 | 9 | soft_furnishings | 卷帘 | roller_shade | 待定义 | Form 待定义 |
| 440 | 9 | mirrors_art | 装饰吸音板 | acoustic_art_panel | 待定义 | Form 待定义 |
| 441 | 9 | mirrors_art | 艺术印刷画 | art_print | 待定义 | Form 待定义 |
| 442 | 9 | mirrors_art | 盘饰墙 | decorative_plate_wall | 待定义 | Form 待定义 |
| 443 | 9 | mirrors_art | 展台 | display_plinth | 待定义 | Form 待定义 |
| 444 | 9 | mirrors_art | 组合相框墙 | gallery_wall_set | 待定义 | Form 待定义 |
| 445 | 9 | mirrors_art | 编绳壁挂 | macrame_wall_hanging | 待定义 | Form 待定义 |
| 446 | 9 | mirrors_art | 照片框 | photo_frame | 待定义 | Form 待定义 |
| 447 | 9 | mirrors_art | 照片陈列架 | photo_ledge | 待定义 | Form 待定义 |
| 448 | 9 | mirrors_art | 海报夹 | poster_hanger | 待定义 | Form 待定义 |
| 449 | 9 | home_infrastructure | 灯座 | lamp_socket | 待定义 | Form 待定义 |
| 450 | 9 | home_infrastructure | 灯开关面板 | light_switch_faceplate | 待定义 | Form 待定义 |
| 451 | 10 | home_infrastructure | 水槽下水器 | sink_waste_outlet | 待定义 | Form 待定义 |
| 452 | 10 | home_infrastructure | 蓄水罐 | water_storage_tank | 待定义 | Form 待定义 |
| 453 | 10 | tools_diy | 门插销 | door_bolt | 待定义 | Form 待定义 |
| 454 | 10 | personal_care | 染发碗 | hair_dye_bowl | 待定义 | Form 待定义 |
| 455 | 10 | personal_care | 手持化妆镜 | hand_mirror_personal | 待定义 | Form 待定义 |
| 456 | 10 | personal_care | 理疗烤灯 | infrared_heat_lamp | 待定义 | Form 待定义 |
| 457 | 10 | tools_diy | 照度计 | light_meter | 待定义 | Form 待定义 |
| 458 | 10 | personal_care | 发光化妆镜 | makeup_mirror_lighted | 待定义 | Form 待定义 |
| 459 | 10 | personal_care | 美甲灯 | nail_uv_lamp | 待定义 | Form 待定义 |
| 460 | 10 | personal_care | 剃须碗 | shaving_bowl | 待定义 | Form 待定义 |
| 461 | 10 | tools_diy | 工地工作灯 | worksite_led_light | 待定义 | Form 待定义 |
| 462 | 10 | tabletop | 烘焙烤盘 | baking_sheet | 待定义 | Form 待定义 |
| 463 | 10 | tabletop | 啤酒杯 | beer_glass | 待定义 | Form 待定义 |
| 464 | 10 | tabletop | 面包篮 | bread_basket | 待定义 | Form 待定义 |
| 465 | 10 | tabletop | 面包盒 | bread_box | 待定义 | Form 待定义 |
| 466 | 10 | tabletop | 黄油碟 | butter_dish | 待定义 | Form 待定义 |
| 467 | 10 | tabletop | 蛋糕罩 | cake_dome | 待定义 | Form 待定义 |
| 468 | 10 | tabletop | 蛋糕架 | cake_stand | 待定义 | Form 待定义 |
| 469 | 10 | food_grocery | 面条碗 | noodle_bowl | 待定义 | Form 待定义 |
| 470 | 10 | food_grocery | 米饭碗 | rice_bowl_prepared | 待定义 | Form 待定义 |
| 471 | 10 | mobility_recreation | 自行车前灯 | bike_light_front | 待定义 | Form 待定义 |
| 472 | 10 | mobility_recreation | 自行车尾灯 | bike_light_rear | 待定义 | Form 待定义 |
| 473 | 10 | mobility_recreation | 折叠露营椅 | camping_chair_foldable | 待定义 | Form 待定义 |
| 474 | 10 | clothing_footwear | 衣物收纳盒 | clothes_storage_box | 待定义 | Form 待定义 |
| 475 | 10 | clothing_footwear | 衣物毛絮盒 | lint_storage_box | 待定义 | Form 待定义 |
| 476 | 10 | clothing_footwear | 行李箱架 | suitcase_storage_rack | 待定义 | Form 待定义 |
| 477 | 10 | home_infrastructure | 角阀 | angle_valve | 待定义 | Form 待定义 |
| 478 | 10 | home_infrastructure | 给水防回流器 | backflow_preventer_plumbing | 待定义 | Form 待定义 |
| 479 | 10 | home_infrastructure | 球阀 | ball_valve_plumbing | 待定义 | Form 待定义 |
| 480 | 10 | personal_care | 创可贴盒 | adhesive_bandage_box | 待定义 | Form 待定义 |
| 481 | 10 | tools_diy | 活动扳手 | adjustable_wrench | 待定义 | Form 待定义 |
| 482 | 10 | tools_diy | 风速计 | air_flow_meter | 待定义 | Form 待定义 |
| 483 | 10 | tools_diy | 无气喷涂机 | airless_paint_sprayer | 待定义 | Form 待定义 |
| 484 | 10 | tools_diy | 内六角扳手套装 | allen_key_set | 待定义 | Form 待定义 |
| 485 | 10 | tools_diy | 角钢支架 | angle_bracket | 待定义 | Form 待定义 |
| 486 | 10 | tools_diy | 角度检测仪 | angle_finder | 待定义 | Form 待定义 |
| 487 | 10 | tools_diy | 角磨机 | angle_grinder | 待定义 | Form 待定义 |
| 488 | 10 | food_grocery | 苹果 | apple | 待定义 | Form 待定义 |
| 489 | 10 | food_grocery | 杏 | apricot | 待定义 | Form 待定义 |
| 490 | 10 | food_grocery | 洋蓟 | artichoke | 待定义 | Form 待定义 |
| 491 | 10 | food_grocery | 芦笋 | asparagus | 待定义 | Form 待定义 |
| 492 | 10 | food_grocery | 牛油果 | avocado | 待定义 | Form 待定义 |
| 493 | 10 | food_grocery | 贝果 | bagel | 待定义 | Form 待定义 |
| 494 | 10 | mobility_recreation | 运动相机 | action_camera | 待定义 | Form 待定义 |
| 495 | 10 | mobility_recreation | 天文望远镜 | astronomical_telescope | 待定义 | Form 待定义 |
| 496 | 10 | mobility_recreation | 婴儿自行车拖车 | baby_bike_trailer | 待定义 | Form 待定义 |
| 497 | 10 | mobility_recreation | 徒步帐篷 | backpacking_tent | 待定义 | Form 待定义 |
| 498 | 10 | clothing_footwear | 防护围裙 | apron_clothing | 待定义 | Form 待定义 |
| 499 | 10 | clothing_footwear | 婴儿鞋 | baby_shoes | 待定义 | Form 待定义 |
| 500 | 10 | clothing_footwear | 背包 | backpack | 待定义 | Form 待定义 |

## 谁来做，怎么记录验收

- S1 作者：将 2,973 Family 的排名结果与前 500 名生产目标保存在 catalog/model_500_priority_plan.v1.json，连同 30 品类配额、每项分数及阻断原因。
- S2：在原 37 条遗留队列安全迁移后，单一 durable 队列领取已解除门禁的任务；本轮**不写入、不启动** S2 队列。
- S3 ChatGPT/Codex：逐个确定 Family/Form 几何身份，产出独立参数化 item 源码；不得将大小、颜色和材质变体作为新增独立 Form 冲量。
- S4 Windows Night Factory：单 Blender 进程、后台参数化构建、记录日志及 SHA 和输出资产；不得并行多 Blender 进程。
- S5/S6 独立技术与视觉 QA：不通过不入库；Claude 只接 S7 有证据的缺陷修复。
- Cloud 发布：仅发布通过 QA 且所有权、材质、尺寸和 GLB/Viewer 验收的资产，与公开 MCP 9 个工具合同解耦。

## 并行提交 OpenAI 的策略

- **冻结 MCP 9 个用户目的明确的工具**，不要为了新增家具添加新的公有工具或改变工具 Schema。以当时真实云端功能与当前可公开资产作为宣传范围。
- 提交前先用真正可用的模型验证有家具的 create_design、修改、查询、Viewer；OpenAI 不只审核工具，还检查隐私、权限、服务器、案例和 UX。
- 官方没有固定两周审核 SLA。审核窗口期间允许持续补充模型并经过独立 QA；不建议未经验证就改工具定义。
- 机器和身份：Mac 主仓库负责规划/服务端，Windows Worker 做 Blender，双方共享 Git 主线和工单协议。Night Worker 不使用开发工作树的临时代码进行自动派发。

**本次计划不是线上任务执行报告。不能把 500 个已排号模型称为已生产、已通过审核或已上架。**
