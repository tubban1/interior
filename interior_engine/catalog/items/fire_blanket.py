"""ChatGPT-authored original topology for fire_blanket/case; non-certified visual model.

2026-11-18 repair r12: simplified to the conventional rigid fire-blanket container. One moulded
case standing on its own bottom (nothing below it), a slightly raised front cover panel, a black
dispensing-slot gasket on the top, and two woven pull tapes rising out of that slot into black
pull tabs (the usual "pull down sharply" product). The front carries one safety sign: a red
rounded plate with a welded white flame silhouette and a white "pull" arrow pointing at the tabs.
No lid, hinge, finger-pull or text bars."""
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,attach
from interior_engine.catalog.items._night14_contract import install_form

# White flame silhouette (x, z), unit height, base centre at (0, 0); counter-clockwise in XZ.
_FLAME=[(0,0),(.22,.04),(.34,.16),(.37,.32),(.30,.50),(.24,.62),(.27,.78),(.20,.70),(.10,.66),
        (.04,.80),(-.02,1.0),(-.14,.84),(-.26,.66),(-.33,.48),(-.36,.30),(-.32,.14),(-.20,.04)]
# Upward arrow (x, z), unit height.
_ARROW=[(-.14,0),(.14,0),(.14,.55),(.34,.55),(0,1.0),(-.34,.55),(-.14,.55)]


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


def case(p):
 o=root("fire_blanket_case")
 w,d,h=p["width"],p["depth"],p["height"]
 b=p["body"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 red=material_variant("lacquer_cream","fire_blanket_sign_red_r12",ramp=("#A3222A","#BC3036"),rough=.42)
 from interior_engine.materials.pbr import create
 white=create("lacquer_cream")   # sign white (textured cream lacquer, not plain white)
 cw,cd=w*.96,d*.86
 zt=h-3.4                      # top of the moulded case; tapes and tabs rise above it to h
 yf=-cd/2
 cube(o,"moulded_case",(cw,cd,zt),(0,0,zt/2),b,9)
 # Raised front cover panel: 0.2 cm proud of the case front, its edge reads as the cover seam.
 pw,ph=cw-2.4,zt-2.4
 cube(o,"front_cover_panel",(pw,.6,ph),(0,yf+.1,zt/2),b,2.5)
 yp=yf-.2                      # front face of the cover panel
 # Safety sign: red rounded plate, white flame and white pull arrow, each welded and proud.
 sw,sh=pw*.80,ph*.52;sz=ph*.40+1.2
 use_material(cube(o,"safety_sign_plate",(sw,.24,sh),(0,yp-.08,sz),"lacquer_cream",.8),red)
 ys=yp-.2                      # sign front face
 fh=sh*.70
 _plate(o,"sign_flame",_FLAME,-sw*.18,sz-fh/2,fh,ys-.16,ys+.02,white)
 _plate(o,"sign_pull_arrow",_ARROW,sw*.24,sz-fh*.42,fh*.84,ys-.16,ys+.02,white)
 # Dispensing slot on the top: a black gasket frame proud of the case top.
 gl=cw*.70
 cube(o,"slot_gasket",(gl,cd*.42,.5),(0,0,zt-.1),"rubber_black",1.2)
 # Two woven pull tapes rising out of the slot into stiffened black pull tabs.
 for s,nm in ((-1,"left"),(1,"right")):
  x=s*gl*.30
  cube(o,"pull_tape_"+nm,(2.4,.3,3.2),(x,0,zt+1.0),"woven_binding_ink",.4)
  cube(o,"pull_tab_"+nm,(3.4,1.0,2.2),(x,0,h-1.1),"rubber_black",3)
 return o

def install(register):
 install_form(register,"fire_blanket","case",case,[25, 8, 32],'Wall-mounted fire blanket protective case with pull tabs; prop only',role='equipment')
