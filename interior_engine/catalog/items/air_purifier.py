"""S0/S1 slot 64 air_purifier/box; authored parametric Form with actual functional topology.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_64_73.air_purifier). The front is now a closed, framed fabric pre-filter
behind horizontal louvre ribs, the housing is one soft-radiused shell, nothing protrudes
past the declared width/depth/height and the base is a recessed shadow plinth.
"""
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.registry import number,choice

# Same choices as the former shared builder (_win_batch_64_73.FINS); kept identical.
FINS=("lacquer_cream","lacquer_sage","metal_dark","stainless","oak","walnut","ceramic_charcoal")

def _box(o,n,size,center,mat,edge=1.2,seg=3):
    return cube(o,n,size,center,mat,bevel_mm=edge,segments=seg)

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("air_purifier_box")
    # Contrasting textile pre-filter: sage weave on light/wood cases, oat linen on dark/sage cases.
    fabric="linen_oat" if m in ("metal_dark","ceramic_charcoal","lacquer_sage") else "sofa_fabric"
    trim="ceramic_charcoal" if m!="ceramic_charcoal" else "metal_light"
    plinth=1.4                     # recessed shadow plinth height
    top=h-.6                       # housing top; the outlet grille sits flush up to h
    front=-d/2+1.0                 # housing front face; the grille panel fills the last 1 cm
    # Recessed dark plinth (shadow gap) carries the body; the body never touches z<0.
    _box(o,"recessed_plinth",(w-3,d-3,plinth),(0,0,plinth/2),trim,.6)
    # One continuous housing shell with generous real edge radii (no open frame).
    body_h=top-plinth
    _box(o,"housing_shell",(w,d-1.3,body_h),(0,.35,plinth+body_h/2),m,14,4)
    # Front intake: framed panel, fabric pre-filter, horizontal louvre ribs, all flush.
    gz0=plinth+h*.10;gz1=plinth+h*.78;gh=gz1-gz0;gw=w-6
    _box(o,"intake_bezel",(gw+2.4,.6,gh+2.4),(0,front-.3,(gz0+gz1)/2),m,2)
    _box(o,"fabric_prefilter",(gw,.5,gh),(0,front-.55,(gz0+gz1)/2),fabric,1.5)
    n=max(10,int(gh/2.6))
    for i in range(n):
        z=gz0+1.2+i*(gh-2.4)/(n-1)
        _box(o,"intake_louvre_%02d"%i,(gw-.6,.5,.55),(0,-d/2+.25,z),m,.2,2)
    for side,x in (("left",-gw/2-.3),("right",gw/2+.3)):
        _box(o,"louvre_stile_"+side,(.8,.6,gh),(x,-d/2+.3,(gz0+gz1)/2),m,.3,2)
    # Removable filter cartridge pull tab under the grille (finger recess, dark).
    _box(o,"filter_pull_recess",(w*.32,.5,1.4),(0,-d/2+.25,gz0-1.6),trim,.4)
    # Top: inset dark outlet field with flush louvre bars, control strip and carry slot.
    ox0=-d/2+7.5;ox1=d/2-3.5
    _box(o,"outlet_field",(w-7,ox1-ox0,.5),(0,(ox0+ox1)/2,top+.2),trim,.6)
    k=max(6,int((ox1-ox0)/2.2))
    for i in range(k):
        y=ox0+1+i*(ox1-ox0-2)/(k-1)
        _box(o,"outlet_louvre_%02d"%i,(w-8,.7,.45),(0,y,h-.25),m,.2,2)
    _box(o,"control_strip",(w*.52,3.2,.35),(0,-d/2+4.2,top+.15),trim,.5)
    _box(o,"status_display",(w*.16,1.6,.1),(-w*.12,-d/2+4.2,top+.38),"glass_opal",0)
    for i,x in enumerate((w*.06,w*.14,w*.22)):
        cylinder(o,"control_button_%d"%i,.65,.2,(x,-d/2+4.2,top+.42),"metal_light",vertices=20,bevel_mm=.3)
    # Rear: power inlet and a recessed carry handle slot (dark), both flush on the shell.
    _box(o,"rear_carry_slot",(w*.42,.3,2.2),(0,d/2-.16,top-6),trim,.6)
    cylinder(o,"power_inlet",1.1,.3,(w*.28,d/2-.16,plinth+6),trim,vertices=24,bevel_mm=.2).rotation_euler[0]=1.5707963
    set_dynamic(o,support_surfaces=[],component_rules={
        "removable":["fabric_prefilter"],"intake":"front grille with textile pre-filter",
        "exhaust":"top louvred outlet","material_slots":{"filter":fabric,"case":m}})
    return o

def install(register):
    w,d,h,material=34,27,64,"lacquer_cream"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"air_purifier/box: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("air_purifier","box",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
