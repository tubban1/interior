"""Small outdoor bicycle shelter with four posts, pitched roof and U-shaped cycle hoops."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form


def _arc_u(x,y0,y1,top,r,z0,steps=8):
 """Sheffield-stand profile in the plane x=const: two legs and a top rail with radius-r bends."""
 pts=[(x,y0,z0),(x,y0,top-r)]
 for k in range(1,steps):
  a=math.pi/2*k/steps
  pts.append((x,y0+r-r*math.cos(a),top-r+r*math.sin(a)))
 pts+=[(x,y0+r,top),(x,y1-r,top)]
 for k in range(1,steps):
  a=math.pi/2*k/steps
  pts.append((x,y1-r+r*math.sin(a),top-r+r*math.cos(a)))
 pts+=[(x,y1,top-r),(x,y1,z0)]
 return pts


def small(p):
 # 2026-11-19 r18 (review: inverted butterfly roof, floating struts, hovering rear slab,
 # hairline racks, two unanchored posts): rebuilt as a real gable-pitched shelter. Ridge at the
 # centre line, both roof slopes fall to the front/rear eaves into gutters; slopes rest on three
 # rafter pairs, a ridge beam and two eave beams carried by four anchored posts with knee braces.
 o=root("bicycle_shelter_small");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 px=w/2-12;py=d/2-20                      # post centre lines
 tan=.22;th=math.atan(tan);c,s=math.cos(th),math.sin(th)
 tp=4.0;ridge=h-2.0                        # roof sheet thickness; sheet top at the ridge
 Ls=(d/2)/c                                # sheet length along the slope (outer top edge at y=±d/2)
 under0=ridge-tp/c                         # sheet underside at the ridge line
 def under(y):return under0-abs(y)*tan
 for sy in (-1,1):
  # unit along-slope (u) and outward normal (n) in the y-z plane for this slope
  uy,uz=sy*c,-s;ny,nz=sy*s,c
  cy=0+uy*Ls/2-ny*tp/2;cz=ridge+uz*Ls/2-nz*tp/2
  sl=cube(o,"roof_slope_"+("front" if sy<0 else "rear"),(w,Ls,tp),(0,cy,cz),b,1.5)
  sl.rotation_euler[0]=-sy*th
  # standing seams so the sheet reads as profiled metal roofing, not a flat board
  rl=Ls-3;rh=1.8
  ry_=uy*(rl/2+.5)+ny*(rh/2-.3);rz_=ridge+uz*(rl/2+.5)+nz*(rh/2-.3)
  for k in range(-4,5):
   sm=cube(o,"roof_standing_seam_%s_%d"%("front" if sy<0 else "rear",k+4),(1.2,rl,rh),(k*w/10,ry_,rz_),b,.4)
   sm.rotation_euler[0]=-sy*th
  # half-round eave gutter tucked under the low edge so run-off is collected
  gz=under(d/2-4.5)-2.2
  g=cylinder(o,"eave_gutter_"+("front" if sy<0 else "rear"),4,w-2,(0,sy*(d/2-4.5),gz),t,24,1)
  g.rotation_euler[1]=math.pi/2
 # ridge cap covering the meeting line of both slopes; its top is the overall height
 cube(o,"ridge_cap",(w-2,12,4.5),(0,0,h-2.25),t,1)
 # ridge beam and rafters directly under the sheets (0.3 cm bearing overlap)
 rb=10;cube(o,"ridge_beam",(2*px+10,8,rb),(0,0,under0+.3-rb/2),t,1)
 ry=py+13;tr=8;Lr=ry/c
 for xi,x in enumerate((-px,0,px)):
  for sy in (-1,1):
   uy,uz=sy*c,-s;ny,nz=sy*s,c
   ym=sy*ry/2;zt=under(ym)+.3
   r=cube(o,"rafter_%d_%s"%(xi,"front" if sy<0 else "rear"),(6,Lr,tr),(x,ym-ny*tr/2,zt-nz*tr/2),t,1)
   r.rotation_euler[0]=-sy*th
 # eave beams on the post heads, tucked into the rafter undersides
 eb=10;ebt=under(py)+.3-tr/c+1.2;ebz=ebt-eb/2
 for sy in (-1,1):
  cube(o,"eave_beam_"+("front" if sy<0 else "rear"),(2*px+10,9,eb),(0,sy*py,ebz),t,1)
 ph=ebz+2
 for sx in (-1,1):
  for sy in (-1,1):
   tag="%d_%d"%(sx,sy)
   cube(o,"vertical_corner_post_"+tag,(8,8,ph-.5),(sx*px,sy*py,.5+(ph-.5)/2),t,1.5)
   cube(o,"anchor_foot_"+tag,(20,20,1.5),(sx*px,sy*py,.75),t,.5)
   for bx in (-1,1):
    for by in (-1,1):
     cylinder(o,"anchor_bolt_%s_%d_%d"%(tag,bx,by),1.0,2.4,(sx*px+bx*7,sy*py+by*7,1.4),"stainless",12,.5)
   # knee brace from post into the eave beam, running inward along the beam
   kz=ebz-eb/2
   line(o,"knee_brace_"+tag,[(sx*px,sy*py,kz-30),(sx*(px-30),sy*py,kz+2)],15,t)
 # rear wind screen: horizontal slats held between the rear posts by top and bottom rails
 sw=2*px;zb=12;n=9;sh=(ph-zb-35)/n-3       # slat height leaves a 3 cm reveal between slats
 cube(o,"rear_screen_bottom_rail",(sw,5,5),(0,py,zb),t,1)
 z=zb+2.3
 for i in range(n):
  cube(o,"rear_weather_screen_slat_%d"%i,(sw,2.5,sh),(0,py,z+sh/2),b,1)
  z+=sh+3
 cube(o,"rear_screen_top_rail",(sw,5,5),(0,py,z-3+2.3),t,1)
 # three Sheffield-type stands, perpendicular to the screen, on welded ground flanges
 for j in range(3):
  x=(j-1)*w*.29
  y0,y1=-d*.17,d*.21
  line(o,"bicycle_parking_u_rack_%d"%j,_arc_u(x,y0,y1,80,12,1.0),24,"stainless")
  for yy in (y0,y1):
   cylinder(o,"rack_ground_flange_%d_%d"%(j,int(yy>0)),6,1.6,(x,yy,.8),"stainless",24,.5)
 return o
def install(register):install_form(register,"bicycle_shelter","small",small,(250,190,235),"Open-sided outdoor bicycle shelter with four structural posts, pitched canopy, rear wind panel and three separate U bicycle racks",role="outdoor")
