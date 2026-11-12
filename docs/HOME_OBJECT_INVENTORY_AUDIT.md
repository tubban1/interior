# Interior 全家居物品枚举与参数覆盖审计

状态：人工整理的家居和庭院空间可见物品类型清单，不是已建成模型、商品 SKU 全库或全球穷尽证明。

## 关键统计

| 统计项 | 数量 |
|---|---:|
| 现有顶层类别 | 24 |
| 细分类别组 | 44 |
| 枚举物品家族 | 500 |
| 候选几何形态 | 1206 |
| 已有 Blender 家族 | 31 |
| 已有 Blender 形态 | 72 |
| 未有 Blender 生成器的家族 | 469 |
| 未有 Blender 生成器的形态 | 1134 |
| 需要扩展底层几何操作的细分类 | 17 |
| 需要扩展类别材料准入的细分类 | 33 |
| 旧 37 任务中需统一命名的项 | 29 |
| 旧 Roadmap 中尺寸被写进形态名的项 | 12 |
| 本次审计证实可在 Three.js 连续调参的形态 | 0 |

## 不能直接宣布 24 类全覆盖的原因

第一，旧 outdoor_garden 把活动家居、围栏、地形、种植、灌溉、遮阳、水景混在一起；各类需要不同的几何和安装规则。
第二，室内外是另一条独立的适用环境轴；同一个家具家族不应仅因搬到阳台就复制一个型号，而要有耐候、湿区、防紫外、荷载与安装属性。
第三，原来的九种几何操作并不能直接覆盖复杂地形、硬质铺装、弯曲管线、水面与风张力的参数化。
第四，传统家居参数中 cm/颜色/材质不足以描述户外排水、面积、流量、承重、坡度和维修净空。

## 新增几何操作缺口（拟议，当前尚未实现）

| 操作 | 涉及细分类数 |
|---|---:|
| `spline_extrusion` | 11 |
| `cutout_boolean` | 10 |
| `surface_tiling` | 4 |
| `terrain_heightfield` | 3 |
| `fabric_tension` | 2 |
| `scatter_instances` | 1 |
| `water_surface` | 1 |

## 必须扩展的物理材料族（拟议）

`rubber`, `concrete_cement`, `soil_substrate`, `water_liquid`, `composite`, `asphalt_bitumen`, `synthetic_turf`, `insulation`, `photovoltaic`

新增建议单位： `m2`, `m3`, `liters`, `liters_per_minute`, `kg`, `kg_per_m2`, `percent_slope`, `watts_per_m2`, `kilowatts`, `millimeters`, `newtons`, `pressure_kpa`

建议优先独立审查的八个顶层领域（先不改变已上线分类）

- `landscape_hardscape`: Ground terrain/grade, paving, drainage and outdoor circulation have different constraints than loose outdoor furniture.
- `outdoor_architecture`: Pergola/gazebo/shed and boundary structures require anchors and structural loads.
- `garden_irrigation`: Pipes, drains, rainwater and sprinkler routing, not furniture transforms.
- `water_features`: Water surface/depth, safety, pump/service connections.
- `outdoor_shading`: Wind and fabric tension/deployment mechanics.
- `home_fitness`: Motion clearance and load dynamics.
- `garage_workshop`: Vehicle paths, heavy storage, equipment clearances.
- `energy_utility`: Solar/charging/roof-mounted devices and utilities.

## 完整细分类与候选家族/形态

每一行是规划目录中的候选，不等同于 Windows 已实现，也不等同于机器已通过几何操作能力适配。

### seating → seating

适用空间：indoor, balcony, terrace, garden。 家族 11；形态 36。

基本几何：fixed_parts, repeat_modules, stretch_zone, reposition_supports, articulate, discrete_structure。
 主要材料：fabric, wood, metal, plastic。
 尺寸/功能参数：width_cm, depth_cm, height_cm, seat_height_cm, seat_depth_cm, front_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `sofa` | `two_seat`, `three_seat`, `L_corner`, `sleeper`, `modular`, `curved` |
| `armchair` | `lounge`, `wood_frame`, `recliner`, `swivel` |
| `chair` | `dining_wood`, `upholstered`, `folding`, `rocking` |
| `banquette` | `straight`, `L_corner` |
| `stool` | `backless`, `bar`, `counter`, `saddle` |
| `ottoman` | `round`, `square`, `storage` |
| `bench` | `entry`, `dining`, `outdoor`, `storage` |
| `chaise_longue` | `single`, `daybed`, `curved` |
| `floor_chair` | `foldable`, `meditation` |
| `beanbag` | `round`, `pear` |
| `hammock_chair` | `suspended`, `stand` |

### dining_tables → dining_tables

适用空间：indoor, balcony, terrace, garden。 家族 5；形态 16。

基本几何：stretch_zone, reposition_supports, discrete_structure, articulate。
 主要材料：wood, metal, stone, glass, plastic。
 尺寸/功能参数：top_width_cm, top_depth_cm, table_height_cm, seating_capacity, chair_pullback_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `table` | `rect`, `round`, `drop_leaf`, `extendable`, `oval`, `square` |
| `bar_table` | `rect`, `round`, `pedestal` |
| `counter_table` | `straight`, `island`, `end_attached` |
| `picnic_table` | `integrated_bench`, `folding` |
| `breakfast_nook` | `fixed`, `folding` |

### occasional_tables → occasional_tables

适用空间：indoor, balcony, terrace, garden。 家族 7；形态 20。

基本几何：stretch_zone, reposition_supports, discrete_structure。
 主要材料：wood, metal, stone, glass, plastic。
 尺寸/功能参数：top_width_cm, top_depth_cm, top_height_cm, reach_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `coffee_table` | `rect`, `round`, `nesting`, `lift_top`, `organic` |
| `side_table` | `round_pedestal`, `c_shape`, `rect`, `nesting` |
| `console_table` | `narrow`, `drawer`, `shelf` |
| `plant_table` | `round`, `tiered` |
| `tray_table` | `folding`, `removable_tray` |
| `bedside_table` | `open`, `drawer` |
| `serving_cart` | `two_tier`, `wheeled` |

### workstations → workstations

适用空间：indoor, garage。 家族 7；形态 17。

基本几何：stretch_zone, reposition_supports, discrete_structure, articulate。
 主要材料：wood, metal, plastic, fabric。
 尺寸/功能参数：worktop_width_cm, worktop_depth_cm, work_height_cm, legroom_cm, cable_route_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `desk` | `simple`, `with_drawers`, `L_corner`, `sit_stand` |
| `drawing_table` | `tilting`, `fixed` |
| `computer_station` | `dual_monitor`, `cabinet` |
| `office_chair` | `ergonomic`, `task`, `executive` |
| `desk_hutch` | `shelf`, `wall` |
| `keyboard_tray` | `sliding`, `foldaway` |
| `workbench_desk` | `portable`, `fixed` |

### storage → storage

适用空间：indoor, balcony, terrace, garage, garden。 家族 13；形态 40。

基本几何：stretch_zone, repeat_modules, reposition_supports, articulate, discrete_structure。
 主要材料：wood, metal, glass, plastic, fabric。
 尺寸/功能参数：width_cm, depth_cm, height_cm, opening_envelope_cm, shelf_spacing_cm, load_kg。

| 物品家族 | 候选几何形态 |
|---|---|
| `cabinet` | `nightstand`, `sideboard`, `tv_console`, `display`, `filing` |
| `wardrobe` | `sliding`, `two_door`, `corner`, `open`, `walk_in` |
| `shelf` | `bookcase`, `wall_shelf`, `modular`, `ladder` |
| `chest_of_drawers` | `tall`, `wide`, `underbed` |
| `shoe_cabinet` | `tilt`, `outward`, `bench` |
| `coat_rack` | `floor`, `wall_hooks`, `rail` |
| `closet_system` | `rail_shelf`, `walk_in`, `modular` |
| `storage_cube` | `single`, `grid`, `stacked` |
| `storage_bench` | `entry`, `outdoor` |
| `storage_basket` | `round`, `rect`, `stackable` |
| `utility_cart` | `wheeled`, `three_tier` |
| `media_console` | `low`, `wall_unit` |
| `locker` | `single`, `multi` |

### sleeping → sleeping

适用空间：indoor。 家族 9；形态 31。

基本几何：stretch_zone, discrete_structure, repeat_modules。
 主要材料：wood, metal, fabric, foam。
 尺寸/功能参数：sleep_width_cm, sleep_length_cm, frame_width_cm, frame_height_cm, side_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `bed` | `platform`, `slatted_wood`, `upholstered`, `storage`, `canopy`, `loft`, `bunk` |
| `sofa_bed` | `pullout`, `futon`, `clickclack` |
| `daybed` | `single`, `trundle`, `upholstered` |
| `crib` | `slatted`, `convertible`, `travel` |
| `cot` | `folding`, `camp` |
| `headboard` | `panel`, `tufted`, `slatted`, `freestanding` |
| `mattress` | `single`, `double`, `foam`, `spring` |
| `bed_base` | `slatted`, `boxspring`, `adjustable` |
| `bed_rail` | `safety`, `decorative` |

### lighting → lighting

适用空间：indoor, balcony, terrace, garden。 家族 9；形态 29。

基本几何：reposition_supports, articulate, discrete_structure, repeat_modules。
 主要材料：metal, glass, ceramic, fabric, plastic, emissive。
 尺寸/功能参数：light_position_cm, light_spread_deg, kelvin, power_w, mounting_height_cm, clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `lamp` | `floor_arc`, `floor_tripod`, `pendant_dome`, `pendant_globe`, `table_ceramic`, `wall_sconce`, `desk`, `ceiling_track` |
| `string_lights` | `wall_drape`, `festoon`, `curtain`, `net` |
| `candle` | `pillar`, `taper`, `tealight` |
| `ceiling_spot` | `single`, `track`, `downlight` |
| `strip_light` | `linear`, `cove`, `under_cabinet` |
| `wall_washer` | `linear`, `spot` |
| `garden_bollard` | `short`, `tall` |
| `step_light` | `recessed`, `surface` |
| `pool_light` | `submersible`, `recessed` |

### soft_furnishings → soft_furnishings

适用空间：indoor, balcony, terrace, garden。 家族 13；形态 44。

基本几何：rebuild_surface, stretch_zone, repeat_modules。
 主要材料：fabric, plastic, paper, metal。
 尺寸/功能参数：width_cm, length_cm, thickness_cm, drop_cm, pattern_pitch_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `curtain` | `straight`, `pleated`, `tab_top`, `eyelet`, `sheer` |
| `cushion` | `square`, `round`, `lumbar`, `bolster` |
| `rug` | `rect`, `round`, `runner`, `irregular` |
| `throw` | `draped`, `folded`, `knitted` |
| `tablecloth` | `runner`, `fitted_drop`, `rect`, `round` |
| `blind` | `roller`, `venetian`, `roman`, `vertical` |
| `floor_mat` | `door`, `bath`, `kitchen`, `anti_fatigue` |
| `upholstery_cover` | `sofa`, `armchair`, `seat` |
| `bed_linen` | `duvet_cover`, `fitted_sheet`, `pillowcase` |
| `outdoor_cushion` | `chair`, `bench`, `sunbed` |
| `canopy_fabric` | `shade_sail`, `tensioned` |
| `screen_fabric` | `roller`, `zip_track` |
| `mosquito_net` | `bed`, `door`, `window` |

### tabletop → tabletop

适用空间：indoor, balcony, terrace, garden。 家族 15；形态 36。

基本几何：rigid_uniform, discrete_structure, repeat_modules。
 主要材料：ceramic, glass, metal, wood, plastic, fabric, paper。
 尺寸/功能参数：diameter_cm, height_cm, capacity_ml, stack_height_cm, surface_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `tableware` | `place_setting`, `glass`, `teapot_set`, `plate`, `bowl`, `cup`, `mug` |
| `tray` | `rect`, `round`, `handled` |
| `cutlery_set` | `fork_knife_spoon`, `serving` |
| `vase_table` | `small`, `centerpiece` |
| `coaster` | `round`, `square` |
| `placemat` | `rect`, `round` |
| `carafe` | `glass`, `ceramic` |
| `water_jug` | `glass`, `plastic` |
| `fruit_bowl` | `round`, `pedestal` |
| `napkin_holder` | `stand`, `box` |
| `serving_board` | `wood`, `stone` |
| `teapot` | `ceramic`, `glass` |
| `coffee_press` | `french_press`, `filter_drip` |
| `pan_set` | `saucepan`, `skillet` |
| `knife_block` | `wood`, `magnetic` |

### mirrors_art → mirrors_art

适用空间：indoor, balcony, terrace。 家族 9；形态 21。

基本几何：stretch_zone, rigid_uniform, reposition_supports。
 主要材料：glass, mirror, wood, metal, paper, fabric。
 尺寸/功能参数：width_cm, height_cm, frame_width_cm, mount_height_cm, wall_projection_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `mirror` | `floor_standing`, `round_wall`, `arched`, `rect` |
| `picture_frame` | `rect`, `round`, `multi` |
| `canvas_art` | `rect`, `panoramic` |
| `wall_clock` | `round`, `square` |
| `wall_sculpture` | `metal`, `wood` |
| `pinboard` | `cork`, `fabric` |
| `whiteboard` | `wall`, `rolling` |
| `wall_tapestry` | `woven`, `macrame` |
| `decorative_screen` | `folding`, `slatted` |

### plants_floral → plants_floral

适用空间：indoor, balcony, terrace, garden。 家族 11；形态 29。

基本几何：rigid_uniform, repeat_modules, rebuild_surface, discrete_structure。
 主要材料：foliage, ceramic, glass, wood, stone, plastic。
 尺寸/功能参数：pot_diameter_cm, canopy_width_cm, height_cm, plant_density, watering_need, root_space。

| 物品家族 | 候选几何形态 |
|---|---|
| `plant` | `floor_pot`, `hanging`, `tabletop`, `tall_tree` |
| `flowers` | `bouquet_in_vase`, `cut_bundle` |
| `vase` | `bottle`, `bud`, `cylinder` |
| `plant_pot` | `round`, `square`, `self_watering` |
| `planter` | `long_box`, `raised_bed`, `tiered` |
| `plant_stand` | `single`, `tiered`, `rolling` |
| `terrarium` | `glass_dome`, `glass_box` |
| `vertical_garden` | `living_wall`, `module` |
| `seedling_tray` | `cell_grid`, `mini_greenhouse` |
| `trellis` | `fan`, `lattice`, `arch` |
| `hanging_basket` | `round`, `rect` |

### accessories → accessories

适用空间：indoor, balcony, terrace, garden。 家族 14；形态 29。

基本几何：rigid_uniform, repeat_modules, discrete_structure。
 主要材料：wood, metal, plastic, paper, fabric, ceramic。
 尺寸/功能参数：width_cm, depth_cm, height_cm, quantity, host_surface_id。

| 物品家族 | 候选几何形态 |
|---|---|
| `books` | `row`, `stack`, `open` |
| `figurine` | `small`, `large` |
| `decorative_bowl` | `shallow`, `deep` |
| `sculpture` | `abstract`, `figurative` |
| `bookend` | `single`, `pair` |
| `decorative_box` | `round`, `rect` |
| `clock` | `mantel`, `desk` |
| `umbrella_stand` | `round`, `rect` |
| `key_holder` | `wall`, `tabletop` |
| `coat_hook` | `single`, `rail` |
| `magazine_rack` | `floor`, `wall` |
| `storage_organizer` | `compartments`, `stackable` |
| `incense_holder` | `ceramic`, `metal` |
| `diffuser` | `reed`, `electric` |

### celebrations → celebrations

适用空间：indoor, balcony, terrace, garden。 家族 11；形态 27。

基本几何：rigid_uniform, repeat_modules, discrete_structure, rebuild_surface。
 主要材料：paper, fabric, plastic, metal, wax, emissive。
 尺寸/功能参数：occupied_width_cm, height_cm, quantity, anchor_position_cm, pattern_scale_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `balloon` | `single`, `cluster`, `arch` |
| `banner` | `bunting`, `flag`, `string` |
| `gift_box` | `cube`, `flat`, `cylinder` |
| `cake` | `round_single`, `round_tiered` |
| `wreath` | `round`, `oval` |
| `garland` | `foliage`, `lighted`, `streamer` |
| `holiday_tree` | `tabletop`, `floor` |
| `lantern` | `paper`, `metal`, `solar` |
| `table_centerpiece` | `floral`, `candle` |
| `ornament` | `bauble`, `star` |
| `party_backdrop` | `fabric`, `balloon_grid` |

### architectural_shell → architectural_shell

适用空间：indoor, balcony, terrace, garden, garage。 家族 16；形态 45。

基本几何：stretch_zone, repeat_modules, discrete_structure, articulate, cutout_boolean, spline_extrusion, surface_tiling。
 主要材料：wood, stone, metal, glass, paint。
 尺寸/功能参数：wall_length_cm, thickness_cm, height_cm, host_wall_id, opening_width_cm, opening_height_cm, load_context。

| 物品家族 | 候选几何形态 |
|---|---|
| `wall_segment` | `straight`, `curved`, `partition` |
| `door` | `swing`, `sliding`, `pocket`, `folding`, `flush` |
| `window` | `casement`, `awning`, `fixed`, `bay`, `sliding` |
| `glass_partition` | `fixed`, `sliding` |
| `ceiling_panel` | `flat`, `acoustic`, `coffered` |
| `floor_finish` | `plank`, `tile`, `carpet` |
| `wall_panel` | `slat`, `wainscot`, `acoustic` |
| `skirting` | `straight`, `corner` |
| `column` | `round`, `rect` |
| `beam` | `exposed`, `boxed` |
| `staircase` | `straight`, `L_turn`, `U_turn`, `spiral` |
| `stair_rail` | `glass`, `metal`, `wood` |
| `threshold` | `flush`, `raised` |
| `ramp` | `straight`, `turn` |
| `loft_hatch` | `hinged`, `sliding` |
| `roof_skylight` | `fixed`, `venting` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`, `surface_tiling`

### kitchen_systems → kitchen_systems

适用空间：indoor, outdoor。 家族 14；形态 38。

基本几何：stretch_zone, repeat_modules, articulate, discrete_structure, cutout_boolean。
 主要材料：wood, stone, metal, glass, paint。
 尺寸/功能参数：module_width_cm, module_depth_cm, counter_height_cm, appliance_cutout_cm, door_swing_cm, plumbing_offset_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `kitchen_base` | `drawer`, `door`, `corner`, `oven_housing` |
| `kitchen_wall` | `single_door`, `double_door`, `open_shelf` |
| `kitchen_tall` | `pantry`, `appliance` |
| `countertop` | `straight`, `L_corner`, `U_shape`, `island` |
| `backsplash` | `tile`, `slab`, `glass` |
| `kitchen_island` | `storage`, `sink`, `cooktop` |
| `kitchen_sink` | `single_bowl`, `double_bowl`, `undermount` |
| `kitchen_faucet` | `single_lever`, `pullout` |
| `cabinet_front` | `flat`, `shaker`, `reeded` |
| `pantry_pullout` | `tall`, `narrow` |
| `dish_rack` | `countertop`, `wall` |
| `range_hood` | `wall`, `island`, `integrated` |
| `breakfast_bar` | `peninsula`, `island` |
| `food_prep_station` | `butcher_block`, `steel` |

尚缺几何操作：`cutout_boolean`

### bath_plumbing → bath_plumbing

适用空间：indoor, spa。 家族 14；形态 38。

基本几何：discrete_structure, articulate, stretch_zone, cutout_boolean。
 主要材料：ceramic, glass, metal, stone, plastic。
 尺寸/功能参数：fixture_width_cm, fixture_depth_cm, mount_height_cm, water_connector_cm, drain_position_cm, approach_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `toilet` | `floor_compact`, `wall_hung`, `smart` |
| `bidet` | `standalone`, `integrated` |
| `washbasin` | `wall_hung`, `pedestal`, `vessel`, `undermount` |
| `vanity` | `single`, `double`, `floating` |
| `shower` | `walk_in`, `enclosed`, `tub_combo` |
| `shower_screen` | `fixed`, `sliding`, `hinged` |
| `bathtub` | `freestanding`, `built_in`, `corner` |
| `shower_head` | `rain`, `handheld`, `wall` |
| `tap` | `single_lever`, `two_handle`, `thermostatic` |
| `towel_rail` | `bar`, `heated`, `ladder` |
| `soap_holder` | `wall`, `freestanding` |
| `toilet_paper_holder` | `wall`, `stand` |
| `medicine_cabinet` | `mirror`, `plain` |
| `mirror_cabinet` | `single`, `double` |

尚缺几何操作：`cutout_boolean`

### laundry_utility → laundry_utility

适用空间：indoor, garage, terrace。 家族 11；形态 24。

基本几何：repeat_modules, stretch_zone, discrete_structure, articulate。
 主要材料：metal, plastic, wood, fabric。
 尺寸/功能参数：bay_width_cm, service_gap_cm, access_clearance_cm, utility_height_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `laundry_cabinet` | `tall`, `base` |
| `washing_utility_sink` | `floor`, `wall` |
| `drying_rack` | `folding`, `ceiling`, `freestanding` |
| `ironing_board` | `foldable`, `pullout` |
| `laundry_basket` | `round`, `rect`, `rolling` |
| `cleaning_closet` | `broom`, `utility` |
| `utility_shelf` | `heavy_duty`, `modular` |
| `recycling_station` | `dual_bin`, `triple_bin` |
| `trash_bin` | `pedal`, `sliding` |
| `folding_station` | `counter`, `drop_leaf` |
| `detergent_shelf` | `wall`, `under_sink` |

### appliances → appliances

适用空间：indoor, outdoor, garage。 家族 18；形态 41。

基本几何：discrete_structure, articulate。
 主要材料：metal, plastic, glass, ceramic。
 尺寸/功能参数：external_bbox_cm, door_swing_cm, vent_gap_cm, power_position_cm, service_gap_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `refrigerator` | `freestanding`, `built_in`, `french_door` |
| `freezer` | `upright`, `chest` |
| `oven` | `built_in`, `freestanding` |
| `microwave` | `counter`, `built_in` |
| `cooktop` | `induction`, `gas`, `electric` |
| `dishwasher` | `integrated`, `freestanding` |
| `washing_machine` | `front_load`, `top_load` |
| `dryer` | `front_load`, `heat_pump` |
| `coffee_machine` | `espresso`, `drip`, `integrated` |
| `kettle` | `electric`, `stovetop` |
| `toaster` | `two_slot`, `four_slot` |
| `air_fryer` | `basket`, `oven_style` |
| `vacuum` | `stick`, `robot`, `cylinder` |
| `air_purifier` | `tower`, `box` |
| `fan` | `tower`, `pedestal`, `ceiling` |
| `humidifier` | `ultrasonic`, `evaporative` |
| `dehumidifier` | `portable`, `ducted` |
| `water_dispenser` | `counter`, `floor` |

### media_smart_home → media_smart_home

适用空间：indoor, terrace。 家族 13；形态 28。

基本几何：discrete_structure, articulate, stretch_zone。
 主要材料：metal, glass, plastic, fabric。
 尺寸/功能参数：screen_width_cm, mount_height_cm, view_distance_cm, cable_path_cm, speaker_angle_deg。

| 物品家族 | 候选几何形态 |
|---|---|
| `tv` | `wall_mount`, `stand`, `projector_screen` |
| `projector` | `ceiling`, `tabletop` |
| `projector_screen` | `fixed`, `motorized` |
| `home_speaker` | `bookshelf`, `floor`, `soundbar` |
| `subwoofer` | `cube`, `slim` |
| `router` | `tabletop`, `wall` |
| `camera_security` | `ceiling`, `wall` |
| `smart_hub` | `tabletop`, `wall` |
| `smart_switch` | `wall`, `flush` |
| `smart_thermostat` | `wall`, `stand` |
| `charging_station` | `desk`, `wall` |
| `network_rack` | `mini`, `tall` |
| `intercom` | `wall`, `doorbell` |

### climate_air → climate_air

适用空间：indoor, outdoor。 家族 13；形态 29。

基本几何：discrete_structure, reposition_supports, spline_extrusion。
 主要材料：metal, plastic, paint。
 尺寸/功能参数：device_bbox_cm, airflow_vector, duct_diameter_cm, maintenance_access_cm, noise_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `radiator` | `panel`, `vertical`, `column` |
| `air_conditioner` | `split_wall`, `ceiling_cassette`, `portable` |
| `heat_pump` | `indoor`, `outdoor` |
| `vent_grille` | `linear`, `round` |
| `vent_register` | `floor`, `ceiling` |
| `duct` | `round`, `rect` |
| `ceiling_fan` | `three_blade`, `five_blade` |
| `fireplace` | `wood`, `gas`, `electric` |
| `wood_stove` | `freestanding`, `inset` |
| `chimney` | `flue`, `roof_cap` |
| `thermostat` | `wall`, `surface` |
| `underfloor_heating` | `manifold`, `heating_zone` |
| `air_exchanger` | `wall`, `ceiling` |

尚缺几何操作：`spline_extrusion`

### circulation_accessibility → circulation_accessibility

适用空间：indoor, balcony, terrace, garden。 家族 11；形态 24。

基本几何：stretch_zone, discrete_structure, spline_extrusion。
 主要材料：wood, stone, metal, plastic。
 尺寸/功能参数：passage_clear_cm, turning_circle_cm, ramp_grade, step_rise_cm, rail_height_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `handrail` | `wall`, `stair`, `guard` |
| `grab_bar` | `straight`, `L_angle`, `folding` |
| `platform_lift` | `vertical`, `incline` |
| `stair_lift` | `rail_seat`, `platform` |
| `wheelchair_ramp` | `straight`, `landing` |
| `door_closer` | `hydraulic`, `concealed` |
| `door_automation` | `swing`, `sliding` |
| `threshold_transition` | `flush`, `ramped` |
| `accessibility_sign` | `wall`, `floor` |
| `wayfinding_marker` | `floor`, `wall` |
| `stair_nosing` | `straight`, `contrast` |

尚缺几何操作：`spline_extrusion`

### outdoor_garden → outdoor_garden

适用空间：balcony, terrace, garden, courtyard。 家族 12；形态 29。

基本几何：repeat_modules, stretch_zone, rigid_uniform, discrete_structure。
 主要材料：wood, metal, fabric, stone, plastic, foliage。
 尺寸/功能参数：ground_footprint_cm, weather_exposure, anchor_type, drainage_requirement。

| 物品家族 | 候选几何形态 |
|---|---|
| `garden_chair` | `folding`, `dining`, `lounge` |
| `garden_table` | `bistro`, `dining`, `picnic` |
| `garden_sofa` | `modular`, `straight`, `corner` |
| `sun_lounger` | `adjustable`, `flat` |
| `garden_bench` | `backrest`, `backless` |
| `outdoor_storage` | `box`, `cabinet`, `shed` |
| `garden_planter` | `rect`, `round`, `raised` |
| `garden_cart` | `wheelbarrow`, `utility` |
| `balcony_table` | `folding_rail`, `half_round` |
| `balcony_shelf` | `wall`, `free` |
| `outdoor_rug` | `rect`, `round` |
| `garden_fire_bowl` | `round`, `rect` |

### children_pets → children_pets

适用空间：indoor, balcony, terrace, garden。 家族 15；形态 33。

基本几何：discrete_structure, repeat_modules。
 主要材料：wood, fabric, plastic, metal, foam。
 尺寸/功能参数：reach_height_cm, load_kg, anti_tip, entrapment_gap_cm, age_band。

| 物品家族 | 候选几何形态 |
|---|---|
| `child_bed` | `toddler`, `low`, `bunk` |
| `highchair` | `baby`, `convertible` |
| `changing_table` | `dresser`, `foldaway` |
| `playpen` | `foldable`, `fixed` |
| `toy_storage` | `open_bin`, `modular` |
| `children_desk` | `adjustable`, `play` |
| `play_mat` | `foam_tile`, `roll` |
| `baby_gate` | `doorway`, `stair` |
| `pet_bed` | `round`, `rect`, `elevated` |
| `cat_tree` | `post`, `multi_level` |
| `pet_crate` | `wire`, `soft` |
| `pet_feeder` | `single`, `double`, `automatic` |
| `pet_litter_box` | `open`, `covered` |
| `pet_ramp` | `folding`, `fixed` |
| `pet_door` | `wall`, `door` |

### safety_security → safety_security

适用空间：indoor, balcony, terrace, garden, garage。 家族 12；形态 24。

基本几何：discrete_structure。
 主要材料：plastic, metal, glass, emissive。
 尺寸/功能参数：mount_height_cm, coverage_radius_cm, power_supply, maintenance_access_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `smoke_detector` | `ceiling`, `battery` |
| `co_alarm` | `wall`, `ceiling` |
| `fire_extinguisher` | `portable`, `wall` |
| `fire_blanket` | `case`, `pouch` |
| `sprinkler_head` | `ceiling`, `recessed` |
| `first_aid_cabinet` | `wall`, `portable` |
| `emergency_light` | `wall`, `ceiling` |
| `security_sensor` | `door_window`, `motion` |
| `door_lock` | `mechanical`, `electronic` |
| `window_guard` | `fixed`, `removable` |
| `pool_cover` | `slatted`, `mesh` |
| `fence_gate_latch` | `manual`, `self_closing` |

### entryway_systems → storage

适用空间：indoor。 家族 8；形态 16。

基本几何：stretch_zone, repeat_modules, articulate。
 主要材料：wood, metal, fabric。
 尺寸/功能参数：width_cm, depth_cm, mounting_height_cm, door_swing_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `entryway_unit` | `bench_hooks`, `cabinet_mirror` |
| `umbrella_cabinet` | `slim`, `open` |
| `hallway_console` | `floating`, `slim` |
| `wall_key_panel` | `hooks`, `tray` |
| `mail_sorter` | `wall`, `tabletop` |
| `shoe_rack` | `slanted`, `shelf` |
| `boot_tray` | `rubber`, `metal` |
| `entry_mat_system` | `recessed`, `surface` |

### home_fitness → workstations

适用空间：indoor, garage, terrace, garden。 家族 11；形态 22。

基本几何：discrete_structure, articulate, repeat_modules。
 主要材料：metal, plastic, fabric, foam。
 尺寸/功能参数：working_area_cm, equipment_bbox_cm, motion_clearance_cm, ceiling_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `exercise_bike` | `upright`, `recumbent` |
| `rowing_machine` | `foldable`, `full_length` |
| `treadmill` | `folding`, `fixed` |
| `weight_rack` | `squat`, `storage` |
| `dumbbell_rack` | `vertical`, `horizontal` |
| `exercise_mat` | `yoga`, `fitness` |
| `fitness_bench` | `flat`, `adjustable` |
| `pullup_bar` | `doorway`, `wall` |
| `home_climbing_wall` | `panel`, `hold_grid` |
| `boxing_bag` | `hanging`, `stand` |
| `balance_ball` | `round`, `half` |

### hobby_music → accessories

适用空间：indoor, garage。 家族 12；形态 25。

基本几何：discrete_structure, articulate, stretch_zone。
 主要材料：wood, metal, plastic, fabric。
 尺寸/功能参数：instrument_bbox_cm, playing_clearance_cm, mount_type, acoustic_gap_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `piano` | `upright`, `grand`, `digital` |
| `keyboard_stand` | `X_frame`, `Z_frame` |
| `guitar_stand` | `single`, `wall` |
| `drum_kit` | `acoustic`, `electric` |
| `easel` | `studio`, `table` |
| `art_table` | `drafting`, `paint` |
| `sewing_machine` | `tabletop`, `integrated` |
| `sewing_cabinet` | `drop_leaf`, `storage` |
| `craft_cart` | `rolling`, `stacked` |
| `model_display` | `shelf`, `cabinet` |
| `gaming_chair` | `racing`, `office` |
| `board_game_table` | `rect`, `folding` |

### garage_workshop → storage

适用空间：garage, shed, garden。 家族 12；形态 26。

基本几何：stretch_zone, repeat_modules, articulate, discrete_structure。
 主要材料：metal, wood, plastic。
 尺寸/功能参数：tool_load_kg, storage_clearance_cm, vehicle_clearance_cm, mount_height_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `workbench` | `wood`, `metal`, `folding` |
| `pegboard` | `wall`, `freestanding` |
| `tool_chest` | `roller`, `stacked` |
| `garage_cabinet` | `tall`, `wall` |
| `bike_rack` | `floor`, `wall`, `ceiling` |
| `ski_storage` | `wall`, `rack` |
| `ladder_rack` | `wall`, `ceiling` |
| `parking_stop` | `rubber`, `concrete` |
| `tire_rack` | `four_wheel`, `stack` |
| `charging_wallbox` | `wall`, `pedestal` |
| `vehicle_shelter` | `carport`, `garage` |
| `storage_loft` | `ceiling`, `wall` |

### cleaning_maintenance → laundry_utility

适用空间：indoor, garage, shed, balcony, terrace。 家族 10；形态 20。

基本几何：discrete_structure, articulate, repeat_modules。
 主要材料：plastic, metal, wood。
 尺寸/功能参数：tool_length_cm, storage_footprint_cm, maintenance_clearance_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `mop_holder` | `wall`, `freestanding` |
| `bucket` | `round`, `rect` |
| `brush_storage` | `wall`, `cart` |
| `hose_reel` | `wall`, `wheeled` |
| `wet_vac` | `compact`, `shop` |
| `pressure_washer` | `portable`, `cart` |
| `air_compressor` | `small`, `trolley` |
| `watering_can` | `metal`, `plastic` |
| `waste_sorting_unit` | `under_sink`, `freestanding` |
| `folding_ladder` | `two_step`, `multi` |

### outdoor_shade → outdoor_garden

适用空间：balcony, terrace, garden, courtyard。 家族 9；形态 23。

基本几何：fabric_tension, spline_extrusion, articulate, discrete_structure。
 主要材料：fabric, metal, wood, plastic。
 尺寸/功能参数：span_cm, projection_cm, deploy_angle_deg, wind_load, anchor_strength。

| 物品家族 | 候选几何形态 |
|---|---|
| `parasol` | `center_pole`, `cantilever`, `half_round` |
| `shade_sail` | `triangular`, `rectangular`, `custom_polygon` |
| `retractable_awning` | `wall`, `cassette` |
| `pergola_roof` | `louvered`, `fabric`, `polycarbonate` |
| `gazebo_canopy` | `square`, `hex`, `round` |
| `vertical_outdoor_blind` | `roller`, `zip_screen` |
| `privacy_screen` | `folding`, `slatted`, `living` |
| `beach_umbrella` | `small`, `large` |
| `sunshade_frame` | `free_standing`, `wall` |

尚缺几何操作：`fabric_tension`, `spline_extrusion`

### outdoor_structures → architectural_shell

适用空间：balcony, terrace, garden, courtyard, roof_terrace。 家族 14；形态 34。

基本几何：stretch_zone, repeat_modules, spline_extrusion, cutout_boolean, surface_tiling。
 主要材料：wood, metal, glass, stone, plastic。
 尺寸/功能参数：span_cm, height_cm, post_spacing_cm, footing_cm, snow_wind_load, anchor_type。

| 物品家族 | 候选几何形态 |
|---|---|
| `pergola` | `wood_post`, `metal_post`, `louvered` |
| `gazebo` | `open`, `screened` |
| `greenhouse` | `lean_to`, `freestanding` |
| `garden_shed` | `panel`, `log` |
| `carport` | `single`, `double` |
| `fence` | `slat`, `picket`, `mesh`, `solid` |
| `gate` | `swing`, `sliding` |
| `deck_railing` | `glass`, `wood`, `metal` |
| `outdoor_stair` | `wood`, `concrete`, `metal` |
| `garden_arch` | `wood`, `metal` |
| `trellis_wall` | `lattice`, `wire` |
| `privacy_wall` | `screen`, `solid` |
| `retaining_wall` | `block`, `stone`, `timber` |
| `balcony_guardrail` | `glass`, `metal` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`, `surface_tiling`

### outdoor_groundworks → outdoor_garden

适用空间：balcony, terrace, garden, courtyard, driveway。 家族 12；形态 30。

基本几何：surface_tiling, terrain_heightfield, spline_extrusion, cutout_boolean。
 主要材料：stone, wood, metal, plastic。
 尺寸/功能参数：surface_area_m2, slope_percent, thickness_cm, drainage_grade, slip_rating。

| 物品家族 | 候选几何形态 |
|---|---|
| `decking` | `plank`, `composite`, `tile` |
| `patio_paving` | `slab`, `paver`, `gravel` |
| `garden_path` | `stepping_stone`, `gravel`, `paver` |
| `driveway_surface` | `block`, `concrete`, `gravel` |
| `garden_steps` | `slab`, `timber`, `stone` |
| `edging` | `metal`, `stone`, `wood` |
| `mulch_bed` | `bark`, `gravel` |
| `ground_grid` | `grass_grid`, `gravel_stabilizer` |
| `raised_terrace` | `timber`, `stone` |
| `outdoor_matting` | `tile`, `rubber` |
| `roof_terrace_pedestal` | `adjustable`, `fixed` |
| `drainage_channel` | `linear`, `grate` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`, `surface_tiling`, `terrain_heightfield`

### landscape_plants → plants_floral

适用空间：garden, courtyard, balcony, terrace, greenhouse。 家族 14；形态 32。

基本几何：scatter_instances, terrain_heightfield, repeat_modules, rebuild_surface。
 主要材料：foliage, stone, wood, plastic。
 尺寸/功能参数：planting_density, root_depth_cm, canopy_cm, seasonal_state, soil_volume_l, water_need。

| 物品家族 | 候选几何形态 |
|---|---|
| `lawn` | `natural`, `artificial`, `wildflower` |
| `hedge` | `clipped`, `informal` |
| `tree` | `deciduous`, `evergreen`, `fruit` |
| `shrub` | `rounded`, `tall` |
| `groundcover` | `creeping`, `mat` |
| `flower_bed` | `annual`, `perennial`, `mixed` |
| `vegetable_bed` | `raised`, `ground` |
| `herb_garden` | `pot`, `bed` |
| `climbing_vine` | `trellis`, `arch` |
| `succulent_garden` | `pot`, `rock` |
| `rock_garden` | `alpine`, `desert` |
| `topiary` | `sphere`, `cone`, `spiral` |
| `green_roof` | `sedum`, `meadow` |
| `compost_soil` | `bed`, `bag` |

尚缺几何操作：`scatter_instances`, `terrain_heightfield`

### irrigation_drainage → outdoor_garden

适用空间：garden, balcony, terrace, courtyard, greenhouse。 家族 14；形态 29。

基本几何：spline_extrusion, repeat_modules, cutout_boolean。
 主要材料：metal, plastic, stone。
 尺寸/功能参数：water_flow_lpm, pipe_diameter_cm, run_length_cm, connector_size, grade_percent。

| 物品家族 | 候选几何形态 |
|---|---|
| `irrigation_pipe` | `drip`, `soaker`, `main` |
| `drip_emitter` | `single`, `multi` |
| `sprinkler` | `pop_up`, `oscillating` |
| `garden_tap` | `wall`, `freestanding` |
| `water_timer` | `hose`, `manifold` |
| `rain_barrel` | `round`, `rect` |
| `water_butt` | `tank`, `slim` |
| `surface_drain` | `channel`, `point` |
| `french_drain` | `gravel`, `pipe` |
| `gutter` | `half_round`, `rect` |
| `downpipe` | `round`, `square` |
| `rain_chain` | `cup`, `link` |
| `soakaway` | `crate`, `gravel` |
| `irrigation_valve_box` | `round`, `rect` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`

### outdoor_water_features → outdoor_garden

适用空间：garden, terrace, courtyard。 家族 12；形态 27。

基本几何：cutout_boolean, terrain_heightfield, water_surface, spline_extrusion。
 主要材料：stone, metal, glass, plastic。
 尺寸/功能参数：basin_width_cm, water_depth_cm, capacity_l, pump_flow_lpm, child_safety_zone。

| 物品家族 | 候选几何形态 |
|---|---|
| `pond` | `lined`, `natural`, `raised` |
| `pool` | `plunge`, `lap`, `above_ground` |
| `fountain` | `wall`, `freestanding`, `cascade` |
| `waterfall` | `rock`, `wall` |
| `birdbath` | `pedestal`, `ground` |
| `water_channel` | `linear`, `curved` |
| `spa_tub` | `inflatable`, `hard_shell` |
| `pool_ladder` | `fixed`, `removable` |
| `pool_pump` | `above_ground`, `plantroom` |
| `pool_skimmer` | `surface`, `integrated` |
| `pool_filter` | `cartridge`, `sand` |
| `pool_safety_cover` | `rigid`, `flex` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`, `terrain_heightfield`, `water_surface`

### outdoor_cooking → kitchen_systems

适用空间：balcony, terrace, garden, courtyard。 家族 10；形态 25。

基本几何：stretch_zone, discrete_structure, articulate, cutout_boolean。
 主要材料：metal, stone, wood, glass。
 尺寸/功能参数：appliance_envelope_cm, heat_clearance_cm, gas_electrical_connector, wind_shelter, drain。

| 物品家族 | 候选几何形态 |
|---|---|
| `barbecue_grill` | `gas`, `charcoal`, `electric` |
| `outdoor_kitchen` | `linear`, `L_corner`, `island` |
| `pizza_oven` | `wood`, `gas`, `portable` |
| `outdoor_sink` | `single`, `double` |
| `outdoor_counter` | `stone`, `steel` |
| `grill_trolley` | `portable`, `cart` |
| `side_burner` | `single`, `double` |
| `fire_pit` | `wood`, `gas`, `smokeless` |
| `smoker` | `offset`, `vertical`, `pellet` |
| `outdoor_refrigerator` | `undercounter`, `portable` |

尚缺几何操作：`cutout_boolean`

### outdoor_play_recreation → children_pets

适用空间：garden, courtyard, terrace。 家族 12；形态 26。

基本几何：discrete_structure, articulate, repeat_modules。
 主要材料：wood, metal, plastic, fabric, foam。
 尺寸/功能参数：play_zone_cm, fall_height_cm, safety_clearance_cm, anchor_depth_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `swing_set` | `single`, `double`, `platform` |
| `playhouse` | `wood`, `plastic` |
| `slide` | `freestanding`, `playset` |
| `sandbox` | `rect`, `hex`, `covered` |
| `trampoline` | `round`, `in_ground` |
| `outdoor_climbing_frame` | `wood`, `metal` |
| `basketball_hoop` | `wall`, `freestanding` |
| `garden_game` | `cornhole`, `giant_chess` |
| `outdoor_pingpong` | `foldable`, `fixed` |
| `football_goal` | `portable`, `fixed` |
| `pet_run` | `enclosed`, `open` |
| `dog_house` | `insulated`, `standard` |

### outdoor_utilities → outdoor_garden

适用空间：balcony, terrace, garden, courtyard, garage, shed。 家族 12；形态 24。

基本几何：discrete_structure, repeat_modules, articulate。
 主要材料：wood, metal, plastic, stone。
 尺寸/功能参数：utility_footprint_cm, service_gap_cm, wind_stability, weatherproofing, anchoring。

| 物品家族 | 候选几何形态 |
|---|---|
| `garden_storage_box` | `large`, `small` |
| `wheelie_bin_shelter` | `single`, `triple` |
| `parcel_drop_box` | `wall`, `ground` |
| `outdoor_tool_rack` | `wall`, `freestanding` |
| `bicycle_shelter` | `small`, `large` |
| `log_store` | `open`, `covered` |
| `compost_bin` | `open`, `tumbler` |
| `garden_waste_bin` | `round`, `rect` |
| `hose_cabinet` | `wall`, `ground` |
| `clothesline` | `rotary`, `wall_retractable` |
| `outdoor_shower` | `wall`, `free_standing` |
| `pet_washing_station` | `ground`, `elevated` |

### outdoor_boundary → architectural_shell

适用空间：balcony, terrace, garden, courtyard, driveway。 家族 10；形态 24。

基本几何：spline_extrusion, repeat_modules, stretch_zone。
 主要材料：metal, wood, stone, glass。
 尺寸/功能参数：boundary_length_cm, height_cm, post_spacing_cm, anchoring, visibility。

| 物品家族 | 候选几何形态 |
|---|---|
| `property_fence` | `solid`, `picket`, `mesh` |
| `hedge_screen` | `living`, `artificial` |
| `garden_gate` | `swing`, `double`, `sliding` |
| `garden_wall` | `masonry`, `stone`, `wood` |
| `gabion` | `rect`, `stepped` |
| `driveway_gate` | `swing`, `sliding` |
| `balcony_screen` | `glass`, `fabric`, `slat` |
| `security_bollard` | `fixed`, `retractable` |
| `mailbox_post` | `single`, `multi` |
| `address_sign` | `wall`, `freestanding` |

尚缺几何操作：`spline_extrusion`

### solar_power_outdoor → media_smart_home

适用空间：balcony, terrace, garden, roof_terrace, garage。 家族 10；形态 21。

基本几何：discrete_structure, spline_extrusion, articulate。
 主要材料：metal, glass, plastic。
 尺寸/功能参数：power_w, tilt_deg, orientation_deg, roof_anchoring, cable_route_cm。

| 物品家族 | 候选几何形态 |
|---|---|
| `solar_panel` | `roof`, `balcony`, `ground` |
| `inverter` | `wall`, `freestanding` |
| `battery_cabinet` | `wall`, `floor` |
| `ev_charger` | `wall`, `pedestal` |
| `outdoor_socket` | `wall`, `post` |
| `garden_cable` | `buried`, `conduit` |
| `landscape_transformer` | `low_voltage`, `wall` |
| `weather_station` | `roof`, `post` |
| `solar_lantern` | `post`, `ground` |
| `solar_water_pump` | `pond`, `irrigation` |

尚缺几何操作：`spline_extrusion`

### spa_wellness → bath_plumbing

适用空间：indoor, terrace, garden。 家族 8；形态 17。

基本几何：discrete_structure, cutout_boolean, articulate。
 主要材料：wood, stone, metal, glass。
 尺寸/功能参数：hot_clearance_cm, ventilation_flow, wet_zone, heater_kw, drain。

| 物品家族 | 候选几何形态 |
|---|---|
| `sauna` | `indoor`, `barrel`, `garden` |
| `steam_cabin` | `single`, `double` |
| `cold_plunge` | `tub`, `barrel` |
| `spa_bench` | `wood`, `stone` |
| `shower_steam` | `enclosed`, `walkin` |
| `massage_table` | `foldable`, `fixed` |
| `hot_tub` | `round`, `square` |
| `sauna_stove` | `electric`, `wood` |

尚缺几何操作：`cutout_boolean`

### storage_construction → architectural_shell

适用空间：indoor, garage, garden。 家族 10；形态 21。

基本几何：cutout_boolean, spline_extrusion, surface_tiling, stretch_zone。
 主要材料：wood, stone, metal, paint。
 尺寸/功能参数：surface_length_cm, width_cm, finish_thickness_cm, opening_anchor, subsurface_condition。

| 物品家族 | 候选几何形态 |
|---|---|
| `acoustic_panel` | `felt`, `slat` |
| `insulation_panel` | `rigid`, `batt` |
| `wallpaper` | `roll`, `panel` |
| `molding` | `crown`, `chairrail` |
| `built_in_niche` | `rect`, `arch` |
| `partition_screen` | `folding`, `sliding` |
| `glass_block_wall` | `straight`, `curved` |
| `floor_transition_strip` | `wood`, `metal` |
| `wall_tile` | `square`, `metro`, `large` |
| `ceiling_tile` | `grid`, `large` |

尚缺几何操作：`cutout_boolean`, `spline_extrusion`, `surface_tiling`

### home_office_gear → workstations

适用空间：indoor。 家族 9；形态 19。

基本几何：discrete_structure, articulate, stretch_zone。
 主要材料：metal, plastic, glass, wood。
 尺寸/功能参数：device_size_cm, desk_footprint_cm, cable_clearance_cm, monitor_ergonomics。

| 物品家族 | 候选几何形态 |
|---|---|
| `monitor` | `flat`, `curved`, `ultrawide` |
| `monitor_arm` | `single`, `dual` |
| `desk_lamp` | `gooseneck`, `rigid` |
| `printer` | `desktop`, `multifunction` |
| `scanner` | `flatbed`, `portable` |
| `document_tray` | `stacked`, `desktop` |
| `cpu_tower` | `mini`, `full` |
| `computer_keyboard` | `full`, `compact` |
| `mouse_pad` | `standard`, `large` |

### seasonal_outdoor → celebrations

适用空间：balcony, terrace, garden, courtyard。 家族 8；形态 17。

基本几何：repeat_modules, discrete_structure, fabric_tension。
 主要材料：fabric, paper, metal, plastic, emissive。
 尺寸/功能参数：light_clearance_cm, wind_load, anchor_type, seasonal_installation。

| 物品家族 | 候选几何形态 |
|---|---|
| `outdoor_festival_lights` | `festoon`, `net`, `icicle` |
| `garden_flag` | `post`, `wall` |
| `outdoor_wreath` | `door`, `wall` |
| `decorative_wind_chime` | `metal`, `wood` |
| `garden_sculpture` | `stone`, `metal` |
| `outdoor_projection_screen` | `fixed`, `foldable` |
| `outdoor_cushion_cover` | `single`, `multi` |
| `seasonal_windsock` | `pole`, `wall` |

尚缺几何操作：`fabric_tension`

## 夜间 Roadmap 的核对事项

37 项现有 Roadmap 不等于这版 1,206 种形态的全量工作清单。
29 项名称未精确对上，12 项把数字尺寸编码到 Form 名。
这类 width/length/depth 变体必须先被规范化为参数，避免重复算作新模型。
本次不直接改动夜间任务工作区或执行队列；参数化能力尚未实现的 Form，不能靠生成多尺寸 GLB 冒充解决。

### 逐项需核对的旧任务（保留原任务 ID）

| ID | Family / Form | 原因 |
|---|---|---|
| IR-020 | `bench/dining_straight` | form_name_mismatch |
| IR-022 | `console/entry_narrow` | family_missing |
| IR-023 | `shoe_cabinet/flip_front` | form_name_mismatch |
| IR-026 | `sofa/modular_corner` | form_name_mismatch |
| IR-027 | `media_screen/tv_wall` | family_missing |
| IR-028 | `art_frame/rect` | family_missing |
| IR-029 | `lamp/linear_pendant` | form_name_mismatch |
| IR-030 | `room_divider/open_slat` | family_missing |
| IR-031 | `storage/cube_modular` | family_missing |
| IR-032 | `kitchen_base/drawer_60` | form_name_mismatch |
| IR-033 | `kitchen_base/door_60` | form_name_mismatch |
| IR-034 | `kitchen_wall/door_60` | form_name_mismatch |
| IR-035 | `kitchen_tall/pantry_60` | form_name_mismatch |
| IR-036 | `kitchen_counter/corner_L` | family_missing |
| IR-038 | `refrigerator/freestanding_60` | form_name_mismatch |
| IR-039 | `oven/built_in_60` | form_name_mismatch |
| IR-042 | `shower/walk_in_90` | form_name_mismatch |
| IR-043 | `bath/freestanding_170` | family_missing |
| IR-044 | `washer/front_loading_60` | family_missing |
| IR-045 | `dryer/front_loading_60` | form_name_mismatch |
| IR-046 | `door/swing_80` | form_name_mismatch |
| IR-047 | `window/casement_120` | form_name_mismatch |
| IR-048 | `radiator/wall_panel` | form_name_mismatch |
| IR-049 | `stairs/straight_with_rail` | family_missing |
| IR-050 | `outdoor_seating/weatherproof_pair` | family_missing |
| IR-051 | `planter_box/balcony_rect` | family_missing |
| IR-052 | `baby_cot/slatted` | family_missing |
| IR-054 | `smoke_alarm/ceiling` | family_missing |
| IR-055 | `ac_indoor/wall_split` | family_missing |

### Form 名含数值尺寸的任务

| ID | Family / Form |
|---|---|
| IR-032 | `kitchen_base/drawer_60` |
| IR-033 | `kitchen_base/door_60` |
| IR-034 | `kitchen_wall/door_60` |
| IR-035 | `kitchen_tall/pantry_60` |
| IR-038 | `refrigerator/freestanding_60` |
| IR-039 | `oven/built_in_60` |
| IR-042 | `shower/walk_in_90` |
| IR-043 | `bath/freestanding_170` |
| IR-044 | `washer/front_loading_60` |
| IR-045 | `dryer/front_loading_60` |
| IR-046 | `door/swing_80` |
| IR-047 | `window/casement_120` |

## 何时能声称参数适配？

枚举只能证明哪些对象已经纳入设计范围，以及哪些能力缺失。
逐种物品还需要 Category/Family/Form + 尺寸范围 + 几何操作 + 材质槽 + 环境性能 + 安装锚点 + 净空约束。
未来 Windows 组件资产真实导出且 Mac Viewer 精确验证后，才可以将 Form 标为参数化已实现。
不能对所有现实世界家居物品作最终穷尽声明；保留分类新增提案与审查门槛。

## 参考

- IKEA Switzerland products: https://www.ikea.com/ch/en/cat/products-products/
- IKEA Switzerland outdoor: https://www.ikea.com/ch/en/cat/outdoor-products-od001/
- GS1 GPC: https://www.gs1ie.org/standards/data-exchange/global-product-classification-gpc/
