"""Parametric garden_game/cornhole Form: one regulation-style deployed cornhole board.

Round 18 rebuild: a sloped board whose painted ply deck has a real through hole, an oak
2x4 perimeter frame under the deck, folding back legs pivot-bolted outside the side rails with a
cross brace, and filled fabric bean bags settled (one draped over another, one resting short of the hole). The whole board fills the reported
bbox exactly (width along the board length, depth across, height at the raised back end).
"""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,attach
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


def _bean_bag(parent,part,cu,cw,rot,half,bt,support,mat,ph):
    """Filled fabric bag draped onto support(u,w): pinched sides, sewn perimeter flange,
    bean fill slumped downhill and lumpy, edges lifting off the surface it rests on.
    Returns top(u,w) so later bags can drape over this one."""
    N=22;seam=.45
    cr,sr=math.cos(rot),math.sin(rot)
    dx,dy=-cr,sr                     # downhill (-u) expressed in bag-local axes
    def prof(x,y):
        f=((1-min(1.0,x*x)**2)*(1-min(1.0,y*y)**2))**.6
        f*=1+.24*(x*dx+y*dy)+.07*math.sin(3.3*x+ph)*math.sin(2.9*y+1.7*ph)
        return max(0.0,f)
    def to_uw(x,y,grow=0.0):
        px=x*(1-.08*(1-y*y));py=y*(1-.08*(1-x*x))
        if grow:
            m=max(abs(px),abs(py)) or 1;px+=grow*px/m/half;py+=grow*py/m/half
        lx,ly=px*half,py*half
        return cu+lx*cr-ly*sr,cw+lx*sr+ly*cr
    def thick(x,y):
        return seam+(bt-seam)*prof(x,y)
    def base(x,y,u,w):
        e=max(abs(x),abs(y))
        return support(u,w)-.12+.4*max(0.0,(e-.75)/.25)**2
    idx={};verts=[]
    def add(p):verts.append((p[0]/100,p[1]/100,p[2]/100));return len(verts)-1
    g=[-1+2*i/N for i in range(N+1)]
    for i,x in enumerate(g):
        for j,y in enumerate(g):
            u,w=to_uw(x,y);b=base(x,y,u,w)
            idx['t',i,j]=add((u,w,b+thick(x,y)))
            idx['b',i,j]=add((u,w,b))
    faces=[];smooth=set()
    for i in range(N):
        for j in range(N):
            smooth.add(len(faces))
            faces.append((idx['t',i,j],idx['t',i+1,j],idx['t',i+1,j+1],idx['t',i,j+1]))
            faces.append((idx['b',i,j],idx['b',i,j+1],idx['b',i+1,j+1],idx['b',i+1,j]))
    ring=[(i,0) for i in range(N)]+[(N,j) for j in range(N)]+[(i,N) for i in range(N,0,-1)]+[(0,j) for j in range(N,0,-1)]
    ft=[];fb=[]
    for (i,j) in ring:
        x,y=g[i],g[j];u,w=to_uw(x,y,.55)
        mid=base(x,y,*to_uw(x,y))+.14    # seam height follows its own edge, never folds
        ft.append(add((u,w,mid+.13)));fb.append(add((u,w,mid-.13)))
    n=len(ring)
    for k in range(n):
        q=(k+1)%n;(i,j),(i2,j2)=ring[k],ring[q]
        faces.append((idx['t',i,j],ft[k],ft[q],idx['t',i2,j2]))
        faces.append((ft[k],fb[k],fb[q],ft[q]))
        faces.append((fb[k],idx['b',i,j],idx['b',i2,j2],fb[q]))
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free()
    for fi in smooth:me.polygons[fi].use_smooth=True   # flat seam/underside: no flipped corner normals
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    me.materials.append(create(mat))
    def top(u,w):
        du,dw=u-cu,w-cw
        x=(du*cr+dw*sr)/half;y=(-du*sr+dw*cr)/half
        e=max(abs(x),abs(y))
        if e>=1:return None
        k=min(1.0,(1-e)/.3);k=k*k*(3-2*k)   # footprint fades to nothing at the seam: no step
        return support(u,w)-.12+thick(x,y)*k
    return top


def cornhole(p):
    o=root("garden_game_cornhole")
    w,d,h=p["width"],p["depth"],p["height"]
    b,t=p["body"],p["trim"]
    T=h*.29                      # deck + 2x4 frame on edge (~9.3 cm at default)
    deck_t=1.8                   # 18 mm ply deck
    rail_t=3.8                   # 2x4 thickness
    lt=3.0                       # folding-leg thickness
    W=d-2*lt-1.2                 # legs pivot outside the rails; bolt heads 6 mm proud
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
    # team bean bags: filled fabric bags settled on the deck, one draped over another and
    # one resting short of the hole (whole footprint on the deck, no rigid overhang)
    bag=7.6*s;bt=3.6
    def deck_top(u,w):
        dist=math.hypot(u-hu,w)
        if dist<hr:
            k=min(1.0,(hr-dist)/4.5);return T/2-2.0*k*k*(3-2*k)
        return T/2
    tops=[]
    def support_from(under):     # frozen stack: the deck plus the bags already placed
        def support(u,w):
            z=deck_top(u,w)
            for tp in under:
                v=tp(u,w)
                if v is not None:z=max(z,v-.15)
            return z
        return support
    for i,(u,ww,rot,m,ph) in enumerate(((-L/2+26*s,-10*s,.3,"fabric_clay",.4),
                                        (-L/2+36*s,3*s,-.45,"fabric_ink",1.9),
                                        (hu-23*s,-7*s,.88,"fabric_clay",3.1))):   # fully on the deck, clear of the hole lip
        tops.append(_bean_bag(bd,"bean_bag_"+str(i+1),u,ww,rot,bag,bt,support_from(list(tops)),m,ph))
    bpy.context.view_layer.update()
    for c in list(bd.children):
        mw=c.matrix_world.copy();c.parent=o;c.matrix_world=mw
    bpy.data.objects.remove(bd,do_unlink=True)

    # Folding back legs (world frame): vertical, pivot-bolted outside each side rail.
    ca,sa=math.cos(a),math.sin(a)
    def zat(x,v):                # world z of the local height v at world x
        u=(x+v*sa)/ca
        return h/2+u*sa+v*ca
    lw=6.0*s
    xl=w/2-11*s
    ly=W/2+lt/2+.05              # leg plate bears on the outside face of each side rail
    ltop=zat(xl-lw/2,vd)-.3
    zb=(zat(xl,-T/2)+zat(xl,vd))/2
    for sgn in (-1,1):
        n="l" if sgn<0 else "r"
        cube(o,"folding_leg_"+n,(lw,lt,ltop),(xl,sgn*ly,ltop/2),t,2.5)
        # carriage bolt passes through leg and rail; head + washer outside, wing nut inside
        sh=cylinder(o,"pivot_bolt_"+n,.6,rail_t+lt+.8,(xl,sgn*(W/2+(lt-rail_t)/2+.05),zb),t,16,0)
        sh.rotation_euler[0]=math.pi/2
        ws=cylinder(o,"pivot_washer_"+n,1.9,.2,(xl,sgn*(W/2+lt+.13),zb),t,24,0)
        ws.rotation_euler[0]=math.pi/2
        hd=cylinder(o,"bolt_head_"+n,1.3,.4,(xl,sgn*(W/2+lt+.38),zb),t,24,1)
        hd.rotation_euler[0]=math.pi/2
        nt=cylinder(o,"wing_nut_"+n,1.0,.7,(xl,sgn*(W/2-rail_t-.3),zb),t,6,0)
        nt.rotation_euler[0]=math.pi/2
    br=cylinder(o,"leg_cross_brace",1.4,W+lt,(xl,0,ltop*.3),t,24,1.5)
    br.rotation_euler[0]=math.pi/2
    return o

def install(register):
 install_form(register,"garden_game","cornhole",cornhole,[120, 65, 32],"Distinct original geometry for garden_game cornhole",role="equipment")
