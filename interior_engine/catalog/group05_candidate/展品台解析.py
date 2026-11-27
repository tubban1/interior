"""只检验候选合同的解析和尺寸推算，不构建几何。"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRACT = HERE / '逐件/INT-B-301/item.json'

def derive(defs, overrides):
    for key, value in overrides.items():
        if key not in defs:
            raise ValueError('未知参数 '+key)
        spec = defs[key]
        if spec['type'] == 'string':
            if value not in spec['enum'] or not isinstance(value, str):
                raise ValueError('非法饰面')
        else:
            kind = type(value)
            if kind not in (int, float) or (spec['type']=='integer' and kind is not int):
                raise ValueError('类型错误 '+key)
            if not math.isfinite(value) or not spec['minimum'] <= value <= spec['maximum']:
                raise ValueError('越界 '+key)
    v = {k:overrides.get(k,s['default']) for k,s in defs.items()}
    w,d,h = (v[k] for k in ('width_cm','depth_cm','height_cm'))
    n,s = v['module_count'],v['shelf_count']
    # Each independently assembled box has its own two side panels. The top is 2.4 cm thick.
    bay = w / n - 3.6
    clear = (h-6-2.4-10-1.8-s*1.8)/(s+1)
    if bay < 30 or clear < 12:
        raise ValueError('模块净宽不足30 cm 或每格层间净高不足12 cm')
    return dict(bbox_cm=[[-w/2,-d/2,0],[w/2,d/2,h]],feet_total=n*4,
                clear_bay_width_cm=bay,storage_clear_height_cm=clear,
                module_seams_x_cm=[-w/2+j*w/n for j in range(1,n)],
                shelves_total=n*s,shelf_clear_depth_cm=d-5,
                display_top_z_cm=h,front_material=v['front_material_ref'])

def test():
    defs = json.loads(CONTRACT.read_text())['params']
    records=[]
    def accept(edit):
        result=derive(defs,edit)
        assert result==derive(defs,edit)
        if any(v!=defs[k]['default'] for k,v in edit.items()):
            assert result!=derive(defs,{})
        records.append({'edit':edit,'result':'accepted','targets':result})
    def reject(edit):
        try: derive(defs,edit)
        except ValueError as exc:
            clean={k:repr(v) if isinstance(v,float) and not math.isfinite(v) else v for k,v in edit.items()}
            records.append({'edit':clean,'result':'rejected','cause':str(exc)})
        else: raise AssertionError(edit)
    accept({})
    for k,p in defs.items():
        if p['type']=='string':
            for v in p['enum']: accept({k:v})
            reject({k:'unsupported_finish'})
            reject({k:3})
            continue
        lo,hi=p['minimum'],p['maximum']
        for v in (range(lo,hi+1) if p['type']=='integer' else (lo+j*(hi-lo)/5 for j in range(6))):
            accept({k:v})
        for v in (lo-1,hi+1,True,None,'60',float('inf'),float('nan')): reject({k:v})
        if p['type']=='integer': reject({k:1.5})
    accept({'width_cm':210,'module_count':3})
    accept({'height_cm':72,'shelf_count':2})
    reject({'width_cm':100,'module_count':3})
    reject({'height_cm':66,'shelf_count':3})
    reject({'size':100})
    return records
if __name__=='__main__':print(json.dumps(test(),ensure_ascii=False,indent=1))
