"""ChatGPT authored ten distinct interior Forms, 06:45 Windows batch 4.
Uncommitted isolated worktree; visual approval pending.
"""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
import math
import bpy
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items.lamp import rod,lathe
from interior_engine.catalog.items.tableware import material_variant,clear_glass
from interior_engine.catalog.items.tableware import _r14_glass_mat

# ---------------------------------------------------------------- round-15 private helpers
# Used only by shower (enclosed) and shower_screen (fixed).
def _r15_glass_pane(parent,part,size,center,thin_axis,face_key="r15_bath_glass_face",face_alpha=.09):
 """8 mm clear glass pane: faces in a very light, nearly neutral alpha-blended film
 (transmission 0.5, raised specular, so the QA rig keeps it see-through instead of turning it
 into a refractive slab) and the four 8 mm cut edges in a denser green film, the cue that
 reads as real clear float glass in EEVEE and three.js alike."""
 ob=cube(parent,part,size,center,"glass",.4)
 face=_r14_glass_mat(face_key,"#B9CCCB",face_alpha,rough=.03,spec=1.0)
 edge=_r14_glass_mat("r15_bath_glass_edge","#2F6A58",.82,rough=.03,spec=1.0)
 ob.data.materials[0]=face;ob.data.materials.append(edge)
 for poly in ob.data.polygons:
  poly.material_index=0 if abs(poly.normal[thin_axis])>.5 else 1
 return ob

def _r15_tiled_wall(parent,name,axis,u0,u1,z0,z1,n0,n1,tile,grout,cols,rows,gap=.3,face=.5):
 """Wall panel spanning u0..u1 (along world X if axis=='x' else world Y), z0..z1, n0..n1 in
 the normal direction: a grout-coloured core recessed 0.4 cm behind glazed porcelain tiles on
 BOTH faces (tiles overlap the core by 1 mm, nothing coplanar), grid of cols x rows tiles with
 joints of gap cm, so the panel reads as a tiled wall through the glass and from outside."""
 core_n0,core_n1=n0+face-.1,n1-face+.1
 def box(part,uc,ul,zc,zl,nc,nl,mat,bev):
  if axis=="x":return _r11_set(cube(parent,part,(ul,nl,zl),(uc,nc,zc),"stone_light",bev),mat)
  return _r11_set(cube(parent,part,(nl,ul,zl),(nc,uc,zc),"stone_light",bev),mat)
 box(name+"_grout_core",(u0+u1)/2,u1-u0,(z0+z1)/2,z1-z0,(core_n0+core_n1)/2,core_n1-core_n0,grout,0)
 tw,th=(u1-u0)/cols,(z1-z0)/rows
 for side,nc in (("a",n0+face/2),("b",n1-face/2)):
  for i in range(cols):
   for j in range(rows):
    ua=u0+i*tw+(gap/2 if i else 0);ub=u0+(i+1)*tw-(gap/2 if i<cols-1 else 0)
    za=z0+j*th+(gap/2 if j else 0);zb=z0+(j+1)*th-(gap/2 if j<rows-1 else 0)
    box("%s_tile_%s_%d_%d"%(name,side,i,j),(ua+ub)/2,ub-ua,(za+zb)/2,zb-za,nc,face,tile[(i+j)%2],1.0)

# ---------------------------------------------------------------- round-11 private helpers
# Used only by kitchen_wall, medicine_cabinet, mirror_cabinet, shower, shower_head,
# shower_screen, toilet and paper_holder; bathtub and backsplash do not call them.
def _r11_set(ob,mat):
 for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
 return ob

def _r11_chrome():
 return material_variant("stainless","r11_bath_chrome",rough=.1)

def _r11_door_finish(base):
 # Form-local satin lacquer / oiled wood: lower roughness so the door face carries a sheen.
 return material_variant(base,"r11_cab_door_"+base,rough=(.2 if base.startswith("lacquer") else .34))

def _r11_mesh(parent,part,verts,faces,material,smooth=True,flat=()):
 me=bpy.data.meshes.new(part);me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.update()
 for i,poly in enumerate(me.polygons):poly.use_smooth=smooth and i not in flat
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(create(material) if isinstance(material,str) else material)
 return ob

def _r11_ring_lathe(parent,part,prof,material,center,axis_y=False,seg=48):
 """Closed (r,z) loop (counter-clockwise, no repeated point) revolved about the local Z axis: a
 hollow tube / collar with real wall thickness. axis_y turns the axis to world Y."""
 verts=[];n=len(prof)
 for r,z in prof:
  for k in range(seg):
   a=2*math.pi*k/seg;verts.append((r*math.cos(a),r*math.sin(a),z))
 faces=[]
 for j in range(n):
  a0,b0=j*seg,((j+1)%n)*seg
  for k in range(seg):
   q=(k+1)%seg;faces.append((a0+k,a0+q,b0+q,b0+k))
 ob=_r11_mesh(parent,part,verts,faces,material)
 ob.location=tuple(c/100 for c in center)
 if axis_y:ob.rotation_euler[0]=math.pi/2
 return ob

def _r11_loft(parent,part,rings,material,seg=72):
 """Closed solid lofted through plan rings (z, half_width, y_mid, y_front, y_back, e_front,
 e_back): superellipse-like outlines whose front (-Y) and back (+Y) halves differ (round
 front, squarer back). Flat bottom and top caps."""
 verts=[];faces=[]
 for z,a,c,yf,yb,ef,eb in rings:
  for i in range(seg):
   t=2*math.pi*i/seg;cs,sn=math.cos(t),math.sin(t);e=eb if sn>0 else ef
   x=a*math.copysign(abs(cs)**e,cs)
   y=c+((yb-c) if sn>0 else (c-yf))*math.copysign(abs(sn)**e,sn)
   verts.append((x,y,z))
 n=len(rings)
 for j in range(n-1):
  for i in range(seg):
   k=(i+1)%seg;faces.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
 c0=len(verts);verts.append((0,rings[0][2],rings[0][0]))
 c1=len(verts);verts.append((0,rings[-1][2],rings[-1][0]))
 L=(n-1)*seg;flat=set()
 for i in range(seg):
  k=(i+1)%seg
  flat.add(len(faces));faces.append((c0,k,i))
  flat.add(len(faces));faces.append((c1,L+i,L+k))
 return _r11_mesh(parent,part,verts,faces,material,True,flat)

def _r11_back_hardware(o,w,d,h,keyholes):
 # Steel wall hanging rail across the back with the two hanger housings it carries.
 cube(o,"wall_hanging_rail",(w-8,1.0,4.5),(0,d/2+.45,h-5),"metal_dark",.3)
 for s in (-1,1):cube(o,"rail_hanger_%s"%("l" if s<0 else "r"),(3.2,1.3,6),(s*(w/2-6),d/2+.5,h-5.5),"stainless",.3)
 if keyholes:
  for s in (-1,1):
   x=s*(w/2-6);z=h*.22;k="l" if s<0 else "r"
   cube(o,"keyhole_plate_%s"%k,(3.2,.3,5),(x,d/2+.12,z),"stainless",.3)
   cube(o,"keyhole_slot_%s"%k,(.8,.2,2.2),(x,d/2+.3,z+.6),"metal_dark",0)
   _r6_y_cyl(o,"keyhole_eye_%s"%k,.75,.2,(x,d/2+.3,z-.9),"metal_dark",20,0)

def _r11_carcass(o,w,d,h,body,shelves,ts=1.8,tb=1.5):
 iw=w-2*ts+.1
 for s in (-1,1):cube(o,"carcass_side_%s"%("l" if s<0 else "r"),(ts,d,h),(s*(w-ts)/2,0,h/2),body,1.0)
 for nm,z in (("bottom",ts/2),("top",h-ts/2)):cube(o,"carcass_%s_deck"%nm,(iw,d-tb,ts),(0,-tb/2,z),body,1.0)
 cube(o,"carcass_back",(iw,tb,h),(0,d/2-tb/2,h/2),body,.5)
 for i,z in enumerate(shelves):cube(o,"interior_shelf_%d"%i,(iw,d-tb-2,1.8),(0,(2-tb)/2,z),body,.8)

def _r11_cabinet(o,w,d,h,body,door,shelves,open_deg,handle_z,handle_len,hinge_z,keyholes):
 """Flush wall carcass with a full-overlay door (even 2 mm reveal top / bottom / right) hung on
 knuckle hinges at its back-left corner and shown ajar so the shelves read, a brass bar pull on
 two standoffs, a wall hanging rail and optional keyhole hangers on the back."""
 _r11_carcass(o,w,d,h,body,shelves)
 W,H,t=w-.75,h-.4,1.8;th=math.radians(open_deg);P=(-w/2+.55,-d/2-.1)
 eu=(math.cos(th),-math.sin(th));en=(-math.sin(th),-math.cos(th))
 def pt(u,n,z):return (P[0]+u*eu[0]+n*en[0],P[1]+u*eu[1]+n*en[1],z)
 dr=cube(o,"door",(W,t,H),pt(W/2,t/2,h/2),door,1.2);dr.rotation_euler[2]=-th
 _r11_set(dr,_r11_door_finish(door))
 for i,z in enumerate(hinge_z):cylinder(o,"hinge_knuckle_%d"%i,.5,6,(P[0],P[1],z),"stainless",20,.2)
 hu=W-4
 cylinder(o,"pull_bar",.6,handle_len,pt(hu,t+2.2,handle_z),"brass",24,.3)
 for i,dz in enumerate((-(handle_len/2-1.6),handle_len/2-1.6)):
  rod(o,"pull_standoff_%d"%i,pt(hu,t-.3,handle_z+dz),pt(hu,t+2.2,handle_z+dz),.42,.42,"brass",16,.1)
 _r11_back_hardware(o,w,d,h,keyholes)

def _r11_catmull(ctrl,n):
 pts=[ctrl[0]]+list(ctrl)+[ctrl[-1]];segs=len(ctrl)-1;out=[]
 for i in range(n+1):
  u=i/n*segs;k=min(int(u),segs-1);t=u-k;p0,p1,p2,p3=pts[k],pts[k+1],pts[k+2],pts[k+3]
  out.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3) for a,b,c,e in zip(p0,p1,p2,p3)))
 return out

def kitchen_wall(p):
 # Round-11 repair: flush carcass with an even-reveal full-overlay door (no lid-like top slab),
 # satin door finish, brass bar pull on standoffs, door ajar to show the shelf, and a slim steel
 # hanging rail instead of the chunky black blocks.
 w,d,h=p["width"],p["depth"],p["height"];o=root("kitchen_wall")
 _r11_cabinet(o,w,d,h,p["body"],p["door"],[h*.5],0,h*.2,14,(h*.13,h*.87),False)  # closed by default: open doors collide in room layouts
 return o

def _r6_y_cyl(parent,part,radius,depth,center,material,vertices=32,bevel_mm=.3,axis=0):
 # round-6 private helper: cylinder whose axis runs along Y (axis=0) or X (axis=1)
 ob=cylinder(parent,part,radius,depth,center,material,vertices,bevel_mm)
 ob.rotation_euler[axis]=math.pi/2;return ob

def _r6_tub_shell(parent,part,w,d,h,material,seg=96):
 """One closed double-skinned tub shell (cm): soft-oval plan, tapered outer wall standing on
 the floor, rolled rim, inner basin with a reclined back at the -X end and a flat floor."""
 a,b=w/2,d/2;zf=h*.125
 outer=[(12.5,0),(11.6,.5),(11.0,1.5),(9.5,h*.12),(7.8,h*.26),(6.0,h*.40),(4.4,h*.54),(3.0,h*.68),
        (1.8,h*.79),(1.0,h*.88),(.2,h-3.0),(0,h-1.8),(.3,h-.7),(1.2,h-.1),(2.2,h)]
 inner=[(3.4,h-.2),(4.3,h-1.0),(4.8,h-2.5),(6.0,h*.80),(7.2,h*.67),(8.5,h*.55),(9.9,h*.43),
        (11.5,h*.32),(14.5,h*.20),(18,h*.15),(21,zf+.25),(24,zf)]
 rings=[(e,z,0.0) for e,z in outer]+[(e,z,9.0*(1-(z-zf)/(h-zf))) for e,z in inner]
 verts=[];faces=[]
 for e,z,sh in rings:
  ax=a-e-sh;by=b-e
  for i in range(seg):
   t=2*math.pi*i/seg;cs,sn=math.cos(t),math.sin(t)
   verts.append(((sh+ax*math.copysign(abs(cs)**.8,cs))/100,by*math.copysign(abs(sn)**.8,sn)/100,z/100))
 n=len(rings)
 for j in range(n-1):
  for i in range(seg):
   k=(i+1)%seg
   faces.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
 c0=len(verts);verts.append((0,0,0))
 c1=len(verts);verts.append((9.0/100,0,zf/100))
 L=(n-1)*seg
 for i in range(seg):
  k=(i+1)%seg
  faces.append((c0,k,i))
  faces.append((c1,L+i,L+k))
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 for poly in me.polygons:poly.use_smooth=True
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(create(material))
 return ob

def bathtub(p):
 # Round-6 repair: the slab-built box is replaced by one seamless double-skinned oval shell
 # that stands on the floor, with a rolled rim, reclined back, larger waste and overflow.
 w,d,h=p["width"],p["depth"],p["height"];o=root("bathtub");zf=h*.125
 _r6_tub_shell(o,"bath_shell",w,d,h,p["finish"])
 dx=w*.2
 cylinder(o,"chrome_drain",3.6,.9,(dx,0,zf+.2),"stainless",48,.6)
 cylinder(o,"drain_plug",2.4,.5,(dx,0,zf+.75),"stainless",48,1)
 _r6_y_cyl(o,"overflow_cover",3.2,1.3,(w/2-7.1,0,h*.72),"stainless",48,.8,axis=1)
 _r6_y_cyl(o,"overflow_dial",1.5,.6,(w/2-7.9,0,h*.72),"stainless",32,.6,axis=1)
 return o

def medicine_cabinet(p):
 # Round-11 repair: flush carcass (no lid-like top), even-reveal overlay door in satin finish
 # on tucked-in knuckle hinges, shown ajar so the two shelves read, brass pull on standoffs,
 # hanging rail and keyhole hangers on the back.
 w,d,h=p["width"],p["depth"],p["height"];o=root("medicine_cabinet")
 _r11_cabinet(o,w,d,h,p["carcass"],p["door"],[h*.34,h*.67],0,h*.5,10,(h*.15,h*.85),True)  # closed by default
 return o

def mirror_cabinet(p):
 # Round-11 repair: flush carcass with a full-overlay mirror door (aluminium core, mirror glass
 # with a satin-etched border so it reads as a mirror, not a grey panel), tucked knuckle hinges,
 # chrome bar pull on standoffs, hanging rail and keyhole hangers on the back.
 w,d,h=p["width"],p["depth"],p["height"];o=root("mirror_cabinet")
 _r11_carcass(o,w,d,h,p["body"],[h/3,h*2/3],1.6,1.2)
 # Round-13 repair (dotted line along the door top: the etched border strips shared their top and
 # side faces with the door core in a 0.2 mm overlap and z-fought): the door is now one brushed
 # aluminium core with ONE bevelled silver mirror plate standing 0.45 cm proud of it and inset
 # 1.2 cm on every side, so no two faces are coplanar and a clean aluminium reveal frames the
 # mirror. The plate is a near-perfect reflector with a faint cool tint and a polished bevel that
 # catches highlights, so it reads as silvered glass rather than a grey panel.
 chrome=_r11_chrome()
 cube(o,"door_core",(w-.4,1.0,h-.4),(0,-d/2-.6,h/2),"metal_light",.6)
 mi=1.2;ym=-d/2-1.3
 mirror=material_variant("mirror","r13_mirror_silver",color="#F2F6F6",rough=.004)
 _r11_set(cube(o,"mirror_glass",(w-.4-2*mi,.5,h-.4-2*mi),(0,ym,h/2),"mirror",2.0),mirror)
 for i,z in enumerate((h*.15,h*.85)):cylinder(o,"hinge_knuckle_%d"%i,.5,6,(-w/2+.5,-d/2-.1,z),"stainless",20,.2)
 hx=w/2-3.0;yb=-d/2-1.58-1.6;L=18
 _r11_set(cylinder(o,"mirror_pull_bar",.55,L,(hx,yb,h/2),"stainless",24,.3),chrome)
 for i,dz in enumerate((-(L/2-1.6),L/2-1.6)):
  _r11_set(rod(o,"pull_standoff_%d"%i,(hx,-d/2-1.5,h/2+dz),(hx,yb,h/2+dz),.4,.4,"stainless",16,.1),chrome)
 _r11_back_hardware(o,w,d,h,True)
 return o

# ---------------------------------------------------------------- round-17 private helpers
# Used only by shower (enclosed).
def _r17_tray(parent,w,d,T,rim=5.0,g=7.5,material="stone_light",floor_mat=None):
 """Closed stone-resin tray mesh: outer walls with a 4 mm top chamfer, a flat perimeter rim
 (walls and glass channels stand on it), an inner chamfer down 0.8 cm, then a four-way floor
 falling another 1.2 cm to a central square drain well (2*g wide, 0.8 cm deep). Rings run
 counter-clockwise seen from above; every quad faces outward / upward. The four sloped floor
 faces take floor_mat (a darker anti-slip finish) so rim, chamfer and fall read separately."""
 def ring(hx,hy,z):return [(-hx,-hy,z),(hx,-hy,z),(hx,hy,z),(-hx,hy,z)]
 rings=[ring(w/2,d/2,0),ring(w/2,d/2,T-.4),ring(w/2-.4,d/2-.4,T),ring(w/2-rim,d/2-rim,T),
        ring(w/2-rim-1.2,d/2-rim-1.2,T-.8),ring(g,g,T-2.0),ring(g,g,T-2.8)]
 verts=[v for r in rings for v in r];faces=[(0,3,2,1)]
 for a in range(len(rings)-1):
  for k in range(4):
   i0,i1=4*a+k,4*a+(k+1)%4
   faces.append((i0,i1,i1+4,i0+4))
 n=4*(len(rings)-1);faces.append((n,n+1,n+2,n+3))
 ob=_r11_mesh(parent,"shower_tray",verts,faces,material,smooth=False)
 if floor_mat is not None:
  ob.data.materials.append(floor_mat)
  for i in range(17,21):ob.data.polygons[i].material_index=1
 return ob

def _r17_tiled_wall(parent,name,axis,u0,u1,z0,z1,n0,n1,tiles,grout,tw,rows,gap=.35,face=.55):
 """Like _r15_tiled_wall but laid in running bond (odd rows offset half a tile, cut tiles at the
 ends) and cycling three glazed tile materials, so the wall reads as real tiles, not a panel."""
 core_n0,core_n1=n0+face-.1,n1-face+.1
 def box(part,uc,ul,zc,zl,nc,nl,mat,bev):
  if axis=="x":return _r11_set(cube(parent,part,(ul,nl,zl),(uc,nc,zc),"stone_light",bev),mat)
  return _r11_set(cube(parent,part,(nl,ul,zl),(nc,uc,zc),"stone_light",bev),mat)
 box(name+"_grout_core",(u0+u1)/2,u1-u0,(z0+z1)/2,z1-z0,(core_n0+core_n1)/2,core_n1-core_n0,grout,0)
 th=(z1-z0)/rows
 for side,nc in (("a",n0+face/2),("b",n1-face/2)):
  for j in range(rows):
   za=z0+j*th+(gap/2 if j else 0);zb=z0+(j+1)*th-(gap/2 if j<rows-1 else 0)
   cuts=[u0];u=u0+(tw/2 if j%2 else tw)
   while u<u1-4:cuts.append(u);u+=tw
   cuts.append(u1)
   for i in range(len(cuts)-1):
    ua=cuts[i]+(gap/2 if i else 0);ub=cuts[i+1]-(gap/2 if i<len(cuts)-2 else 0)
    box("%s_tile_%s_%d_%d"%(name,side,i,j),(ua+ub)/2,ub-ua,(za+zb)/2,zb-za,nc,face,tiles[(i+2*j+(side=="b"))%3],1.2)

def shower(p):
 # Round-11 repair: stone-resin tray with a slotted grate, marble wall panel at the back that
 # carries the fittings, framed glass (corner posts, wall profiles, floor channels, top rails)
 # in alpha-blended clear glass, a frameless door on two clamp hinges with a through-glass
 # bar handle, and a riser rail with mixer, wall bracket, overhead arm and rain head.
 # Round-13 repair (repeating marble rows, teal glass tinting the chrome behind it, a lone wall in
 # an open cube frame, a featureless near-white tray): a conventional CORNER enclosure. Two
 # full-height large-format porcelain wall panels (back + left, fine non-repeating stone grain,
 # no veins) carry the fittings; glass only on the two open sides (fixed panel + hinged door at
 # the front, one side panel at the right) in a near-neutral, very faintly tinted clear glass, so
 # chrome behind it stays chrome. The tray is a mid-grey textured stone-resin slab, so tray,
 # walls and glass separate clearly.
 # Round-15 repair (milky glass, flat pale walls and tray): 8 mm clear glass with a very light
 # face film and green cut edges (_r15_glass_pane); the two wall panels are now glazed porcelain
 # tiles (60-ish x 29 cm, stacked) on a recessed grout core on both faces, so the grout grid
 # shows crisply through the glass; the tray is a darker anthracite stone-resin.
 w,d,h=p["width"],p["depth"],p["height"];o=root("shower_enclosed");T=5.0
 seal=clear_glass("r11_shower_seal","#6E8C87",.55,.2)
 chrome=_r11_chrome()
 # Round-17 repair (flat near-white walls with indistinguishable tiles, a flat grey tray with a
 # lost drain, near-invisible glass in three.js, unclear door): sage-grey glazed porcelain tiles
 # (three tones, running bond, ~45 x 20 cm) on a light recessed grout; a moulded speckled
 # stone-resin tray with chamfered edge, perimeter rim and a four-way fall to a 15 cm slotted
 # drain; a denser glass film; a 7 mm dark seal gap between fixed panel and door (stainless edge
 # clip on the panel, magnetic seal on the door), a soft seal at the hinge edge, larger
 # glass-clamp hinges and a longer, thicker through-glass handle.
 _r17_tray(o,w,d,T,material=material_variant("stone_light","r17_shower_tray_resin",ramp=("#9A9389","#D2CBC0"),rough=.45,noise_scale=90,noise_detail=6),
           floor_mat=material_variant("stone_light","r17_shower_tray_floor",ramp=("#6F6A63","#A8A197"),rough=.7,noise_scale=110,noise_detail=6))
 dark=material_variant("metal_dark","r17_drain_well",rough=.6)
 cube(o,"drain_well_liner",(14.6,14.6,.4),(0,0,T-2.7),"metal_dark",0).data.materials[0]=dark
 for i,(cx,cy,sx,sy) in enumerate(((0,-6.85,14.6,.9),(0,6.85,14.6,.9),(-6.85,0,.9,12.8),(6.85,0,.9,12.8))):
  _r11_set(cube(o,"drain_frame_%d"%i,(sx,sy,.55),(cx,cy,T-2.37),"stainless",.15),chrome)
 for i in range(6):
  _r11_set(cube(o,"drain_bar_%d"%i,(12.9,.75,.45),(0,-5.0+2.0*i,T-2.4),"stainless",.1),chrome)
 tiles=tuple(material_variant("ceramic_sage","r17_shower_tile_%s"%k,ramp=c,rough=.1) for k,c in
             (("a",("#879581","#A2AE9B")),("b",("#7A8975","#95A28E")),("c",("#93A08C","#B0BBA8"))))
 grout=material_variant("concrete","r17_shower_grout",ramp=("#CCC7BD","#DEDAD1"),rough=.85)
 rows=max(1,round((h-T)/20))
 _r17_tiled_wall(o,"back_wall","x",-w/2,w/2,T,h,d/2-2,d/2,tiles,grout,45,rows)
 _r17_tiled_wall(o,"left_wall","y",-d/2,d/2-2.05,T,h,-w/2,-w/2+2,tiles,grout,45,rows)
 xs=w/2-1.4;yf=-d/2+1.4;gz0,gz1=T+1,h-2
 fk,fa="r17_shower_glass_face",.17
 k="r"
 cube(o,"corner_post_%s"%k,(2.4,2.4,h-T),(xs,yf,(h+T)/2),"stainless",.4)
 cube(o,"wall_profile_%s"%k,(2.4,2.4,h-T),(xs,d/2-3.2,(h+T)/2),"stainless",.4)
 y0,y1=-d/2+2.3,d/2-4.1;yc=(y0+y1)/2
 _r15_glass_pane(o,"side_glass_%s"%k,(.8,y1-y0,gz1-gz0),(xs,yc,(gz0+gz1)/2),0,fk,fa)
 cube(o,"side_floor_channel_%s"%k,(2.4,y1-y0,1.8),(xs,yc,T+.85),"stainless",.3)
 cube(o,"side_top_rail_%s"%k,(2.4,y1-y0+.6,3),(xs,yc,h-1.5),"stainless",.4)
 # Front wall profile on the left wall panel (2 cm thick) holds the fixed glass.
 cube(o,"wall_profile_front_l",(2.4,2.4,h-T-2.9),(-w/2+3.25,yf,(h+T-2.9)/2),"stainless",.4)
 # Round-19 repair (door too narrow, ~47 cm): a real walk-in hinged door, 60 cm glass at the
 # default 90 cm width (scaling gently with width), with a narrower fixed inline panel.
 x0=-w/2+3.4;dx1=w/2-3.4;dw=min(w-6.8-1.6-10,max(55.0,60+.3*(w-90)))
 dx0=dx1-dw;x1=dx0-1.6;zd0,zd1=T+1.3,h-3.4
 _r15_glass_pane(o,"fixed_glass_panel",(x1-x0,.8,gz1-gz0),((x0+x1)/2,yf,(gz0+gz1)/2),1,fk,fa)
 cube(o,"front_floor_channel",(x1-x0+.3,2.4,1.8),((x0+x1)/2-.15,yf,T+.85),"stainless",.3)
 cube(o,"front_top_rail",(w-4.35,2.4,3),(-.125,yf,h-1.5),"stainless",.4)
 # Stainless edge clip on the fixed panel's free edge, then a 7 mm gap to the door's seal.
 _r11_set(cube(o,"fixed_panel_edge_clip",(1.0,1.6,gz1-gz0-.4),(x1-.2,yf,(gz0+gz1)/2),"stainless",.2),chrome)
 _r15_glass_pane(o,"hinged_glass_door",(dx1-dx0,.8,zd1-zd0),((dx0+dx1)/2,yf,(zd0+zd1)/2),1,fk,fa)
 gasket=material_variant("rubber_black","r17_door_seal",color="#3F4847",rough=.45)
 _r11_set(cube(o,"door_magnetic_seal",(1.0,1.8,zd1-zd0-.6),(dx0-.1,yf,(zd0+zd1)/2),"rubber_black",.2),gasket)
 _r11_set(cube(o,"door_hinge_seal",(.8,1.4,zd1-zd0-.6),(dx1-.1,yf,(zd0+zd1)/2),"rubber_black",.2),gasket)
 _r11_set(cube(o,"door_sweep_seal",(dx1-dx0,1.3,1.3),((dx0+dx1)/2,yf,zd0-.5),"glass",.2),seal)
 for i,z in enumerate((T+28,h-32)):
  _r11_set(cube(o,"door_clamp_hinge_%d"%i,(6.2,3.4,9),(w/2-4.9,yf,z),"stainless",.7),chrome)
  _r6_y_cyl(o,"hinge_cap_%d"%i,1.1,.5,(w/2-5.5,yf-1.9,z),"stainless",24,.15).data.materials[0]=chrome
 hx=dx0+5.5
 for k,yo in (("outer",yf-2.9),("inner",yf+2.9)):
  _r11_set(rod(o,"door_handle_%s"%k,(hx,yo,84),(hx,yo,126),1.1,1.1,"stainless",28,.6),chrome)
 for i,z in enumerate((87,123)):
  _r11_set(rod(o,"handle_through_post_%d"%i,(hx,yf-2.9,z),(hx,yf+2.9,z),.65,.65,"stainless",16,.1),chrome)
 pf=d/2-2;yr=pf-5.4;yh=yr-22
 for part in (_r6_y_cyl(o,"thermostatic_mixer",3.2,6,(0,pf-2.9,100),"stainless",48,.8),
              rod(o,"mixer_lever",(0,pf-5.6,98.5),(0,pf-10,97),.6,.5,"stainless",16,.3),
              rod(o,"riser_rail",(0,yr,102),(0,yr,196.5),1.1,1.1,"stainless",32,.4),
              _r6_y_cyl(o,"riser_wall_flange",2.4,.8,(0,pf-.3,186),"stainless",40,.5),
              rod(o,"riser_bracket",(0,pf-.5,186),(0,yr,186),.8,.8,"stainless",20,.2),
              rod(o,"riser_elbow",(0,yr,195.5),(0,yr,199.6),1.1,1.0,"stainless",32,.4),
              rod(o,"shower_arm",(0,yr+.4,199),(0,yh-.6,199),1.0,1.0,"stainless",32,.4),
              rod(o,"head_neck",(0,yh,199),(0,yh,196.6),.9,.9,"stainless",24,.2)):
  _r11_set(part,chrome)
 head=lathe(o,"rain_head",[(0,195.2),(9.6,195.2),(10,195.6),(9.8,196.3),(7,196.9),(0,197.1)],"stainless",64)
 head.location=(0,yh/100,0);_r11_set(head,chrome)
 cylinder(o,"rain_face_plate",9,.2,(0,yh,195.15),"metal_dark",64,0)
 return o

def _r13_bright_chrome():
 # Round-13: polished chrome for the handset (the rough .1 r11 chrome on a mid-grey base read as
 # dull gunmetal): near-white metal base, low but not mirror roughness, like the approved tap.
 return material_variant("stainless","r13_bright_chrome",color="#E6E6E3",rough=.13)

def _r13_spiral_hose(parent,part,ctrl,r,amp,pitch,material,n=560,seg=20):
 """Round-13 (shower_head only): closed spiral-wound metal hose swept along a Catmull-Rom path
 (cm). The radius carries a single-start helical rib r+amp*cos(2*pi*s/pitch - a), so the hose
 reads as a flexible interlocked chrome hose, not a smooth rod. Parallel-transport frames, end
 caps fanned to the axis."""
 pts=_r11_catmull(ctrl,n);m=len(pts)
 def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
 def nrm(v):
  l=math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]) or 1.0
  return (v[0]/l,v[1]/l,v[2]/l)
 def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
 def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
 s=[0.0]
 for i in range(1,m):s.append(s[-1]+math.sqrt(dot(sub(pts[i],pts[i-1]),sub(pts[i],pts[i-1]))))
 tan=[nrm(sub(pts[min(i+1,m-1)],pts[max(i-1,0)])) for i in range(m)]
 ref=(1.0,0.0,0.0) if abs(tan[0][0])<.9 else (0.0,1.0,0.0)
 nv=nrm(cross(cross(tan[0],ref),tan[0]));verts=[]
 for i in range(m):
  t=tan[i]
  if i:
   k=dot(nv,t);nv=nrm((nv[0]-k*t[0],nv[1]-k*t[1],nv[2]-k*t[2]))
  bv=cross(t,nv);ph=2*math.pi*s[i]/pitch
  for j in range(seg):
   a=2*math.pi*j/seg;rr=r+amp*math.cos(ph-a);ca,sa=math.cos(a)*rr,math.sin(a)*rr
   verts.append(tuple(pts[i][q]+nv[q]*ca+bv[q]*sa for q in range(3)))
 faces=[]
 for i in range(m-1):
  for j in range(seg):
   q=(j+1)%seg;faces.append((i*seg+j,i*seg+q,(i+1)*seg+q,(i+1)*seg+j))
 c0=len(verts);verts.append(pts[0]);c1=len(verts);verts.append(pts[-1]);L=(m-1)*seg;flat=set()
 for j in range(seg):
  q=(j+1)%seg
  flat.add(len(faces));faces.append((c0,q,j))
  flat.add(len(faces));faces.append((c1,L+j,L+q))
 return _r11_mesh(parent,part,verts,faces,material,True,flat)

def shower_head(p):
 # Round-11 repair: one-piece handset (ergonomic turned grip flowing into a domed spray head),
 # satin spray face with dark rubber nozzles in rings, a wall holder whose conical cup cradles
 # the grip, and a smooth 1.5 cm hose looping down to a wall outlet elbow.
 # Round-13 repair: bright polished chrome; satin spray face; the hose is a spiral-wound
 # flexible metal hose in a soft, wide loop; the holder is a sturdy cone cup that the tapered
 # grip drops into (clearance, no pinch) on a thick arm and wall rose.
 L=p["height"];o=root("shower_head_handheld");fin=p["finish"]
 mat=_r13_bright_chrome() if fin=="stainless" else create(fin)
 R=.2*L;Lh=L-2*R+1.2;s=Lh/18.0
 prof=[(0,0),(1.15,0),(1.3,.35),(1.3,1.6),(1.18,1.8),(1.35,2.6),(1.5,5*s),(1.75,9.5*s),(1.65,12.5*s),
       (1.35,15*s),(1.2,Lh-.3),(1.1,Lh),(0,Lh)]
 _r11_set(lathe(o,"grip_handle",prof,fin,48),mat)
 zc=Lh-1.2+R
 hd=lathe(o,"spray_head_body",[(0,0),(R*.7,0),(R-.4,.5),(R,1.4),(R-.1,2.3),(R-.45,2.6),(0,2.6)],fin,64)
 hd.rotation_euler[0]=math.pi/2;hd.location=(0,.013,zc/100);_r11_set(hd,mat)
 _r11_set(_r6_y_cyl(o,"spray_face",R-.9,.3,(0,-1.4,zc),"metal_light",64,.1),
          material_variant("metal_light","r13_spray_face_satin",ramp=("#CFD0CD","#E4E5E2"),rough=.32))
 n=0
 for rr,cnt in ((1.3,6),(2.6,12),(3.7,16)):
  if rr>R-1.3:continue
  for i in range(cnt):
   a=i*math.tau/cnt+(.5*math.tau/cnt if cnt==12 else 0)
   _r6_y_cyl(o,"nozzle_%02d"%n,.2,.3,(rr*math.cos(a),-1.6,zc+rr*math.sin(a)),"rubber_black",12,0);n+=1
 # Holder cup on the lower, downward-tapering part of the grip (grip r ~1.53 at z0, ~1.72 at
 # z1); cup bore 1.55 -> 1.74 leaves ~0.02 cm all round, so the grip rests in the cone.
 z0=5.5*s;z1=9.0*s;zh=(z0+z1)/2
 _r11_set(_r11_ring_lathe(o,"holder_cradle_cup",[(1.55,z0),(2.7,z0),(3.0,z1),(1.74,z1)],fin,(0,0,0),False,48),mat)
 _r11_set(rod(o,"holder_arm",(0,2.4,zh),(0,6.2,zh),1.35,1.55,fin,24,.3),mat)
 _r11_set(_r6_y_cyl(o,"holder_wall_flange",3.2,1.0,(0,6.5,zh),fin,48,.6),mat)
 _r11_set(cylinder(o,"hose_handset_nut",1.05,1.8,(0,0,-.6),fin,32,.3),mat)
 hose=_r13_spiral_hose(o,"flexible_hose",[(0,0,.3),(0,.15,-4),(.5,.6,-9.5),(2.6,1.5,-14),(6.5,2.8,-16.2),
                                          (10.6,3.8,-14.6),(12.8,4.4,-11.3),(13,4.6,-8.6)],.72,.1,.42,fin)
 _r11_set(hose,mat)
 _r11_set(cylinder(o,"hose_outlet_nut",1.2,2.6,(13,4.6,-7.7),fin,24,.3),mat)
 _r11_set(_r6_y_cyl(o,"wall_outlet_elbow",1.0,2.6,(13,5.6,-6.9),fin,24,.2),mat)
 _r11_set(_r6_y_cyl(o,"wall_outlet_flange",2.6,1.0,(13,6.5,-6.9),fin,40,.5),mat)
 return o

def shower_screen(p):
 # Round-11 repair: walk-in profile - one alpha-blended clear glass panel held in a wall
 # U-profile, standing on a clear floor seal (no picture-frame top / bottom trim), braced by a
 # 19 mm chrome stabiliser bar from a through-glass clamp to a wall flange.
 w,h=p["width"],p["height"];o=root("shower_screen_fixed")
 # Round-13 repair (teal opaque-looking glass, a diagonal stabiliser bar in plan below the glass
 # top, a barely visible floor seal): near-neutral faintly tinted clear glass; the 19 mm bar now
 # runs straight back along the glass, parallel to it, from a round flange on the SAME wall that
 # carries the U-profile to a through-glass clamp 5 cm below the top edge near the free end
 # (nothing diagonal, nothing floating off into the room); the glass stands in a visible
 # stainless floor U-channel along its whole foot, so it reads as properly supported.
 chrome=_r11_chrome()
 # Round-15 repair (grey-green opaque-looking slab): 8 mm clear glass with a very light face
 # film and green cut edges (_r15_glass_pane), transmission 0.5 so the QA rig keeps it clear.
 _r15_glass_pane(o,"glass_screen",(w-1.2,.8,h-1.15),(.6,0,(h+1.15)/2),1,"r15_screen_glass_face",.14)
 cube(o,"wall_profile",(2.6,3.4,h-1),(-w/2+1.3,0,h/2),"stainless",.4)
 cube(o,"floor_channel",(w-1.3,2.0,1.8),(.35,0,.9),"stainless",.4)
 xc=w/2-14;zb=h-5;yb=2.6
 _r11_set(_r6_y_cyl(o,"bar_glass_clamp",2.0,3.6,(xc,0,zb),"stainless",40,.6),chrome)
 _r11_set(rod(o,"stabilizer_bar",(xc,yb,zb),(-w/2+1.0,yb,zb),.95,.95,"stainless",24,.2),chrome)
 _r11_set(_r6_y_cyl(o,"bar_wall_flange",1.8,1.2,(-w/2+.6,yb,zb),"stainless",40,.5,axis=1),chrome)
 return o

def toilet(p):
 # Round-11 repair: one lofted glazed pan (narrow foot flaring into a round-fronted bowl with a
 # square back-to-wall shroud and a flat cistern deck), closed seat and lid lying on the rim,
 # hinge posts and bar on the deck, a soft-cornered cistern standing on the deck with its lid
 # and a flush dual push plate set into the lid.
 w,d,h=p["width"],p["depth"],p["height"];o=root("toilet_floor_compact")
 sx,sy,sz=w/37,d/62,h/78
 glaze=material_variant("ceramic_white","r11_toilet_glaze",rough=.12)
 seatm=material_variant("ceramic_white","r11_toilet_seat",rough=.24)
 R=lambda rings,c,ef,eb:[(z*sz,a*sx,c*sy,yf*sy,yb*sy,ef,eb) for z,a,yf,yb in rings]
 pan=[(0,10.2,-14.2,30.0),(1.2,10.6,-14.6,30.4),(3.0,10.0,-14.3,30.4),(14,10.2,-16.5,30.4),(22,12.0,-20.5,30.4),
      (29,15.0,-25.5,30.4),(34.5,17.4,-29.2,30.4),(38.8,18.3,-30.8,30.6),(40.3,18.0,-30.5,30.4)]
 _r11_set(_r11_loft(o,"ceramic_pan",R(pan,0,.85,.45),"ceramic_white",96),glaze)
 seat=[(40.25,16.6,-29.2,1.8),(40.8,17.3,-29.9,2.3),(41.6,17.3,-29.9,2.3),(42.0,16.7,-29.3,1.9)]
 _r11_set(_r11_loft(o,"seat_ring",R(seat,-13.5,.85,.85),"ceramic_white",96),seatm)
 lid=[(41.95,16.9,-29.5,2.4),(42.6,17.5,-30.1,3.0),(43.6,17.4,-30.0,2.9),(44.1,16.4,-29.0,2.0)]
 _r11_set(_r11_loft(o,"seat_lid",R(lid,-13.5,.85,.85),"ceramic_white",96),seatm)
 chrome=_r11_chrome()
 for s in (-1,1):
  _r11_set(cube(o,"seat_hinge_post_%s"%("l" if s<0 else "r"),(3,3.6,2.6),(s*9*sx,3.6*sy,41.55*sz),"stainless",.6),chrome)
 _r11_set(_r6_y_cyl(o,"seat_hinge_bar",.9,20*sx,(0,3.4*sy,42.6*sz),"stainless",24,.2,axis=1),chrome)
 _r11_set(cube(o,"cistern",(34*sx,15*sy,36.2*sz),(0,23.5*sy,58.3*sz),"ceramic_white",15),glaze)
 _r11_set(cube(o,"cistern_lid",(35*sx,16*sy,1.8*sz),(0,23.5*sy,77.1*sz),"ceramic_white",6),glaze)
 _r11_set(cylinder(o,"dual_flush_button",3.0,.6,(0,23.5*sy,h-.25),"stainless",48,.3),chrome)
 cube(o,"flush_button_split",(.3,6.0,.1),(0,23.5*sy,h+.08),"metal_dark",0)
 return o

def paper_holder(p):
 # Round-11 repair: weighted floor plate, pole with welded collars, two real 1.3 cm arms with
 # up-turned end stops; each carries a hollow paper roll (visible kraft core) hanging on the arm,
 # the upper one with a loose tail sheet.
 # Round-13 repair (flat rigid tail card, plain blocky rolls, 15 cm cantilevers with the top roll
 # flush with the pole top): shorter 13.3 cm arms, the main roll hung 11 cm below a turned
 # finial that now caps the pole, pillow-edged rolls in an embossed tissue finish, and a real
 # 2.3 mm tail sheet that wraps over the top of the roll and falls down its front face with a
 # slight outward drape.
 h=p["height"];o=root("toilet_paper_holder_stand");fin=p["finish"]
 mat=_r11_chrome() if fin=="stainless" else create(fin)
 paper=material_variant("cotton_white","r13_tissue_embossed",ramp=("#E2DDD2","#F8F5EF"),rough=.9,
                        noise_scale=420,bump_strength=.55)
 _r11_set(cylinder(o,"floor_plate",11.5,1.6,(0,-4,.8),fin,64,4),mat)
 _r11_set(rod(o,"vertical_stand",(0,0,1.0),(0,0,h-1.5),1.25,1.25,fin,32,.6),mat)
 _r11_set(lathe(o,"pole_finial",[(0,h-3.0),(1.4,h-3.0),(1.62,h-2.4),(1.75,h-1.5),(1.58,h-.65),(1.0,h-.12),(0,h)],fin,48),mat)
 yc=-7.25;ye=-13.3
 for tag,za in (("main",h-11.0),("spare",h*.42)):
  _r11_set(cylinder(o,"%s_arm_collar"%tag,1.7,2.6,(0,0,za),fin,32,.4),mat)
  _r11_set(rod(o,"%s_paper_arm"%tag,(0,0,za),(0,ye,za),.65,.65,fin,20,.3),mat)
  _r11_set(rod(o,"%s_arm_end_stop"%tag,(0,ye,za),(0,ye,za+2.4),.65,.6,fin,20,.3),mat)
  zc=za-1.35
  _r11_ring_lathe(o,"%s_paper_roll"%tag,[(2.2,-5.25),(4.95,-5.25),(5.32,-5.12),(5.5,-4.75),(5.5,4.75),(5.32,5.12),(4.95,5.25),(2.2,5.25)],paper,(0,yc,zc),True,64)
  _r11_ring_lathe(o,"%s_cardboard_core"%tag,[(2.0,-5.3),(2.25,-5.3),(2.25,5.3),(2.0,5.3)],"gift_kraft",(0,yc,zc),True,40)
  if tag=="main":
   # Tail section in the x-z plane: an arc hugging the roll from 100 deg (just past the top)
   # round to 0 deg (the +x side), then a hanging drop that eases 0.5 cm outward; extruded
   # across the sheet width (y) as one closed 2.3 mm solid.
   ri,t,hw=5.53,.23,4.9;sec=[]
   for k in range(15):
    a=math.radians(100-100*k/14);sec.append((ri*math.cos(a),ri*math.sin(a)))
   for k in range(1,11):
    u=k/10;sec.append((ri+.5*u*u,-11.0*u))
   inn=sec;out=[]
   for k,(x,z) in enumerate(sec):
    x0,z0=sec[max(k-1,0)];x1,z1=sec[min(k+1,len(sec)-1)];tx,tz=x1-x0,z1-z0;l=math.hypot(tx,tz)
    out.append((x-t*tz/l,z+t*tx/l))
   n=len(sec);V=[]
   for y in (yc-hw,yc+hw):
    V+=[(x,y,zc+z) for x,z in inn]+[(x,y,zc+z) for x,z in out]
   F=[];flat=set()
   A,B=0,2*n                     # A: y- side, B: y+ side; inner rows 0..n-1, outer rows n..2n-1
   for k in range(n-1):
    F.append((A+k,B+k,B+k+1,A+k+1))              # inner (roll-facing) skin
    F.append((A+n+k,A+n+k+1,B+n+k+1,B+n+k))      # outer skin
    flat.add(len(F));F.append((A+k,A+k+1,A+n+k+1,A+n+k))      # y- edge
    flat.add(len(F));F.append((B+k,B+n+k,B+n+k+1,B+k+1))      # y+ edge
   flat.add(len(F));F.append((A,A+n,B+n,B))                   # top end
   flat.add(len(F));F.append((A+n-1,B+n-1,B+2*n-1,A+2*n-1))   # bottom end
   _r11_mesh(o,"paper_tail",V,F,paper,True,flat)
 return o

def backsplash(p):
 # Round-6 repair: back-painted glass (a colour coat sits behind the glass, so it reads the
 # same in EEVEE and three.js) held in a full stainless perimeter frame that reaches the
 # wall; standoff barrels run through to the wall and the socket is a flush wall plate.
 w,h=p["width"],p["height"];o=root("backsplash_glass")
 cube(o,"glass_splash_panel",(w-.6,.8,h-1.2),(0,0,h/2),p["glass"],.4)
 cube(o,"back_paint_coat",(w-.8,.3,h-1.4),(0,.57,h/2),"lacquer_sage",0)
 cube(o,"lower_rail",(w+1,2.5,2.2),(0,.35,1.1),"stainless",.5)
 cube(o,"upper_rail",(w+1,2.5,1.4),(0,.35,h-.7),"stainless",.5)
 for s in (-1,1):cube(o,"side_trim_%s"%s,(1.2,2.3,h-3.2),(s*(w/2-.2),.35,h/2+.4),"stainless",.5)
 for x in (-w/2+4.5,w/2-4.5):
  for z in (6,h-5):
   _r6_y_cyl(o,"corner_standoff_%s_%s"%(x,z),1.5,.5,(x,-.6,z),"stainless",32,.8)
   _r6_y_cyl(o,"standoff_barrel_%s_%s"%(x,z),.9,.9,(x,1.14,z),"stainless",20,.2)
 sx,sz=w*.22,h*.32
 cube(o,"socket_cutout_frame",(13,.5,9),(sx,-.6,sz),"stainless",.8)
 cube(o,"socket_face",(10.5,.7,6.5),(sx,-1.15,sz),"ceramic_white",1.5)
 for x in (-2.6,2.6):
  _r6_y_cyl(o,"socket_port_%s"%x,1.9,.5,(sx+x,-1.5,sz),"ceramic_charcoal",32,.5)
  for q in (-.75,.75):_r6_y_cyl(o,"socket_pin_%s_%s"%(x,q),.28,.3,(sx+x+q,-1.72,sz),"rubber_black",12,0)
 return o

_R11_BBOX={
 ("mirror_cabinet","single"):([-32.5,-11.73,0],[32.5,9.15,75]),
 ("shower","enclosed"):([-45,-47.6,0],[45,45,210]),  # round-17 thicker handle bar
 ("shower_head","handheld"):([-5.6,-3.0,-17.03],[15.6,7,28]),  # round-13 spiral hose loop
 ("shower_screen","fixed"):([-47.5,-1.8,0],[47.5,4.4,205]),  # round-13 bar parallel to the glass
 ("toilet","floor_compact"):([-18.3,-30.8,0],[18.3,31.5,78.13]),
 ("toilet_paper_holder","stand"):([-11.5,-15.5,0],[11.5,7.5,67]),  # round-13 shorter arms
}

def install(register):
 specs=[
 ("kitchen_wall","single_door",kitchen_wall,{"width":number("width",60,40,100,"Cabinet width"),"depth":number("depth",35,25,50,"Cabinet depth"),"height":number("height",75,55,110,"Cabinet height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Carcass"),"door":choice("lacquer_cream",("oak","walnut","lacquer_cream"),"Door")},"wall","Wall cabinet with a hinged door, inner shelf and mounting brackets"),
 ("bathtub","freestanding",bathtub,{"width":number("width",170,130,200,"Bath length"),"depth":number("depth",75,60,100,"Bath width"),"height":number("height",58,45,70,"Bath rim height"),"finish":choice("ceramic_white",("ceramic_white","lacquer_cream"),"Tub finish")},"floor","Hollow freestanding tub with rolled rim, overflow and drain"),
 ("medicine_cabinet","plain",medicine_cabinet,{"width":number("width",46,30,80,"Width"),"depth":number("depth",18,12,28,"Depth"),"height":number("height",65,45,95,"Height"),"carcass":choice("oak",("oak","lacquer_cream"),"Body"),"door":choice("lacquer_cream",("oak","lacquer_cream"),"Door")},"wall","Medicine storage with internal shelves, door and hinges"),
 ("mirror_cabinet","single",mirror_cabinet,{"width":number("width",65,45,100,"Width"),"depth":number("depth",16,12,26,"Depth"),"height":number("height",75,50,110,"Height"),"body":choice("lacquer_cream",("oak","lacquer_cream"),"Cabinet body")},"wall","Mirrored hinged door on a shelved bathroom cabinet"),
 ("shower","enclosed",shower,{"width":number("width",90,75,130,"Shower width"),"depth":number("depth",90,75,130,"Shower depth"),"height":number("height",210,190,240,"Enclosure height")},"floor","Glass enclosed shower with tray, hinged door, riser and drain"),
 ("shower_head","handheld",shower_head,{"height":number("height",28,22,40,"Head length"),"finish":choice("stainless",("stainless","metal_dark"),"Finish")},"wall","Handheld shower with hose, nozzles and grip"),
 ("shower_screen","fixed",shower_screen,{"width":number("width",95,60,140,"Panel width"),"height":number("height",205,180,235,"Panel height")},"floor","Fixed glass shower screen with stabilization rail"),
 ("toilet","floor_compact",toilet,{"width":number("width",37,32,50,"Width"),"depth":number("depth",62,52,78,"Depth"),"height":number("height",78,65,90,"Height")},"floor","Compact toilet with pedestal, bowl, seat and cistern"),
 ("toilet_paper_holder","stand",paper_holder,{"height":number("height",67,48,85,"Stand height"),"finish":choice("stainless",("stainless","metal_dark"),"Finish")},"floor","Free-standing toilet paper holder with roll and spare-roll arm"),
 ("backsplash","glass",backsplash,{"width":number("width",120,60,260,"Width"),"height":number("height",55,35,90,"Height"),"glass":choice("glass",("glass","glass_opal"),"Glass finish")},"wall","Glass kitchen splashback with mounting hardware and socket surround")
 ]
 for family,form,fn,params,mount,desc in specs:
  v={k:x["default"] for k,x in params.items()};w=v.get("width",30);d=v.get("depth",12);h=v.get("height",30)
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"bathroom" if family not in ("kitchen_wall","backsplash") else "kitchen","clearance_cm":{"front":50,"behind":5},"support_surfaces":[],"description":desc}
  # Round-6 repair: default-parameter bbox of the reframed splashback (frame reaches the wall).
  # Round-11 repair: default-parameter bboxes of the rebuilt forms (door ajar, rails, hose, bar).
  if (family,form) in _R11_BBOX:
   lo,hi=_R11_BBOX[(family,form)];md["bbox_cm"]={"min":lo,"max":hi,"size":[round(b-a,2) for a,b in zip(lo,hi)]}
  if (family,form)==("backsplash","glass"):md["bbox_cm"]={"min":[-60.5,-1.87,0],"max":[60.5,1.6,55],"size":[121,3.47,55]}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative placement; plumbing, safety and mounting require engineering review."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])
