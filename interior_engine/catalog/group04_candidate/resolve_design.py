from math import isfinite,hypot

def resolve(n,params,edits):
    if edits.keys()-params.keys():raise ValueError('unknown_key')
    v={k:s['default'] for k,s in params.items()};v.update(edits)
    for k,s in params.items():
        a=v[k]
        if s['type']=='string':
            if type(a) is not str or a not in s['enum']:raise ValueError(k)
        else:
            if type(a) not in (float,int) or not isfinite(a) or not s['minimum']<=a<=s['maximum']:raise ValueError(k)
            if s['type']=='integer' and type(a) is not int:raise ValueError(k)
    if n==106:
        if {'height_cm','work_surface_height_cm'}<=edits.keys() and edits['height_cm']!=edits['work_surface_height_cm']:raise ValueError('worktop height conflict')
        v['work_surface_height_cm']=v['height_cm']=edits.get('work_surface_height_cm',v['height_cm'])
    w,d,h=[v[k+'_cm'] for k in ('width','depth','height')]
    bays,shelves=v.get('module_count'),v.get('shelf_count')
    def require(ok,reason):
        if not ok:raise ValueError(reason)
    wall=n==104
    result={'bbox_cm':[[-w/2,-d if wall else -d/2,0],[w/2,0 if wall else d/2,h]],'material':{params['front_material_ref']['slot_targets'][0]:v['front_material_ref']},'supports':{},'clearance_cm':{},'parts':{}}
    p,s,c=result['parts'],result['supports'],result['clearance_cm']
    if n==102:
        g=v['module_spacing_cm'];clear=(w-(bays-1)*g)/bays-6;pitch=(h-21)/shelves;require(clear>=50 and pitch>=42,'insufficient luggage opening')
        pp=w/bays if bays==1 else (w+g)/bays
        p.update(bay_centres_cm=[round((j-(bays-1)/2)*pp,3) for j in range(bays)],deck_count=bays*shelves)
        s['luggage_decks']={'clear_width_cm':clear,'usable_depth_cm':d-7,'top_z_cm':[12+j*pitch for j in range(shelves)]};c.update(front_loading=65,rear_fixing=6)
    elif n==103:
        # .55 admits the whole declared envelope (tallest 6.4 cm on the narrowest 12 cm base = .53); the
        # body is one low solid chassis on four corner feet, so that proportion is still stable.
        require(h/w<=.55,'desk base disproportionate to reader height')
        p.update(card_reader_face_cm=[w-2.4,d-2],card_alignment_recess_cm=[8.8,5.7,.12],cable_exit_local_cm=[0,d/2,1.1])
        s['feet']={'type':'countertop-contact','foot_centres_xy_cm':[[x*(w/2-.8),y*(d/2-.8)] for x in (-1,1) for y in (-1,1)]};c.update(front_card_access=12,rear_cable=5)
    elif n==104:
        col=(w-3-(bays-1)*1.2)/bays;row=(h-3-(shelves-1)*1.2)/shelves
        require(col>=8.2 and row>=9.5,'cubby clear aperture too small')
        p.update(cubby_grid=[bays,shelves],rear_rail_hole_x_cm=[-w*.32,w*.32])
        s['key_cubbies']={'opening_cm':[col,d-1.5,row],'bottoms_z_cm':[1.5+j*(row+1.2) for j in range(shelves)]}
        c.update(front_service=v['front_clearance_cm'],mount_top_access=5)
    elif n==105:
        clear=(w-12-(bays-1)*1.2)/bays;require(clear>=52,'seat bay too narrow')
        p.update(joiners=bays-1,back_top_cm=h,back_depth_cm=d*.21)
        s['seat_modules']={'count':bays,'clear_width_cm':clear,'usable_depth_cm':d*.68,'unloaded_top_cm':43};c.update(front_approach=65,end_access=15)
    elif n==106:
        p.update(top_thickness_cm=3.6,lower_shelf_count=shelves,trestle_centres_cm=[-w*.32,w*.32])
        s['top']={'usable_xy_cm':[w-2,d-2],'z_cm':h}
        if shelves:s['lower_shelf']={'usable_xy_cm':[w*.70,d*.73],'z_cm':13,'clear_height_cm':h-3.6-13}
        c.update(front_access=v['front_clearance_cm'])
    elif n==107:
        # 2.25 admits the whole declared envelope (116 cm on a 52 x 46 cm base = 2.23); the plinth is a
        # plain closed box on a recessed base, built the same way at that slenderness.
        require(h<=2.25*max(w,d),'plinth proportions exceed selected freestanding design')
        p.update(stone_return_cm=1.6,recessed_base_cm=[w-6,d-6,5],corner_mitre_deg=45)
        s['display_top']={'top_cm':h,'usable_xy_cm':[w-2,d-2]};c.update(view_front=65,maintenance_rear=10)
    elif n==108:
        sh,sd=v['seat_height_cm'],v['seat_depth_cm'];require(h-sh>=30 and d-sd>=8,'backrest or rear frame lacks allowance')
        p.update(back_rise_cm=h-sh,trestle_centres_x_cm=[-w/2+6+j*(w-12)/bays for j in range(bays+1)])
        s['seat']={'top_cm':sh,'usable_width_cm':w-8,'usable_depth_cm':sd};c.update(front_seating=65,back_to_column=6)
    else:
        diam,count=v['wheel_diameter_cm'],v['wheel_count'];require(count in (4,6),'paired castors require four or six')
        require(count!=6 or w>=(120 if n==109 else 90),'base too short for optional six wheels')
        inset=diam/2+3;xs=[-w/2+inset,w/2-inset]
        if count==6:xs.insert(1,0)
        p['wheel_centres_cm']=[[x,y,diam/2] for x in xs for y in (-d/2+inset,d/2-inset)];p['wheel_radius_cm']=diam/2
        deck=diam+6;c.update(handle_push=65,front_access=55,turn_sweep_radius=hypot(w,d)/2)
        if n==109:
            bw=(w-26-6-1.5*(bays-1))/bays;pitch=(h-deck-8-shelves*1.6)/(shelves+1)
            require(bw>=25 and pitch>=18,'service cubby aperture too small')
            p.update(bag_end_bay_width_cm=26,cabinet_bays=bays,shelves_total=shelves*bays)
            s['supply_shelves']={'clear_opening_cm':[bw,d-6,pitch],'z_cm':[deck+(j+1)*(pitch+1.6) for j in range(shelves)]}
        else:
            opening=(w-8-2*(bays-1))/bays;require(opening>=34,'liner opening too narrow')
            p.update(liner_count=bays,liner_internal_cm=[opening,d-8,h-deck-8],rim_z_cm=h-3)
            s['bag_bottom']={'tray_top_z_cm':deck,'clear_xy_cm':[w-7,d-7]};c['top_loading']=35
    return result
