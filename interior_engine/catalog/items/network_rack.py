"""Mini wall-network rack with U-space rails, switch and vented patch panel.

2026-11-18 repair r11 (review: black appliances unreadable, notch teeth, hairline diagonal patch
cables; plain back with tiny clips; open front; flat sage shell without vents): rebuilt as a real
wall cabinet. Sheet-steel shell (powder-coat variant of the body lacquer) with louvred vent slots
on both sides, two fan guards in the roof and, on the wall side (+Y), a mounting back panel with
keyhole slots, cable-entry grommets and a vent grille. The front is a hinged smoked-glass door in
a steel frame with a swing-lock handle. Inside, two 19-inch rails carry: a brushed patch panel
with white keystone jacks, a 1U brush cable manager, a light-grey switch with dark RJ45 ports and
green link LEDs, short 6 mm blue patch-cord loops from panel to switch, a cantilever shelf with a
router and a 1U power strip. Same params/defaults/bbox (55 x 42 x 70, wall side = +Y).
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant,clear_glass,use_material


def _rounded(points,r,steps=4):
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  u=[b[i]-a[i] for i in range(3)];v=[c[i]-b[i] for i in range(3)]
  lu=math.sqrt(sum(x*x for x in u));lv=math.sqrt(sum(x*x for x in v))
  u=[x/lu for x in u];v=[x/lv for x in v]
  t=min(r,lu/2,lv/2)
  p0=[b[i]-u[i]*t for i in range(3)];p1=[b[i]+v[i]*t for i in range(3)]
  for k in range(steps+1):
   s=k/steps
   out.append(tuple((1-s)**2*p0[i]+2*(1-s)*s*b[i]+s*s*p1[i] for i in range(3)))
 out.append(points[-1])
 return out


def _shell_mat(b):
 if b in ("lacquer_sage","lacquer_cream"):
  key="network_rack_powdercoat_%s_r11"%b
  material_variant(b,key,rough=.6,noise_scale=1500,bump_strength=.35,bump_distance=.00014)
  return key
 return b


def mini(p):
 o=root("network_rack_mini");w,d,h=p["width"],p["depth"],p["height"];b,t=_shell_mat(p["body"]),p["trim"]
 st=1.2                       # sheet thickness
 yf=-d/2+2.0                  # shell front edge (door sits in front of it)
 yb=d/2                       # wall side
 sd=yb-yf                     # shell depth
 yc=(yf+yb)/2
 # --- shell: top/bottom define the outline; sides inset 0.2 cm so their louvres stay in bbox
 for s,n in ((-1,"bottom"),(1,"top")):
  zc=st/2 if s<0 else h-.4-st/2
  cube(o,"shell_"+n,(w,sd,st),(0,yc,zc),b,1)
 zt=h-.4-st                   # underside of the roof panel
 for s in (-1,1):
  cube(o,"shell_side_"+str(s),(st,sd-.3,zt-st+.2),(s*(w/2-.2-st/2),yc-.05,(st+zt)/2),b,1)
  for j in range(6):
   z=h*.30+j*h*.075
   cube(o,"side_louvre_slot_%d_%d"%(s,j),(1.05,sd*.42,.9),(s*(w/2-.2-.45),yc+sd*.08,z),"rubber_black",.2)
 cube(o,"rear_mount_panel",(w-.4-2*st+.3,st,zt-st+.2),(0,yb-.35-st/2,(st+zt)/2),b,.6)
 # roof fan guards (sit in the 0.4 cm above the roof panel)
 for s in (-1,1):
  cx=s*w*.2;cy=yc+sd*.12
  cylinder(o,"roof_fan_guard_%d"%s,min(5.5,w*.1),.42,(cx,cy,h-.21),"rubber_black",48,.5)
  for k,r in enumerate((2.0,3.6)):
   pts=[(cx+r*math.cos(2*math.pi*i/40),cy+r*math.sin(2*math.pi*i/40),h-.12) for i in range(41)]
   line(o,"fan_guard_wire_%d_%d"%(s,k),pts,1.2,"metal_dark")
 # wall side: keyhole slots, cable-entry grommets, vent grille (all within the 0.4 cm margin)
 yo=yb-.2
 for s in (-1,1):
  cube(o,"wall_keyhole_%d"%s,(1.2,.4,3.0),(s*w*.32,yo,h*.82),"rubber_black",.3)
  g=cylinder(o,"cable_entry_grommet_%d"%s,2.2,.4,(s*w*.18,yo,h*.2),"rubber_black",32,.6)
  g.rotation_euler[0]=math.pi/2
 for j in range(7):
  cube(o,"rear_vent_slot_%d"%j,(w*.36,.4,.8),(0,yo,h*.45+j*1.9),"metal_dark",.2)
 # --- 19-inch rails (attached to roof and floor panels)
 yr=yf+5.0                    # rail front face
 rx=24.15 if w>52 else w/2-2.2
 for s in (-1,1):
  cube(o,"rack_rail_"+str(s),(1.6,2,zt-st+.2),(s*(rx+.2),yr+1,(st+zt)/2),t,.4)
 pw=2*rx+1.0                  # equipment front-plate width (ears overlap the rails)
 bw=pw-5                      # equipment body width
 def unit(name,z,plate,body,u=4.4):
  cube(o,name+"_front_plate",(pw,.5,u),(0,yr-.2,z),plate,.6)
  cube(o,name+"_chassis",(bw,sd*.55,u-.4),(0,yr+sd*.275,z),body,.6)
 # patch panel
 zp=h*.80
 unit("patch_panel",zp,"stainless","metal_dark")
 ports=12
 px=[(k-(ports-1)/2)*(bw/ports) for k in range(ports)]
 for k,x in enumerate(px):
  cube(o,"keystone_jack_%02d"%k,(1.4,.4,1.2),(x,yr-.55,zp),"lacquer_cream",.3)
 # brush cable manager
 zm=zp-4.6
 unit("cable_manager",zm,"metal_dark","metal_dark")
 cube(o,"cable_manager_brush",(bw-4,.5,1.2),(0,yr-.6,zm),"rubber_black",.3)
 # switch
 zs=zm-4.6
 unit("network_switch",zs,"metal_light","metal_dark")
 for k,x in enumerate(px):
  cube(o,"rj45_port_%02d"%k,(1.4,.4,1.15),(x,yr-.55,zs-.3),"rubber_black",.3)
 led=material_variant("glass_opal","network_rack_link_led_r11",color="#7ED79A",rough=.2)
 for k in range(0,ports,2):
  cube(o,"link_led_%02d"%k,(.5,.3,.35),(px[k]+.5,yr-.5,zs+1.35),"network_rack_link_led_r11",0)
 # short patch-cord loops from each of the first eight keystones down into the switch
 material_variant("rubber_black","network_rack_patch_blue_r11",color="#3B6EA8",ramp=("#33639A","#4A7DB6"),rough=.45)
 for k in range(8):
  x=px[k];yl=yr-.6-1.6-.25*(k%3)
  pts=[(x,yr-.6,zp),(x,yl,zp),(x,yl,zs-.3),(x,yr-.6,zs-.3)]
  line(o,"patch_cord_%d"%k,_rounded(pts,1.0),3.0,"network_rack_patch_blue_r11")
 # cantilever shelf with a small router, power strip at the bottom
 zsh=h*.30
 cube(o,"cantilever_shelf",(pw,sd*.6,.6),(0,yr+sd*.3-.4,zsh),t,.3)
 cube(o,"cantilever_shelf_lip",(pw,.6,3.0),(0,yr-.2,zsh+1.2),t,.3)
 cube(o,"router",(bw*.55,sd*.38,3.6),(0,yr+sd*.25,zsh+.25+1.8),"lacquer_cream",3)
 for k in range(4):
  cube(o,"router_led_%d"%k,(.4,.3,.3),(-bw*.2+k*2,yr+sd*.06-.1,zsh+2.6),"network_rack_link_led_r11",0)
 zpdu=st+3.6
 unit("power_strip",zpdu,"metal_dark","metal_dark")
 for k in range(6):
  cube(o,"pdu_socket_%d"%k,(3.0,.4,2.6),(-bw*.38+k*bw*.15,yr-.55,zpdu),"lacquer_cream",.6)
 # --- front door: steel frame + smoked glass + hinges + swing-lock handle
 dy0,dy1=-d/2+1.0,yf+.1        # door depth (frame overlaps the shell edge by 0.1)
 dyc=(dy0+dy1)/2;dt=dy1-dy0
 fb=3.4
 dw=w-.4;dz0,dz1=.2,h-.6
 cube(o,"door_frame_top",(dw,dt,fb),(0,dyc,dz1-fb/2),t,.8)
 cube(o,"door_frame_bottom",(dw,dt,fb),(0,dyc,dz0+fb/2),t,.8)
 for s in (-1,1):
  cube(o,"door_frame_stile_"+str(s),(fb,dt,dz1-dz0-2*fb+.4),(s*(dw/2-fb/2),dyc,(dz0+dz1)/2),t,.8)
 gl=clear_glass("network_rack_smoked_glass_r11",color="#7D8A8C",alpha=.28,rough=.06)
 g=cube(o,"door_smoked_glass",(dw-2*fb+.6,.5,dz1-dz0-2*fb+.6),(0,dyc,(dz0+dz1)/2),"glass",.3)
 use_material(g,gl)
 for z in (h*.2,h*.8):
  cylinder(o,"door_hinge_%d"%int(z),.6,4,(-dw/2+.4,dyc,z),"stainless",20,.3)
 cube(o,"swing_lock_body",(2.2,1.0-.02,10),(dw/2-fb/2,-d/2+.5,h*.5),"stainless",.6)
 cube(o,"swing_lock_lever",(1.2,.6,6),(dw/2-fb/2,-d/2+.3,h*.5-1),"rubber_black",.4)
 return o


def install(register):install_form(register,"network_rack","mini",mini,(55,42,70),"Open-front mini network rack with U-space mounting rails, three RJ45 switch/patch panels and cable runs",mount="wall",role="equipment")
