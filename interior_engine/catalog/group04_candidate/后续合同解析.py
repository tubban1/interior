"""组 04 的离线设计提案。所有尺寸以 cm 计，规格与排除决定待生产方审核。"""
from math import cos, isfinite, radians, sin

MATERIALS = {
    'wood':['natural_oak', 'walnut_veneer'], 'metal':['brushed_steel','graphite_powder_coat'],
    'stone':['light_quartz','grey_sintered_stone'], 'resin':['warm_grey_abs','black_abs'],
    'felt':['grey_felt','indigo_felt'], 'fabric':['oat_weave','slate_weave'],
    'enamel':['white_enamel','pale_green_enamel'], 'lab':['dark_phenolic','grey_epoxy'],
    'rubber':['black_elastomer','grey_elastomer'], 'glass':['clear_glass','low_iron_glass'],
    'mirror':['neutral_silver_mirror','smoked_mirror'], 'ceramic':['white_glaze','ivory_glaze'],
    'vinyl':['grey_vinyl','blue_vinyl'], 'translucent':['opal_diffuser','frosted_diffuser']
}
# 模糊宿主按此分支暂拟；交接卡内的其他选择仍待取证。
HOST_CHOICE={142:'地',171:'地',185:'地',187:'墙',200:'顶',208:'地',211:'地',217:'台',
             227:'地',233:'地',234:'地',242:'架',258:'墙',259:'墙',270:'地',278:'架',282:'地'}
MODULE={111:(3,'布草架分跨'),112:(2,'并排柜仓'),115:(3,'格栅分扇'),117:(2,'行李格'),
        120:(3,'浴袍分列'),121:(3,'备餐柜段'),122:(2,'储物分仓'),
        261:(2,'托盘货架跨'),262:(2,'悬臂架跨'),263:(3,'箱格列'),264:(3,'并排流利道'),
        281:(2,'护栏段'),283:(3,'退货格列'),290:(2,'绳段'),294:(2,'拼接墙板'),
        295:(4,'抽拉画框'),296:(2,'展位墙段'),298:(2,'登记柜段'),300:(2,'陈列仓')}
SHELF={111:3,112:1,113:1,117:1,120:3,121:2,122:1,123:1,161:2,164:10,196:2,
       218:3,223:5,230:2,241:3,254:3,255:2,261:2,262:3,263:3,264:3,267:1,
       283:3,286:2,287:2,298:1,299:3,300:3}
# 某些 module_spacing 语义对应上下层、相邻灯位或同架画框，而非柜段拼缝。
GAPS={111:('bay',2),161:('level',22),164:('level',9),196:('level',20),218:('level',32),
      223:('level',13),230:('level',20),241:('level',25),254:('level',32),255:('level',34),
      261:('bay',5),262:('bay',4),264:('bay',4),286:('level',30),287:('level',30),
      295:('bay',3),299:('level',34),300:('bay',2)}
WORKTOP={121:95,122:92,125:75,126:74,127:103,128:73,129:74,130:75,139:82,
         145:112,146:105,153:90,155:72,157:94,166:90,170:90,177:75,178:97,
         187:84,195:91,202:79,211:84,216:92,220:78,221:76,226:76,228:78,298:78}
CABLE={125,126,127,128,129,130,132,133,134,139,140,141,142,143,144,145,146,149,
       153,157,158,159,160,166,169,170,172,177,178,180,211,214,216,217,218,220,
       221,224,227,228,229}
# 不给无电的吸音条、轨道白板、工具桌、手动升降演讲台默认装上线槽。
CABLE-= {145,149,153,158,216}
SEAT={147:(44,50),154:(44,48),156:(43,39),183:(45,46),193:(48,47),
      199:(53,46),212:(53,47),219:(44,46),222:(54,32),225:(54,48),
      233:(46,43),246:(43,31),260:(44,41)}
DOOR={182:'底部单扇检修门',188:'上铰补给盖',189:'锁闭上盖',190:'对开玻璃门',
      191:'单扇冷藏门',194:'两侧独立传递门',198:'圆形舱门',207:'病历仓门',
      208:'物资柜门',286:'单扇陈列门',287:'单扇维护门'}
MOUNT_OPTIONS={135:['wall_rail','wall_standoff'],149:['ceiling_rail','ceiling_cable'],
 151:['wall_rail','wall_standoff'],158:['wall_rail','wall_standoff'],160:['ceiling_plate','ceiling_rail'],
 188:['wall_rail','wall_standoff'],189:['wall_rail','wall_standoff'],218:['wall_rail','wall_standoff'],
 257:['wall_rail','wall_standoff'],287:['recess_frame','recess_flange'],294:['floor_feet','floor_plate'],
 296:['floor_feet','floor_plate']}
MOUNT_TEXT={'地':'底脚接地中心','墙':'后安装面下缘中心','墙嵌':'墙面洞口下缘中心，向墙内为正 Y',
            '地嵌':'地面开口中心，向下为负 Z','桌':'台面接触中心','台':'台面接触中心','架':'宿主搁面中心',
            '柜':'柜内承托底面中心','顶':'顶面连接中心，向下为负 Z','顶轨':'顶轨连接中心，向下为负 Z'}
UNDERSIDE={132,133}
EXCLUDE={
 'shelf_count':'专用构件清单未设独立可编辑搁物层；固定托面、踏级或轨道的数量随指定造型保留。',
 'module_count':'候选结构作为单件配套构成；其部件不是可并排复制的柜体模块。',
 'module_spacing_cm':'当前轮廓没有可变间距的重复收纳模块；专用固定构件间距须按节点图核验。',
 'seat_height_cm':'本体没有独立座面；座椅、轮椅或行李承面不能直接充当本件的座高。',
 'seat_depth_cm':'本体没有可坐的独立座面；随件支承面或相邻家具进深不能充当其座深。',
 'work_surface_height_cm':'本件未设置可独立调整的工作台面；操作面、坐面或宿主标高分别管理。',
 'cable_management':'本方案没有单独可切换的布线附件，专用供电或管线接口需按对应实物核对。',
 'panel_thickness_cm':'专用部件没有采用需要独立调厚的围护板，固定壳壁随结构审定。',
 'door_clearance_cm':'候选专用结构没有独立铰接门扇；座位入口或开放通道单独核验。',
 'door_opening_deg':'没有独立可旋转的门扇；具体折叠、调姿或抽拉运动由各自专用机构决定。',
 'wheel_count':'宿主和造型固定轮组形式；变更数量会改变此型号的固定节点与支承方案。',
 'wheel_diameter_cm':'该型号挂接墙面，专用部件无接地行走轮，未设计轮径调节。'}
def spec(task,card,row):
    n=task['sequence']
    w,d,h=map(float,row[1:4]); slot,material,feature=row[4:7]; value,access=map(float,row[7:])
    host=HOST_CHOICE.get(n,card['proposed_mount_to_verify'])
    anchor=MOUNT_TEXT[host]
    if n in UNDERSIDE: anchor='桌板下表面安装中心，向下为负 Z'
    if n in {131,144}: anchor='桌边上表面夹座中心，后侧压紧；夹具跨越桌板'
    if n==114: anchor='墙面开孔下缘中心，面板正面向 −Y，底盒嵌入 +Y'
    if n==175: anchor='墙面投递口下缘中心，出书侧位于 +Y'
    params={}; excluded={}
    def num(k,base,lo,hi,label,target):
        params[k]=dict(default=base,minimum=lo,maximum=hi,description=label,target=target)
    def enum(k,values,label,target):
        params[k]=dict(default=values[0],enum=values,description=label,target=target)
    for k,src in task['parameter_contract']['semantics'].items():
        if k in ('width_cm','depth_cm','height_cm'):
            a,zh={'width_cm':(w,'宽'),'depth_cm':(d,'深'),'height_cm':(h,'高')}[k]
            num(k,a,round(a*.9,3),round(a*1.1,3),f'含外露附件的闭合或基准姿态外廓{zh} / reference-pose {k[:-3]}','宿主坐标系包络')
        elif k.endswith('_ref'):
            enum(k,MATERIALS[material],slot+'表面候选材质 / component finish',slot)
            params[k]['slot_targets']=[slot]
        elif k=='module_count' and n in MODULE:
            base,target=MODULE[n]; num(k,base, max(1,base-1),base+1,target+'数量 / repeated bays',target)
        elif k=='shelf_count' and n in SHELF:
            base=SHELF[n];num(k,base,max(1,base-1),base+1,'每列搁置层数 / support levels per bay','承托层')
        elif k=='module_spacing_cm' and n in GAPS:
            kind,g=GAPS[n]; label={'bay':'相邻模块侧缝','level':'相邻层面垂直节距','track':'轨道排灯中心间距'}[kind]
            num(k,g,round(g*.8,3),round(g*1.2,3),label+' / repeat spacing',kind)
        elif k=='work_surface_height_cm' and n in WORKTOP:
            z=WORKTOP[n];num(k,z,round(z*.9,2),round(z*1.1,2),'可用工作面标高 / work plane elevation','盆口离地' if n==187 else '工作面')
        elif k in ('seat_height_cm','seat_depth_cm') and n in SEAT:
            a=SEAT[n][int(k=='seat_depth_cm')]
            num(k,a,a-3,a+3,'未承载座面标高 / unloaded seat height' if k=='seat_height_cm' else '座面可用进深 / usable seat depth','坐垫')
        elif k=='front_clearance_cm':
            num(k,access,round(access*.85,2),round(access*1.25,2),'主要接近侧的布置预留 / approach envelope','前侧空间')
        elif k=='cable_management' and n in CABLE:
            if n==132: opts=['linked_single_channel','linked_split_channel']
            elif n==133: opts=['single_tray','tray_with_divider']
            elif n==134: opts=['single_feed','divided_feed']
            else: opts=['rear_clip','rear_guide_channel']
            enum(k,opts,'布线附件截面 / cable guide profile','走线槽或线夹')
        elif k=='panel_thickness_cm' and n in {123,126,127,128,129,131,157,296}:
            v={127:1.2,131:2.4,128:3,296:3}.get(n,2.4)
            num(k,v,round(v*.75,2),round(v*1.25,2),'围护板成品厚 / enclosure thickness','围护板')
        elif k=='door_clearance_cm' and n in {123,126,127,129,157}:
            v={123:48,126:90,127:82,129:95,157:52}[n]
            num(k,v,v-5,v+10,'开门侧保留深度 / door-side reservation','门扇一侧预留区')
        elif k in ('wheel_count','wheel_diameter_cm') and n!=255:
            if k=='wheel_count' and n in {124,162,176,180,207,265,277}:
                num(k,4,4,6,'成对脚轮，四轮或六轮 / paired caster count','轮架及连接座')
                params[k]['allowed_values']=[4,6]
            elif k=='wheel_count':
                excluded[k]=f"{task['identity']['name_zh']}本方案按四只脚轮布置。"+EXCLUDE[k]
            else:
                dia= {124:12,148:5,162:10,176:12,180:10,186:10,197:10,207:10,209:12,215:6,265:12,273:10,277:12}[n]
                num(k,dia,round(dia*.8,2),round(dia*1.2,2),'四轮踏面外径 / caster tread diameter','四只轮组')
        elif k=='mount_type':
            enum(k,MOUNT_OPTIONS[n],'同种宿主上的连接件 / mounting interface','连接件')
        elif k=='mount_offset_cm':
            num(k,2,0.5,3.5,'基准面至主体安装面的间隔 / bracket stand-off','连接件')
        elif k=='door_opening_deg' and n in DOOR:
            num(k,0,0,90,DOOR[n]+'开度 / opening angle',DOOR[n])
        elif k=='glass_transmission':
            enum(k,['clear_neutral','slight_tint'],'透射玻璃候选光学外观 / glazing preset','冷藏柜观察玻璃' if n==191 else '展柜玻璃')
        elif k=='pivot_offset_cm':
            num(k,2,1,3,'转轴相对交叉腿中心线偏移 / pivot eccentricity','交叉腿')
        elif k=='travel_limit_deg':
            num(k,32,25,40,'交叉腿相对直立的单侧张开限角 / leg stop angle','限位块')
        else:
            reason=EXCLUDE[k]
            if n==255 and k=='wheel_count': reason='本候选采用墙面托槽，安装路径和部件清单均无行走轮，拟同时排除轮数及轮径。'
            if n==265 and k=='shelf_count':reason='four_shelf 指定四层，固定四个托板；可变层数会改变原定 Form 身份，拟排除自由编辑。'
            excluded[k]=task['identity']['name_zh']+'采用'+card['proposed_form_specific_parts']+'。'+reason
        if k in params: params[k].update(type=src['type'],unit=src['unit'])
    return {'params':params,'excluded':excluded,'host':host,'anchor':anchor,'access':access,'feature':feature,'feature_cm':value,'n':n}

def resolve(s,edits):
    params=s['params']; n=s['n']
    if set(edits)-set(params): raise ValueError('unknown_key')
    v={k:p['default'] for k,p in params.items()};v.update(edits)
    for k,p in params.items():
        a=v[k]
        if p['type']=='string': ok=isinstance(a,str) and a in p['enum']
        else:
            ok=type(a) in (float,int) and isfinite(a) and p['minimum']<=a<=p['maximum']
            if p['type']=='integer': ok=ok and type(a) is int
        if not ok: raise ValueError(k)
    zkey='work_surface_height_cm'
    if zkey in v and params[zkey]['default']==params['height_cm']['default']:
        if {zkey,'height_cm'}<=edits.keys() and v[zkey]!=v['height_cm']:raise ValueError('工作面与整体最高点冲突')
        v[zkey]=v['height_cm']=edits.get(zkey,v['height_cm'])
    w,d,h=(v[k] for k in ('width_cm','depth_cm','height_cm'))
    host=s['host'];offset=v.get('mount_offset_cm',0)
    low=[-w/2,-d/2,0];high=[w/2,d/2,h]
    if host=='墙':
        low[1],high[1]=-d,0
        if n in {114,175}:
            face=s['feature_cm'] if n==114 else 2
            low[1],high[1]=-face,d-face
    if host=='墙嵌':low[1],high[1]=-2,d-2
    if host in {'地嵌','顶','顶轨'} or n in UNDERSIDE:low[2],high[2]=-h,0
    if n in {131,144}:low[2],high[2]=-5,h-5
    mounts={'宿主':host,'基点':s['anchor']}
    if offset: mounts['连接段长度_cm']=offset
    if 'mount_type' in v:mounts['接头截面']=v['mount_type']
    parts={s['feature']:s['feature_cm']}
    if n in {135,136}:
        # 锁定上、下两条边框，外高变化只改变可用板面。
        border_sum=params['height_cm']['default']-s['feature_cm']
        parts[s['feature']]=h-border_sum
    finish={p['target']:v[k] for k,p in params.items() if k.endswith('_ref')}
    clear={'front_minus_y':v.get('front_clearance_cm',s['access'])}
    if 'module_count' in v:
        count=v['module_count'];gap=v.get('module_spacing_cm',0)
        usable=(w-(count-1)*gap)/count
        parts['模块中心X_cm']=[round((j-(count-1)/2)*(usable+gap),3) for j in range(count)]
        parts['模块毛宽_cm']=usable
    if 'shelf_count' in v:
        count=v['shelf_count']
        pitch=v['module_spacing_cm'] if GAPS.get(n,('',))[0]=='level' else (h*.88/count)
        base=h*.08
        top_reserve={164:3,223:8}.get(n,1)  # 网框上边与瓶架顶部取瓶净空的候选值。
        if base+(count-1)*pitch>h-top_reserve:raise ValueError('最高层未留足顶部使用余量')
        parts['层面局部标高_cm']=[round(base+j*pitch,3) for j in range(count)]
    if n==111:
        opening=parts['模块毛宽_cm']-2.4
        parts['独立布草格净宽_cm']=opening
        parts['墙轨挂耳X_cm']=[round(x,3) for c in parts['模块中心X_cm'] for x in (c-opening*.36,c+opening*.36)]
        clear['架顶挂入余量']=5
    elif n==112:
        # 设备仓固定宽度，剩余空间由侧部柜仓分担。一个模块时两者位于同一开口。
        equipment=parts['冷藏模块预留宽']
        parts.pop('模块中心X_cm');parts.pop('模块毛宽_cm')
        free=w-equipment-4.8
        count=v['module_count']
        parts['分仓可用宽_cm']=[w-4.8] if count==1 else [equipment]+[(free-(count-2)*1.8)/(count-1)]*(count-1)
        parts['散热格栅有效宽_cm']=equipment-6
        clear['设备后部预留']=8
    elif n==113:
        parts['门轴局部X_cm']=-w/2+1.2
        clear['箱门90度开启前距']=w-2.4
        clear['宿主柜门先行打开']='待比对宿主门铰与重叠扫掠'
    elif n==114:
        parts['底盒嵌深_cm']=d-parts['面板出墙量']
        parts['候选开孔宽高_cm']=[w-1.6,h-1.2]
        clear['盒后接线空间']=3
    elif n==115:
        bay=w/v['module_count']
        slat=parts['单条正面宽'];count=max(2,int((bay-4)/(slat+3)))
        parts['每扇木条数']=count
        parts['木条间隙_cm']=(bay-4-count*slat)/(count-1)
    elif n==116:
        # 设计限位针对折叠运动，基准姿态为展开。以织带面为顶参考，固定脚垫和顶扣间隙。
        deck=h-4
        leg_length=deck/cos(radians(v['travel_limit_deg']))
        parts['织带承托面高度']=deck
        parts['交叉腿有效长_cm']=leg_length
        parts['展开态单腿侧移_cm']=leg_length*sin(radians(v['travel_limit_deg']))
        parts['交叉轴Z_cm']=deck/2+v['pivot_offset_cm']
        clear['收折后上方增量']=max(0,leg_length+4-h)
    elif n==117:
        # 行李箱主格保持宽度，附加窄格用于收纳小件。
        main=parts['箱体入口净宽'];count=v['module_count']
        spare=w-main-3.6-(count-1)*1.2
        if count>1 and spare/(count-1)<2:raise ValueError('侧格小于候选板件安装余量')
        parts.pop('模块中心X_cm');parts.pop('模块毛宽_cm')
        parts['主格与侧格净宽_cm']=[w-3.6] if count==1 else [main]+[spare/(count-1)]*(count-1)
    elif n==118:
        span=parts['单盆开口宽'];parts['双盆开口中心X_cm']=[-w/4,w/4]
        parts['双盆开口间桥宽_cm']=w/2-span
        parts['盆口前后余边各_cm']=(d-34)/2
        clear['底部排水接口检修预留']=24
    elif n==119:
        parts['可挂净宽随整体宽_cm']=w-7
        parts['加热横杆']= [{'z_cm':round(h*(j+1)/9,2),'可挂净宽_cm':w-7} for j in range(8)]
        parts['横杆可挂宽']=w-7
        clear['墙侧织物间隔']=max(1,d-5)
    elif n==120:
        parts['单格有效宽_cm']=parts['模块毛宽_cm']-2.4
        parts['层间净高_cm']=h*.88/v['shelf_count']-1.8
        parts['叠放净深']=d-6
    if n==117:parts['箱体入口净宽']=parts['主格与侧格净宽_cm'][0]
    if n==194:
        parts['传递门动作约束']='分别验证送入侧与接收侧单门扫掠；互锁性能待供应方证据。'
    if n==293:parts['轨道接头中心_cm']=[0,0,0]
    if n==265:parts['四层托板标高_cm']=[round(v['wheel_diameter_cm']+3+j*(h-v['wheel_diameter_cm']-7)/3,2) for j in range(4)]
    if zkey in v:
        if n!=187 and v[zkey]>h:raise ValueError('操作面越过壳体')
        parts['盆口相对地面标高_cm' if n==187 else '工作面Z_cm']=v[zkey]
    if 'seat_height_cm' in v:
        if v['seat_depth_cm']>=d or v['seat_height_cm']>h:raise ValueError('座面越界')
        parts['座面标高与可用进深_cm']=[v['seat_height_cm'],v['seat_depth_cm']]
    if 'wheel_diameter_cm' in v:
        r=v['wheel_diameter_cm']/2;parts['轮半径_cm']=r
        count=v.get('wheel_count',4)
        if count not in (4,6):raise ValueError('轮数必须成对')
        xs=[-w/2+r+2,w/2-r-2]
        if count==6:xs.insert(1,0)
        parts['轮轴心_cm']=[[x,sy*(d/2-r-2),r] for x in xs for sy in (-1,1)]
    if 'door_opening_deg' in v:
        a=radians(v['door_opening_deg'])
        radius={182:w*.55,188:d*.85,189:d*.85,190:w*.46,191:w*.9,194:w*.75,198:min(w,h)*.72,207:w*.78,208:w*.85,286:w*.88,287:w*.9}[n]
        parts['门转角_deg']=v['door_opening_deg']
        if n in {188,189}:
            clear['上掀净高']=radius*sin(a)
        else:
            clear['当前门尖向前伸出']=radius*sin(a)
            if n==194:clear['当前后门向后伸出']=radius*sin(a)
            clear['开至90度前方维护区']=radius
    if 'pivot_offset_cm' in v:
        parts['转轴偏心_cm']=v['pivot_offset_cm']
        parts['限位点局部坐标_cm']=[2*cos(radians(v['travel_limit_deg']))+v['pivot_offset_cm'],2*sin(radians(v['travel_limit_deg']))]
    if 'glass_transmission' in v: finish[params['glass_transmission']['target']]={'clear_neutral':[1,.03],'slight_tint':[.88,.08]}[v['glass_transmission']]
    if 'cable_management' in v: parts['线缆附件型式']=v['cable_management']
    if 'panel_thickness_cm' in v:parts['围板内皮距外皮_cm']=v['panel_thickness_cm']
    if 'door_clearance_cm' in v:clear['门侧预留']=v['door_clearance_cm']
    return {'bbox_cm':[low,high],'mount':mounts,'parts':parts,'material_slots':finish,'clearance_cm':clear}
