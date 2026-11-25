"""Lossless source contract remains in contracts/. Only propose representable runtime fields."""
def descriptor(entry):
    m=entry['metadata'];original=entry['contract']['metadata'];mount=m['mount']
    role=m['role'];roles={'dining','seating','sofa','storage','lighting','decor','other','bed','occasional_table','rug'}
    role=role if role in roles else {'occasional_tables':'occasional_table','dining_tables':'dining','sleeping':'bed'}.get(role,'other')
    mode={'floor':'floor','support':'surface','wall':'wall','ceiling':'ceiling'}.get(mount,'host')
    relation={'floor':'floor','surface':'on_top','wall':'wall','ceiling':'ceiling','host':'attach_to'}[mode]
    raw=original['mount'];description=raw.get('anchor') or raw.get('description') or mount
    lo,hi=m['bbox_cm']
    meta={'role':role,'mount':mode,'bbox_cm':{'min':lo,'max':hi,'size':[round(y-x,5) for x,y in zip(lo,hi)]},'clearance_cm':m['clearance_cm'],'support_surfaces':[],'description':description}
    return meta,[{'relation':relation,'description':description}]

