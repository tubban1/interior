"""Proposed analytical dimensions. All lengths are in cm. No structural design or ratings."""
from pathlib import Path
import math,json
def calc(i, params, edits):
    vals={k:v['default'] for k,v in params.items()}
    for key,value in edits.items():
        if key not in params:raise ValueError('unknown key')
        s=params[key]
        if s['type']=='string':
            if type(value) is not str or value not in s['enum']:raise ValueError('invalid finish')
        else:
            if type(value) not in (int,float) or not math.isfinite(value):raise ValueError('invalid number')
            if s['type']=='integer' and type(value) is not int:raise ValueError('integer required')
            if not s['minimum']<=value<=s['maximum']:raise ValueError('outside authored envelope')
            if 'choices' in s and value not in s['choices']:raise ValueError('disallowed count')
        vals[key]=value
    w,d,h=[vals[k+'_cm'] for k in ('width','depth','height')]
    n=vals.get('module_count',1);pitch=w/n;out={'design_bbox_cm':[w,d,h],'editable_finish':vals['front_material_ref']}
    def need(c,reason):
        if not c:raise ValueError(reason)
    if i==302:
        th=vals['panel_thickness_cm'];need(pitch>=50 and d>=th+15,'insufficient clear frame or foot projection')
        out.update(clear_textile_panel_cm=[pitch-6,h-7],grooved_frame_depth_cm=th,foot_overhang_each_cm=(d-th)/2,frames=n)
    elif i==303:
        ramp=(d-14)/2;need(ramp/h>=2,'ramp would exceed the proposed profile')
        out.update(connected_units=n,one_unit_run_cm=pitch,three_channels_clear_cm=[3.2,h-1.4],lid_span_cm=14,ramp_run_each_cm=ramp)
    elif i==304:
        wheel=vals['wheel_diameter_cm'];count=vals['wheel_count'];need(h>=wheel+12 and pitch>=60,'wheel pocket or unit too short')
        out.update(deck_tile_cm=[pitch,d,3],level_foot_top_cm=h-7,retracted_wheel_bottom_cm=2,
                   transport_axle_height_cm=wheel/2,transport_wheels_total=n*count,per_unit_wheels=count)
    elif i==305:
        need(pitch>=38,'section too narrow for proposed tread')
        out.update(tread_width_cm=pitch,tread_run_cm=d/4,rise_cm=h/4,top_z_cm=[h*j/4 for j in range(1,5)],side_by_side_sections=n)
    elif i==306:
        th=vals['panel_thickness_cm'];sc=vals['shelf_count'];toprun=d-6
        out.update(reading_top_cm=[w,toprun],lip_height_cm=1.6,reading_top_drop_cm=round(math.tan(math.radians(12))*toprun,4),
                   carcass_panel_cm=th,shelf_width_cm=w-2*th,shelf_z_cm=[(h-14)*j/(sc+1) for j in range(1,sc+1)])
    elif i==307:
        # Three feet with a common centre. Depth is independent of the spread of the two rear feet.
        out.update(foot_centres_cm=[[-(w-4)/2,(d-4)/3],[(w-4)/2,(d-4)/3],[0,-2*(d-4)/3]],pole_top_z_cm=h,lock_collar_z_cm=h*.60,socket_position_cm=[0,0,h])
    elif i==308:
        need(pitch>=40,'not enough length for end fittings and diagonals')
        out.update(segments=n,chord_centres_rect_cm=[d-4,h-4],end_connector_x_cm=[-w/2+j*pitch for j in range(n+1)],diagonal_clear_span_cm=pitch-6)
    elif i==309:
        need(pitch>=55,'insufficient interlock span')
        out.update(joined_barriers=n,segment_pitch_cm=pitch,hook_z_cm=[.3*h,.78*h],foot_depth_cm=d,clear_panel_width_cm=pitch-7)
    elif i==310:
        post=14;lane=(w-(n+1)*post)/n;need(lane>=56,'opening narrower than the proposed digital layout')
        out.update(lanes=n,pedestal_count=n+1,clear_lane_cm=lane,window_front_y_cm=-d/2,reader_z_cm=h-12,rear_panel_depth_cm=d*.22)
    return out

def test(i,params):
    result=[];base=calc(i,params,{})
    def check(edits,accept):
        try:out=calc(i,params,edits)
        except ValueError:
            if accept:raise
        else:
            if not accept:raise AssertionError(('should reject',edits))
            if any(params[k]['default']!=v for k,v in edits.items()):assert out!=base,(i,edits)
        result.append({'edits':{k:('NaN' if type(v) is float and math.isnan(v) else v) for k,v in edits.items()},'expected':'accept' if accept else 'reject'})
    check({},True)
    for k,s in params.items():
        if s['type']=='string':good=s['enum'];bad=['unlisted',False]
        else:
            lo,hi=s['minimum'],s['maximum']
            good=s.get('choices',range(lo,hi+1)) if s['type']=='integer' else [round(lo+(hi-lo)*j/5,5) for j in range(6)]
            bad=[lo-1,hi+1,True,None,float('nan')]
            if s['type']=='integer':bad.append(1.5)
        for v in good:
            edits={k:v}
            if i==310 and k=='width_cm' and v<154:edits['module_count']=1
            if i==310 and k=='module_count' and v==3:edits['width_cm']=280
            check(edits,True)
        for v in bad:check({k:v},False)
    check({'unknown_parameter':1},False)
    check({'width_cm':params['width_cm']['maximum'],'front_material_ref':params['front_material_ref']['enum'][-1]},True)
    check({'height_cm':params['height_cm']['maximum'],'depth_cm':params['depth_cm']['maximum']},True)
    if i==304:check({'wheel_count':3},False)
    if i==310:check({'module_count':3,'width_cm':110},False)
    return result
if __name__=='__main__':
    for f in sorted(Path(__file__).resolve().parent.glob('INT-*/item.json')):
        p=json.loads(f.read_text());print(f.parent.name,len(test(int(f.parent.name[-3:]),p['params'])))
