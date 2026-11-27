"""Hand-thrown ceramic table carafe: hollow belly, narrow pouring neck, flared rim,
integral curved handle and a modeled directional pouring spout. Not liquid-safe certified.
"""
import math
from interior_engine.catalog.modeling import root, line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items.lamp import lathe,ring
from interior_engine.catalog.items._casework import set_dynamic

BODY=("ceramic_sage","terracotta","marble_white","stone_light")
ACCENT=("brass","oak","dark_wood")

def _catmull(pts,per=8):
    """Smooth 3D Catmull-Rom through the control points (form QA r2: the handle was a
    faceted 7-point polyline)."""
    P=[pts[0]]+list(pts)+[pts[-1]];out=[]
    for k in range(len(pts)-1):
        p0,p1,p2,p3=P[k],P[k+1],P[k+2],P[k+3]
        for i in range(per):
            t=i/per
            out.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t
                                 +(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(3)))
    out.append(tuple(pts[-1]));return out

def _pull_spout(ob,h,reach=1.4,lift=.5):
    """Pull the thrown rim outward/upward on the -Y side into a pinched pouring lip, the way a
    potter forms a spout: the vessel shell and the rolled rim get the same displacement, so the
    spout is one continuous lip instead of a separate tab."""
    for v in ob.data.vertices:
        x,y,z=(c*100 for c in v.co)
        rr=math.hypot(x,y)
        if rr<1e-6:continue
        d=math.atan2(y,x)+math.pi/2
        d=math.atan2(math.sin(d),math.cos(d))
        wa=max(0.0,math.cos(d))**8
        wz=min(1.0,max(0.0,(z-h*.86)/(h*.11)))**2
        k=wa*wz
        if k<=0:continue
        s=(rr+reach*k)/rr
        v.co=(x*s/100,y*s/100,(z+lift*k)/100)
    ob.data.update()

def ceramic(p):
    r=root("carafe_ceramic")
    h=float(p["height"]);diam=float(p["diameter"]);neck=float(p["neck_diameter"])
    wall=float(p["wall_thickness"]);handle_gap=float(p["handle_projection"])
    mat=p["body"];accent=p["accent"]
    R=diam/2;rn=neck/2
    # Closed section creates a hollow ceramic vessel: exterior bottom -> shoulder
    # -> flared lip -> interior neck -> interior belly -> inner base.
    # Form QA r2: foot ring now stands on z=0 (was floating at 0.65 cm).
    profile=[(0,0),(R*.65,0),(R*.81,.55),(R*.96,h*.16),
      (R,h*.36),(R*.94,h*.52),(R*.76,h*.67),(rn,h*.79),
      (rn*.96,h*.94),(rn*1.17,h),(rn*1.17-wall,h),
      (rn-wall,h*.94),(rn-wall,h*.79),(R*.76-wall,h*.67),
      (R*.94-wall,h*.52),(R-wall,h*.36),(R*.96-wall,h*.16),
      (R*.81-wall,2.0),(0,2.0)]
    # 2026-11-17 repair (belly read as flat polygonal planes): the 8-point outer and inner
    # walls are resampled as smooth Catmull-Rom curves before revolving.
    def smooth(seq,per=6):
        return [(a,b) for a,b,_ in _catmull([(a,b,0.0) for a,b in seq],per)]
    profile=profile[:2]+smooth(profile[2:10])+smooth(profile[10:18])+profile[18:]
    vessel=lathe(r,"hollow_ceramic_vessel",profile,mat,128)
    # A flared rolled lip is separately modeled, not a filled top cap.
    rim=ring(r,"rolled_pouring_rim",rn*1.17-wall*.55,h-.3,wall*.48,mat,96)
    _pull_spout(vessel,h);_pull_spout(rim,h)
    # Handle curves from upper shoulder to lower belly at the back (+Y).
    y=R*.73
    pts=[(0,y,h*.66),(0,R+handle_gap*.35,h*.70),
      (0,R+handle_gap,h*.59),(0,R+handle_gap*1.10,h*.45),
      (0,R+handle_gap*.86,h*.34),(0,R+handle_gap*.42,h*.30),
      (0,R*.90,h*.30)]  # 2026-11-17: lower end runs straight into the belly, no curl
    line(r,"ceramic_handle_arc",_catmull(pts),wall*12,mat)
    # Separate accent band hugging the foot just above the floor contact.
    ring(r,"decorative_foot_band",R*.75-.05,.3,.22,accent,72)
    set_dynamic(r,component_rules={
      "fixed_parts":["decorative_foot_band"],
      "regenerated_parts":["hollow_ceramic_vessel","rolled_pouring_rim","ceramic_handle_arc"],
      "material_slots":{"ceramic_body":"ceramic","foot_band":"accent"},
      "anchor_rules":{"surface_contact":[0,0,0],"vessel_axis":[0,0,h/2],
                      "pour_direction":[0,-1,0],"handle_grip":[0,R+handle_gap,h*.45],
                      "watertightness_verified":False,"food_contact_certified":False}})
    return r

def install(register):
    p={"height":number("height",25,18,34,"Total carafe height"),
       "diameter":number("diameter",15,12,20,"Widest vessel body diameter"),
       "neck_diameter":number("neck_diameter",7.5,5.5,9.5,"Opening neck diameter"),
       "wall_thickness":number("wall_thickness",.55,.4,.8,"Ceramic shell wall thickness"),
       "handle_projection":number("handle_projection",5,3.5,7,"Handle extends beyond body radius"),
       "body":choice("ceramic_sage",BODY,"Hand-thrown glazed body material"),
       "accent":choice("brass",ACCENT,"Decorative separate foot band")}
    md={"bbox_cm":{"min":[-7.5,-7.5,0],"max":[7.5,13.6,25.5],"size":[15,21.1,25.5]},
        "mount":"surface","role":"tableware","clearance_cm":{"front":8,"side":8,"behind":8},
        "support_surfaces":[],
        "description":"Hollow ceramic carafe with flared mouth, pulled pinched pouring lip, smooth curved handle and raised foot ring; decorative only, food safety and watertightness not certified."}
    register("carafe","ceramic",ceramic,p,md,[
      {"relation":"on","description":"Stable flat shelf or dining surface; allow handle reach.","room_functions":["dining","kitchen","living"]},
      {"relation":"near","description":"Do not use as certified food-contact or watertight container."}],
      catalog_label_params=["height","diameter","body"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_glass(params):
    return _group05_create(361, params)
