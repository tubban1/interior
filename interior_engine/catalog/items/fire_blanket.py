"""ChatGPT-authored original topology for fire_blanket/case; non-certified visual model.

2026-11-19 repair r14 (Claude): conventional wall-mounted rigid fire-blanket container.
A steel back plate (two keyhole mounting slots on its rear face) carries a moulded case. The
front is a flip-down lid: dark seam gasket all round, a piano hinge along its bottom edge, a
perforated red tear strip across the top, a red safety sign (smooth symmetric three-tongue flame,
blanket-with-tapes pictogram and a downward pull arrow, all thin raised white inlays) and a white
instruction label with dark text bars. Two soft woven pull tapes hang from a black rubber slot in
the case bottom and end in stitched pull loops (the usual "pull down sharply" product)."""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.items._night14_contract import install_form


def _qbez(a,c,b,n):
 """Quadratic Bezier a->b with control c, n samples, excluding the end point b."""
 out=[]
 for i in range(n):
  t=i/n;u=1-t
  out.append((u*u*a[0]+2*u*t*c[0]+t*t*b[0],u*u*a[1]+2*u*t*c[1]+t*t*b[1]))
 return out


def _flame_outline():
 """Smooth symmetric classic flame (x, z), unit height, base centre (0, 0): round belly, two side
 tongues and a tall central tongue. Built from quadratic Bezier segments, mirrored about x=0."""
 segs=[((0,0),(.20,0),(.31,.08)),          # round belly, lower quarter
       ((.31,.08),(.42,.17),(.41,.32)),    # round belly, upper quarter
       ((.41,.32),(.42,.56),(.38,.78)),    # outer edge curving up to the right side tongue tip
       ((.38,.78),(.27,.58),(.15,.50)),    # inner edge down into a deep notch
       ((.15,.50),(.24,.78),(0,1.0))]      # central tongue, right edge up to the sharp top tip
 right=[]
 for a,c,b in segs:right+=_qbez(a,c,b,12)
 right.append((0,1.0))
 left=[(-x,z) for x,z in reversed(right[1:-1])]
 return right+left


def _keyhole_outline(r=.55,slot=.24,drop=1.25,n=28):
 """Keyhole (x, z): round head of radius r centred at (0, 0) with a slot of half width `slot`
 falling `drop` below the centre."""
 a0=math.asin(slot/r)
 pts=[(slot,-drop)]
 start=-math.pi/2+a0;end=-math.pi/2-a0+2*math.pi
 for i in range(n+1):
  a=start+(end-start)*i/n
  pts.append((r*math.cos(a),r*math.sin(a)))
 pts.append((-slot,-drop))
 return pts


# Downward pull arrow (x, z), unit height, tip at z=0.
_ARROW=[(-.14,1.0),(.14,1.0),(.14,.45),(.34,.45),(0,0),(-.34,.45),(-.14,.45)]


def _plate(o,part,ring,cx,cz,scale,y0,y1,mat):
 """One welded flat emblem: a closed (x,z) outline extruded between y0 and y1 (cm)."""
 n=len(ring);verts=[]
 for y in (y0,y1):
  for x,z in ring:verts.append(((cx+x*scale)/100,y/100,(cz+z*scale)/100))
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 for i in range(n):
  j=(i+1)%n;faces.append((i,j,n+j,n+i))
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part);me.materials.append(mat)
 return ob


def _boxes(o,part,boxes,mat):
 """Many small separate closed boxes in one mesh: boxes = [((cx,cy,cz),(sx,sy,sz)), ...] in cm."""
 bm=bmesh.new()
 for (cx,cy,cz),(sx,sy,sz) in boxes:
  r=bmesh.ops.create_cube(bm,size=1.0)
  for v in r["verts"]:
   v.co.x=(cx+v.co.x*sx)/100;v.co.y=(cy+v.co.y*sy)/100;v.co.z=(cz+v.co.z*sz)/100
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
 me=bpy.data.meshes.new(part);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part);me.materials.append(mat)
 return ob


def case(p):
 o=root("fire_blanket_case")
 w,d,h=p["width"],p["depth"],p["height"]
 b,trim=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 from interior_engine.materials.pbr import create
 red=material_variant("lacquer_cream","fire_blanket_sign_red_r12",ramp=("#A3222A","#BC3036"),rough=.42)
 white=create("lacquer_cream")      # sign / label white (textured cream lacquer, not plain white)
 ink=create("rubber_black")
 yb,yf=d/2,-d/2                     # rear and front bbox faces
 zb=4.6                              # underside of the back plate; tapes hang below to z=0

 # Moulded case (full bbox width and height down to the tape slot).
 cw=w;zc0,zc1=zb,h
 yc0,yc1=yf+1.0,yb-.5                # case front / back faces
 cube(o,"moulded_case",(cw,yc1-yc0,zc1-zc0),(0,(yc0+yc1)/2,(zc0+zc1)/2),b,9)
 # Steel back plate, inset behind the case, with two keyhole mounting slots on its rear face.
 cube(o,"back_plate",(cw-3.0,.52,zc1-zc0-2.4),(0,yb-.34,(zc0+zc1)/2),trim,3)
 for s,nm in ((-1,"left"),(1,"right")):
  _plate(o,"keyhole_slot_"+nm,_keyhole_outline(.75,.32,1.7),s*cw*.30,zc1-4.6,1.0,yb-.3,yb,ink)

 # Flip-down front lid: dark seam gasket proud of the case, lid panel on it.
 lw,lz0,lz1=cw-1.2,zc0+1.1,zc1-.7
 cube(o,"lid_seam_gasket",(lw+.4,.4,lz1-lz0+.4),(0,yc0-.15,(lz0+lz1)/2),"rubber_black",1)
 yl0,yl1=yc0-.75,yc0-.25            # lid front / back faces
 cube(o,"front_lid",(lw,yl1-yl0,lz1-lz0),(0,(yl0+yl1)/2,(lz0+lz1)/2),b,3)
 # Piano hinge along the lid's bottom edge: alternating knuckles on one pin.
 hz,hy,hr=lz0-.15,yc0-.3,.36
 hl=lw*.94;nk=7;kl=hl/nk
 pin=cylinder(o,"hinge_pin",hr*.55,hl+.4,(0,hy,hz),trim,24,0)
 pin.rotation_euler=(0,math.pi/2,0)
 for i in range(nk):
  x=-hl/2+kl*(i+.5)
  k=cylinder(o,"hinge_knuckle_%d"%i,hr,kl-.12,(x,hy,hz),trim,24,.6)
  k.rotation_euler=(0,math.pi/2,0)

 # Perforated red tear strip across the top of the lid.
 yfa=yl0                             # lid front face
 tz,th=lz1-1.0,1.0
 use_material(cube(o,"tear_strip",(lw-.8,.14,th),(0,yfa-.05,tz),"lacquer_cream",.4),red)
 perf=[];nperf=30;pl=(lw-1.6)/nperf
 for row in (tz-th*.30,tz+th*.30):
  for i in range(nperf):
   perf.append(((-(lw-1.6)/2+pl*(i+.5),yfa-.13,row),(pl*.55,.08,.09)))
 _boxes(o,"tear_strip_perforation",perf,ink)

 # Red safety sign with white inlays.
 sw=lw*.88;sz1=tz-th/2-.6;sh=(lz1-lz0)*.44;sz=sz1-sh/2
 use_material(cube(o,"safety_sign_plate",(sw,.22,sh),(0,yfa-.09,sz),"lacquer_cream",.9),red)
 ys=yfa-.20                          # sign front face
 yi0,yi1=yf,ys+.02                   # inlays: thin raised white, front at the bbox face
 fh=sh*.74
 _plate(o,"sign_flame",_flame_outline(),-sw*.25,sz-fh/2,fh,yi0,yi1,white)
 # "FIRE BLANKET" legend: three left-aligned white text bars between the flame and the arrow.
 px0=-sw*.02;bl=sw*.22
 _boxes(o,"sign_legend_bars",
        [((px0+bl*f/2,(yi0+yi1)/2,sz+sh*dz),(bl*f,yi1-yi0,sh*hh))
         for f,dz,hh in ((1.0,.20,.10),(.82,.02,.10),(.62,-.18,.07))],white)
 ah=sh*.70
 _plate(o,"sign_pull_arrow",_ARROW,sw*.34,sz-ah/2,ah,yi0,yi1,white)

 # White instruction label with dark text bars.
 lbz1=sz-sh/2-.7;lbz0=lz0+1.3;lbw=sw
 use_material(cube(o,"instruction_label",(lbw,.14,lbz1-lbz0),(0,yfa-.05,(lbz0+lbz1)/2),"lacquer_cream",.6),white)
 yt=yfa-.14
 lh=lbz1-lbz0;bars=[]
 bars.append(((0,yt,lbz1-lh*.14),(lbw*.62,.09,lh*.11)))          # heading
 widths=(.82,.74,.80,.56,.78,.66)
 for i,f in enumerate(widths):
  zz=lbz1-lh*(.32+i*.105)
  bars.append(((-lbw*.42+lbw*f*.42,yt,zz),(lbw*f*.84,.09,lh*.045)))
 _boxes(o,"label_text_bars",bars,ink)

 # Black rubber dispensing slot in the case bottom and two woven pull tapes with loops.
 sy=(yc0+yc1)/2-.4
 cube(o,"bottom_slot_gasket",(cw*.62,1.5,.6),(0,sy,zc0-.05),"rubber_black",1.5)
 for s,nm in ((-1,"left"),(1,"right")):
  x=s*cw*.20
  tw=2.0
  tape=cube(o,"pull_tape_"+nm,(tw,.32,zc0+.2-2.6),(x,sy,(zc0+.2+2.6)/2),"woven_binding_ink",1.2,4)
  for f in tape.data.polygons:f.use_smooth=True
  cube(o,"pull_tape_hem_"+nm,(tw+.1,.5,.55),(x,sy,2.75),"woven_binding_ink",1.5,4)
  r=.22;rx,rz=tw*.42,1.25
  ring=[(x+rx*math.cos(2*math.pi*i/32),sy,r+rz+rz*math.sin(2*math.pi*i/32)) for i in range(32)]
  ring.append(ring[0])
  line(o,"pull_loop_"+nm,ring,r*10,"woven_binding_ink")
 return o

def install(register):
 install_form(register,"fire_blanket","case",case,[25, 8, 32],'Wall-mounted fire blanket protective case with pull tabs; prop only',role='equipment')
