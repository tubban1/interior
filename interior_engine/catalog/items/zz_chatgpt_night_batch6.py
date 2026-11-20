"""ChatGPT Windows night batch6: ten semantically distinct parametric interior Forms."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
import bpy,math
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create

# ---------------------------------------------------------------- round-11 private helpers
# Used only by towel_rail, vanity, washbasin, radiator and thermostat (round-11 repair); every
# other Form in this file is unchanged.
def _r11_mat(base,key,**kw):
 from interior_engine.catalog.items.tableware import material_variant
 return material_variant(base,key,**kw)

def _r11_use(ob,mat):
 if isinstance(mat,str):return ob
 for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
 return ob

def _r11_glaze(name):
 # Glossy vitreous-china glaze (same procedural ceramic graph, lower roughness) for sanitaryware.
 return _r11_mat("ceramic_white","sanitary_glaze_r11",rough=.12) if name=="ceramic_white" else name

def _r11_cyl(parent,part,r,depth,center,mat,vertices,bevel_mm,axis):
 ob=cylinder(parent,part,r,depth,center,mat if isinstance(mat,str) else "stainless",vertices,bevel_mm)
 if axis is not None:ob.rotation_euler[axis]=math.pi/2
 return _r11_use(ob,mat)

def _r11_ycyl(parent,part,r,depth,center,mat,vertices=48,bevel_mm=.5):
 return _r11_cyl(parent,part,r,depth,center,mat,vertices,bevel_mm,0)

def _r11_xcyl(parent,part,r,depth,center,mat,vertices=48,bevel_mm=.5):
 return _r11_cyl(parent,part,r,depth,center,mat,vertices,bevel_mm,1)

def _r11_zcyl(parent,part,r,depth,center,mat,vertices=48,bevel_mm=.5):
 return _r11_cyl(parent,part,r,depth,center,mat,vertices,bevel_mm,None)

def _r11_finish_mesh(ob,me,mat,sharp_deg=45):
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 for poly in me.polygons:poly.use_smooth=True
 try:me.set_sharp_from_angle(angle=math.radians(sharp_deg))
 except Exception:pass
 me.update()
 me.materials.append(create(mat) if isinstance(mat,str) else mat)
 return ob

def _r11_ring(ax,ayf,ayb,z,cy=0.0,ef=1.0,eb=None):
 """Superellipse section (cm): half-width ax, front (-Y) / back (+Y) half-depths, centre y cy,
 exponent ef on the front half and eb on the back half (small = squarer). ax<=0 -> pole."""
 return (ax,ayf,ayb,z,cy,ef,ef if eb is None else eb)

def _r11_shell(parent,part,rings,mat,seg=64,sharp_deg=50):
 """One closed, welded shell skinned through superellipse rings (first and last are poles)."""
 verts=[];idx=[]
 for ax,ayf,ayb,z,cy,ef,eb in rings:
  if ax<=0:
   idx.append([len(verts)]);verts.append((0.0,cy/100,z/100));continue
  r=[]
  for i in range(seg):
   t=2*math.pi*i/seg;c,s=math.cos(t),math.sin(t);e=eb if s>0 else ef
   x=ax*math.copysign(abs(c)**e,c);y=cy+(ayb if s>0 else ayf)*math.copysign(abs(s)**e,s)
   r.append(len(verts));verts.append((x/100,y/100,z/100))
  idx.append(r)
 faces=[]
 for a,b in zip(idx,idx[1:]):
  if len(a)==1:faces+=[(a[0],b[(k+1)%seg],b[k]) for k in range(seg)]
  elif len(b)==1:faces+=[(a[k],a[(k+1)%seg],b[0]) for k in range(seg)]
  else:faces+=[(a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]) for k in range(seg)]
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part)
 return _r11_finish_mesh(ob,me,mat,sharp_deg)

def _r11_basin_rings(bx,ayf,ayb,cy,depth,ef=.9,eb=.7):
 """Inner bowl skin from the rim (z=0) down to the floor pole (z=-depth), relative heights."""
 prof=[(1.0,0),(.985,.5),(.96,1.5),(.92,4),(.84,depth*.52),(.68,depth*.74),(.45,depth*.89),(.2,depth*.975)]
 return [(bx*k,ayf*k,ayb*k,-dz,cy,ef,eb) for k,dz in prof]+[(0,0,0,-depth,cy,ef,eb)]

def _r11_lift(rings,z0):
 return [(a,b,c,z+z0,cy,ef,eb) for a,b,c,z,cy,ef,eb in rings]

def _r11_mixer(o,part,x,y,z0,reach,mat="stainless"):
 """Single-lever basin mixer standing on a deck at height z0: flange, softly tapered turned body,
 cartridge hub, a solid rear-rising lever, a tapered spout pointing -Y and a small aerator.
 Top of the lever is ~z0+13.85, lever tail ~y+6.04, spout tip y-reach (cm)."""
 from interior_engine.catalog.items.lamp import lathe,rod
 _r11_zcyl(o,part+"_flange",2.5,.7,(x,y,z0+.25),mat,48,2)
 b=lathe(o,part+"_body",[(0,z0+.4),(2.0,z0+.4),(1.95,z0+6),(1.85,z0+10.2),(1.6,z0+10.9),(0,z0+11.1)],"stainless",48)
 b.location=(x/100,y/100,0);_r11_use(b,mat)
 _r11_use(rod(o,part+"_spout",(x,y-1.0,z0+8.6),(x,y-reach,z0+8.0),1.05,.85,"stainless",32,.4),mat)
 _r11_zcyl(o,part+"_aerator",.6,.6,(x,y-reach+.9,z0+7.25),"metal_light",24,.2)
 _r11_zcyl(o,part+"_cartridge_hub",1.5,1.3,(x,y,z0+11.4),mat,48,2.5)
 lv=cube(o,part+"_lever",(1.1,6.4,.6),(x,y+2.9,z0+12.6),"stainless",2.5,3)
 lv.rotation_euler[0]=math.radians(18);_r11_use(lv,mat)

def towel_rail(p):
 # Round-11 repair: a real 1.9 cm tube bar held at both ends by two wall posts. Each post rises
 # from a 5.2 cm wall rosette (axis along Y, flat against the wall at +Y) and ends in a rounded
 # bar bracket that the tube runs into, so every part is visibly carrying the bar.
 w=p["width"];f=p["finish"];o=root("towel_rail_bar")
 R=2.6;xp=w/2-R;zc=R;yb=4.2;yr=-2.8
 for s in (-1,1):
  x=s*xp
  _r11_ycyl(o,"wall_rosette_%s"%s,R,1.0,(x,yb-.5,zc),f,48,1.5)
  _r11_ycyl(o,"wall_post_%s"%s,.9,6.2,(x,yr+3.1,zc),f,32,.5)
  _r11_xcyl(o,"bar_bracket_%s"%s,1.4,2.8,(x,yr,zc),f,40,4)
 _r11_xcyl(o,"towel_bar",.95,2*xp,(0,yr,zc),f,48,.5)
 return o

def vanity(p):
 # Round-11 repair: floor-standing vanity built like the real product. Carcass sides run to the
 # floor with a 5 cm recessed toe-kick; two overlay doors with a 4 mm centre reveal and vertical
 # bar pulls close the whole front up to the top; an integrated basin top (one welded shell:
 # 3 cm slab with a recessed rounded bowl, floor, drain, overflow) carries a single-lever mixer
 # on the rear tap deck.
 from interior_engine.catalog.items._casework import panel,handle
 w,d,h=p["width"],p["depth"],p["height"];body=p["body"];o=root("vanity_single")
 T=3.0;zc=h-T;cw=w/2-1.0;yb=d/2-.4;yf=-d/2+2.6;kick=8.4;inner=2*cw-3.4
 for s in (-1,1):panel(o,"carcass_side_%s"%s,(1.8,yb-yf,zc+.2),(s*(cw-.9),(yb+yf)/2,(zc+.2)/2),body,2.0)
 panel(o,"bottom_board",(inner,yb-.7-yf,1.8),(0,(yb-.7+yf)/2,kick+.9),body,1.2)
 panel(o,"back_panel",(inner,.8,zc+.2-kick-1.8),(0,yb-.4,(kick+1.8+zc+.2)/2),body,.8)
 panel(o,"recessed_toe_kick",(inner,1.8,kick+.2),(0,yf+5.0,(kick+.2)/2),body,1.0)
 dz0,dz1=kick+.3,zc-.3;yd=yf-.05
 for s in (-1,1):
  panel(o,"door_%s"%s,(cw-.2,1.9,dz1-dz0),(s*(cw+.2)/2,yd-.95,(dz0+dz1)/2),body,2.0)
  handle(o,"door_%s_pull"%s,s*4.0,dz1-11,yd-1.9,"bar_dark",False,16,body)
 # integrated basin top
 top=_r11_glaze(p["top"]);cyb=-d*.04;bx=min(w*.27,24);ayf,ayb=d*.30,d*.26;Dp=14.0
 outer=[(.25,15.2),(.5,14.6),(.72,12.6),(.88,9.5),(.97,6.0),(1.02,T)]
 rings=[_r11_ring(0,0,0,h-Dp-1.3,cyb)]
 rings+=[_r11_ring(bx*k+1.3,ayf*k+1.3,ayb*k+1.3,h-dz,cyb,.9,.7) for k,dz in outer]
 E=.1
 rings+=[_r11_ring(w/2-.3,d/2-.3,d/2-.3,h-T,0,E),_r11_ring(w/2,d/2,d/2,h-T+.3,0,E),
         _r11_ring(w/2,d/2,d/2,h-.4,0,E),_r11_ring(w/2-.4,d/2-.4,d/2-.4,h,0,E)]
 rings+=_r11_lift(_r11_basin_rings(bx,ayf,ayb,cyb,Dp),h)
 _r11_shell(o,"integrated_basin_top",rings,top,64)
 _r11_zcyl(o,"pop_up_waste",1.9,.4,(0,cyb,h-Dp+.1),"stainless",40,1)
 ov=_r11_ycyl(o,"overflow_slot",.7,.8,(0,cyb-ayf*.9424,h-2.6),"ceramic_charcoal",24,.2);ov.scale[0]=1.6
 ty=(cyb+ayb+d/2)/2
 _r11_mixer(o,"basin_mixer",0,ty,h,min(12.0,ty-cyb-ayb*.1))
 return o

def washbasin(p):
 # Round-11 repair: a real pedestal washbasin. The basin is one welded glazed shell: flat back
 # against the wall, rounded front apron, a 15 cm deep recessed bowl with drain and overflow and
 # a rear tap deck carrying a single-lever mixer. A flared pedestal (wider foot, slim waist,
 # trumpet top) runs up into the basin underside.
 from interior_engine.catalog.items.lamp import lathe
 w,d,h=p["width"],p["depth"],p["height"];o=root("washbasin_pedestal")
 glaze=_r11_glaze("ceramic_white");ax,ay=w/2,d/2;zt=h-19
 def R(k,dz,off=0):return _r11_ring(ax*k-off,ay*k-off,ay*k-off,h-dz,0,.85,.12)
 rings=[_r11_ring(0,0,0,zt)]+[R(.38,19),R(.78,18.2),R(.93,16.2),R(.99,12.5),R(1.0,8),R(1.0,1.0),R(1.0,.15,.35),R(1.0,0,.9)]
 cyb=-d*.05;bx,byf,byb=w*.36,d*.34,d*.25;Dp=15.0
 rings+=_r11_lift(_r11_basin_rings(bx,byf,byb,cyb,Dp),h)
 _r11_shell(o,"basin_shell",rings,glaze,72)
 _r11_zcyl(o,"pop_up_waste",2.0,.5,(0,cyb,h-Dp+.15),"stainless",40,1)
 ov=_r11_ycyl(o,"overflow_slot",.7,.8,(0,cyb-byf*.9424,h-2.6),"ceramic_charcoal",24,.2);ov.scale[0]=1.8
 s=min(w,d*1.2);py=d*.06
 prof=[(0,0),(s*.2,0),(s*.2+.1,.6),(s*.2-.5,1.6),(s*.165,4),(s*.145,zt*.18),(s*.14,zt*.46),(s*.143,zt*.71),
       (s*.16,zt*.86),(s*.2,zt*.95),(s*.24,zt+1.0),(0,zt+1.2)]
 pd=lathe(o,"flared_pedestal",prof,"ceramic_white",64);pd.location=(0,py/100,0);_r11_use(pd,glaze)
 ty=(cyb+byb+ay)/2
 _r11_mixer(o,"basin_mixer",0,ty,h,min(12.0,ty-cyb-byb*.2))
 return o

def _r11_fluted_panel(o,part,w,z0,z1,y_flat,y_crest,amp,pitch,mat):
 """Pressed-steel water panel: flat inner face at y_flat, outer face at y_crest with rounded
 vertical flutes (seams pressed in by amp), welded ends; one closed mesh."""
 n=max(4,round(w/pitch));p=w/n;N=n*12;sg=1 if y_flat>y_crest else -1
 V=[];F=[]
 for i in range(N+1):
  x=-w/2+w*i/N;t=(1+math.cos(2*math.pi*(x+w/2)/p-math.pi))/2;yf=y_crest+sg*amp*t**4
  for y,z in ((yf,z0),(yf,z1),(y_flat,z0),(y_flat,z1)):V.append((x/100,y/100,z/100))
 for i in range(N):
  a,b=4*i,4*i+4
  F+=[(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a+1,b+1,b+3,a+3),(a,a+2,b+2,b)]
 F+=[(0,1,3,2),(4*N,4*N+2,4*N+3,4*N+1)]
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=.002;bv.segments=2
 bv.limit_method="ANGLE";bv.angle_limit=math.radians(60)
 return _r11_finish_mesh(ob,me,mat,50)

def radiator(p):
 # Round-11 repair: a double panel convector radiator (type 21). Two closed pressed-steel water
 # panels with rounded vertical flutes, convector fins between them, a slotted top grille and
 # side covers in satin powder-coat steel; two wall brackets hook the rear panel. Valves are
 # plumbed: a tail from each bottom corner into a valve body, a pipe from each body back into
 # the wall (with rosette), a white thermostatic head on the right and a lockshield cap left.
 from interior_engine.catalog.items._casework import boxes
 w,h,d=p["width"],p["height"],p["depth"];o=root("radiator_panel")
 mat=_r11_mat(p["finish"],"radiator_satin_%s_r11"%p["finish"],rough=.5)
 g=min(4.0,max(1.0,d*.26));t=1.8 if d>=9 else 1.5
 ya=-d/2+t;yr=d/2-g-t;ym=(ya+yr)/2
 _r11_fluted_panel(o,"front_water_panel",w,0,h,ya,-d/2,.55,3.3,mat)
 _r11_fluted_panel(o,"rear_water_panel",w,0,h,yr,d/2-g,.55,3.3,mat)
 fins=[];x=-(w/2-1.0)
 while x<=w/2-1.0+1e-6:fins.append(((.12,yr-ya+.2,h-3.4),(x,ym,2.0+(h-3.4)/2)));x+=1.0
 boxes(o,"convector_fins",fins,"metal_dark",0)
 n=int((w-1.6-.55)/1.3)+1;x0=-(n-1)*1.3/2
 _r11_use(boxes(o,"top_grille_slats",[((.55,yr-ya+.2,.7),(x0+i*1.3,ym,h-.65)) for i in range(n)],"stainless",.6),mat)
 for s in (-1,1):_r11_use(cube(o,"side_cover_%s"%s,(.4,yr-ya+.3,h-.4),(s*(w/2-.25),ym,.3+(h-.4)/2),"stainless",.5),mat)
 for s in (-1,1):
  x=s*w*.3
  _r11_use(cube(o,"wall_bracket_plate_%s"%s,(3.2,.5,9),(x,d/2-.25,h-7.5),"stainless",.8),mat)
  _r11_use(cube(o,"wall_bracket_arm_%s"%s,(1.6,g-.2,1.4),(x,d/2-g/2-.3,h-4.5),"stainless",.5),mat)
 for s,tag in ((1,"thermostatic"),(-1,"lockshield")):
  xs=s*(w/2+3.6)
  _r11_xcyl(o,"%s_valve_tail"%tag,.9,4.4,(s*(w/2+1.6),ym,4.0),"stainless",32,.4)
  _r11_zcyl(o,"%s_valve_body"%tag,1.4,4.8,(xs,ym,4.0),"stainless",32,.8)
  _r11_ycyl(o,"%s_supply_pipe"%tag,.8,d/2-.3-ym,(xs,(ym+d/2-.3)/2,2.4),"stainless",32,.3)
  _r11_ycyl(o,"%s_pipe_rosette"%tag,1.8,.5,(xs,d/2-.25,2.4),"stainless",40,.8)
 xs=w/2+3.6
 _r11_zcyl(o,"thermostatic_collar",1.6,.8,(xs,ym,6.6),"stainless",40,.6)
 _r11_zcyl(o,"thermostatic_head",2.2,6.0,(xs,ym,9.8),"lacquer_cream",48,3)
 _r11_zcyl(o,"lockshield_cap",1.1,1.6,(-xs,ym,7.0),"stainless",32,.6)
 return o

def acoustic_panel(p):
 w,h=p["width"],p["height"];o=root("acoustic_panel_felt")
 cube(o,"recycled_felt_back",(w,3,h),(0,0,h/2),p["felt"],.4)
 for i in range(9):
  x=(i-4)*w/10
  cube(o,"vertical_acoustic_fin_%02d"%i,(w/20,5,h-8),(x,-2,h/2),p["felt"],.4)
 for x in (-w*.35,w*.35):
  for z in (12,h-12):cube(o,"concealed_mount_%s_%s"%(x,z),(5,2,6),(x,2,z),"metal_dark",.2)
 return o

def _r6_tilt(ob,axis,deg):
 # round-6 private helper: object-level tilt (used only by the repaired Forms below)
 ob.rotation_euler[axis]=math.radians(deg);return ob

def _r6_disc_grid(parent,part,centers,radius,z_low,z_high,material,seg=12):
 """One welded-per-disc mesh of short closed prisms (cm) -> dark perforation marks."""
 verts=[];faces=[]
 for cx,cy in centers:
  k=len(verts)
  for z in (z_low,z_high):
   for i in range(seg):
    a=2*math.pi*i/seg
    verts.append(((cx+radius*math.cos(a))/100,(cy+radius*math.sin(a))/100,z/100))
  for i in range(seg):
   j=(i+1)%seg
   faces.append((k+i,k+j,k+seg+j,k+seg+i))
  faces.append(tuple(k+i for i in reversed(range(seg))))
  faces.append(tuple(k+seg+i for i in range(seg)))
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(create(material))
 return ob

def _r14_shell(parent,part,xo,zo0,zo1,xi,zi0,zi1,yf,yb,back_t,mat,bevel_mm):
 """Round-14 (built_in_niche only): one closed, welded rectangular shell (cm), symmetric in x.
 Outer section x +-xo, z zo0..zo1; inner opening x +-xi, z zi0..zi1; front face at yf, back at yb.
 back_t None -> an open ring (face frame); otherwise an open-front tray whose back is back_t thick."""
 def rect(x,z0,z1,y):return [(-x,y,z0),(x,y,z0),(x,y,z1),(-x,y,z1)]
 V=rect(xo,zo0,zo1,yf)+rect(xi,zi0,zi1,yf)+rect(xo,zo0,zo1,yb)+rect(xi,zi0,zi1,yb if back_t is None else yb-back_t)
 OF,IF,OB,IB=0,4,8,12;F=[]
 for k in range(4):
  n=(k+1)%4
  F.append((OF+k,OF+n,IF+n,IF+k))          # front ring
  F.append((OF+k,OB+k,OB+n,OF+n))          # outer walls
  F.append((IF+k,IF+n,IB+n,IB+k))          # inner walls
  if back_t is None:F.append((OB+k,IB+k,IB+n,OB+n))   # back ring
 if back_t is not None:F+=[(OB+3,OB+2,OB+1,OB+0),(IB+0,IB+1,IB+2,IB+3)]
 me=bpy.data.meshes.new(part);me.from_pydata([(x/100,y/100,z/100) for x,y,z in V],[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
 _r11_finish_mesh(ob,me,mat,30)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=3
 bv.limit_method="ANGLE";bv.angle_limit=math.radians(40)
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 return ob

def _r14_led_glow():
 # warm 2700 K LED diffuser that reads lit (same idea as strip_light's r13 glow), niche only
 m=_r11_mat("bulb_opal","niche_led_glow_r14",color="#F7ECDC",rough=.42)
 pr=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 pr.inputs["Emission Strength"].default_value=8.0
 return m

def built_in_niche(p):
 # Round-14 repair (review: black fixing tabs read as clips, a paler top lid with an uneven rear
 # overhang, and a closed oak box that read as a freestanding bookcase with invisible lights).
 # Now a recessed wall-niche insert: one welded face-frame ring (the only part proud of the wall,
 # full w x h) around a one-piece timber lining tray (same finish and grain on every face, lapped
 # 1.5 mm by the frame), housed in a plain matte gypsum back box that is all you see from
 # behind (no fixing hardware, no lip). The recess is lit: a warm LED line just behind the head of
 # the frame and two flush LED downlight discs in the lining head. Outside size unchanged.
 w,d,h=p["width"],p["depth"],p["height"];o=root("built_in_niche_rect");f=p["finish"]
 fw,ft,bt=5.5,1.8,1.8              # frame width / frame thickness / lining thickness
 yf=-d/2                           # wall face = frame front
 xi,zi0,zi1=w/2-fw+.15,fw-.15,h-fw+.15        # lining inner (frame laps it 1.5 mm)
 xo,zo0,zo1=xi+bt,zi0-bt,zi1+bt               # lining outer
 ly0,ly1=yf+ft-.1,d/2-.6                      # lining front (0.1 into frame) / back
 _r14_shell(o,"face_frame",w/2,0,h,w/2-fw,fw,h-fw,yf,yf+ft,None,f,2.5)
 _r14_shell(o,"niche_lining",xo,zo0,zo1,xi,zi0,zi1,ly0,ly1,bt,f,1.5)
 _r14_shell(o,"plaster_back_box",xo+.55,zo0-.55,zo1+.55,xo+.05,zo0-.05,zo1+.05,ly0,d/2,.5,"stone_light",1.5)
 # two shelves housed 0.2 cm into the lining sides and back, set 1.2 cm behind the frame
 sy0,sy1=yf+ft+1.2,ly1-bt+.2
 for i,zs in enumerate((h*.36,h*.66)):
  cube(o,"display_shelf_%d"%i,(2*xi+.4,sy1-sy0,2.4),(0,(sy0+sy1)/2,zs),f,1.5)
 glow=_r14_led_glow()
 # LED line: aluminium profile let 0.5 mm into the lining head just behind the frame, opal diffuser below
 ly=yf+ft+1.4
 cube(o,"led_profile",(2*xi-2.0,1.6,.8),(0,ly,zi1-.35),"metal_light",.3)
 _r11_use(cube(o,"led_line_diffuser",(2*xi-2.6,1.1,.5),(0,ly,zi1-.95),"bulb_opal",.6),glow)
 # two flush downlight discs mid-depth in the lining head
 yc=(sy0+ly1-bt)/2
 for s in (-1,1):
  x=s*xi*.5
  cylinder(o,"downlight_trim_%s"%s,3.0,.4,(x,yc,zi1-.15),"stainless",48,.8)
  _r11_use(cylinder(o,"downlight_%s"%s,2.3,.3,(x,yc,zi1-.4),"bulb_opal",48,.6),glow)
 return o

def ceiling_panel(p):
 # Round-6 repair: hangs below the ceiling plane (z=0). Room-facing underside is a
 # framed fabric field with a dense visible perforation grid; four wire hangers run from
 # ceiling anchors to grippers on two carrier rails fixed to the panel back.
 w,d=p["width"],p["depth"];o=root("ceiling_panel_acoustic")
 cube(o,"perforated_panel",(w-1.6,d-1.6,4),(0,0,-13.9),p["finish"],.6)
 for s in (-1,1):
  cube(o,"edge_trim_x_%s"%s,(1,d,4.4),(s*(w/2-.5),0,-13.8),"metal_light",.5)
  cube(o,"edge_trim_y_%s"%s,(w-1.6,1,4.3),(0,s*(d/2-.55),-13.8),"metal_light",.5)
 nx=int((w-12)/3.5)+1;ny=int((d-12)/3.5)+1
 pts=[(-(w/2-6)+i*(w-12)/(nx-1),-(d/2-6)+j*(d-12)/(ny-1)) for i in range(nx) for j in range(ny)]
 _r6_disc_grid(o,"perforation_field",pts,.7,-15.96,-15.6,"rubber_black")
 for sy in (-1,1):
  y=sy*d*.34
  cube(o,"carrier_rail_%s"%sy,(w*.86,2.4,1.4),(0,y,-11.3),"metal_light",.4)
  for sx in (-1,1):
   x=sx*w*.36
   cylinder(o,"wire_gripper_%s_%s"%(sx,sy),.6,2.4,(x,y,-9.5),"stainless",20,.3)
   line(o,"hanger_wire_%s_%s"%(sx,sy),[(x,y,-8.6),(x,y,-.6)],.9,"stainless")
   cylinder(o,"ceiling_anchor_%s_%s"%(sx,sy),1.6,1,(x,y,-.5),"stainless",24,.3)
 return o

_R10_CARPET={"linen":("wool_rug","wool_rug_clay"),"metal_dark":("wool_rug_charcoal","wool_rug")}
# Round-12 (floor_finish only): field ramp (None = stock wool colours) and a one-shade-deeper
# self-coloured ramp for the serged edge, as Form-local variants of the stock wool-rug graph.
_R12_CARPET_TONES={"linen":(("#B8A88C","#E9DFCB"),("#A8977A","#D3C6AE")),
                   "metal_dark":((None),("#3D3B38","#5E5C57"))}

def _r12_hash(i,j):
 v=math.sin(i*127.1+j*311.7)*43758.5453
 return v-math.floor(v)

def _r12_noise(x,y,cell):
 # smooth value noise 0..1 on a `cell` cm lattice (floor_finish only)
 gx,gy=x/cell,y/cell;i,j=math.floor(gx),math.floor(gy);fx,fy=gx-i,gy-j
 fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
 a,b=_r12_hash(i,j),_r12_hash(i+1,j);c,e=_r12_hash(i,j+1),_r12_hash(i+1,j+1)
 return (a+(b-a)*fx)*(1-fy)+(c+(e-c)*fx)*fy

def _r12_ss(t):
 t=max(0.0,min(1.0,t));return t*t*(3-2*t)

def _r10_rrect_loop(hx,hy,r,z,steps=4):
 # round-10 private helper (floor_finish only): closed rounded-rectangle path at height z
 pts=[]
 for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  for k in range(steps+1):
   a=math.radians(a0+90*k/steps)
   pts.append((sx*(hx-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a),z))
 return pts+[pts[0]]

# Round-14 (floor_finish only): richer mid-tone heathered wool field (linen = warm camel/taupe,
# metal_dark = graphite) with a visible pile: ~1 cm tuft speckle, soft nap shading patches (the pile
# direction, slightly elongated along Y) and a stronger pile bump; binding a dark contrasting tape.
def _r14_binding(parent,part,w,d,mat,a=1.6,hz=.75,rc=4.0,steps=8,m=24,e=.55):
 """Round-14 (floor_finish only): welded, closed binding-tape tube swept round a rounded
 rectangle. Outer edge exactly at w/2, d/2 (corner radius rc), tape a cm half-width, flattened
 (superellipse exponent e) section 2*hz tall resting on the floor."""
 hx,hy,r=w/2-a,d/2-a,rc-a;path=[]
 for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  for k in range(steps+1):
   t=math.radians(a0+90*k/steps);path.append((sx*(hx-r)+r*math.cos(t),sy*(hy-r)+r*math.sin(t),math.cos(t),math.sin(t)))
 V=[];F=[];n=len(path)
 for x,y,nx,ny in path:
  for j in range(m):
   f=2*math.pi*j/m;c,s_=math.cos(f),math.sin(f)
   u=a*math.copysign(abs(c)**e,c);v=hz+hz*math.copysign(abs(s_)**e,s_)
   V.append((x+nx*u,y+ny*u,v))
 for i in range(n):
  for j in range(m):
   i2,j2=(i+1)%n,(j+1)%m;F.append((i*m+j,i2*m+j,i2*m+j2,i*m+j2))
 me=bpy.data.meshes.new(part);me.from_pydata([(x/100,y/100,z/100) for x,y,z in V],[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
 return _r11_finish_mesh(ob,me,mat,70)

_R14_CARPET={"linen":(("#64503C","#9C8062"),("#2E2620","#463A30")),
             "metal_dark":(("#3C3A37","#6A6761"),("#171615","#2A2826"))}

def _r14_carpet_mats(base,fin):
 import bpy as _b
 from interior_engine.materials.pbr import rgba
 fr,er=_R14_CARPET[fin]
 # Round-16: the r14 graph had ~9 cm heather blotches and a 6 cm nap patch noise; the GLB bake
 # tiles the field every 50-60 cm, so those blotches showed as a repeating suede/felt motif.
 # Now only fine, uniform cut-pile detail survives in the texture (fibre heather ~2.5 mm, tuft
 # cells ~8 mm, strong pile bump); all larger-scale variation comes from the non-periodic
 # geometric pile sheet in floor_finish(), so nothing repeats with the bake tile.
 fk="carpet_field_r16_"+fin;new=_b.data.materials.get("Interior/"+fk) is None
 fm=_r11_mat(base,fk,ramp=fr,bump_strength=1.0)
 if new:
  nt=fm.node_tree;ns,lk=nt.nodes,nt.links
  for n in ns:
   if n.type=="TEX_NOISE":
    n.inputs["Scale"].default_value=400.0;n.inputs["Detail"].default_value=2.0  # fibre heather ~2.5 mm
   if n.type=="TEX_VORONOI":n.inputs["Scale"].default_value=130.0  # cut-pile tufts ~8 mm
   if n.type=="MIX_RGB":n.inputs[0].default_value=.72               # tuft-dominated speckle
   if n.type=="BUMP":n.inputs["Distance"].default_value=.0030
  pr=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
  pr.inputs["Sheen Tint"].default_value=rgba(fr[1])
 bk="carpet_binding_r14_"+fin;newb=_b.data.materials.get("Interior/"+bk) is None
 em=_r11_mat(base,bk,ramp=er,rough=.7)
 if newb:
  # dark tape must stay dark: the stock wool sheen (light tint) bleached it grey at grazing angles
  bp=next(n for n in em.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
  bp.inputs["Sheen Weight"].default_value=.08;bp.inputs["Sheen Tint"].default_value=rgba(er[1])
  bp.inputs["Specular IOR Level"].default_value=.3
 return fm,em

# Round-26 (floor_finish only). Review: flat tan slab with no visible pile, speckled/cloudy top
# with no tuft or loop structure, a hard dark-brown binding like a tray rim, and no design.
# Now a hand-tufted, carved wool rug in tone-on-tone wool:
# - field: high cut pile (1.8-2.0 cm) in a light heathered oat (graphite for metal_dark) with
#   visible ~6 mm tufts in 4.5 mm tufting rows;
# - a 12 cm border band in a lower (1.45 cm) loop pile of a deeper tone of the same wool, with
#   2 cm loop rows running parallel to the edge (mitred at the corners);
# - carved (sheared) grooves showing the darker backing: one between border and field, a fine
#   inner line, and a windowpane lattice across the field;
# - a narrow 2 cm binding in the border tone (matching edge, no contrasting rim).
_R26_CARPET={"linen":{"field":("#9E8B6C","#D6C8AD"),"border":("#7F6851","#AC937A"),
                      "groove":("#5A4A3B","#7A6753"),"binding":("#76614D","#9C846C")},
             "metal_dark":{"field":("#4D4B47","#77746E"),"border":("#363533","#57554F"),
                           "groove":("#242322","#3A3836"),"binding":("#3A3936","#5A5853")}}

def _r26_carpet_mat(key,ramp,kind):
 """Form-local wool-rug variant (floor_finish only). kind: 'cut' (tufted cut pile in rows),
 'loop' (loop-pile rows), 'plain' (backing / binding tape, fine tuft only)."""
 import bpy as _b
 from interior_engine.materials.pbr import rgba
 m=_b.data.materials.get("Interior/"+key)
 if m is not None:return m
 m=_r11_mat("wool_rug",key,ramp=ramp)
 nt=m.node_tree;ns,lk=nt.nodes,nt.links
 pos=next(n for n in ns if n.type=="NEW_GEOMETRY").outputs["Position"]
 mot=next(n for n in ns if n.type=="TEX_NOISE")
 vor=next(n for n in ns if n.type=="TEX_VORONOI")
 inv=next(n for n in ns if n.type=="MATH" and n.operation=="SUBTRACT")
 mix=next(n for n in ns if n.type=="MIX_RGB")
 bump=next(n for n in ns if n.type=="BUMP")
 pr=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
 mot.inputs["Scale"].default_value=90.0;mot.inputs["Detail"].default_value=3.0  # ~1 cm yarn heather
 def wave(direction,period_m,distortion=0.0):
  wv=ns.new("ShaderNodeTexWave");wv.wave_type="BANDS";wv.bands_direction=direction
  wv.inputs["Scale"].default_value=2*math.pi/(20.0*period_m)
  wv.inputs["Distortion"].default_value=distortion;wv.inputs["Detail"].default_value=1.0
  lk.new(pos,wv.inputs["Vector"]);return wv
 def madd(src,a,b):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY_ADD"
  lk.new(src,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
 def mul(x,y):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY";lk.new(x,n.inputs[0]);lk.new(y,n.inputs[1]);return n.outputs[0]
 if kind=="cut":
  vor.inputs["Scale"].default_value=165.0;vor.inputs["Randomness"].default_value=.9  # ~6 mm tufts
  rows=wave("Y",.0045,.6)
  h=mul(inv.outputs[0],madd(rows.outputs["Fac"],.35,.65))
  mix.inputs[0].default_value=.72;bump.inputs["Strength"].default_value=.85;bump.inputs["Distance"].default_value=.0035
  pr.inputs["Sheen Weight"].default_value=.32
 elif kind=="loop":
  # bouclé loops ~7 mm (isotropic; the loop rows themselves are geometric ridges)
  vor.inputs["Scale"].default_value=140.0;vor.inputs["Randomness"].default_value=.6
  h=inv.outputs[0]
  mix.inputs[0].default_value=.75;bump.inputs["Strength"].default_value=.9;bump.inputs["Distance"].default_value=.0040
  pr.inputs["Sheen Weight"].default_value=.22
 else:
  vor.inputs["Scale"].default_value=420.0
  h=inv.outputs[0]
  mix.inputs[0].default_value=.5;bump.inputs["Strength"].default_value=.5;bump.inputs["Distance"].default_value=.0012
  pr.inputs["Sheen Weight"].default_value=.08
 lk.new(h,mix.inputs[2]);lk.new(h,bump.inputs["Height"])
 pr.inputs["Sheen Tint"].default_value=rgba(ramp[1])
 return m

def _r26_axis(A,walls,step,gap=.04,fine=None):
 """Grid coordinates on [-A, A] (cm) with a pair of lines gap either side of each wall;
 intervals whose midpoint satisfies fine(q) use the step fine[1] instead."""
 pts={-A,A}
 for q in walls:
  if -A<q-gap and q+gap<A:pts.add(round(q-gap,5));pts.add(round(q+gap,5))
 pts=sorted(pts);out=[pts[0]]
 for p0,p1 in zip(pts,pts[1:]):
  st=fine[1] if fine and fine[0]((p0+p1)/2) else step
  n=max(1,math.ceil((p1-p0)/st-1e-9))
  for k in range(1,n+1):out.append(p0+(p1-p0)*k/n)
 return out

def _r26_split(V,q):
 """Two triangles of quad q (vertex indices into V) along the diagonal whose halves are most
 coplanar (floor_finish only)."""
 def nrm(a,b,c):
  (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=V[a],V[b],V[c]
  ux,uy,uz=x1-x0,y1-y0,z1-z0;vx,vy,vz=x2-x0,y2-y0,z2-z0
  n=(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx);L=math.sqrt(sum(c_*c_ for c_ in n)) or 1.0
  return tuple(c_/L for c_ in n)
 a,b,c,d=q
 s1=((a,b,c),(a,c,d));s2=((a,b,d),(b,c,d))
 def flat(sp):
  n1,n2=nrm(*sp[0]),nrm(*sp[1]);return sum(x*y for x,y in zip(n1,n2))
 return list(s1 if flat(s1)>=flat(s2) else s2)

# Round-27 (floor_finish only). Review f29: field read as flat felt/vinyl, the carved windowpane
# grooves and 3x2 panels read as floor tiles, and the plain border + inner band read as a printed
# frame. Rebuilt as a plain bound area carpet: one continuous cut-pile field (no grid, no bands)
# whose geometry carries real tufts (~9 mm, +-2.5 mm height) and soft nap swirls (~8-20 cm) so the
# pile reads at catalog distance, finished by a real rolled binding tape; the pile stands 2.0 cm
# proud of the floor, visibly thicker than the 1.8 cm tape at the edge.
_R27_CARPET={"linen":{"field":("#6F5C43","#BFAA86"),"binding":("#5E4D3C","#7E6A55")},
             "metal_dark":{"field":("#353331","#6E6B65"),"binding":("#232221","#3A3936")}}

def _r27_pile_mat(key,ramp,kind):
 """Form-local wool cut-pile variant (floor_finish only). kind 'pile': heathered cut pile with
 fibre-scale (~3 mm) noise bump, ~5 mm tuft cells and +-8 % tonal heather at ~2-4 cm;
 kind 'tape': tight woven binding tape."""
 import bpy as _b
 from interior_engine.materials.pbr import rgba
 m=_b.data.materials.get("Interior/"+key)
 if m is not None:return m
 m=_r11_mat("wool_rug",key,ramp=ramp)
 nt=m.node_tree;ns,lk=nt.nodes,nt.links
 pos=next(n for n in ns if n.type=="NEW_GEOMETRY").outputs["Position"]
 mot=next(n for n in ns if n.type=="TEX_NOISE")
 vor=next(n for n in ns if n.type=="TEX_VORONOI")
 inv=next(n for n in ns if n.type=="MATH" and n.operation=="SUBTRACT")
 mix=next(n for n in ns if n.type=="MIX_RGB")
 bump=next(n for n in ns if n.type=="BUMP")
 cr=next(n for n in ns if n.type=="VALTORGB")
 pr=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
 def tex_noise(scale,detail):
  n=ns.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
  n.inputs["Roughness"].default_value=.55;lk.new(pos,n.inputs["Vector"]);return n.outputs["Fac"]
 def madd(src,a,b):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY_ADD"
  lk.new(src,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
 def mul(x,y):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY";lk.new(x,n.inputs[0]);lk.new(y,n.inputs[1]);return n.outputs[0]
 def add(x,y):
  n=ns.new("ShaderNodeMath");n.operation="ADD";lk.new(x,n.inputs[0]);lk.new(y,n.inputs[1]);return n.outputs[0]
 if kind=="pile":
  mot.inputs["Scale"].default_value=35.0;mot.inputs["Detail"].default_value=3.0     # 2-4 cm yarn heather
  vor.inputs["Scale"].default_value=200.0;vor.inputs["Randomness"].default_value=.95 # ~5 mm tuft cells
  fibre=tex_noise(330.0,6.0)                                                         # ~3 mm fibre noise
  # tuft dome (inv) modulated by fibre noise -> per-tuft fibre ends; drives colour and bump
  h=mul(inv.outputs[0],madd(fibre,.6,.55))
  mix.inputs[0].default_value=.45
  lk.new(h,mix.inputs[2]);lk.new(add(h,madd(fibre,.35,0.0)),bump.inputs["Height"])
  cr.color_ramp.elements[0].position=.28;cr.color_ramp.elements[1].position=.74
  bump.inputs["Strength"].default_value=1.0;bump.inputs["Distance"].default_value=.0040
  pr.inputs["Sheen Weight"].default_value=.35;pr.inputs["Sheen Roughness"].default_value=.6
  pr.inputs["Roughness"].default_value=.95
 else:
  mot.inputs["Scale"].default_value=60.0
  vor.inputs["Scale"].default_value=520.0  # ~2 mm tape weave
  mix.inputs[0].default_value=.6;lk.new(inv.outputs[0],mix.inputs[2]);lk.new(inv.outputs[0],bump.inputs["Height"])
  bump.inputs["Strength"].default_value=.6;bump.inputs["Distance"].default_value=.0010
  pr.inputs["Sheen Weight"].default_value=.08;pr.inputs["Specular IOR Level"].default_value=.3
 pr.inputs["Sheen Tint"].default_value=rgba(ramp[1])
 return m

# Round-28 (floor_finish only). Review f30: the pile read as blotchy camouflage mottling on a rigid
# slab, and the dark binding read as a separate rim / plastic tray. Now: no cm-scale noise at all in
# the pile - only an even ~9 mm tuft speckle x ~3 mm fibre texture, with a mild
# (+-4 %) yarn heather; geometry carries only +-0.8 mm per-tuft relief (no nap swirls); the binding is a
# self-coloured tape a shade deeper than the pile, rounder in section and 1.5 cm tall, so it sits
# below the 2.0 cm pile surface, which rolls softly down into it.
_R28_CARPET={"linen":{"field":("#7A664C","#C0AC8C"),"binding":("#83705A","#A38F72")},
             "metal_dark":{"field":("#3A3836","#6C6964"),"binding":("#3E3C3A","#5B5955")}}

def _r28_pile_mat(key,ramp,kind):
 """Form-local wool cut-pile variant (floor_finish only). 'pile': ~4 mm tuft cells x ~3 mm fibre
 noise, mild +-4 % heather at ~1.5 cm; 'tape': fine woven binding tape."""
 import bpy as _b
 from interior_engine.materials.pbr import rgba
 m=_b.data.materials.get("Interior/"+key)
 if m is not None:return m
 m=_r11_mat("wool_rug",key,ramp=ramp)
 nt=m.node_tree;ns,lk=nt.nodes,nt.links
 pos=next(n for n in ns if n.type=="NEW_GEOMETRY").outputs["Position"]
 mot=next(n for n in ns if n.type=="TEX_NOISE")
 vor=next(n for n in ns if n.type=="TEX_VORONOI")
 inv=next(n for n in ns if n.type=="MATH" and n.operation=="SUBTRACT")
 mix=next(n for n in ns if n.type=="MIX_RGB")
 bump=next(n for n in ns if n.type=="BUMP")
 cr=next(n for n in ns if n.type=="VALTORGB")
 pr=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
 def tex_noise(scale,detail):
  n=ns.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
  n.inputs["Roughness"].default_value=.5;lk.new(pos,n.inputs["Vector"]);return n.outputs["Fac"]
 def madd(src,a,b):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY_ADD"
  lk.new(src,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
 def mul(x,y):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY";lk.new(x,n.inputs[0]);lk.new(y,n.inputs[1]);return n.outputs[0]
 def add(x,y):
  n=ns.new("ShaderNodeMath");n.operation="ADD";lk.new(x,n.inputs[0]);lk.new(y,n.inputs[1]);return n.outputs[0]
 if kind=="pile":
  mot.inputs["Scale"].default_value=260.0;mot.inputs["Detail"].default_value=4.0   # ~4 mm fibre tone
  vor.inputs["Scale"].default_value=115.0;vor.inputs["Randomness"].default_value=.9 # ~9 mm tufts (even speckle)
  fibre=tex_noise(420.0,5.0)                                                         # ~2.5 mm fibre ends
  h=mul(inv.outputs[0],madd(fibre,.5,.6))
  mix.inputs[0].default_value=.8
  heather=madd(tex_noise(70.0,2.0),.08,-.04)                                         # mild +-4 % heather
  col=ns.new("ShaderNodeMath");col.operation="ADD";col.use_clamp=True
  lk.new(mix.outputs[0],col.inputs[0]);lk.new(heather,col.inputs[1])
  lk.new(h,mix.inputs[2]);lk.new(col.outputs[0],cr.inputs["Fac"])
  lk.new(add(h,madd(fibre,.4,0.0)),bump.inputs["Height"])
  cr.color_ramp.elements[0].position=.2;cr.color_ramp.elements[1].position=.8
  bump.inputs["Strength"].default_value=1.0;bump.inputs["Distance"].default_value=.0030
  pr.inputs["Sheen Weight"].default_value=.4;pr.inputs["Sheen Roughness"].default_value=.55
  pr.inputs["Roughness"].default_value=.95
 else:
  mot.inputs["Scale"].default_value=300.0
  vor.inputs["Scale"].default_value=520.0  # ~2 mm tape weave
  mix.inputs[0].default_value=.6;lk.new(inv.outputs[0],mix.inputs[2]);lk.new(inv.outputs[0],bump.inputs["Height"])
  cr.color_ramp.elements[0].position=.2;cr.color_ramp.elements[1].position=.8
  bump.inputs["Strength"].default_value=.5;bump.inputs["Distance"].default_value=.0008
  pr.inputs["Sheen Weight"].default_value=.25;pr.inputs["Roughness"].default_value=.9
 pr.inputs["Sheen Tint"].default_value=rgba(ramp[1])
 return m

# Round-29 (floor_finish only). Review f31: the pile read as speckled sand / felt with no fibre
# structure and the self-coloured binding vanished, so the carpet read as a flat slab. Now a wool
# loop-pile (Berber) carpet: 1.2 cm loop rows running along the length, ~7.5 mm loops staggered row
# to row, a per-row yarn tone and elongated Berber flecks (2.5 cm cells) that sit in the rows, so the
# direction reads at catalog distance; finished with a distinctly darker woven cotton twill tape
# (3.2 cm) held by a neat line of contrasting lock stitches along its inner half.
_R29_CARPET={"linen":{"pile":("#76634A","#C2B190"),"fleck":("#5A4838","#E3D8C2"),
                      "tape":("#3E3126","#5A4838"),"thread":("#D6C8AC","#E9DFCA")},
             "metal_dark":{"pile":("#2F2D2B","#75726C"),"fleck":("#1E1D1C","#9E9A93"),
                           "tape":("#1D1C1B","#33312F"),"thread":("#8C8881","#A6A29A")}}

def _r29_carpet_mat(key,tones,kind):
 """Form-local wool loop-pile ('pile') or cotton twill tape ('tape') material, built from scratch
 (floor_finish only). The first noise node sets the export bake tile (pile 300/500 = 0.6 m, tape
 300/1500 = 0.2 m); row / loop / fleck pitches divide the half tile, so the seamless wrap keeps them."""
 import bpy as _b
 from interior_engine.materials.pbr import rgba
 name="Interior/"+key;m=_b.data.materials.get(name)
 if m is not None:return m
 m=_b.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree;ns,lk=nt.nodes,nt.links;ns.clear()
 out=ns.new("ShaderNodeOutputMaterial");pr=ns.new("ShaderNodeBsdfPrincipled")
 lk.new(pr.outputs["BSDF"],out.inputs["Surface"])
 pos=ns.new("ShaderNodeNewGeometry").outputs["Position"]
 def noise(scale,detail):
  n=ns.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
  n.inputs["Roughness"].default_value=.5;lk.new(pos,n.inputs["Vector"]);return n.outputs["Fac"]
 def op(o,a,b=None,clamp=False):
  n=ns.new("ShaderNodeMath");n.operation=o;n.use_clamp=clamp
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,(int,float)):n.inputs[i].default_value=v
   else:lk.new(v,n.inputs[i])
  return n.outputs[0]
 def madd(x,a,b):
  n=ns.new("ShaderNodeMath");n.operation="MULTIPLY_ADD";lk.new(x,n.inputs[0])
  n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
 def white(x,y):
  c=ns.new("ShaderNodeCombineXYZ");lk.new(x,c.inputs[0]);lk.new(y,c.inputs[1])
  w=ns.new("ShaderNodeTexWhiteNoise");w.noise_dimensions="3D";lk.new(c.outputs[0],w.inputs["Vector"])
  return w.outputs["Value"]
 def arch(f,pw):   # 0 at the cell edges, 1 mid-cell
  return op("POWER",op("SINE",op("MULTIPLY",f,math.pi)),pw)
 def ramp(fac,lo,hi,p0,p1):
  r=ns.new("ShaderNodeValToRGB");e=r.color_ramp.elements
  e[0].position,e[0].color=p0,rgba(lo);e[1].position,e[1].color=p1,rgba(hi)
  lk.new(fac,r.inputs["Fac"]);return r.outputs["Color"]
 def mixc(fac,a,hexcol):
  n=ns.new("ShaderNodeMixRGB");n.blend_type="MIX";lk.new(fac,n.inputs[0])
  lk.new(a,n.inputs[1]);n.inputs[2].default_value=rgba(hexcol);return n.outputs[0]
 sep=ns.new("ShaderNodeSeparateXYZ");lk.new(pos,sep.inputs[0]);X,Y=sep.outputs[0],sep.outputs[1]
 bump=ns.new("ShaderNodeBump");lk.new(bump.outputs["Normal"],pr.inputs["Normal"])
 if kind=="pile":
  fib=noise(500.0,2.0)                                   # FIRST noise: ~2 mm fibre ends, 0.6 m tile
  ry=op("MULTIPLY",Y,250.0/3.0)                         # 1.2 cm loop rows along X
  rid=op("FLOOR",ry);row=arch(op("FRACT",ry),1.0)
  lx=op("ADD",op("MULTIPLY",X,400.0/3.0),op("MULTIPLY",rid,.5))  # 7.5 mm loops, half-staggered
  loop=arch(op("FRACT",lx),.7)
  h=op("ADD",op("MULTIPLY",row,madd(loop,.32,.68)),madd(fib,.16,-.08))
  rtone=white(rid,op("MULTIPLY",rid,0.0))                # per-row yarn tone
  hz=noise(60.0,2.0)                                     # gentle ~1.5 cm heather
  c=op("ADD",op("ADD",madd(h,.72,.12),madd(rtone,.14,-.07)),madd(hz,.10,-.05),clamp=True)
  col=ramp(c,tones["pile"][0],tones["pile"][1],.08,.92)
  fx=op("ADD",op("MULTIPLY",X,40.0),op("MULTIPLY",rid,.37))   # 2.5 cm fleck cells in each row
  cell=white(op("FLOOR",fx),rid);shape=op("MULTIPLY",arch(op("FRACT",fx),.6),row)
  dk=op("MULTIPLY",op("GREATER_THAN",cell,.95),shape);lt=op("MULTIPLY",op("LESS_THAN",cell,.03),shape)
  col=mixc(op("MULTIPLY",dk,.5),col,tones["fleck"][0]);col=mixc(op("MULTIPLY",lt,.4),col,tones["fleck"][1])
  lk.new(col,pr.inputs["Base Color"]);lk.new(h,bump.inputs["Height"])
  bump.inputs["Strength"].default_value=1.0;bump.inputs["Distance"].default_value=.0035
  pr.inputs["Roughness"].default_value=.95;pr.inputs["Sheen Weight"].default_value=.3
  pr.inputs["Sheen Roughness"].default_value=.55;pr.inputs["Sheen Tint"].default_value=rgba(tones["pile"][1])
 else:
  fib=noise(1500.0,2.0)                                  # FIRST noise: 0.2 m tile
  tw=ns.new("ShaderNodeTexWave");tw.wave_type="BANDS";tw.bands_direction="DIAGONAL"
  tw.inputs["Scale"].default_value=2*math.pi/(20*.0028);tw.inputs["Distortion"].default_value=.3
  lk.new(pos,tw.inputs["Vector"])                        # ~2.8 mm cotton twill ribs
  h=op("ADD",op("MULTIPLY",tw.outputs["Fac"],.75),op("MULTIPLY",fib,.25))
  col=ramp(madd(h,.6,.2),tones["tape"][0],tones["tape"][1],.1,.9)
  lk.new(col,pr.inputs["Base Color"]);lk.new(h,bump.inputs["Height"])
  bump.inputs["Strength"].default_value=.6;bump.inputs["Distance"].default_value=.0008
  pr.inputs["Roughness"].default_value=.82;pr.inputs["Sheen Weight"].default_value=.12
  pr.inputs["Sheen Tint"].default_value=rgba(tones["tape"][1]);pr.inputs["Specular IOR Level"].default_value=.35
 return m

def _r29_tape_v(u,a,hz,e):
 """Height (cm) of the _r14_binding superellipse section's upper surface at offset u from the
 tape centre line (|u| <= a)."""
 c=min(1.0,abs(u)/a)**(1.0/e);s_=math.sqrt(max(0.0,1-c*c))
 return hz+hz*s_**e

def _r29_stitches(parent,part,w,d,off,rc,z,mat,pitch=.9,ln=.56,wd=.15,th=.12):
 """Neat lock stitches: small thread capsules (8-vertex tapered boxes) every ~`pitch` cm along a
 rounded rectangle `off` cm inside the carpet edge, centred at height z (floor_finish only)."""
 hx,hy,r=w/2-off,d/2-off,rc-off;poly=[]
 for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  for k in range(17):
   t=math.radians(a0+90*k/16);poly.append((sx*(hx-r)+r*math.cos(t),sy*(hy-r)+r*math.sin(t)))
 poly.append(poly[0]);cum=[0.0]
 for (x0,y0),(x1,y1) in zip(poly,poly[1:]):cum.append(cum[-1]+math.hypot(x1-x0,y1-y0))
 L=cum[-1];n=int(L//pitch);V=[];F=[];seg=0
 for k in range(n):
  s=(k+.5)*L/n
  while cum[seg+1]-cum[seg]<1e-9 or cum[seg+1]<s:seg+=1
  (x0,y0),(x1,y1)=poly[seg],poly[seg+1];sl=cum[seg+1]-cum[seg];f=(s-cum[seg])/sl
  cx,cy=x0+(x1-x0)*f,y0+(y1-y0)*f;tx,ty=(x1-x0)/sl,(y1-y0)/sl;nx_,ny_=-ty,tx
  b=len(V)
  for dz in (-th/2,th/2):
   hl=ln/2*(1 if dz<0 else .9);hw=wd/2*(1 if dz<0 else .75)
   for sl_,sw in ((-1,-1),(1,-1),(1,1),(-1,1)):
    V.append((cx+tx*sl_*hl+nx_*sw*hw,cy+ty*sl_*hl+ny_*sw*hw,z+dz))
  F+=[(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
 me=bpy.data.meshes.new(part);me.from_pydata([(x/100,y/100,zz/100) for x,y,zz in V],[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
 return _r11_finish_mesh(ob,me,mat,30)

def floor_finish(p):
 from interior_engine.catalog.items._decor import mesh_object
 w,d=p["width"],p["depth"];o=root("floor_finish_carpet")
 fin=p["finish"] if p["finish"] in _R29_CARPET else "linen"
 tones=_R29_CARPET[fin]
 mf=_r29_carpet_mat("carpet_berber_r29_"+fin,tones,"pile")
 mt=_r29_carpet_mat("carpet_twill_tape_r29_"+fin,tones,"tape")
 mth=_r11_mat("wool_rug","carpet_thread_r29_"+fin,ramp=tones["thread"],rough=.6)
 # backing / primary-backing body (hidden under the pile and the binding)
 body=cube(o,"carpet_body",(w-3.0,d-3.0,1.0),(0,0,.5),"wool_rug",0)
 bv=body.modifiers.new("soft_pile_edge","BEVEL");bv.width=.0035;bv.segments=4
 body.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 _r11_use(body,mt)
 # binding tape: 3.2 cm wide (a=1.6), 1.7 cm tall, outer edge exactly at w/2, d/2
 A,HZ,E,RC=1.6,.85,.7,4.0
 # one continuous loop-pile sheet; its rim (2.4 cm in) tucks under the tape, emerges from the
 # tape's inner edge at about half its height and rolls softly up to the 2.0 cm pile surface
 RIM,RISE=2.4,2.0
 a,b=w/2-RIM,d/2-RIM
 st=max(.9,math.sqrt(w*d/40000.0))
 nx,ny=max(2,math.ceil(2*a/st))+1,max(2,math.ceil(2*b/st))+1
 X=[-a+2*a*i/(nx-1) for i in range(nx)];Y=[-b+2*b*j/(ny-1) for j in range(ny)]
 raw=[];lo,hi=1e9,-1e9
 for j,y in enumerate(Y):
  for i,x in enumerate(X):
   h=_r12_hash(i*1.37+5.1,j*2.11-3.7)          # +-0.8 mm per-loop relief
   lo,hi=min(lo,h),max(hi,h);raw.append((x,y,h))
 V=[]
 for x,y,h in raw:
  z=1.84+.16*(h-lo)/(hi-lo)
  t=min(a-abs(x),b-abs(y))
  z=.96+(z-.96)*_r12_ss(t/RISE)
  V.append((x,y,z))
 F=[]
 for j in range(ny-1):
  for i in range(nx-1):
   k=j*nx+i;F.append((k,k+1,k+nx+1,k+nx))
 sheet=mesh_object(o,"loop_pile",V,F,["wool_rug"],smooth=True)
 sheet.data.materials[0]=mf
 _r14_binding(o,"edge_binding",w,d,mt,a=A,hz=HZ,rc=RC,e=E)
 # lock-stitch line along the inner half of the tape top (u = -0.42 a from the tape centre)
 U=-.42*A
 _r29_stitches(o,"binding_stitches",w,d,A-U,RC,_r29_tape_v(U,A,HZ,E)+.01,mth)
 return o

def air_conditioner(p):
 # Round-6 repair: hangs below the ceiling plane (z=0): galvanised casing on four threaded
 # hanger rods, service connections on the sides, and a decorative fascia whose underside
 # carries four tilted discharge louvres around a framed slatted return grille.
 w,d,h=p["width"],p["depth"],p["height"];o=root("air_conditioner_ceiling_cassette");f=p["finish"]
 zf=-h+1.6;H=h-3.9
 cube(o,"recessed_unit",(w,d,H),(0,0,-H/2),"metal_light",1)
 cube(o,"casing_flange",(w+.6,d+.6,.8),(0,0,-H+3),"stainless",.3)
 cube(o,"faceplate",(w+6,d+6,3),(0,0,zf+1.5),f,6)
 for s in (-1,1):
  cube(o,"outlet_throat_x_%s"%s,(6,d*.62,.5),(s*(w/2-2),0,zf-.05),"metal_dark",.3)
  _r6_tilt(cube(o,"louver_x_%s"%s,(3.6,d*.6,.5),(s*(w/2-2),0,zf-.6),f,.8),1,s*25)
  cube(o,"outlet_throat_y_%s"%s,(w*.62,6,.5),(0,s*(d/2-2),zf-.05),"metal_dark",.3)
  _r6_tilt(cube(o,"louver_y_%s"%s,(w*.6,3.6,.5),(0,s*(d/2-2),zf-.6),f,.8),0,-s*25)
 gw,gd=w*.56,d*.56
 cube(o,"return_grille_void",(gw,gd,.5),(0,0,zf-.05),"metal_dark",.3)
 for s in (-1,1):
  cube(o,"return_frame_x_%s"%s,(1.6,gd+3.2,.9),(s*(gw/2+.6),0,zf-.25),f,.8)
  cube(o,"return_frame_y_%s"%s,(gw,1.6,.9),(0,s*(gd/2+.6),zf-.2),f,.8)
 k=max(3,round((gd/2-1.6)/3));pitch=(gd/2-1.6)/k
 for i in range(-k,k+1):
  cube(o,"central_return_slit_%s"%(i+k),(gw,1.5,.45),(0,i*pitch,zf-.375),f,.6)
 cube(o,"ir_receiver_window",(4,1.6,.5),(w*.42,-d*.42,zf-.1),"display_gloss_black",.4)
 for sx in (-1,1):
  for sy in (-1,1):
   x=sx*(w/2+1.6);y=sy*d*.3
   cube(o,"ceiling_bracket_%s_%s"%(sx,sy),(3,5,.6),(sx*(w/2+1.3),y,-6),"stainless",.3)
   cylinder(o,"hanger_rod_%s_%s"%(sx,sy),.4,7.5,(x,y,-3.75),"stainless",16,0)
   cylinder(o,"hanger_nut_top_%s_%s"%(sx,sy),.85,.6,(x,y,-5.4),"stainless",6,.2)
   cylinder(o,"hanger_nut_low_%s_%s"%(sx,sy),.85,.6,(x,y,-6.6),"stainless",6,.2)
 line(o,"refrigerant_gas_pipe",[(-w*.25,d/2-1,-5),(-w*.25,d/2+2.6,-5)],9,"brass")
 line(o,"refrigerant_liquid_pipe",[(-w*.25+4,d/2-1,-5),(-w*.25+4,d/2+2.6,-5)],6,"brass")
 line(o,"condensate_drain_stub",[(w*.28,d/2-1,-4.5),(w*.28,d/2+2.6,-4.5)],12,"metal_dark")
 cube(o,"electrical_box",(12,2,7),(w*.2,-d/2-.8,-6.5),"metal_dark",.5)
 return o

def _r11_seven_segment(cx,cz,W,H,t,digit,y,dy):
 """Boxes (size, centre) of one 7-segment digit on the plane y (cm); small gaps between bars."""
 on={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}[digit]
 gp=.05;hl=W-2*t-2*gp;vl=(H-3*t)/2-2*gp;vz=t/2+(H-3*t)/4
 seg={"a":((hl,dy,t),(cx,y,cz+H/2-t/2)),"g":((hl,dy,t),(cx,y,cz)),"d":((hl,dy,t),(cx,y,cz-H/2+t/2)),
      "f":((t,dy,vl),(cx-W/2+t/2,y,cz+vz)),"b":((t,dy,vl),(cx+W/2-t/2,y,cz+vz)),
      "e":((t,dy,vl),(cx-W/2+t/2,y,cz-vz)),"c":((t,dy,vl),(cx+W/2-t/2,y,cz-vz))}
 return [seg[k] for k in on]

def thermostat(p):
 # Round-11 repair: one-piece rounded wall thermostat body (no separate dark backplate), a
 # glossy black LCD lens with a lit cyan 7-segment read-out "21.5 deg", and two round +/- push
 # buttons with dark printed symbols, all mounted on the body face.
 from interior_engine.catalog.items._casework import boxes
 w,h=p["width"],p["height"];f=p["finish"];o=root("thermostat_surface")
 yc=.2;yfr=yc-1.2
 cube(o,"thermostat_body",(w,2.4,h),(0,yc,h/2),f,7,4)
 sw,sh,sz=w*.66,h*.34,h*.63
 cube(o,"lcd_lens",(sw,.3,sh),(0,yfr-.05,sz),"display_gloss_black",.8)
 H=sh*.55;W=H*.55;tt=H*.13;yd=yfr-.24
 segs=[]
 for cx,dg in ((-(W+.5)-.2,"2"),(-.2,"1"),(W+.5-.2+.25,"5")):segs+=_r11_seven_segment(cx,sz,W,H,tt,dg,yd,.1)
 segs.append(((tt,.1,tt),(W/2+.13,yd,sz-H/2+tt/2)))
 segs.append(((tt*1.2,.1,tt*1.2),(W+.5-.2+.25+W/2+.45,yd,sz+H/2-tt*.6)))
 _r11_use(boxes(o,"lcd_readout",segs,"glass_opal",0),_r11_mat("glass_opal","thermostat_lcd_cyan_r11",color="#8FD8E8",rough=.2))
 bz=h*.25;bx=w*.17;ys=yfr-.27
 marks=[]
 for s in (-1,1):
  _r11_ycyl(o,"push_button_%s"%("minus" if s<0 else "plus"),.8,.5,(s*bx,yfr,bz),f,40,.8)
  marks.append(((.8,.06,.14),(s*bx,ys,bz)))
 marks+=[((.14,.06,.33),(bx,ys,bz+.235)),((.14,.06,.33),(bx,ys,bz-.235))]
 boxes(o,"button_symbols",marks,"display_gloss_black",0)
 return o

def install(register):
 specs=[
 ("towel_rail","bar",towel_rail,{"width":(60,30,110)},{"finish":("stainless","metal_dark")},"wall","Wall towel bar with standoffs and endcaps"),
 ("vanity","single",vanity,{"width":(80,55,140),"depth":(50,40,65),"height":(85,70,105)},{"body":("oak","walnut","lacquer_cream"),"top":("ceramic_white","oak")},"floor","Bathroom vanity with two doors and integrated washbasin"),
 ("washbasin","pedestal",washbasin,{"width":(58,42,85),"depth":(48,35,70),"height":(84,70,100)},{},"floor","Pedestal basin with bowl, waste and tap"),
 ("radiator","panel",radiator,{"width":(100,55,180),"height":(60,35,110),"depth":(10,7,20)},{"finish":("stainless","metal_dark")},"wall","Panel radiator with convector fins and thermostatic valve"),
 ("acoustic_panel","felt",acoustic_panel,{"width":(60,30,120),"height":(120,60,240)},{"felt":("linen","metal_dark")},"wall","Wall acoustic felt with vertical fins"),
 ("built_in_niche","rect",built_in_niche,{"width":(80,40,180),"depth":(30,15,65),"height":(120,60,240)},{"finish":("oak","walnut","lacquer_cream")},"wall","Recessed rectangular display niche with shelf and lighting"),
 ("ceiling_panel","acoustic",ceiling_panel,{"width":(60,40,140),"depth":(60,40,140)},{"finish":("linen","lacquer_cream")},"ceiling","Perforated suspended acoustic ceiling panel"),
 ("floor_finish","carpet",floor_finish,{"width":(200,100,500),"depth":(160,100,500)},{"finish":("linen","metal_dark")},"floor","Carpet floor covering with underlay and edge binding"),
 ("air_conditioner","ceiling_cassette",air_conditioner,{"width":(60,45,100),"depth":(60,45,100),"height":(25,15,40)},{"finish":("lacquer_cream","stainless")},"ceiling","Four-way ceiling cassette with return vents and faceplate"),
 ("thermostat","surface",thermostat,{"width":(12,8,20),"height":(12,8,20)},{"finish":("lacquer_cream","metal_dark")},"wall","Wall thermostat with display, controls and ventilation"),
 ]
 for family,form,fn,nums,choices,mount,desc in specs:
  params={k:number(k,*v,k.replace("_"," ").title()) for k,v in nums.items()}
  params.update({k:choice(v[0],v,k.replace("_"," ").title()) for k,v in choices.items()})
  defaults={k:v["default"] for k,v in params.items()}
  w=defaults.get("width",30);d=defaults.get("depth",12);h=defaults.get("height",defaults.get("width",20))
  md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":"interior","description":desc,"clearance_cm":{"front":40,"behind":5},"support_surfaces":[]}
  # Round-6 repair: these two Forms now hang below the ceiling plane (default-parameter bbox).
  if (family,form)==("ceiling_panel","acoustic"):md["bbox_cm"]={"min":[-30,-30,-16],"max":[30,30,0],"size":[60,60,16]}
  if (family,form)==("air_conditioner","ceiling_cassette"):md["bbox_cm"]={"min":[-33,-33,-24.99],"max":[33,33,0],"size":[66,66,24.99]}
  # Round-10 repair: the carpet is 1.45 cm thick (border band / binding top), not width-tall.
  # Round-14: the rolled binding now tops out at 1.5 cm.
  # Round-26: the carved field pile tops out at exactly 2.0 cm.
  if (family,form)==("floor_finish","carpet"):md["bbox_cm"]={"min":[-100,-80,0],"max":[100,80,2.0],"size":[200,160,2.0]}
  # Round-11 repair: real default-parameter bounds of the rebuilt towel rail, vanity (door pulls,
  # mixer), washbasin (mixer), radiator (plumbed valves) and thermostat.
  _R11_BBOX={("towel_rail","bar"):([-30,-4.2,0],[30,4.2,5.2]),
             ("vanity","single"):([-40,-27.15,0],[40,25,98.81]),
             ("washbasin","pedestal"):([-29,-24,0],[29,24,97.81]),
             ("radiator","panel"):([-55.4,-5,0],[55.8,5,60]),
             ("thermostat","surface"):([-6,-1.3,0],[6,1.4,12])}
  if (family,form) in _R11_BBOX:
   lo,hi=_R11_BBOX[(family,form)];md["bbox_cm"]={"min":lo,"max":hi,"size":[round(b-a,3) for a,b in zip(lo,hi)]}
  register(family,form,fn,params,md,[{"relation":mount,"description":"Illustrative parametric model; installation requires site-specific engineering verification."}],catalog_label_params=[k for k in ("width","height","finish") if k in params])

