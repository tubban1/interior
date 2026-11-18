"""S0/S1 slot 73 humidifier/evaporative; authored parametric Form with actual functional topology.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_64_73): one
rounded tower of constant footprint with tank, louvred intakes, outlet grille and control strip.

2026-11-18 repair r10 (review: read as a dehumidifier of two stacked boxes; no visible water
tank or wick; painted-on louvre and grille stripes; flat control panel; a sharp seam with no
handle or latch; a thin dark plinth plate): rebuilt so the function is visible.
- A rounded base basin in the body finish carries a translucent blue-tinted water tank (the
  reservoir) through which the water level and a cylindrical evaporative wick standing in the
  water are seen.
- The upper fan housing is one hollow lofted shell: its top is a real opening with a recessed
  dark fan deck and fan hub, crossed by raised outlet slats, so the grille reads as cut through.
- Two side latches bridge the tank seam, a dark finger grip sits under the housing front edge,
  and the top-front control panel is gloss black glass with a teal display, a brushed rotary
  dial and two buttons. Front faces -Y; all parts stay in the declared bbox.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items import _win_batch_64_73 as base
from interior_engine.catalog.items.tableware import material_variant,clear_glass
from interior_engine.catalog.registry import number,choice


def _rr(hx,hy,rc,z,cx=0.0,cy=0.0,m=6):
    """Counter-clockwise rounded rectangle loop (cm)."""
    rc=max(.05,min(rc,hx-.02,hy-.02));pts=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        ox,oy=cx+sx*(hx-rc),cy+sy*(hy-rc)
        for i in range(m+1):
            a=math.pi/2*(q+i/m)
            pts.append((ox+rc*math.cos(a),oy+rc*math.sin(a),z))
    return pts


def _loft(parent,part,loops,material):
    """Skin consecutive loops (same point count) like lamp.lathe; a 3-tuple is a pole. Loops run
    bottom -> outward -> up -> inward (-> down into an opening) for outward normals. Faces in one
    plane z=const are flat shaded, the others smooth. material: name or bpy material."""
    V=[];R=[]
    for L in loops:
        if isinstance(L,tuple):
            R.append([len(V)]);V.append(tuple(c/100 for c in L))
        else:
            R.append(list(range(len(V),len(V)+len(L))));V+=[tuple(c/100 for c in p) for p in L]
    F=[]
    for a,b in zip(R,R[1:]):
        n=max(len(a),len(b))
        if len(a)==1:F+=[(a[0],b[(k+1)%n],b[k]) for k in range(n)]
        elif len(b)==1:F+=[(a[k],a[(k+1)%n],b[0]) for k in range(n)]
        else:F+=[(a[k],a[(k+1)%n],b[(k+1)%n],b[k]) for k in range(n)]
    me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    for poly in me.polygons:
        zs=[me.vertices[i].co.z for i in poly.vertices]
        poly.use_smooth=(max(zs)-min(zs))>1e-7
    me.materials.append(material if isinstance(material,bpy.types.Material) else create(material))
    return ob


def _box(o,n,s,c,m,bev=1.0,seg=3):
    return cube(o,n,s,c,m,bevel_mm=bev,segments=seg)


def generate(params):
    p=params
    o=root("humidifier_evaporative");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    hx,hy=w/2,d/2;rc=min(4.5,hy*.35)
    tank_glass=clear_glass("humidifier_tank_r10",color="#8DB9CC",alpha=.34,rough=.06)
    water=clear_glass("humidifier_water_r10",color="#5E9FBF",alpha=.5,rough=.03)
    material_variant("glass_opal","humidifier_display_r10",color="#7FD3C6",rough=.15)
    # --- base basin in the body finish (rounded foot, shallow recess for the tank)
    zb=6.5
    _loft(o,"base_basin",[(0.0,0.0,0.0),_rr(hx-1.6,hy-1.6,rc-1.6,0.0),_rr(hx-.6,hy-.6,rc-.6,.35),
          _rr(hx,hy,rc,1.4),_rr(hx,hy,rc,zb-.4),_rr(hx-.25,hy-.25,rc-.25,zb),(0.0,0.0,zb)],m)
    # --- translucent water tank, slightly inset between basin and housing
    tz0,tz1=zb-.1,h*.5
    ti=.5
    _loft(o,"water_tank",[(0.0,0.0,tz0),_rr(hx-ti-.4,hy-ti-.4,rc-ti-.4,tz0),_rr(hx-ti,hy-ti,rc-ti,tz0+.4),
          _rr(hx-ti,hy-ti,rc-ti,tz1-.2),_rr(hx-ti-.3,hy-ti-.3,rc-ti-.3,tz1),(0.0,0.0,tz1)],tank_glass)
    wz1=tz0+(tz1-tz0)*.5
    _loft(o,"water",[(0.0,0.0,tz0+.45),_rr(hx-ti-.5,hy-ti-.5,rc-ti-.5,tz0+.45),
          _rr(hx-ti-.5,hy-ti-.5,rc-ti-.5,wz1),(0.0,0.0,wz1)],water)
    # cylindrical evaporative wick standing in the water, dark end caps
    rw=min(hx,hy)*.55
    cylinder(o,"wick_bottom_cap",rw+.4,.8,(0,0,tz0+.5),"ceramic_charcoal",72,2)
    cylinder(o,"evaporative_wick",rw,tz1-tz0-1.8,(0,0,(tz0+tz1)/2-.1),"linen_oat",72,1)
    cylinder(o,"wick_top_cap",rw+.4,.8,(0,0,tz1-.75),"ceramic_charcoal",72,2)
    # --- upper fan housing: hollow shell with a real top opening
    hz0=tz1-.2;zt=h-.8
    ohx,ohy0,ohy1=hx-3.0,-hy+8.5,hy-3.0
    ohy=(ohy1-ohy0)/2;ocy=(ohy0+ohy1)/2;orc=2.0;od=3.2
    _loft(o,"fan_housing",[(0.0,0.0,hz0),_rr(hx-1.0,hy-1.0,rc-1.0,hz0),_rr(hx-.3,hy-.3,rc-.3,hz0+.25),
          _rr(hx,hy,rc,hz0+1.2),_rr(hx,hy,rc,zt-1.3),_rr(hx-.3,hy-.3,rc-.3,zt-.3),
          _rr(hx-1.1,hy-1.1,rc-1.1,zt),_rr(ohx+.3,ohy+.3,orc+.3,zt,0.0,ocy),
          _rr(ohx,ohy,orc,zt-.3,0.0,ocy),_rr(ohx,ohy,orc,zt-od,0.0,ocy),(0.0,ocy,zt-od)],m)
    _box(o,"fan_deck",(2*ohx-.4,2*ohy-.4,.4),(0,ocy,zt-od+.25),"ceramic_charcoal",1)
    cylinder(o,"fan_hub",3.0,.6,(0,ocy,zt-od+.7),"metal_dark",48,1.5)
    ns=int((2*ohy-1.4)/2.0)+1
    for i in range(ns):
        y=ocy-ohy+.9+i*(2*ohy-1.8)/(ns-1)
        _box(o,"outlet_slat_%02d"%i,(2*ohx+.6,.8,1.6),(0,y,zt-.95),m,.8)
    # --- latches bridging the tank seam, finger grip under the housing front
    for s in (-1,1):
        _box(o,"tank_latch_"+("l" if s<0 else "r"),(.8,6.0,4.0),(s*(hx-.45),0,hz0+.6),"ceramic_charcoal",2.5)
    _box(o,"housing_finger_grip",(w*.32,.8,1.2),(0,-hy+.45,hz0+.7),"ceramic_charcoal",3)
    # --- top-front control panel: black glass, display, rotary dial, two buttons
    cy=(-hy+1.1+ohy0-.3)/2
    _box(o,"control_panel_glass",(w*.56,ohy0-.3-(-hy+1.1)-.3,.45),(0,cy,zt+.12),"glass_ceramic_black",1.5)
    _box(o,"display_window",(w*.13,1.9,.2),(-w*.17,cy,zt+.42),"humidifier_display_r10",.6)
    cylinder(o,"rotary_dial",1.4,.75,(w*.03,cy,h-.375),"metal_light",48,1.2)
    for i in range(2):
        cylinder(o,"control_button_%d"%i,.55,.32,(w*.14+i*w*.07,cy,zt+.4),"metal_light",24,.8)
    return base.metadata(o,w,d,h,None,components={"principle":"fan draws room air over the wet wick standing in the tank and blows it out of the top grille",
        "water_tank":"translucent lower reservoir with visible water and cylindrical wick, latched to the fan housing",
        "controls":"top-front glass panel with display, rotary dial and 2 buttons"})


def install(register):
    w,d,h,material=35,28,62,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,base.FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"humidifier/evaporative: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("humidifier","evaporative",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
