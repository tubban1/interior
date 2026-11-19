"""Original independent topology: Raised dog kennel with pitched roof, front arched doorway and side vents.

Repair r18 (2026-11-19): the front and back walls are now single solid gable walls (pentagon up to
the roof line, the front one with a real round-topped door opening), the side walls reach into the
roof underside, the roof is one welded chevron slab with standing seams, ridge cap, barge boards and
fascia, the walls carry board-and-batten siding with cream corner posts and an arch trim, and the
side vents are framed louvres instead of a loose bar. Everything stays inside the default
width x depth x height envelope reported by the shared contract.
"""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

ACCENT="lacquer_cream"

def _mesh(o,part,verts,faces,mat,tri_caps=()):
    me=bpy.data.meshes.new(part);me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    if tri_caps:
        bm.faces.ensure_lookup_table()
        bmesh.ops.triangulate(bm,faces=[bm.faces[i] for i in tri_caps])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    me.materials.append(create(mat))
    return ob

def _prism_y(o,part,prof,y0,y1,mat):
    """Extrude a closed (x,z) polygon (convex or not) from y0 to y1; caps are ear-clip triangulated."""
    n=len(prof)
    verts=[(x,y0,z) for x,z in prof]+[(x,y1,z) for x,z in prof]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return _mesh(o,part,verts,faces,mat,tri_caps=(0,1) if n>4 else ())

def _band_y(o,part,pairs,y0,y1,mat,closed):
    """Solid band between an inner and an outer (x,z) curve, extruded from y0 to y1."""
    n=len(pairs);verts=[]
    for (ix,iz),(ox,oz) in pairs:
        verts+=[(ix,y0,iz),(ox,y0,oz),(ix,y1,iz),(ox,y1,oz)]
    faces=[];m=n if closed else n-1
    for i in range(m):
        a=4*i;b=4*((i+1)%n)
        faces+=[(a,a+1,b+1,b),(a+2,b+2,b+3,a+3),(a+1,a+3,b+3,b+1),(a,b,b+2,a+2)]
    if not closed:
        e=4*(n-1);faces+=[(0,2,3,1),(e,e+1,e+3,e+2)]
    return _mesh(o,part,verts,faces,mat)

def _ray_poly(c,d,poly):
    best=1e9
    for i in range(len(poly)):
        ax,az=poly[i];bx,bz=poly[(i+1)%len(poly)]
        ex,ez=bx-ax,bz-az;den=d[0]*ez-d[1]*ex
        if abs(den)<1e-12:continue
        t=((ax-c[0])*ez-(az-c[1])*ex)/den;s=((ax-c[0])*d[1]-(az-c[1])*d[0])/den
        if t>1e-9 and -1e-9<=s<=1+1e-9:best=min(best,t)
    return best

def standard(p):
    o=root("dog_house_standard")
    w,d,h=p["width"],p["depth"],p["height"]
    b,t=p["body"],p["trim"]
    hw,hd=w/2,d/2
    zb=h*.094                      # top of raised floor platform
    wx,wy=hw*.876,hd*.867          # outer wall half extents
    ze=h*.646                      # eave height at the wall
    rt=3.5                         # roof slab thickness
    T0=h-1.5;u0=T0-rt              # roof top / underside at the ridge
    s=(u0-(ze-.5))/wx              # roof slope
    u=lambda x:u0-s*abs(x)
    T=lambda x:T0-s*abs(x)
    zt=lambda x:u(x)+.5            # gable wall top line, slightly into the roof
    z0=zb-.2

    # ---- feet, platform, oak floor deck -------------------------------------------------
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"raised_foot_%d_%d"%(sx,sy),(8,8,zb*.58+.2),(sx*hw*.8,sy*hd*.78,(zb*.58+.2)/2),t,.5)
    fz=zb*.58
    cube(o,"raised_floor",(w*.934,d*.934,zb-fz),(0,0,(zb+fz)/2),b,1.5)
    cube(o,"oak_floor_deck",(2*wx-4.6,2*wy-4.6,1.4),(0,0,zb+.6),"oak",.8)

    # ---- front gable wall with round-topped doorway ---------------------------------------
    r=w*.19;zs0=zb+3;zsp=h*.417
    outer=[(-wx,z0),(wx,z0),(wx,zt(wx)),(0,zt(0)),(-wx,zt(wx))]
    c=(0.0,zsp)
    angs=set(round(math.radians(a),9) for a in range(0,360,3))
    for px,pz in outer+[(-r,zs0),(r,zs0)]:
        angs.add(round(math.atan2(pz-c[1],px-c[0])%(2*math.pi),9))
    pairs=[]
    for a in sorted(angs):
        dx,dz=math.cos(a),math.sin(a)
        if dz>=0:ti=r
        else:ti=min(r/abs(dx) if abs(dx)>1e-9 else 1e9,(c[1]-zs0)/(-dz))
        to=_ray_poly(c,(dx,dz),outer)
        pairs.append(((c[0]+dx*ti,c[1]+dz*ti),(c[0]+dx*to,c[1]+dz*to)))
    _band_y(o,"front_gable_wall",pairs,-wy,-wy+2.5,b,True)
    _prism_y(o,"back_gable_wall",outer,wy-2.5,wy,b)
    for sx in (-1,1):
        x0,x1=sorted((sx*(wx-2.5),sx*(wx-.1)))
        top=u(wx-2.5)+.3
        # r19: side walls run 1.5 cm deep into the front/back gable walls so the interior
        # corners are solid (no light-leak seam down the inside corner)
        cube(o,"side_wall_%d"%sx,(x1-x0,2*wy-2.0,top-z0),((x0+x1)/2,0,(top+z0)/2),b,0)
    # r19: flat interior ceiling board just above the doorway closes the dark gable cavity
    zc0=zsp+r+1.6;zc1=zc0+1.4
    cube(o,"interior_ceiling",(2*wx-3.0,2*wy-2.2,zc1-zc0),(0,0,(zc0+zc1)/2),b,0)
    # r19: corner studs fill the four inside corners (no bright seam down the corner)
    # r20: painted in the body colour so they disappear into the lining instead of reading
    # as a lone oak pole through the doorway
    for sx in (-1,1):
        for sy in (-1,1):
            zs_a=zb+1.2;zs_b=zc0+.2
            cube(o,"interior_corner_stud_%d_%d"%(sx,sy),(4.0,4.0,zs_b-zs_a),
                 (sx*(wx-2.5-1.4),sy*(wy-2.5-1.4),(zs_a+zs_b)/2),b,.5)

    # ---- arch trim (proud casing + jamb liner through the wall), threshold ----------------
    tw=4.0;ri=r-.4
    def _arch(rin,rout,zbot):
        arc=[((-rin,zbot),(-rout,zbot)),((-rin,zsp),(-rout,zsp))]
        for k in range(1,36):
            a=math.pi-math.pi*k/36
            arc.append(((rin*math.cos(a),zsp+rin*math.sin(a)),(rout*math.cos(a),zsp+rout*math.sin(a))))
        return arc+[((rin,zsp),(rout,zsp)),((rin,zbot),(rout,zbot))]
    # casing stands 1.3 cm proud of the battens so their ends butt cleanly into its side
    _band_y(o,"front_door_arch_trim",_arch(ri,r+tw,z0),-wy-2.2,-wy+.1,ACCENT,False)
    _band_y(o,"front_door_jamb_liner",_arch(ri+.15,r+.3,zs0),-wy-.6,-wy+2.6,ACCENT,False)
    cube(o,"door_threshold",(2*r+1.0,5.0,zs0-zb+.4),(0,-wy+.2,(zs0+zb)/2),ACCENT,.6)

    # ---- board-and-batten siding ----------------------------------------------------------
    ra=r+tw
    zarc=lambda x:zsp+math.sqrt(max(ra*ra-x*x,0))
    sp=(wx-3.0)/7.4;bw=2.5;k=0
    xs=[]
    while k*sp<=wx:
        xs+=[k*sp] if k==0 else [k*sp,-k*sp];k+=1
    for xc in sorted(xs):
        xa,xb=xc-bw/2,xc+bw/2;lo,hi=min(abs(xa),abs(xb)),max(abs(xa),abs(xb))
        if hi>wx-3.2:continue
        top=[(xb,zt(xb)-.1),(xa,zt(xa)-.1)]
        for side,(y0,y1) in (("front",(-wy-.9,-wy+.2)),("back",(wy-.2,wy+.9))):
            # r19: no battens are cut against the arch casing (their stubs read as a serrated
            # outline); the gable panel above the door stays plain and carries a louvre vent
            if side=="front" and lo<ra+.3:
                continue
            else:
                prof=[(xa,z0),(xb,z0)]+top
            _prism_y(o,"%s_batten_%+.0f"%(side,xc*10),prof,y0,y1,b)
    # r19: framed louvre vent in the plain front gable panel above the door
    gvw,gvh,gfb=16.0,9.0,1.6;gvz=(zsp+ra+zt(0))/2
    gy0,gy1=-wy-2.0,-wy+.2;gym=(gy0+gy1)/2
    for q in (-1,1):
        cube(o,"gable_vent_frame_v_%d"%q,(gfb,gy1-gy0,gvh),(q*(gvw-gfb)/2,gym,gvz),ACCENT,.4)
        cube(o,"gable_vent_frame_h_%d"%q,(gvw-2*gfb+.2,gy1-gy0,gfb),(0,gym,gvz+q*(gvh-gfb)/2),ACCENT,.4)
    cube(o,"gable_vent_back",(gvw-2*gfb+.4,.6,gvh-2*gfb+.4),(0,-wy-.2,gvz),"metal_dark",0)
    for i in range(3):
        sl=cube(o,"gable_vent_slat_%d"%i,(gvw-2*gfb+.1,.5,2.0),(0,-wy-1.0,gvz-(gvh-2*gfb)/3+i*(gvh-2*gfb)/3),ACCENT,.15)
        sl.rotation_euler[0]=-.75
    spy=(wy-3.4)/6;ys=[0.0]+[q*j*spy for j in range(1,7) for q in (-1,1)]
    for sx in (-1,1):
        x0,x1=sorted((sx*(wx-.3),sx*(wx+1.0)))
        for yc in ys:
            if abs(yc)+bw/2>wy-3.3:continue
            top=u(wx-.3)+.3
            cube(o,"side_batten_%d_%+.0f"%(sx,yc*10),(x1-x0,bw,top-z0),((x0+x1)/2,yc,(top+z0)/2),b,.4)
    # cream corner posts wrap each wall corner and run up under the eave
    for sx in (-1,1):
        for sy in (-1,1):
            xa,xb=sorted((sx*(wx-3),sx*(wx+1)))
            ya,yb=sorted((sy*(wy+1),sy*(wy-3)))
            _prism_y(o,"corner_post_%d_%d"%(sx,sy),[(xa,z0),(xb,z0),(xb,u(xb)+.4),(xa,u(xa)+.4)],ya,yb,ACCENT)

    # ---- roof: welded chevron slab, standing seams, ridge cap, barge boards, fascia -----------
    rx=hw-.3;ry=hd-1.5
    _prism_y(o,"pitched_roof",[(-rx,u(rx)),(0,u0),(rx,u(rx)),(rx,T(rx)),(0,T0),(-rx,T(rx))],-ry,ry,t)
    nseam=int((2*ry-6)//10.5)+1;g=(2*ry-6)/(nseam-1)
    for i in range(nseam):
        yc=-ry+3+i*g
        for sx in (-1,1):
            xa,xb=sorted((sx*2.0,sx*(rx-.5)))
            # r20: low-profile seams (0.6 cm proud) so they no longer stack into a louvre band
            _prism_y(o,"roof_standing_seam_%d_%d"%(sx,i),[(xa,T(xa)-.2),(xb,T(xb)-.2),(xb,T(xb)+.6),(xa,T(xa)+.6)],yc-.5,yc+.5,t)
    cw=5.0
    _prism_y(o,"ridge_cap",[(-cw,T(cw)-.3),(0,T0-.3),(cw,T(cw)-.3),(cw,T(cw)+1.5),(0,h),(-cw,T(cw)+1.5)],-(hd-.6),hd-.6,t)
    for sy in (-1,1):
        ya,yb=sorted((sy*(hd-.2),sy*(ry-.1)))
        _prism_y(o,"barge_board_%d"%sy,[(-hw,u(hw)-4.5),(0,u0-4.5),(hw,u(hw)-4.5),(hw,T(hw)-.1),(0,T0-.1),(-hw,T(hw)-.1)],ya,yb,ACCENT)
        # r20: closed metal gable flashing (rake drip edge) caps the barge board and stands
        # above the roof face so the panel ends and seam ribs are hidden at the gables
        fa,fb_=sorted((sy*hd,sy*(ry-1.2)))
        ex=hw-.1
        _prism_y(o,"gable_rake_flashing_%d"%sy,[(-ex,T(ex)-1.0),(0,T0-1.0),(ex,T(ex)-1.0),(ex,T(ex)+2.5),(0,h-.2),(-ex,T(ex)+2.5)],fa,fb_,t)
    for sx in (-1,1):
        x0,x1=sorted((sx*(hw-1.4),sx*hw))
        zlo=u(hw)-4.5;zhi=T(rx)-.15
        cube(o,"eave_fascia_%d"%sx,(x1-x0,2*ry-.4,zhi-zlo),((x0+x1)/2,0,(zhi+zlo)/2),ACCENT,.6)

    # ---- framed louvre vents high on each side wall ---------------------------------------
    # r20: vents dropped ~10 cm so their top sits ~6 cm below the eave fascia and stays visible
    vz=ze-h*.11-10.0;vh=10.0;vw=22.0;fb=1.6
    for sx in (-1,1):
        x0,x1=sorted((sx*(wx+.9),sx*(wx+2.3)))
        xm=(x0+x1)/2
        for q in (-1,1):
            cube(o,"side_vent_frame_v_%d_%d"%(sx,q),(x1-x0,fb,vh),(xm,q*(vw-fb)/2,vz),ACCENT,.4)
            cube(o,"side_vent_frame_h_%d_%d"%(sx,q),(x1-x0,vw-2*fb+.2,fb),(xm,0,vz+q*(vh-fb)/2),ACCENT,.4)
        pa,pb=sorted((sx*(wx+.8),sx*(wx+1.2)))
        cube(o,"side_vent_back_%d"%sx,(pb-pa,vw-2*fb+.4,vh-2*fb+.4),((pa+pb)/2,0,vz),"metal_dark",0)
        for i in range(3):
            sl=cube(o,"side_vent_%d_%d"%(sx,i),(.5,vw-2*fb+.1,2.4),(sx*(wx+1.7),0,vz-(vh-2*fb)/3+i*(vh-2*fb)/3),ACCENT,.15)
            sl.rotation_euler[1]=sx*.75
    return o

def install(register):
    install_form(register,"dog_house","standard",standard,[105, 90, 96],'Raised dog kennel with pitched roof, front arched doorway and side vents',role="equipment")
