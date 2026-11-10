"""Independent review of catalog contact sheets and seven EEVEE images.
The grade is a provisional SINGLE-ITEM visual grade (1..5), NOT the full scene PASS.
"""
RAW=r"""
armchair/lounge|3|软包仍像圆角盒体，座垫缺受压形变
armchair/wood_frame|3|后腿与扶手直接穿插，木作接合未精修
balloon/cluster|3|形态可认，部分绳线重叠且缺真实场景验证
balloon/single|3|气球形态明确，悬线细、落点不够自然
banner/bunting|3|悬链正确但小旗布料过平且缺包边
bed/platform|3|EEVEE 床品体积成立，床头木纹太规律，枕头缺受压
bed/slatted_wood|3|床头木条机械重复，被角垂落还显生硬
bed/upholstered|3|软包床头可辨，但接缝和床品自然感不足
books/row|3|摆放与书挡明确，封面书页过于平整
books/stack|3|层叠关系正确，书页/纸边纹理几何不足
cabinet/nightstand|3|功能正确，缺柜体圆角及抽屉内部构造
cabinet/sideboard|3|抽屉和柜门清晰，纹理与木作接合仍机械
cabinet/tv_console|3|矮柜比例对，线孔和柜内结构不足
cake/round_single|3|蛋糕层和蜡烛清楚，奶油过光滑
cake/round_tiered|3|形态有层级，裱花珠边重复感强
candle/pillar|3|火焰与蜡池可认，侧面缺蜡泪及细微缺陷
candle/taper|3|烛台轮廓较好，照明真实性未验证
candle/tealight|2|目录中很小，玻璃烛杯透明和细节不足
chair/dining_wood|3|比例可用，椅背与座板连接细节少
chair/upholstered|3|面料基本可辨，靠背形态偏方、无压痕
coffee_table/nesting|3|套几关系明确，细腿过于机械
coffee_table/rect|3|轮廓正确，横档与接合细节少
coffee_table/round|3|圆面比例可信，腿架木作构造简单
curtain/straight|3|帘杆齐全但褶纹过规则，无墙窗背景验证
cushion/lumbar|3|比例正确，受压凹陷和织物折痕弱
cushion/round|3|放射褶可认，边缘嵌条仍机械
cushion/square|3|鼓起和滚边成立，缺自然微褶
desk/simple|3|桌面腿架合理，缺精细接合
desk/with_drawers|3|抽屉清楚但柜体与台面风格过单一
flowers/bouquet_in_vase|2|花型只是 Bloomroom 接入前的占位
gift_box/cube|3|蝴蝶结可辨，丝带尾平切/包装纸过平
gift_box/flat|3|扁礼盒形状正确，结尺寸略夸张
lamp/floor_arc|3|弧形灯比例好，底座/线管接头简单
lamp/floor_tripod|3|三腿与布罩成立，布罩无可辨织纹缝
lamp/pendant_dome|3|半球与挂线比例可信，内反射缺细节
lamp/pendant_globe|2|EEVEE 球体灰黑颗粒、没有透明折射
lamp/table_ceramic|3|陶瓷瓶体流畅，但釉色过平和电线生硬
mirror/floor_standing|2|框和尺寸明确，但镜面缺场景反射
mirror/round_wall|2|EEVEE 镜面近黑而非可信反射
plant/floor_pot|3|EEVEE 陶盆和株形可用，叶片缺脉纹且排列略机械
plant/hanging|3|吊绳和垂叶可辨，绳子无织纹
plant/tabletop|3|绿植占地正确，叶片色和形较单调
rug/rect|2|平整且与展台底色接近，绒感不明显
rug/round|2|边缘正确，毯面过平、缺翘角
rug/runner|2|流苏整齐如硬条，缺编织质感
shelf/bookcase|3|层板结构可认，缺连接五金和陈列物
shelf/wall_shelf|2|单件目录无墙体，支架难辨像浮木板
side_table/c_shape|3|C形轮廓正确，金属端口/连接未封闭
side_table/round_pedestal|3|底座结构合理，木纹方向太规律
sofa/L_corner|3|EEVEE 修复后悬空部件归位，整体软包仍像规则方块
sofa/three_seat|3|尺寸正确，模块接缝和坐垫机械重复
sofa/two_seat|3|轮廓与坐位数量正确，缺受压软体形变
string_lights/wall_drape|2|Workbench 里灯串细小，未验真实夜间发光
table/drop_leaf|3|开合形式可认，合页接合表现简单
table/rect|3|基本比例可用，木纹和接合过平
table/round|2|EEVEE 桌边和柱脚呈条码式木纹，不符合自然橡木
tablecloth/fitted_drop|3|桌布下垂可认，但褶皱过规律
tablecloth/runner|2|端部直板，缺布料自然下垂的变化
tableware/glass|1|EEVEE 中玻璃不透明呈噪点深灰、折射硬失败
tableware/place_setting|3|餐具件数齐全，金属叉刀过细，餐巾太平
tableware/teapot_set|3|组合明确，壶嘴/把手直接插入壶身
throw/draped|3|褶纹和搭挂可认，顶部缺真实受力
throw/folded|3|层次成立但针织纹与折边机械
tray/rect|3|造型可用，把手缺安装座
tray/round|3|盘沿与壁厚合理，木纹缺板缝
vase/bottle|3|轮廓合理，釉面细节与枝条不足
vase/bud|3|小花枝可认，材质/细节过少
vase/cylinder|3|唇口及壁厚存在，玻璃透明效果未可靠验证
wardrobe/sliding|3|轨道门形态对，遮板偏厚，连接简化
wardrobe/two_door|3|尺寸正常，柜门太平，细节较少
"""
REV={}
for line in RAW.strip().splitlines():
    key,score,note=line.split("|",2)
    REV[key]=(int(score),note)
