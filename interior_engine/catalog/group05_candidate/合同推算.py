"""阶段 0 设计推算，只接收候选合同和局部参数。不调用 Blender。"""
import math

def solve(item, edits):
    specs = item['params']
    if set(edits) - specs.keys():
        raise ValueError('未知参数')
    values = {}
    for key, p in specs.items():
        v = edits.get(key, p['default'])
        if p['type'] == 'string':
            if not isinstance(v, str) or v not in p['enum']:
                raise ValueError(key + ' 枚举未定义')
        else:
            if type(v) not in (float, int) or not math.isfinite(v):
                raise ValueError(key + ' 需有限数值')
            if p['type'] == 'integer' and type(v) != int:
                raise ValueError(key + ' 需整数')
            if not p['minimum'] <= v <= p['maximum']:
                raise ValueError(key + ' 超出提案区间')
        values[key] = v
    rules = item['layout_rules']
    aliases = rules['aliases']
    for axis in ('width_cm','depth_cm','height_cm'):
        group = [axis]+[k for k,target in aliases.items() if target==axis]
        requested = {edits[k] for k in group if k in edits}
        if len(requested)>1:
            raise ValueError('共用端面收到不同尺寸')
        if requested:
            for k in group:
                values[k]=next(iter(requested))
    if rules['equal_plan_axes']:
        requested = {v for k,v in edits.items() if aliases.get(k,k) in ('width_cm','depth_cm')}
        if len(requested)>1:
            raise ValueError('圆形或正方形主体需要相等的平面外径')
        side = next(iter(requested),values['width_cm'])
        for k,target in aliases.items():
            if target in ('width_cm','depth_cm'):
                values[k]=side
        values.update(width_cm=side,depth_cm=side)
    w,d,h = (values[k] for k in ('width_cm','depth_cm','height_cm'))
    if item['family'] == 'desk' and item['form'] == 'L_corner':
        if values['legroom_cm'] > h - 3.2:
            raise ValueError('膝位净高不得高于 3.2 cm 厚桌板的下表面')
        if not w * .64 <= values['worktop_width_cm'] <= w:
            raise ValueError('长翼须连接返翼，且不能伸出总宽')
        if values['worktop_depth_cm'] >= d:
            raise ValueError('长翼深度须保留返翼的工作区域')
    if 'seat_depth_cm' in values and values['seat_depth_cm'] > d:
        raise ValueError('座面超出总深')
    for k in ('seat_height_cm','work_surface_height_cm','legroom_cm','water_depth_cm','light_position_cm'):
        if k in values and values[k] > h:
            raise ValueError(k + ' 超出设计外高')
    for k in ('screen_width_cm','passage_clear_cm','bay_width_cm','pot_diameter_cm','canopy_width_cm','sleep_width_cm'):
        if k in values and (k != 'passage_clear_cm' or item['family']=='wheelchair_ramp') and values[k] > w:
            raise ValueError(k + ' 超出总宽')
    if 'sleep_length_cm' in values and values['sleep_length_cm'] > d:
        raise ValueError('床垫超出总长')
    if item['family'] == 'public_pamphlet_shelf':
        if (values['shelf_count']-1) * values['module_spacing_cm'] + 10 > h:
            raise ValueError('槽层和间距组合超出背板高度')
    if item['family'] == 'public_accessible_service_desk' and values['work_surface_height_cm'] + 10 > h:
        raise ValueError('低段与高段之间少于提案要求的10 cm高差')
    if item['family'] == 'public_service_counter' and values['work_surface_height_cm'] + 30 >= h:
        raise ValueError('交接台上方未留玻璃窗带')
    mount = item['metadata']['mount']['datum']
    # Local axes: front faces -Y, up is +Z. Embedded and overhead items extend below the datum.
    box = [[-w/2,-d/2,0],[w/2,d/2,h]]
    if mount == 'back':
        box = [[-w/2,-d,-h/2],[w/2,0,h/2]]
    elif mount == 'top':
        box = [[-w/2,-d/2,-h],[w/2,d/2,0]]
    elif mount == 'mixed_pool':
        above = h*rules['pool_rail_above_rim_fraction']
        box = [[-w/2,-d/2,above-h],[w/2,d/2,above]]
    elif mount == 'opening':
        box = [[-w/2,-d/2,-h/2],[w/2,d/2,h/2]]
    targets = {}
    for key, spec in specs.items():
        if key not in ('width_cm','depth_cm','height_cm'):
            targets[spec['binding']] = values[key]
    feature = rules['detail']
    if feature['key'] == 'design':
        targets[feature['label']] = feature['default']
    out = {'bbox_cm':box, 'part_targets':targets}
    f = item['family']
    if f == 'public_service_counter':
        out['glazing_band_above_counter_cm'] = h-values['work_surface_height_cm']
    if f == 'public_waiting_chair_bank':
        out['seat_center_x_cm'] = [(j-2)*w/5 for j in range(5)]
    if f == 'public_accessible_service_desk':
        out['low_bay_knee_box_cm'] = [round(w*.54,2),round(d*.66,2),values['work_surface_height_cm']-5]
    if f == 'public_pamphlet_shelf':
        out['pocket_base_from_bottom_cm'] = [j*values['module_spacing_cm']+3 for j in range(values['shelf_count'])]
    if f == 'public_restroom_baby_station':
        out['folding_board_sweep_radius_cm'] = feature['default']
    if 'water_depth_cm' in values and f!='waterfall':
        out['outer_height_minus_water_column_cm'] = h-values['water_depth_cm']
    return out

def check_cases(item):
    params = item['params']
    base = solve(item,{})
    log = []
    def trial(edits, allowed, label):
        try:
            result = solve(item, edits)
        except ValueError as error:
            if allowed:
                raise
            verdict = str(error)
        else:
            if not allowed:
                raise AssertionError((item['family'], label, edits))
            if any(v != params[k]['default'] for k,v in edits.items()) and result == base:
                raise AssertionError(('参数调整无解析结果',edits))
            verdict = result
        printable = {k:(str(v) if type(v)==float and not math.isfinite(v) else v) for k,v in edits.items()}
        log.append({'case':label,'edits':printable,'accepted':allowed,'actual':verdict})
    trial({},True,'默认')
    for key, p in params.items():
        if p['type'] == 'string':
            for value in p['enum']:
                trial({key:value},True,'枚举映射')
            trial({key:'__unknown__'},False,'未定义枚举')
            trial({key:2},False,'类型')
            continue
        lo,hi = p['minimum'],p['maximum']
        points = list(range(lo,hi+1)) if p['type']=='integer' else [lo]+[round(lo+(hi-lo)*j/5,6) for j in range(1,5)]+[hi]
        for value in points:
            edit = {key:value}
            # A boundary may require a matching second dimension to preserve a real relationship.
            try:
                solve(item,edit)
            except ValueError:
                trial(edit,False,'单项边界与默认外廓冲突')
                compatible = False
                for other, spec in params.items():
                    if other == key or spec['type']=='string':
                        continue
                    for end in ('maximum','minimum'):
                        paired = {key:value,other:spec[end]}
                        try:
                            solve(item,paired)
                        except ValueError:
                            continue
                        trial(paired,True,'边界与相关参数联动')
                        compatible = True
                        break
                    if compatible:
                        break
                if not compatible:
                    raise AssertionError(('候选边界不可达',item['family'], edit))
            else:
                trial(edit,True,'边界或中间值')
        for value in (lo-1,hi+1,True,None,float('nan'),float('inf')):
            trial({key:value},False,'越界、类型或非有限值')
        if p['type']=='integer':
            trial({key:1.5},False,'非整数')
    trial({'unknown_parameter':1},False,'未知键')
    trial({'width_cm':params['width_cm']['maximum'],'depth_cm':params['depth_cm']['maximum']},True,'宽深联动')
    trial({'height_cm':params['height_cm']['maximum'],'width_cm':params['width_cm']['maximum']},True,'宽高联动')
    for alias,axis in item['layout_rules']['aliases'].items():
        trial({alias:params[alias]['minimum'],axis:params[axis]['maximum']},False,'共用端面尺寸冲突')
    if item['layout_rules']['equal_plan_axes']:
        trial({'width_cm':params['width_cm']['maximum'],'depth_cm':params['depth_cm']['minimum']},False,'圆形或正方形约束')
    return log

