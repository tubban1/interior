# Interior S0 分类全量清单（24 顶层品类 / 44 细分类组）

**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


**?????v2?**???? **44 ? Group ??????**??????? API ????????????? 24 ? Category ???????? 20 ??? Category ??? Group ??**?? Subcategory**??????? [S0_CANONICAL_PARAMETER_SYSTEM_V2.md](S0_CANONICAL_PARAMETER_SYSTEM_V2.md)?


**来源**：`catalog/home_categories.v1.json`（Category）、`catalog/home_object_inventory.v1.json`（Cluster）、`catalog/home_parameter_profiles.v1.json`（Family/Form）、`catalog/home_parameter_ontology.v1.json`（参数）。**这是一份中文展示表，不替代这些 JSON 的权威数据。**

| # | Category 顶层品类 | Group 细分类组（全部列出） |
|---:|---|---|
| 1 | 座椅与沙发 `seating` | 座椅与沙发 `seating` |
| 2 | 餐桌 `dining_tables` | 餐桌 `dining_tables` |
| 3 | 茶几和边几 `occasional_tables` | 茶几边几 `occasional_tables` |
| 4 | 书桌与办公家具 `workstations` | 办公工位 `workstations`；家庭健身 `home_fitness`；家庭办公设备 `home_office_gear` |
| 5 | 储物与收纳 `storage` | 储物系统 `storage`；玄关系统 `entryway_systems`；车库/工作间 `garage_workshop` |
| 6 | 床具 `sleeping` | 床与睡眠家具 `sleeping` |
| 7 | 灯具照明 `lighting` | 照明灯具 `lighting` |
| 8 | 软装与织物 `soft_furnishings` | 窗帘/地毯/靠垫 `soft_furnishings` |
| 9 | 桌面器皿 `tabletop` | 餐桌与桌面用品 `tabletop` |
| 10 | 镜画与墙饰 `mirrors_art` | 镜子与墙面艺术 `mirrors_art` |
| 11 | 植物与花艺 `plants_floral` | 盆栽与花艺 `plants_floral`；景观植物 `landscape_plants` |
| 12 | 书籍与装饰附件 `accessories` | 室内装饰配件 `accessories`；音乐与兴趣收藏 `hobby_music` |
| 13 | 活动与节庆用品 `celebrations` | 活动/节庆装饰 `celebrations`；户外季节装饰 `seasonal_outdoor` |
| 14 | 墙地顶、门窗与结构 `architectural_shell` | 建筑主体 `architectural_shell`；户外建筑结构 `outdoor_structures`；围栏与边界 `outdoor_boundary`；储物构筑 `storage_construction` |
| 15 | 厨房与固定装置 `kitchen_systems` | 厨房系统 `kitchen_systems`；户外烹饪 `outdoor_cooking` |
| 16 | 浴厕及给排水 `bath_plumbing` | 浴室/给排水 `bath_plumbing`；水疗健康 `spa_wellness` |
| 17 | 洗衣与家务空间 `laundry_utility` | 洗衣与家务 `laundry_utility`；清洁维护 `cleaning_maintenance` |
| 18 | 家电与小家电 `appliances` | 家用电器 `appliances` |
| 19 | 影音与智能家居 `media_smart_home` | 影音智能家居 `media_smart_home`；户外太阳能供电 `solar_power_outdoor` |
| 20 | 暖通和空气 `climate_air` | 空调/采暖/通风 `climate_air` |
| 21 | 通行与无障碍 `circulation_accessibility` | 通行/无障碍 `circulation_accessibility` |
| 22 | 阳台、露台、庭院 `outdoor_garden` | 户外庭院 `outdoor_garden`；遮阳系统 `outdoor_shade`；地面铺装 `outdoor_groundworks`；灌溉与排水 `irrigation_drainage`；户外水景 `outdoor_water_features`；户外公共设施 `outdoor_utilities` |
| 23 | 儿童与宠物家具 `children_pets` | 儿童/宠物用品 `children_pets`；户外游乐 `outdoor_play_recreation` |
| 24 | 安全、安防、消防 `safety_security` | 安全及防护 `safety_security` |

总数：**24 个 Category、44 个 Group。** 这些 Group 不是 44 个已实现的 Blender Form。

## 各级的 4 个真实例子

从上到下的关系：**Category（业务领域）→ Group（细分类组）→ Family（物品族）→ Form（几何形态）→ 参数语义（尺寸、装配和功能约束）**。

| Category | Group | Family | Form（两个例子） | 参数语义（两个/三个例子） |
|---|---|---|---|---|
| 座椅与沙发 `seating` | `seating` | `sofa` | `two_seat`、`L_corner` | `width_cm`（宽度）、`seat_height_cm`（坐高）、`front_clearance_cm`（前方净空） |
| 储物与收纳 `storage` | `entryway_systems` | `entryway_unit` | `bench_hooks`、`cabinet_mirror` | `width_cm`（宽度）、`mounting_height_cm`（安装高度）、`door_swing_cm`（开门回转） |
| 厨房与固定装置 `kitchen_systems` | `kitchen_systems` | `kitchen_base` | `drawer`、`door` | `module_width_cm`（模块宽度）、`counter_height_cm`（台面高度）、`plumbing_offset_cm`（管线偏移） |
| 阳台露台庭院 `outdoor_garden` | `outdoor_shade` | `parasol` | `center_pole`、`cantilever` | `span_cm`（跨度）、`deploy_angle_deg`（展开角度）、`wind_load`（风荷载） |

**准确区分数据成熟度**：500 Family / 1,206 Form 是规划基线（`design_and_audit_only`），173 个语义参数是统一词汇，不代表所有 Form 的 Blender/Three.js 可编辑参数已实现。Windows Blender 实际 Registry **46 Family / 88 Form**（另有 S1 路线图中的 29 个扩展提案不在原始 1,206 清单）。
