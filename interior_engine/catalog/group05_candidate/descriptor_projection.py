"""Lossless source contract remains in contracts/. Only propose representable runtime fields."""
# Depth of the face that wall_projection_cm is measured to, as a fraction of the bbox depth
# in front of the back mounting plane. INT-B-462: forms451 spans y -.5..+.5 (hanging brackets
# reach +.5) and the silvered glass front is at -.32, so the glass sits .82 of the depth out.
WALL_FACE_DEPTH_FRACTION={('mirror','arched'):.82}
# Items hung from an eave (contract mount type 'eave': INT-B-425 gutter, INT-B-445 rain chain)
# project to mount 'host' with the origin at their top. A scene may place them without the eave
# that carries them; the contract's clearance below then says how high they hang: the solvers put
# the top at the measured bbox height plus this clear drop above the floor.
HANG_CLEARANCE_MOUNTS=('eave',)
# Wall items whose contract mount datum is their base and whose bbox starts at the floor
# (z = 0) stand on the floor against the wall instead of hanging on it (INT-B-385 lean-to
# greenhouse). They declare wall_stands_on_floor: without an explicit height_cm the solvers
# then put the bbox bottom on the floor instead of the 150 cm hanging centre.
FLOOR_STANDING_DATUMS=('base',)
# Skirting boards (INT-B-400) hang from their back plane like other wall items, but their
# bbox bottom belongs on the floor along the wall foot, not at the 150 cm hanging centre.
FLOOR_STANDING_WALL_FAMILIES=('skirting',)
def descriptor(entry):
    m=entry['metadata'];original=entry['contract']['metadata'];mount=m['mount']
    role=m['role'];roles={'dining','seating','sofa','storage','lighting','decor','other','bed','occasional_table','rug'}
    role=role if role in roles else {'occasional_tables':'occasional_table','dining_tables':'dining','sleeping':'bed'}.get(role,'other')
    mode={'floor':'floor','support':'surface','wall':'wall','ceiling':'ceiling'}.get(mount,'host')
    relation={'floor':'floor','surface':'on_top','wall':'wall','ceiling':'ceiling','host':'attach_to'}[mode]
    raw=original['mount'];description=raw.get('anchor') or raw.get('description') or mount
    lo,hi=m['bbox_cm']
    meta={'role':role,'mount':mode,'bbox_cm':{'min':lo,'max':hi,'size':[round(y-x,5) for x,y in zip(lo,hi)]},'clearance_cm':m['clearance_cm'],'support_surfaces':[],'description':description}
    face=WALL_FACE_DEPTH_FRACTION.get((entry['contract']['family'],entry['contract']['form']))
    if face is not None and mode=='wall':meta['wall_face_depth_fraction']=face
    drop=(m.get('clearance_cm') or {}).get('下方')
    if mount in HANG_CLEARANCE_MOUNTS and mode=='host' and drop is not None:meta['hang_clearance_below_cm']=float(drop)
    if mode=='wall' and raw.get('type')=='wall' and ((raw.get('datum') in FLOOR_STANDING_DATUMS and lo[2]==0) or entry['contract']['family'] in FLOOR_STANDING_WALL_FAMILIES):meta['wall_stands_on_floor']=True
    return meta,[{'relation':relation,'description':description}]

