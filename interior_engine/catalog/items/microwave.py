"""S1 slot 76: microwave/built_in, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to _win_batch_74_83).
A closed appliance housing inside a built-in trim kit. The front fascia is one plane: the
side-hinged door (frame + dark viewing window + handle) and the control panel sit flush,
side by side, inside the trim opening; nothing projects beyond the housing sides.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._casework import set_dynamic

MATS=("oak","walnut","stainless","lacquer_cream","lacquer_sage","metal_dark","metal_light","ceramic_charcoal")

def generate(p):
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("microwave_built_in")
    y0=-d/2
    tr=2.2          # trim-kit border width
    tt=1.4          # trim-kit depth
    # Closed housing (top, sides, back) directly behind the trim.
    cube(o,"appliance_housing",(w-1.0,d-tt,h-1.0),(0,y0+tt+(d-tt)/2,h/2),m,bevel_mm=2.0)
    # Built-in trim frame: four mitred bars around the opening.
    cube(o,"trim_left",(tr,tt,h),(-w/2+tr/2,y0+tt/2,h/2),m,bevel_mm=1.2)
    cube(o,"trim_right",(tr,tt,h),(w/2-tr/2,y0+tt/2,h/2),m,bevel_mm=1.2)
    cube(o,"trim_top",(w-2*tr+.1,tt,tr),(0,y0+tt/2,h-tr/2),m,bevel_mm=1.2)
    cube(o,"trim_bottom",(w-2*tr+.1,tt,tr+.8),(0,y0+tt/2,(tr+.8)/2),m,bevel_mm=1.2)
    for i in range(9):
        x=-w*.30+i*w*.075
        cube(o,"bottom_vent_slot_%d"%i,(w*.05,.2,.45),(x,y0-.05,(tr+.8)/2),"rubber_black",bevel_mm=.2)
    # Opening inside the trim; door and panel fill it with 3 mm shadow gaps, flush fronts.
    ox0,ox1=-w/2+tr+.3,w/2-tr-.3
    oz0,oz1=tr+.8+.3,h-tr-.3
    fy0=y0+.3; fy1=y0+tt+.4          # fascia front / back (touches the housing front)
    split=ox0+(ox1-ox0)*.76
    dw=split-.15-ox0; dh=oz1-oz0; dcx=ox0+dw/2; dcz=oz0+dh/2
    cube(o,"door_frame",(dw,fy1-fy0,dh),(dcx,(fy0+fy1)/2,dcz),m,bevel_mm=1.5)
    # Dark viewing window: inset glass with perforated screen behind (reads dark, slightly glossy).
    ww,wh=dw-7.5,dh-7.0
    wcx=dcx-1.6
    cube(o,"window_screen",(ww,.3,wh),(wcx,fy0+.05,dcz),"ceramic_charcoal",bevel_mm=1.0)
    cube(o,"window_gasket",(ww+.8,.15,wh+.8),(wcx,fy0+.025,dcz),"rubber_black",bevel_mm=.5)
    # Vertical bar handle along the latch side, on two short stand-offs.
    hx=split-2.6; hz0,hz1=oz0+dh*.18,oz1-dh*.18
    line(o,"door_handle",[(hx,fy0-2.0,hz0),(hx,fy0-2.0,hz1)],6.5,"stainless")
    for k,z in enumerate((hz0+1.0,hz1-1.0)):
        line(o,"handle_standoff_%d"%k,[(hx,fy0+.1,z),(hx,fy0-2.0,z)],4.0,"stainless")
    # Hinge-side knuckles (left), flush with the door edge.
    for k,z in enumerate((oz0+dh*.15,oz1-dh*.15)):
        cylinder(o,"door_hinge_%d"%k,.55,3.0,(ox0+.2,fy0+.6,z),"metal_dark",vertices=16,bevel_mm=.3)
    # Control panel: flush, same depth as the door, with display, keypad and rotary dial.
    pw=ox1-(split+.15); pcx=split+.15+pw/2
    cube(o,"control_panel",(pw,fy1-fy0,dh),(pcx,(fy0+fy1)/2,dcz),"ceramic_charcoal",bevel_mm=1.2)
    cube(o,"display_window",(pw*.72,.12,dh*.12),(pcx,fy0-.04,oz1-dh*.14),"rubber_black",bevel_mm=.3)
    cube(o,"display_digits",(pw*.40,.06,dh*.045),(pcx,fy0-.12,oz1-dh*.14),"bulb_opal",bevel_mm=0)
    bw,bh=pw*.30,dh*.065
    for r in range(4):
        for c_ in range(2):
            bx=pcx+(c_-.5)*pw*.38
            bz=oz1-dh*.30-r*dh*.095
            cube(o,"key_%d_%d"%(r,c_),(bw,.25,bh),(bx,fy0-.1,bz),"metal_light",bevel_mm=.4)
    dial=cylinder(o,"rotary_dial",min(pw*.30,3.0),1.4,(pcx,fy0-.6,oz0+dh*.20),"stainless",vertices=40,bevel_mm=.8)
    dial.rotation_euler[0]=math.pi/2
    set_dynamic(o,support_surfaces=[],component_rules={"installation":"cabinet cavity built-in with trim kit",
        "movable":"side-hinged front door","front":"flush door and control panel in one fascia plane",
        "material_slots":{"housing_and_door":m,"panel":"ceramic_charcoal","handle":"stainless"}})
    return o

def install(register):
    w,d,h=59,46,38
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"wall","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"microwave/built_in: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("microwave","built_in",generate,params,metadata,
        [{"relation":"wall","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
