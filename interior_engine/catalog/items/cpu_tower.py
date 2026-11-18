"""Independent S1 parametric form cpu_tower/full, Windows slots 111-120.

2026-11-14 form QA round 2: standalone generator (no longer forwards to the shared batch
builder). 2026-11-17 repair r3: a chassis of separate matte powder-coated panels (bottom rail,
tray section, vented left side panel, top panel with a raised slotted dust filter, rear plate with
thumbscrews) joined by real shadow seams and with no coplanar overlaps (the old top vent z-fought
the top plate); a flush front panel in the requested finish (oak by default) with a framed vent of
vertical slats over a dark mesh and a top I/O strip; a tempered-glass RIGHT (+X) side panel with a
black frit border and an all-black build behind it (motherboard, GPU with three fans, tower CPU
cooler, RAM, PSU shroud); a rear face with I/O shield, exhaust fan grille, expansion slot covers
and PSU fan grille. Front faces -Y. All parts inside the declared bbox. Visual reference only.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_batch_111_120 as base
from interior_engine.catalog.items._win_batch_64_73 import torus
from interior_engine.catalog.items.tableware import material_variant,clear_glass

CH="vinyl_charcoal"                     # matte powder-coated steel: every chassis panel, top included


def _box(o,n,size,center,mat,bev=1.0):
    return cube(o,n,size,center,mat,bevel_mm=bev)


def _cyl_y(o,n,r,t,c,mat,verts=40):
    ob=cylinder(o,n,r,t,c,mat,vertices=verts,bevel_mm=.5)
    ob.rotation_euler[0]=math.pi/2
    return ob


def _cyl_x(o,n,r,t,c,mat,verts=40):
    ob=cylinder(o,n,r,t,c,mat,vertices=verts,bevel_mm=.5)
    ob.rotation_euler[1]=math.pi/2
    return ob


def _ring_y(o,n,r,t,c,mat):
    ob=torus(o,n,r,t,c,mat,axis="y")
    return ob


def _ring_x(o,n,r,t,c,mat):
    ob=torus(o,n,r,t,c,mat)
    ob.rotation_euler[1]=math.pi/2
    return ob


def _span(o,n,x0,x1,y0,y1,z0,z1,mat,bev=1.0):
    """Box from explicit min/max extents (cm)."""
    return _box(o,n,(x1-x0,y1-y0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),mat,bev)


def _bez(p0,p1,p2,p3,n=14):
    """Sampled cubic Bezier (cable run)."""
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e for a,b,c,e in zip(p0,p1,p2,p3))
            for t in (k/n for k in range(n+1))]


def _fan(o,n,c,axis,sgn,r,blades=7):
    """Fan face on a surface through c whose outward normal is sgn*axis ("x" or "y"): dark well
    disc, thin bright rim, gunmetal hub and flat charcoal blades, each layer standing on the one below."""
    i="xyz".index(axis)
    def at(off):
        q=list(c);q[i]+=sgn*off;return tuple(q)
    disc=_cyl_x if axis=="x" else _cyl_y
    ring=_ring_x if axis=="x" else _ring_y
    disc(o,n+"_well",r+.2,.3,at(.05),"display_gloss_black",48)
    ring(o,n+"_rim",r,.22,at(.3),"stainless")
    disc(o,n+"_hub",r*.33,.6,at(.38),"metal_dark",24)
    q=at(.32);rr=r*.6
    for k in range(blades):
        a=2*math.pi*k/blades
        if axis=="x":
            b=cube(o,"%s_blade_%d"%(n,k),(.2,r*.6,r*.36),(q[0],q[1]+rr*math.cos(a),q[2]+rr*math.sin(a)),CH,bevel_mm=.5)
            b.rotation_euler[0]=a
        else:
            b=cube(o,"%s_blade_%d"%(n,k),(r*.6,.2,r*.36),(q[0]+rr*math.cos(a),q[1],q[2]+rr*math.sin(a)),CH,bevel_mm=.5)
            b.rotation_euler[1]=-a


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("cpu_tower_full")
    ft=1.5
    for sx in (-1,1):
        for sy in (-1,1):
            _box(o,"rubber_foot_%s_%s"%("l" if sx<0 else "r","f" if sy<0 else "b"),(3.0,5.0,ft+.2),(sx*(w/2-2.5),sy*(d/2-5.0),(ft+.2)/2),"rubber_black",.8)
    z0=ft;H=h-ft
    # 2026-11-17 repair r5 (thin flush front strip): the front is a 3 cm deep solid fascia with
    # recessed slats, separated from the chassis by a dark 0.4 cm shadow reveal.
    fp=3.0                              # front panel thickness
    yfp=-d/2+.3                         # front panel face (buttons proud to -d/2)
    ypb=yfp+fp                          # front panel back
    yc0=ypb+.4                          # chassis front (behind the shadow reveal)
    yr=d/2-.3                           # rear plate face (ports proud to d/2)
    cl=yr-yc0
    # 2026-11-17 repair r3 (z-fighting top vent / glass streaks, featureless black slab, glass not
    # visible from the right, two-tone top): the chassis is rebuilt from separate matte powder-coated
    # panels (one material everywhere, no coplanar overlaps), with the tempered-glass panel on the
    # RIGHT (+X) side so front-right views show the build. Every panel meets its neighbour with a
    # real 0.5-1 mm shadow seam; thumbscrews, a side vent strip and a slotted top filter give detail.
    xg=w/2-.5                           # glass inner face; cavity runs from the tray to here
    xm=w/2-w*.48                        # motherboard tray plane (cavity side faces +X)
    psu_h=H*.20
    _span(o,"bottom_rail",-w/2+.05,w/2-.05,yc0,yr-.05,z0,z0+.6,CH,1.5)
    _span(o,"chassis_tray_section",-w/2+.6,xm,yc0,yr-.5,z0+.3,h-.6,CH,1.0)
    _span(o,"left_side_panel",-w/2+.2,-w/2+.65,yc0+.3,yr-.3,z0+.65,h-1.3,CH,2.0)
    _span(o,"front_shadow_reveal",-w/2+.6,w/2-.6,ypb-.05,yc0+.05,z0+.5,h-.6,"rubber_black",.5)
    # top panel in the roughest matte black so it does not pick up a pale grazing sheen
    _span(o,"top_panel",-w/2+.05,w/2-.05,yc0,yr-.05,h-1.2,h-.15,"rubber_black",3.0)
    _span(o,"psu_shroud",xm-.2,xg-.5,yc0,yr-.5,z0+.3,z0+psu_h,CH,1.5)
    _span(o,"rear_plate",-w/2+.3,w/2-.3,yr-1.0,yr,z0+.7,h-1.35,CH,1.5)
    # tempered glass side panel (0.4 cm) with a black ceramic frit border printed on its inside
    gz0=z0+.65;gz1=h-1.25
    # 2026-11-17 repair r9 (bright L-shaped bars behind the glass, unreadable gloss-black build,
    # glass opaque grey from above, featureless left panel): the panel is smoked ALPHA-BLENDED
    # glass, not refractive glass - the refracted view of a 10 cm deep cavity missed the parts
    # next to every occluder and filled those bands with the white studio (the "L bars"); a
    # blended pane shows exactly what is behind it from every angle. The build is re-finished
    # for contrast (matte PCB, aluminium heatsinks and cooler fins, steel-armoured slots, white
    # RAM light bars, charcoal graphics shroud with an accent bar) and the left steel panel gets
    # a stamped raised field with an intake grid and a rear pull grip.
    pane=_span(o,"glass_side_panel",xg,w/2-.1,yc0+.02,yr-.3,gz0,gz1,"glass",.5)
    pane.data.materials[0]=clear_glass("cpu_tower_smoke_glass_r9","#3A434B",.30,.04)
    fx0,fx1=xg-.3,xg-.02
    _span(o,"glass_frit_front",fx0,fx1,yc0+.02,yc0+1.4,gz0,gz1,"display_gloss_black",.3)
    _span(o,"glass_frit_rear",fx0,fx1,yr-1.6,yr-.3,gz0,gz1,"display_gloss_black",.3)
    _span(o,"glass_frit_top",fx0,fx1,yc0+1.4,yr-1.6,gz1-1.25,gz1,"display_gloss_black",.3)
    _span(o,"glass_frit_bottom",fx0,fx1,yc0+1.4,yr-1.6,gz0,gz0+1.25,"display_gloss_black",.3)
    # left panel: vent strip of dark slots near the front edge (0.15 cm proud of the panel face)
    for c,yy in enumerate((yc0+3.6,yc0+7.0)):
        for k in range(10):
            zz=h-6.0-k*1.2
            _span(o,"side_vent_slot_%d_%02d"%(c,k),-w/2+.05,-w/2+.3,yy-1.4,yy+1.4,zz-.22,zz+.22,"rubber_black",.4)
    # stamped raised field on the left steel panel with a GPU intake grid, and a rear pull grip
    ey0=yc0+11.0;ey1=yr-6.0;ez0=z0+6.0;ez1=h-7.0
    _span(o,"left_panel_raised_field",-w/2+.08,-w/2+.3,ey0,ey1,ez0,ez1,CH,2.5)
    ncol=3;colw=(ey1-ey0-4.0)/ncol;nrow=max(4,int((ez1-ez0)*.42/1.3))
    for c in range(ncol):
        yy=ey0+2.0+colw*(c+.5)
        for k in range(nrow):
            zz=ez0+2.5+k*1.3
            _span(o,"side_intake_slot_%d_%02d"%(c,k),-w/2+.02,-w/2+.2,yy-colw/2+.5,yy+colw/2-.5,zz-.24,zz+.24,"rubber_black",.4)
    _span(o,"left_panel_pull_grip",-w/2+.04,-w/2+.3,yr-3.3,yr-1.5,(z0+h)/2-4.5,(z0+h)/2+4.5,"rubber_black",1.5)
    # internals visible through the glass
    # 2026-11-17 repair r5 (interior read as a few floating grey blocks behind dark glass): a full
    # light-themed build that stays readable through tinted glass. Light grey tray liner, dark
    # ATX board with I/O cover, VRM heatsink, tower cooler (fin stack on copper heatpipes + fan),
    # four RAM sticks with light bars, 24-pin connector, a vertically mounted graphics card with
    # three fans facing the glass (backplate, heatsink, shroud, bracket into the rear plate,
    # support posts, riser ribbon, power plug and sleeved cables into a grommet), a stack of front
    # intake fans, a framed rear exhaust fan and a PSU shroud with label, accent and vent slots.
    # Every part is embedded 0.05 cm or more into the part that carries it.
    gi0=z0+psu_h;gi1=h-1.2
    cav_w=xg-xm-.4
    # 2026-11-17 repair r7 (pale internals read as fuzzy grey-white blobs through the glass, flat
    # grey PSU label): an all-black build. Every large part is matte black, gloss black or
    # gunmetal; the only bright parts are thin crisp ones (fan rims, copper heatpipes, cooler base,
    # I/O bracket, shroud accent line). The pale tray liner and the PSU label are gone.
    BK="rubber_black";GM="metal_dark";PCB="vinyl_charcoal";AL="metal_light"
    pcb=material_variant("vinyl_charcoal","cpu_tower_pcb_r9",ramp=("#20262A","#2C3338"),rough=.62)
    xl=xm+.15                           # liner face
    _span(o,"tray_liner",xm-.05,xl,yc0+.3,yr-.95,gi0-.05,gi1+.05,CH,.3)
    mb_len=min(24.4,cl*.56);mb_h=min(30.5,(gi1-gi0)*.78);ky=mb_len/24.4;kz=mb_h/30.5
    yb1=yr-1.3;yb0=yb1-mb_len;zt=gi1-1.5;zb_=zt-mb_h
    xb=xl+.3                            # board face
    _span(o,"motherboard",xl-.05,xb,yb0,yb1,zb_,zt,PCB,.3).data.materials[0]=pcb
    for k in range(3):
        zz=zb_+(8.6-k*3.6)*kz
        _span(o,"pcie_slot_%d"%k,xb-.05,xb+.75,yb0+9.6*ky,yb1-1.2*ky,zz-.38,zz+.38,AL if k!=1 else BK,.5)
    _span(o,"mb_io_cover",xb-.05,xb+min(3.4,cav_w*.3),yb1-3.6*ky,yb1-.15,zt-14*kz,zt-.8*kz,GM,3)
    _span(o,"mb_vrm_heatsink",xb-.05,xb+2.2,yb1-15.5*ky,yb1-4.4*ky,zt-3.4*kz,zt-.9*kz,AL,2)
    _span(o,"m2_heatsink",xb-.05,xb+.7,yb1-17*ky,yb1-9*ky,zb_+11.5*kz,zb_+13.7*kz,AL,1)
    _span(o,"chipset_heatsink",xb-.05,xb+1.0,yb0+2.5*ky,yb0+9*ky,zb_+3*kz,zb_+9.5*kz,AL,2)
    # tower CPU cooler
    cool_y=yb1-10.0*ky;cool_z=zt-9.5*kz
    chh=min(8.4,cav_w-1.7)              # cooler height above the board
    fw,fh=5.6*ky,10.0*kz
    _span(o,"cpu_cooler_base",xb-.05,xb+1.0,cool_y-2.2,cool_y+2.2,cool_z-2.2,cool_z+2.2,"stainless",1)
    nfin=max(6,int((chh-1.4)/.62))
    for k in range(nfin):
        x=xb+1.3+(chh-1.9)*k/(nfin-1)
        _span(o,"cpu_cooler_fin_%02d"%k,x,x+.16,cool_y-fw/2,cool_y+fw/2,cool_z-fh/2,cool_z+fh/2,AL,.3)
    for a_ in (-1,1):
        for b_ in (-1,1):
            _cyl_x(o,"cpu_heatpipe_%s%s"%("f" if a_<0 else "r","l" if b_<0 else "h"),.45,chh-1.1,
                   (xb+.8+(chh-1.1)/2,cool_y+a_*1.6*ky,cool_z+b_*2.6*kz),"brass",16)
    _span(o,"cpu_cooler_cap",xb+chh-.45,xb+chh,cool_y-fw/2-.15,cool_y+fw/2+.15,cool_z-fh/2-.15,cool_z+fh/2+.15,GM,2)
    cfy=cool_y-fw/2-2.5                 # cooler fan intake face
    _span(o,"cpu_cooler_fan",xb+1.2,xb+chh-.5,cfy,cool_y-fw/2+.02,cool_z-fh/2+.15,cool_z+fh/2-.15,BK,3)
    _fan(o,"cpu_cooler_fan_rotor",(xb+1.2+(chh-1.7)/2,cfy,cool_z),"y",-1,min(chh-1.7,fh-.3)/2-.8)
    # memory, 24-pin connector
    for k in range(4):
        y=cfy-(1.6+k*.95)*ky
        _span(o,"ram_stick_%d"%k,xb-.05,xb+3.0,y-.22,y+.22,cool_z-6.6*kz,cool_z+6.6*kz,GM,.3)
        _span(o,"ram_light_bar_%d"%k,xb+2.9,xb+3.5,y-.27,y+.27,cool_z-6.6*kz+.2,cool_z+6.6*kz-.2,"glass_opal",.5)
    _span(o,"atx_power_connector",xb-.05,xb+1.3,yb0+.3,yb0+1.4,cool_z-3.0*kz,cool_z+2.6*kz,BK,.5)
    # vertically mounted graphics card: fans face the glass
    gpu_len=min(30.0,cl*.68);gh=min(12.0,(gi1-gi0)*.31)
    gzc=gi0+(gi1-gi0)*.37;g1=yr-1.0;g0=g1-gpu_len
    gx0=xb+cav_w*.26;gt=min(5.0,cav_w*.48);gx1=gx0+gt
    _span(o,"gpu_backplate",gx0,gx0+.5,g0,g1-.1,gzc-gh/2,gzc+gh/2,GM,.8)
    _span(o,"gpu_heatsink",gx0+.4,gx0+gt*.45,g0+.5,g1-.4,gzc-gh/2+.35,gzc+gh/2-.35,GM,.3)
    _span(o,"gpu_shroud",gx0+gt*.42,gx1,g0,g1-.1,gzc-gh/2,gzc+gh/2,CH,4)
    _span(o,"gpu_shroud_accent",gx1-.1,gx1+.1,g0+1.0,g1-1.2,gzc+gh/2-.75,gzc+gh/2-.45,AL,.5)
    _span(o,"gpu_io_bracket",gx0,gx1,g1-.15,g1+.05,gzc-gh/2-.6,gzc+gh/2+.6,"stainless",.3)
    for k in range(3):
        _fan(o,"gpu_fan_%d"%k,(gx1,g0+gpu_len*(1/6+k/3),gzc),"x",1,min(gpu_len/6-.5,gh/2-1.0))
    for k,yy in enumerate((g0+3.0,g0+gpu_len*.6)):
        _span(o,"gpu_support_post_%d"%k,gx0+.6,gx1-.8,yy-.8,yy+.8,gi0-.05,gzc-gh/2+.05,BK,1)
    _span(o,"gpu_riser_cable",xl-.05,gx0+.6,g0+gpu_len*.62+1.2,g0+gpu_len*.62+7.0,gzc-gh/2-.3,gzc-gh/2+.05,"cable_dark",.5)
    ppx=gx0+gt*.5+.6;ppy=g0+4.3;ppz=gzc+gh/2
    _span(o,"gpu_power_plug",ppx-.6,ppx+.6,ppy-1.3,ppy+1.3,ppz-.1,ppz+.9,"cable_dark",.5)
    gy=yb0-2.4                          # cable grommet in the tray, in front of the board
    _span(o,"cable_grommet",xl-.05,xl+.25,gy-1.1,gy+1.1,cool_z-6.0,cool_z+3.0,"rubber_black",1)
    for k in range(2):
        ze=cool_z-3.4-k*1.1;yo=(k-.5)*.9
        line(o,"gpu_power_cable_%d"%k,_bez((ppx,ppy+yo,ppz+.8),(ppx,ppy+yo,ze),(xb+3.0,gy+yo*.6,ze),(xl+.05,gy+yo*.6,ze)),3.5,"cable_dark")
    line(o,"atx_power_cable",_bez((xb+1.2,yb0+.85,cool_z),(xb+3.6,yb0+.85,cool_z),(xb+3.6,gy,cool_z+1.2),(xl+.05,gy,cool_z+1.2)),5.5,"cable_dark")
    # front intake fans, standing on the shadow reveal behind the slatted front
    span_z=gi1-gi0;nfan=3 if span_z>=36 else 2
    fz=(span_z-.8)/nfan;fx0,fx1=xm+.6,xg-.7
    for k in range(nfan):
        zc_=gi0+.4+fz*(k+.5)
        _span(o,"front_fan_frame_%d"%k,fx0,fx1,yc0,yc0+2.6,zc_-fz/2+.15,zc_+fz/2-.15,BK,3)
        _fan(o,"front_fan_%d"%k,((fx0+fx1)/2,yc0+2.6,zc_),"y",1,min(fx1-fx0,fz-.3)/2-.8)
    # PSU shroud: accent line, top vent slots
    _span(o,"psu_shroud_accent",xg-.55,xg-.4,yc0+3.0,yr-16.0,z0+psu_h-1.5,z0+psu_h-1.1,"metal_light",.3)
    for k in range(6):
        yy=yc0+7.0+k*1.4
        _span(o,"psu_shroud_vent_%d"%k,(xm+xg)/2-2.2,(xm+xg)/2+3.0,yy-.3,yy+.3,z0+psu_h-.08,z0+psu_h+.1,"rubber_black",.3)
    shield_w=cav_w*.38
    shield_x=xm+shield_w/2+.2
    ex=(xg+xm+shield_w+.2)/2
    er=max(2.0,min(5.0,(cav_w-shield_w)/2-.5,xg-.9-ex))
    _span(o,"rear_fan_frame",ex-er-.3,ex+er+.3,yr-3.5,yr-.95,cool_z-er-.3,cool_z+er+.3,BK,3)
    _fan(o,"rear_exhaust_fan",(ex,yr-3.5,cool_z),"y",-1,er-.35)
    # flush front panel: frame + vertical slats over dark mesh + top I/O strip
    io_h=min(5.0,H*.10)
    vz0=z0+3.0;vz1=h-io_h-1.5
    fpy=yfp+fp/2
    _box(o,"front_panel_top_rail",(w,fp,h-vz1),(0,fpy,(vz1+h)/2),m,1.5)
    _box(o,"front_panel_bottom_rail",(w,fp,vz0-z0),(0,fpy,(z0+vz0)/2),m,1.5)
    for s in (-1,1):
        _box(o,"front_panel_stile_%s"%("l" if s<0 else "r"),(2.0,fp,vz1-vz0),(s*(w/2-1.0),fpy,(vz0+vz1)/2),m,1.5)
    _box(o,"front_vent_mesh",(w-4.0+.2,.4,vz1-vz0+.2),(0,yfp+fp-.2,(vz0+vz1)/2),"cable_dark",.3)
    ns=max(5,int((w-4.0)/1.8))
    pitch=(w-4.0)/ns
    for i in range(ns):
        _box(o,"front_slat_%02d"%i,(pitch*.55,fp-.75,vz1-vz0),(-w/2+2.0+pitch*(i+.5),yfp+.4+(fp-.75)/2,(vz0+vz1)/2),m,.6)
    ioz=h-io_h/2-.5
    _cyl_y(o,"power_button",min(1.0,io_h*.25),.3,(w*.28,yfp-.15,ioz),"stainless",32)
    _ring_y(o,"power_button_ring",min(1.25,io_h*.30),.08,(w*.28,yfp-.04,ioz),"glass_opal")
    for k in range(2):
        _box(o,"front_usb_%d"%k,(1.3,.25,.5),(-w*.30+k*1.8,yfp-.12,ioz),"cable_dark",0)
    _cyl_y(o,"audio_jack",.3,.2,(w*.02,yfp-.1,ioz),"cable_dark",16)
    # slotted top dust filter: dark field (0.1 proud of the top panel), raised frame and slats
    # (0.05 / 0.08 cm higher) - distinct heights, no coplanar faces
    tx=w*.33;ty0=yc0+3.0;ty1=yr-4.0
    _span(o,"top_vent_field",-tx,tx,ty0,ty1,h-.35,h-.05,"rubber_black",.3)
    _span(o,"top_vent_frame_front",-tx-.8,tx+.8,ty0-.8,ty0+.1,h-.25,h,CH,.4)
    _span(o,"top_vent_frame_rear",-tx-.8,tx+.8,ty1-.1,ty1+.8,h-.25,h,CH,.4)
    for s in (-1,1):
        _span(o,"top_vent_frame_%s"%("l" if s<0 else "r"),min(s*(tx-.1),s*(tx+.8)),max(s*(tx-.1),s*(tx+.8)),ty0+.1,ty1-.1,h-.25,h,CH,.4)
    nsl=max(4,int((ty1-ty0-.6)/1.2))
    sp=(ty1-ty0)/nsl
    for k in range(nsl-1):
        yy=ty0+sp*(k+1)
        _span(o,"top_vent_slat_%02d"%k,-tx,tx,yy-.28,yy+.28,h-.12,h-.03,CH,.3)
    # rear: I/O shield, exhaust grille, slot covers, PSU grille, thumbscrews (proud by <=0.3 cm)
    ry=yr+.12
    _box(o,"rear_io_shield",(shield_w,.25,H*.26),(shield_x,ry,h-2.5-H*.13),"metal_light",.3)
    for k in range(6):
        _box(o,"rear_usb_%d"%k,(min(1.3,shield_w*.36),.25,.5),(shield_x+(k%2-.5)*shield_w*.46,ry+.05,h-4.0-(k//2)*2.0),"cable_dark",0)
    _ring_y(o,"rear_exhaust_grille",er,.25,(ex,yr+.04,cool_z),"metal_light")
    _cyl_y(o,"rear_exhaust_hub",er*.32,.25,(ex,ry,cool_z),"cable_dark",24)
    for k in range(7):
        _box(o,"expansion_slot_cover_%d"%k,(cav_w*.8,.25,1.1),((xg+.1+xm)/2,ry,z0+psu_h+3.0+k*1.6),"metal_light",.2)
    pr=min(4.0,psu_h*.38)
    _ring_y(o,"psu_fan_grille",pr,.25,(w*.18,yr+.04,z0+psu_h/2),"metal_light")
    _box(o,"psu_power_inlet",(2.8,.3,1.8),(-w*.26,ry,z0+psu_h/2),"cable_dark",.3)
    for sx in (-1,1):
        for zz in (z0+5.0,h-6.0):
            _cyl_y(o,"rear_thumbscrew_%s_%s"%("l" if sx<0 else "r","low" if zz<h/2 else "high"),.55,.35,(sx*(w/2-1.3),yr+.12,zz),"stainless",24)
    set_dynamic(o,component_rules={"topology":"full tower: powder-coated panel chassis on feet, 3 cm slatted front fascia with shadow reveal and top I/O, tempered glass right side with frit border over a full build (board, tower cooler, RAM, vertical graphics card with three fans, intake and exhaust fans, cables, PSU shroud), vented left panel, slotted top filter, rear I/O, grilles and thumbscrews",
                                   "material_slots":{"front_panel":m,"chassis":CH,"window":"glass"}},support_surfaces=[])
    return o


def install(register):
    w,d,h=23,49,52
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for cpu_tower/full; reference asset only, no safety certification."}
    register("cpu_tower","full",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
