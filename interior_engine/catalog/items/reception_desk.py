"""Office reception return counter: staff workstation, visitor ledge and accessible wing."""
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

def return_counter(p):
    # 2026-11-17 repair round 4 (reviewer: misaligned tops and panels, floating signing ledge and
    # stepped segments, detached return, loose low shelf, hidden dark legs).
    # One carcass with aligned edges: the left w*.27 is a lowered accessible section (signing
    # ledge over its own fascia and gable), a full-height partition ends the raised section, whose
    # fascia carries the high visitor ledge with a rear riser standing on the staff worktop. The
    # right gable runs the full L depth so the perpendicular return top continues the staff
    # worktop at the same height (one L surface) and ends on a return end panel; the low shelves
    # live in a closed pedestal at the return end. Recessed metal kick, metal reveal on the fascia.
    # Neighbouring parts overlap 0.05-0.2 cm so nothing floats and no faces sit back to back.
    ob=root("reception_desk_return_counter")
    w,d,h=p["width"],p["depth"],p["height"]
    ret=p["return_length"]; t=p["top_thickness"]
    body,top,metal=p["body"],p["top"],p["metal"]
    sh=p["signing_height"]
    X,Y=w/2,d/2
    yF=-Y+2                      # fascia front face (tops overhang 2 cm)
    xs=-X+w*.27                  # partition centre between lowered and raised sections
    zS=h-22                      # staff worktop / return top surface
    zL=h-t                       # high ledge underside
    zg=sh-t                      # signing ledge underside
    yL=-Y+d*.22                  # high ledge back edge
    yE=Y+ret-16                  # far end of the return
    # ---- lowered accessible section (public approach is -Y)
    cube(ob,"left_support_panel",(3,Y-yF,zg+.05),(-X+1.5,(yF+Y)/2,(zg+.05)/2),body,1)
    cube(ob,"accessible_signing_ledge",(xs+X,d,t),((-X+xs)/2,0,sh-t/2),top,2)
    cube(ob,"signing_fascia",(xs-1.3-(-X+2.8),3,zg+.05-6),((-X+2.8+xs-1.3)/2,yF+1.5,(6+zg+.05)/2),body,1.5)
    # ---- partition and right gable (full L depth)
    cube(ob,"signing_support",(3,Y-yF,zS-t+.05),(xs,(yF+Y)/2,(zS-t+.05)/2),body,1)
    cube(ob,"right_support_panel",(3,yE-yF,zS-t+.05),(X-1.5,(yF+yE)/2,(zS-t+.05)/2),body,1)
    for n,xx in (("signing_end_upstand",xs),("right_end_upstand",X-1.5)):
        cube(ob,n,(3,yL-.2-yF,zL+.05-(zS-t-.05)),(xx,(yF+yL-.2)/2,(zS-t-.05+zL+.05)/2),body,1)
    # ---- raised section: fascia, high visitor ledge on a rear riser, staff worktop
    cube(ob,"public_privacy_fascia",(X-2.8-(xs+1.3),3,zL+.05-6),((xs+1.3+X-2.8)/2,yF+1.5,(6+zL+.05)/2),body,1.5)
    cube(ob,"fascia_metal_reveal",(X-4-(xs+3),.7,1.6),((xs+3+X-4)/2,yF-.15,h*.55),metal,.3)
    cube(ob,"visitor_high_ledge",(X-(xs-1.5),yL+Y,t),((xs-1.5+X)/2,(-Y+yL)/2,h-t/2),top,3)
    cube(ob,"ledge_rear_riser",(X-2.8-(xs+1.3),2,zL+.05-(zS-.1)),((xs+1.3+X-2.8)/2,yL-1.2,(zS-.1+zL+.05)/2),body,1)
    cube(ob,"staff_keyboard_worktop",(X-(xs-1.5),Y-(yF+2.9),t),((xs-1.5+X)/2,(yF+2.9+Y)/2,zS-t/2),top,2)
    cube(ob,"public_kick_plate",(2*X-6,1.5,6.2),(0,yF+5.75,3.1),metal,.5)
    # ---- perpendicular return continuing the worktop, end panel and storage pedestal
    cube(ob,"perpendicular_staff_return",(54,yE-Y,t),(X-27,(Y+yE)/2,zS-t/2),top,2)
    cube(ob,"return_outer_support",(54-2.9,3,zS-t+.05),(X-54+(54-2.9)/2,yE-1.5,(zS-t+.05)/2),body,1)
    yp0=yE-45
    cube(ob,"return_pedestal_side",(3,yE-2.9-yp0,zS-t+.05),(X-52.5,(yp0+yE-2.9)/2,(zS-t+.05)/2),body,1)
    px0,px1=X-51.2,X-2.8
    cube(ob,"return_pedestal_plinth",(px1-px0-2,yE-3-(yp0+2),4.1),((px0+px1)/2,(yp0+2+yE-3)/2,2.05),metal,.5)
    cube(ob,"return_pedestal_deck",(px1-px0,yE-2.9-yp0,2),((px0+px1)/2,(yp0+yE-2.9)/2,5),body,1)
    for n,zz in (("return_low_storage_shelf",31.25),("return_upper_storage_shelf",57.25)):
        cube(ob,n,(px1-px0,yE-2.9-yp0,2.5),((px0+px1)/2,(yp0+yE-2.9)/2,zz),body,1)
    set_dynamic(ob,support_surfaces=[
      {"name":"visitor_ledge","kind":"work_surface","surface_height_cm":h,
       "size_cm":[round(X-(xs-1.5),2),round(yL+Y,2)],"center_cm":[round((xs-1.5+X)/2,2),round((-Y+yL)/2,2),h],"max_load_kg":15},
      {"name":"accessible_signing_ledge","kind":"work_surface","surface_height_cm":sh,
       "size_cm":[round(xs+X,2),d],"center_cm":[round((-X+xs)/2,2),0,sh],"max_load_kg":15},
      {"name":"staff_return","kind":"work_surface","surface_height_cm":zS,
       "size_cm":[54,round(yE-Y,2)],"center_cm":[X-27,round((Y+yE)/2,2),zS],"max_load_kg":35}],
      component_rules={"fixed_parts":["public_privacy_fascia","staff_keyboard_worktop",
        "perpendicular_staff_return","accessible_signing_ledge"],
        "material_slots":{"body":"casework","top":"work_surface","metal":"hardware"},
        "anchor_rules":{"floor_mounted":True,"accessible_compliance_certified":False},
        "stretch_zone":["visitor_high_ledge","staff_keyboard_worktop"]})
    return ob

def install(register):
    p={
      "width":number("width",210,175,280,"Overall public-facing width in cm"),
      "depth":number("depth",78,68,95,"Main counter depth in cm"),
      "height":number("height",108,100,116,"Raised visitor counter height in cm"),
      "return_length":number("return_length",100,80,135,"Perpendicular staff return depth in cm"),
      "signing_height":number("signing_height",76,72,82,"Lower visitor signing ledge height in cm"),
      "top_thickness":number("top_thickness",3,2.5,4.5,"Solid worktop thickness in cm"),
      "body":choice("walnut",("walnut","oak","lacquer_cream"),"Reception fascia finish"),
      "top":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Reception worktop finish"),
      "metal":choice("metal_dark",("metal_dark","metal_light"),"Structural metal finish")}
    metadata={"bbox_cm":{"min":[-105,-39,0],"max":[105,123,108],
      "size":[210,162,108]},"mount":"floor","role":"work",
      "clearance_cm":{"front":120,"behind":110,"left":90,"right":90},
      "support_surfaces":[],
      "description":"Office reception desk with raised visitor ledge over a privacy fascia, lowered accessible signing section, staff worktop continuing into a perpendicular return with an end storage pedestal; accessibility requires local validation."}
    register("reception_desk","return_counter",return_counter,p,metadata,
      [{"relation":"floor","description":"Visitor approach at front; keep rear staff access and return clear."}],
      catalog_label_params=["width","depth","return_length","body"])
