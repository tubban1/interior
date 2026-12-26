"""Geometry-free candidate design checks for INT-B-101."""
import math


def resolve(specs, edits):
    unknown = edits.keys() - specs.keys()
    if unknown:
        raise ValueError(f'unknown keys: {sorted(unknown)}')
    params = {k: v['default'] for k, v in specs.items()}
    params.update(edits)
    for k, spec in specs.items():
        value = params[k]
        if spec['type'] == 'string':
            if type(value) is not str or value not in spec['enum']:
                raise ValueError(k)
        else:
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(k)
            if spec['type'] == 'integer' and type(value) is not int:
                raise ValueError(k)
            if not spec['minimum'] <= value <= spec['maximum']:
                raise ValueError(k)
    w, d, h = (params[k+'_cm'] for k in ('width','depth','height'))
    wheel, count = params['wheel_diameter_cm'], params['wheel_count']
    if count not in (4, 6):
        raise ValueError('wheel_count must be 4 or 6')
    if count == 6 and w < 105:
        raise ValueError('six caster plates require a deck at least 105 cm wide')
    # Wheels sit inside the plan envelope, including the swept caster fork.
    inset = wheel / 2 + 3
    x = [-w/2 + inset, w/2 - inset]
    if count == 6:
        x.insert(1, 0)
    y = [-d/2 + inset, d/2 - inset]
    deck_z = wheel + 8
    return {
        'bbox_cm':[[-w/2,-d/2,0],[w/2,d/2,h]],
        'wheel_centres_cm':[[xx,yy,wheel/2] for xx in x for yy in y],
        'wheel_radius_cm':wheel/2,
        'deck_top_cm':deck_z,
        'usable_deck_cm':[w-8,d-8],
        'arch_clear_height_cm':h-deck_z-6,
        'frame_tube_outer_diameter_cm':3.2,
        'deck_front_trim_material':params['front_material_ref']
    }


def audit(specs):
    base = resolve(specs, {})
    cases = []
    def check(edits, valid):
        try:
            design=resolve(specs, edits)
        except ValueError:
            if valid:
                raise
            design = None
        else:
            assert valid
            assert len(design['wheel_centres_cm']) in (4,6)
            if any(edits[k] != specs[k]['default'] for k in edits):
                assert design != base
        cases.append({'edits':{k:(repr(v) if type(v) is float and not math.isfinite(v) else v) for k,v in edits.items()}, 'accepted':design is not None})
    check({}, True)
    for k,s in specs.items():
        if s['type']=='number':
            lo,hi=s['minimum'],s['maximum']
            for i in range(6):
                check({k:lo+(hi-lo)*i/5},True)
            for v in [lo-1,hi+1,None,True,float('nan'),float('inf'),'10']:
                check({k:v},False)
        elif s['type']=='integer':
            for n in (4,5,6,7,4.5):
                check({k:n},n in (4,6))
        else:
            for choice in s['enum']:
                check({k:choice},True)
            check({k:'unknown_finish'},False)
    check({'wheel_count':6,'width_cm':123},True)
    check({'wheel_diameter_cm':18,'height_cm':173},True)
    check({'wheel_count':6,'width_cm':95},False)
    check({'undeclared_key':1},False)
    assert resolve(specs,{})==base
    return cases
