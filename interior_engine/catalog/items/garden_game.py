"""Parametric garden_game/cornhole Form: one regulation-style deployed cornhole board.

Round 18 rebuild: a sloped board whose painted ply deck has a real through hole, an oak
2x4 perimeter frame under the deck, folding back legs bolted inside the side rails with a
cross brace, and team bean bags resting on the deck. The whole board fills the reported
bbox exactly (width along the board length, depth across, height at the raised back end).
"""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form


def _slope(w,h,t):
    """Angle a and length L so a board of thickness t spans exactly w by h when tilted."""
    lo,hi=0.0,0.6
    for _ in range(60):
        a=(lo+hi)/2
        L=(w-t*math.sin(a))/math.cos(a)
        if L*math.sin(a)+t*math.cos(a)>h:hi=a
        else:lo=a
    a=(lo+hi)/2
    return a,(w-t*math.sin(a))/math.cos(a)


def _deck_with_hole(parent,part,L,W,v0,v1,hu,r,mat):
    """Closed slab L x W (local u,w) between heights v0..v1 with a round through hole at (hu,0)."""
    angs=[2*math.pi*k/56 for k in range(56)]
    for cu,cw in ((L/2,W/2),(-L/2,W/2),(-L/2,-W/2),(L/2,-W/2)):
        angs.append(math.atan2(cw,cu-hu)%(2*math.pi))
    angs.sort()
    ded=[]
    for a in angs:
        if not ded or a-ded[-1]>1e-4:ded.append(a)
    if 2*math.pi-ded[-1]+ded[0]<1e-4:ded.pop()
    inner=[];outer=[]
    for a in ded:
        c,s=math.cos(a),math.sin(a)
        ts=[]
        if c>1e-9:ts.append((L/2-hu)/c)
        if c<-1e-9:ts.append((-L/2-hu)/c)
        if s>1e-9:ts.append((W/2)/s)
        if s<-1e-9:ts.append((-W/2)/s)
        k=min(ts)
        inner.append((hu+r*c,r*s));outer.append((hu+k*c,k*s))
    n=len(ded);verts=[]
    for (u,w) in inner:verts.append((u/100,w/100,v1/100))   # 0..n-1 inner top
    for (u,w) in outer:verts.append((u/100,w/100,v1/100))   # n..2n-1 outer top
    for (u,w) in inner:verts.append((u/100,w/100,v0/100))   # 2n.. inner bottom
    for (u,w) in outer:verts.append((u/100,w/100,v0/100))   # 3n.. outer bottom
    faces=[];walls=[]
    for i in range(n):
        j=(i+1)%n
        faces.append((i,n+i,n+j,j))                 # top
        faces.append((2*n+i,2*n+j,3*n+j,3*n+i))     # bottom
        walls.append(len(faces));faces.append((i,j,2*n+j,2*n+i))   # hole wall
        faces.append((n+i,3*n+i,3*n+j,n+j))         # outer edge
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free()
    for fi in walls:me.polygons[fi].use_smooth=True
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=.0015;b.segments=2
    b.limit_method='ANGLE';b.angle_limit=math.radians(40)
    me.materials.append(create(mat))
    return ob


def cornhole(p):
    o=root("garden_game_cornhole")
    w,d,h=p["width"],p["depth"],p["height"]
    b,t=p["body"],p["trim"]
    T=h*.29                      # deck + 2x4 frame on edge (~9.3 cm at default)
    deck_t=1.8                   # 18 mm ply deck
    rail_t=3.8                   # 2x4 thickness
    W=d-1.2                      # carriage-bolt heads stand 6 mm proud each side
    a,L=_slope(w,h,T)
    s=w/120.0
    vd=T/2-deck_t                # local height of the deck underside
    hu=L/2-22.9*s                # hole centre 22.9 cm from the raised end
    hr=7.6*s                     # 15.2 cm hole

    # Board parts are built in a tilted local frame, then baked into the item root.
    bd=root("garden_game_cornhole_board");bd.parent=o
    bd.location=(0,0,h/200);bd.rotation_euler=(0,-a,0)
    _deck_with_hole(bd,"deck_with_hole",L,W,vd,T/2,hu,hr,b)
    rh=vd+.1-(-T/2)              # rails tuck 1 mm into the deck underside
    rz=(-T/2+vd+.1)/2
    for sgn in (-1,1):
        cube(bd,"side_rail_"+("l" if sgn<0 else "r"),(L,rail_t,rh),(0,sgn*(W/2-rail_t/2),rz),"oak",2.5)
        cube(bd,("back" if sgn>0 else "front")+"_rail",(rail_t,W-2*rail_t-.1,rh),
             (sgn*(L/2-rail_t/2),0,rz),"oak",2.5)
    # mid-span stiffener under the deck, clear of the hole
    cube(bd,"centre_stretcher",(rail_t,W-2*rail_t-.1,rh*.8),(-L*.12,0,vd+.1-rh*.4),"oak",2.5)
    # team bean bags resting on the painted deck
    bag=15.2*s;bt=3.4
    for i,(u,ww,rot,m) in enumerate(((-L/2+24*s,-13*s,.35,"fabric_clay"),
                                     (-L/2+40*s,12*s,-.5,"fabric_ink"),
                                     (hu-24*s,-9*s,.9,"fabric_clay"))):
        g=soft(bd,"bean_bag_"+str(i+1),(bag,bag,bt),(u,ww,T/2+bt/2-.25),m,1.4)
        g.rotation_euler[2]=rot
    bpy.context.view_layer.update()
    for c in list(bd.children):
        mw=c.matrix_world.copy();c.parent=o;c.matrix_world=mw
    bpy.data.objects.remove(bd,do_unlink=True)

    # Folding back legs (world frame): vertical, bolted inside each side rail.
    ca,sa=math.cos(a),math.sin(a)
    def zat(x,v):                # world z of the local height v at world x
        u=(x+v*sa)/ca
        return h/2+u*sa+v*ca
    lw,lt=6.0*s,3.0
    xl=w/2-11*s
    ly=W/2-rail_t-lt/2-.05
    ltop=zat(xl-lw/2,vd)-.3
    zb=(zat(xl,-T/2)+zat(xl,vd))/2
    for sgn in (-1,1):
        n="l" if sgn<0 else "r"
        cube(o,"folding_leg_"+n,(lw,lt,ltop),(xl,sgn*ly,ltop/2),t,2.5)
        sh=cylinder(o,"pivot_bolt_"+n,.6,rail_t+lt+.4,(xl,sgn*(W/2-(rail_t+lt)/2+.1),zb),t,16,0)
        sh.rotation_euler[0]=math.pi/2
        hd=cylinder(o,"bolt_head_"+n,1.3,.6,(xl,sgn*(W/2+.3),zb),t,24,1)
        hd.rotation_euler[0]=math.pi/2
    br=cylinder(o,"leg_cross_brace",1.4,2*ly+lt-.4,(xl,0,ltop*.3),t,24,1.5)
    br.rotation_euler[0]=math.pi/2
    return o

def install(register):
 install_form(register,"garden_game","cornhole",cornhole,[120, 65, 32],"Distinct original geometry for garden_game cornhole",role="equipment")
