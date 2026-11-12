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

def ceramic(p):
    r=root("carafe_ceramic")
    h=float(p["height"]);diam=float(p["diameter"]);neck=float(p["neck_diameter"])
    wall=float(p["wall_thickness"]);handle_gap=float(p["handle_projection"])
    mat=p["body"];accent=p["accent"]
    R=diam/2;rn=neck/2
    # Closed section creates a hollow ceramic vessel: exterior bottom -> shoulder
    # -> flared lip -> interior neck -> interior belly -> inner base.
    profile=[(0,.65),(R*.65,.65),(R*.81,1.2),(R*.96,h*.16),
      (R,h*.36),(R*.94,h*.52),(R*.76,h*.67),(rn,h*.79),
      (rn*.96,h*.94),(rn*1.17,h),(rn*1.17-wall,h),
      (rn-wall,h*.94),(rn-wall,h*.79),(R*.76-wall,h*.67),
      (R*.94-wall,h*.52),(R-wall,h*.36),(R*.96-wall,h*.16),
      (R*.81-wall,2.0),(0,2.0)]
    lathe(r,"hollow_ceramic_vessel",profile,mat,96)
    # A flared rolled lip is separately modeled, not a filled top cap.
    ring(r,"rolled_pouring_rim",rn*1.17-wall*.55,h-.3,wall*.48,mat,96)
    # Handle curves from upper shoulder to lower belly at the back (+Y).
    y=R*.73
    pts=[(0,y,h*.66),(0,R+handle_gap*.35,h*.70),
      (0,R+handle_gap,h*.59),(0,R+handle_gap*1.10,h*.45),
      (0,R+handle_gap*.88,h*.31),(0,R+handle_gap*.34,h*.25),
      (0,R*.93,h*.28)]
    line(r,"ceramic_handle_arc",pts,wall*12,mat)
    # Raised pour guide on front (-Y), an actual lip crest along local X.
    line(r,"directional_pour_lip",[(-rn*.55,-rn*1.14,h-.4),
      (0,-rn*1.32,h+.45),(rn*.55,-rn*1.14,h-.4)],wall*6,mat)
    ring(r,"decorative_foot_band",R*.74,1.0,.22,accent,72)
    set_dynamic(r,component_rules={
      "fixed_parts":["decorative_foot_band"],
      "regenerated_parts":["hollow_ceramic_vessel","rolled_pouring_rim","ceramic_handle_arc","directional_pour_lip"],
      "material_slots":{"ceramic_body":"ceramic","foot_band":"accent"},
      "anchor_rules":{"surface_contact":[0,0,.65],"vessel_axis":[0,0,h/2],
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
    md={"bbox_cm":{"min":[-7.5,-9.0,0],"max":[7.5,13.3,25.5],"size":[15,22.3,25.5]},
        "mount":"surface","role":"tableware","clearance_cm":{"front":8,"side":8,"behind":8},
        "support_surfaces":[],
        "description":"Hollow ceramic carafe with flared mouth, directional spout crest, curved separate handle and raised foot ring; decorative only, food safety and watertightness not certified."}
    register("carafe","ceramic",ceramic,p,md,[
      {"relation":"on","description":"Stable flat shelf or dining surface; allow handle reach.","room_functions":["dining","kitchen","living"]},
      {"relation":"near","description":"Do not use as certified food-contact or watertight container."}],
      catalog_label_params=["height","diameter","body"])
