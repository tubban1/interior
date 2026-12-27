"""Education, office and medical furniture. Axes +Z up, -Y front; dimensional details in cm."""
import math
from mathutils import Matrix,Vector
from .geometry import clear_glazing, tune

METAL='brushed_steel'
EDGE='graphite'
WHITE='ivory'
RUBBER='rubber'
TWO_PI=2*math.pi
class Parts:
    """Convert dimensions of individual fabricated parts to the shared Builder coordinates."""
    def __init__(self,b):
        self.b=b
        self.w,self.d,self.h=b.dims
        self.p=b.params
        self.m=b.params.get('surface_finish_ref',b.params.get('body_finish_ref',METAL))
    def q(self,xyz):
        return tuple(v/s for v,s in zip(xyz,(self.w,self.d,self.h)))
    def box(self,name,x,y,z,w,d,h,mat,bev=.025):
        return self.b.box(name,self.q((x,y,z)),self.q((w,d,h)),mat,bev)
    def cyl(self,name,x,y,z,w,d,h,mat,axis='Z',seg=20):
        return self.b.cyl(name,self.q((x,y,z)),self.q((w,d,h)),mat,axis,seg)
    def rod(self,name,a,b,r,mat=METAL):
        return self.b.rod(name,self.q(a),self.q(b),r/min(self.w,self.d,self.h),mat)
    def ell(self,name,x,y,z,w,d,h,mat):
        return self.b.ell(name,self.q((x,y,z)),self.q((w,d,h)),mat)
    def path(self,name,pts,r,mat=METAL,seg=32):
        """One continuous swept tube (radius r cm) along a polyline: mitred rings, capped ends.

        The first ring is perpendicular to the first segment; every later ring is the previous ring
        projected along the incoming direction onto the mitre plane through the point, so bends are
        seamless instead of separate capped rods meeting (no dark bands at the joins)."""
        def sub(a,b):return tuple(x-y for x,y in zip(a,b))
        def dot(a,b):return sum(x*y for x,y in zip(a,b))
        def unit(a):
            l=dot(a,a)**.5;return tuple(x/l for x in a)
        def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        pts=[tuple(map(float,p)) for p in pts]
        pts=[p for k,p in enumerate(pts) if k==0 or dot(sub(p,pts[k-1]),sub(p,pts[k-1]))>1e-10]
        dirs=[unit(sub(b2,a2)) for a2,b2 in zip(pts,pts[1:])]
        d0=dirs[0];ref=(1,0,0) if abs(d0[0])<.9 else (0,1,0)
        u=unit(cross(d0,ref));v=cross(d0,u)
        ring=[tuple(pts[0][i]+r*(math.cos(TWO_PI*k/seg)*u[i]+math.sin(TWO_PI*k/seg)*v[i]) for i in range(3)) for k in range(seg)]
        rings=[ring]
        for k in range(1,len(pts)):
            din=dirs[k-1];dout=dirs[k] if k<len(dirs) else din
            nrm=unit(tuple(a2+b2 for a2,b2 in zip(din,dout)));den=dot(din,nrm)
            ring=[tuple(p[i]+dot(sub(pts[k],p),nrm)/den*din[i] for i in range(3)) for p in ring]
            rings.append(ring)
        verts=[self.q(p) for ring in rings for p in ring];faces=[tuple(reversed(range(seg)))]
        for k in range(len(rings)-1):
            for j in range(seg):
                a2=k*seg+j;b2=k*seg+(j+1)%seg;faces.append((a2,b2,b2+seg,a2+seg))
        faces.append(tuple((len(rings)-1)*seg+j for j in range(seg)))
        return self.b.mesh(name,verts,faces,mat)
    def bent(self,name,pts,r,mat=METAL,R=3,seg=32):
        """Bent tube through the corner points: every interior corner gets a circular bend of radius R
        (clamped to the adjoining runs) and the whole run is one swept, seamless tube."""
        pts=[tuple(map(float,p)) for p in pts];out=[pts[0]]
        for p0,p1,p2 in zip(pts,pts[1:],pts[2:]):
            a=[p1[i]-p0[i] for i in range(3)];b=[p2[i]-p1[i] for i in range(3)]
            la=math.sqrt(sum(x*x for x in a));lb=math.sqrt(sum(x*x for x in b))
            d1=[x/la for x in a];d2=[x/lb for x in b]
            c=max(-1.,min(1.,sum(x*y for x,y in zip(d1,d2))));th=math.acos(c)
            if th<math.radians(1):out.append(p1);continue
            t=min(R*math.tan(th/2),.45*la,.45*lb);rr=t/math.tan(th/2)
            n=[y-c*x for x,y in zip(d1,d2)];ln=math.sqrt(sum(x*x for x in n));n=[x/ln for x in n]
            A=[p1[i]-d1[i]*t for i in range(3)];C=[A[i]+n[i]*rr for i in range(3)]
            steps=max(2,int(math.ceil(math.degrees(th)/11)))
            for k in range(steps+1):
                f=th*k/steps
                out.append(tuple(C[i]+rr*(-math.cos(f)*n[i]+math.sin(f)*d1[i]) for i in range(3)))
        out.append(pts[-1])
        return self.path(name,out,r,mat,seg)
    def tube(self,name,a,b,r,mat=METAL,seg=40):
        """Straight round tube with more facets than Builder.rod (smooth silhouettes on legs/posts)."""
        return self.path(name,[a,b],r,mat,seg)
    def turned(self,name,x,y,z,w,d,h,profile,mat,axis='Z',seg=48):
        """Lathe part centred at (x,y,z) with extents w,d,h cm; profile is (radius, height) fractions."""
        return self.b.surface(name,self.q((x,y,z)),self.q((w,d,h)),profile,mat,seg,axis,True)
    def tyre(self,name,x,y,z,width,dia,mat=RUBBER,seg=48):
        """Wheel on an X axle with a rounded tread and recessed hub faces (same extents as a cylinder)."""
        prof=[(0,.04),(.5,.04),(.62,0),(.86,0),(.96,.08),(1,.25),(1,.75),(.96,.92),(.86,1),(.62,1),(.5,.96),(0,.96)]
        return self.turned(name,x,y,z,width,dia,dia,prof,mat,'X',seg)
    def slab(self,name,c,size,angle,mat,axis='X',bev=.035):
        obj=self.box(name,*c,*size,mat,bev)
        self.rotate([obj],axis,angle,c)
        return obj
    def rotate(self,objs,axis,deg,point):
        if not deg:return
        pivot=Vector(point)/100
        xf=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-pivot)
        for obj in objs:obj.data.transform(xf)
    def arc(self,name,x,y,z,rx,ry,plane,start,end,r,mat,steps=12):
        pts=[]
        for j in range(steps+1):
            angle=math.radians(start+(end-start)*j/steps)
            a,b=rx*math.cos(angle),ry*math.sin(angle)
            pts.append((x+a if plane!='YZ' else x,y+(b if plane=='XY' else a if plane=='YZ' else 0),z+(b if plane!='XY' else 0)))
        for a,b in zip(pts,pts[1:]):self.rod(name,a,b,r,mat)
    def ring(self,name,c,size,mat,axis='Z',tube=.08):
        return self.b.torus(name,self.q(c),self.q(size),mat,axis,tube)
    # Basin wall as smooth curves in (radius, height) fractions: a flat foot that rolls into the outer wall,
    # a rounded rim and an inner well with a floor at BOWL_FLOOR.
    BOWL_FLOOR=.095
    @staticmethod
    def bowl_outer(rho):
        """Height fraction of the basin underside at radius fraction rho (<=1)."""
        if rho<=.28:return 0.
        a=math.asin(min(1.,(rho-.28)/.72));return .95*(1-math.cos(a))
    @staticmethod
    def bowl_inner(rho):
        """Height fraction of the basin well surface at radius fraction rho (<=.93)."""
        if rho<=.25:return Parts.BOWL_FLOOR
        a=math.asin(min(1.,(rho-.25)/.68));return Parts.BOWL_FLOOR+.89*(1-math.cos(a))
    def bowl(self,name,c,size,mat):
        # Hollow basin with a genuine recessed well and a separate drain insert; densely sampled curves
        # keep the profile round in elevation instead of a few straight conical bands.
        prof=[(0,0)]
        for k in range(15):
            a=math.pi/2*k/14;prof.append((.28+.72*math.sin(a),.95*(1-math.cos(a))))
        prof+=[(.997,.975),(.985,.995),(.965,1),(.945,.997)]
        for k in range(14,-1,-1):
            a=math.pi/2*k/14;prof.append((.25+.68*math.sin(a),self.BOWL_FLOOR+.89*(1-math.cos(a))))
        prof.append((0,self.BOWL_FLOOR))
        self.b.lathe(name,self.q(c),self.q(size),prof,mat,72)
        floor=c[2]-size[2]*(.5-self.BOWL_FLOOR)
        self.cyl(name+'.drain',c[0],c[1],floor+.1,size[0]*.1,size[1]*.1,.35,EDGE,seg=40)
    def feet(self,top,span=.42):
        for x in (-self.w*span,self.w*span):
            for y in (-self.d*.40,self.d*.40):
                self.tube('frame.leg',(x,y,2.4),(x,y,top),1.55)
                self.cyl('isolating.foot',x,y,1,4.6,4.6,2,RUBBER,seg=40)
                # Ferrule seats the tube on the glide; a fixing plate bolts the leg under the top.
                self.cyl('leg.ferrule',x,y,2.6,3.9,3.9,1.4,METAL,seg=40)
                self.box('leg.mount.plate',x,y,top-.4,6.0,4.4,.8,METAL,.08)
    def wheels(self,dia=None,count=None,xfrac=.42,yfrac=.39):
        dia=dia or self.p.get('wheel_diameter_cm',6)
        count=count or self.p.get('wheel_count',4)
        sx=min(self.w*xfrac,self.w/2-dia*.33);sy=min(self.d*yfrac,self.d/2-dia*.50)
        for x in ([-sx,0,sx] if count==6 else [-sx,sx]):
            for y in (-sy,sy):
                self.tyre('caster.tyre',x,y,dia/2,dia*.32,dia)
                for side in (-1,1):
                    self.box('caster.fork',x+side*dia*.19,y,dia*.83,dia*.08,dia*.28,dia*.65,METAL)
                self.box('caster.crown',x,y,dia*1.14,dia*.50,dia*.33,dia*.18,METAL)
                self.cyl('caster.axle',x,y,dia*.5,dia*.50,dia*.23,dia*.23,'steel','X',16)
        return dia*1.23
    def shell(self,z0,z1,mat,back=True,t=2):
        w,d=self.w,self.d
        for x in (-w/2+t/2,w/2-t/2):self.box('carcass.side',x,0,(z0+z1)/2,t,d,z1-z0,mat)
        for z in (z0+t/2,z1-t/2):self.box('carcass.deck',0,0,z,w-2*t,d,t,mat)
        if back:self.box('carcass.back',0,d/2-t/2,(z0+z1)/2,w-2*t,t,z1-z0-2*t,mat)
    def grid(self,z0,z1,cols,rows,mat):
        self.shell(z0,z1,mat)
        xs=[self.w*(j/cols-.5) for j in range(1,cols)]
        for x in xs:self.box('bay.divider',x,.2,(z0+z1)/2,1.5,self.d-3.4,z1-z0-4,mat)
        # Shelves are housed between the dividers, one board per bay (butt joints, no boards passing
        # through each other at the crossings).
        self.bay_shelves('bay.shelf',[z0+(z1-z0)*j/rows for j in range(1,rows)],xs,1.5,1.6,mat)
    def bay_shelves(self,name,zs,xs,div,thick,mat):
        edges=[-self.w/2+2]+[e for x in xs for e in (x-div/2,x+div/2)]+[self.w/2-2]
        for z in zs:
            for a,b in zip(edges[::2],edges[1::2]):self.box(name,(a+b)/2,0,z,b-a,self.d-3,thick,mat)
    def wall(self,span=.65):
        w,d,h=self.w,self.d,self.h
        off=self.p.get('mount_offset_cm',1.6);rail=self.p.get('mount_type','wall_rail')
        for z in (.18*h,.79*h):
            if 'rail' in rail:
                self.box('hanging.z-rail',0,d/2-off/2,z,w*span,off,h*.042,'aluminium')
            else:
                for x in (-w*.26,w*.26):self.cyl('standoff.anchor',x,d/2-off/2,z,min(4,w*.12),off,min(4,w*.12),'steel','Y',12)
    def cable(self,x,y,z):
        form=self.p.get('cable_management')
        if not form:return
        if 'clip' in form:self.ring('cable.clip',(x,y,z),(2,1,2),'black','Y',.23)
        else:self.box('cable.guide.channel',x,y,z,4,1.8,min(13,self.h*.22),EDGE)
    def face(self,name,x,y,z,w,h,mat,thick=2,glass=False,direction=1):
        start=len(self.b.objects)
        if glass:
            fw=min(w*.09,3.2)
            for xx in (x-w/2+fw/2,x+w/2-fw/2):self.box(name+'.stile',xx,y,z,fw,thick,h,mat)
            for zz in (z-h/2+fw/2,z+h/2-fw/2):self.box(name+'.rail',x,y,zz,w-2*fw,thick,fw,mat)
            panel='smoked_glass' if self.p.get('glass_transmission')=='slight_tint' else 'clear_glass'
            self.box(name+'.glazing',x,y,z,w-2*fw,thick*.45,h-2*fw,panel)
        else:self.box(name+'.panel',x,y,z,w,thick,h,mat)
        sx=x+direction*(w*.5-min(w*.15,4));front=-1 if y<0 else 1
        for zz in (z-3,z+3):self.rod(name+'.handle.stud',(sx,y,zz),(sx,y+front*2.8,zz),.58)
        self.rod(name+'.pull',(sx,y+front*2.8,z-3.35),(sx,y+front*2.8,z+3.35),.68)
        pivot=(x-direction*w*.5,y,z)
        self.rotate(self.b.objects[start:],'Z',front*direction*self.p.get('door_opening_deg',0),pivot)
    def ring_plate(self,name,z0,z1,outer,inner,mat):
        """One-piece slab with a rectangular cut-out; outer/inner are (x0,x1,y0,y1) in cm."""
        corners=lambda r:[(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])]
        verts=[self.q((x,y,z)) for z in (z1,z0) for r in (outer,inner) for x,y in corners(r)]
        faces=[]
        for k in range(4):
            j=(k+1)%4
            faces+=[(k,j,4+j,4+k),(8+k,12+k,12+j,8+j),(8+k,8+j,j,k),(12+k,k+4,j+4,12+j)]
        return self.b.mesh(name,verts,faces,mat)
    def tray(self,name,z,w,d,mat,lip=2):
        self.box(name+'.deck',0,0,z,w,d,1.4,mat)
        for y in (-d/2+.4,d/2-.4):self.box(name+'.lip',0,y,z+lip*.5,w,.8,lip,mat)
        for x in (-w/2+.4,w/2-.4):self.box(name+'.end',x,0,z+lip*.5,.8,d,lip,mat)
    def rim_tray(self,name,z,w,d,mat,lip=2):
        """Pressed tray: the deck sits inside a one-height rim whose ends butt between front and back."""
        t=.9;hh=lip+.7;zc=z+(lip-.7)/2
        self.box(name+'.deck',0,0,z,w-2*t+.1,d-2*t+.1,1.2,mat,0)
        for s in (-1,1):
            self.box(name+'.lip',0,s*(d-t)/2,zc,w,t,hh,mat,.22)
            self.box(name+'.end',s*(w-t)/2,0,zc,t,d-2*t,hh,mat,.22)
    def trolley_posts(self,z0,front_top,top):
        """Posts stand on plates over the casters; the rear pair and the push grip are one bent tube."""
        dia=self.p.get('wheel_diameter_cm',6)
        sx=min(self.w*.42,self.w/2-dia*.33);sy=min(self.d*.39,self.d/2-dia*.50)
        for x in (-sx,sx):
            for y in (-sy,sy):self.box('caster.mount_plate',x,y,z0-.1,max(5.6,dia*.62),max(5.,dia*.55),.7,METAL,.15)
            self.tube('upright',(x,-sy,z0),(x,-sy,front_top),1.4)
        self.bent('upright.push.handle',[(-sx,sy,z0),(-sx,sy,top),(sx,sy,top),(sx,sy,z0)],1.4,METAL,5.5,40)
    def pad(self,ob,segments=6):
        mod=ob.modifiers.get('edge_softening')
        if mod:mod.segments=segments
        return ob
    def handlebar(self,z,y1,y2,xspan):
        # One bent tube: returns and grip are a single swept bar with radiused corners.
        self.bent('push.handle',[(-xspan,y1,z-5),(-xspan,y2,z),(xspan,y2,z),(xspan,y1,z-5)],1.5,METAL,2.5)

def stool(g,rolling):
    w,d,h=g.w,g.d,g.h;dia=5.2 if rolling else 4
    # Padded seat: rounded upholstered edge rolling into a flat top (same envelope as the old disc).
    g.turned('seat.pan',0,0,h-2.8,w*.78,d*.78,5.6,[(0,0),(.95,0),(.985,.06),(1,.24),(1,.6),(.99,.78),(.965,.9),(.92,.975),(.86,1),(0,1)],g.m,'Z',96)
    g.cyl('underseat.hub',0,0,h-7,11,11,5,EDGE,seg=48)
    base=dia+3 if rolling else 3
    g.cyl('post.sleeve',0,0,(base+h*.46)/2,6,6,h*.46-base,'graphite',seg=56)
    g.cyl('post.piston',0,0,(h*.45+h-8)/2,4.4,4.4,h-8-h*.45,'chrome',seg=56)
    # Cast hub receives the sleeve and the five arms; a collar caps the sleeve mouth.
    g.turned('star.hub',0,0,base+1.8,9,9,5.5,[(0,0),(.9,0),(1,.12),(1,.8),(.9,.97),(.72,1),(0,1)],EDGE,'Z',56)
    g.cyl('sleeve.collar',0,0,h*.46-.4,7.2,7.2,1.6,EDGE,seg=56)
    ring=37 if rolling else 36;rc=ring/2/1.058
    g.cyl('footring.clamp',0,0,h*.39,8.6,8.6,3,EDGE,seg=56)
    for j in range(5):
        a=TWO_PI*j/5;c,s=math.cos(a),math.sin(a);x,y=c*w*.43,s*d*.43
        g.tube('star.arm',(0,0,base+3),(x,y,base),1.6,METAL,40)
        # Each arm ends in a domed moulded socket that closes over the tube end and takes the caster
        # stem or glide.
        g.turned('arm.socket',x,y,base+.25,4.2,4.2,3.5,[(0,0),(1,0),(1,.5),(.93,.78),(.72,.95),(.45,1),(0,1)],EDGE,'Z',40)
        if rolling:
            # Twin-wheel caster: two rounded wheels on a common axle under a swivel hood and stem.
            for side in (-1,1):g.tyre('twin.caster.wheel',x+side*dia*.325,y,dia/2,dia*.30,dia,'rubber',40)
            g.cyl('caster.axle',x,y,dia/2,dia*.42,dia*.2,dia*.2,'steel','X',20)
            g.turned('caster.housing',x,y-dia*.06,dia*.66,dia*.34,dia*.86,dia*.5,[(0,0),(1,0),(1,.55),(.85,.86),(.55,1),(0,1)],EDGE,'Z',32)
            for side in (-1,1):g.cyl('caster.hub.cap',x+side*dia*.48,y,dia/2,dia*.03,dia*.5,dia*.5,METAL,'X',48)
            g.cyl('swivel.stem',x,y,(dia*.85+base)/2,dia*.2,dia*.2,base-dia*.85+.6,'steel',seg=24)
        else:g.turned('nonslip.glide',x,y,1.6,4.7,4.7,3.2,[(0,0),(.9,0),(1,.15),(1,.7),(.9,1),(0,1)],RUBBER,'Z',40)
        g.rod('footrest.spoke',(c*3.6,s*3.6,h*.39),(c*rc,s*rc,h*.39),.8)
        if not rolling:g.ell('footring.weld',c*rc,s*rc,h*.39,2.1,2.1,2.1,'chrome')
    if rolling:
        # Finely divided ring: round in plan and section, spokes simply run into the tube.
        prof=[((1+.058*math.cos(TWO_PI*k/20))/1.058,.5+.5*math.sin(TWO_PI*k/20)) for k in range(20)]
        g.turned('chrome.footrest',0,0,h*.39,ring,ring,2.03,prof+[prof[0]],'chrome','Z',128)
    else:g.ring('chrome.footrest',(0,0,h*.39),(ring,ring,2.2),'chrome',tube=.058)
    g.rod('height.release',(0,0,h-7),(w*.29,0,h-9),.6)
def workstation(g,z,thick=3):
    g.box('work.surface',0,0,z-thick/2,g.w,g.d,thick,g.m,.07)
    g.feet(z-thick)
    for y in (-g.d*.4,g.d*.4):g.box('apron.rail',0,y,z-thick-2,g.w*.88,3.4,4.5,'steel')
def lower_frame(g,z0,z1):
    w,d=g.w,g.d
    for x in (-w*.44,w*.44):
        for y in (-d*.43,d*.43):g.rod('upright',(x,y,z0),(x,y,z1),1.4)
def open_base(g,k):
    w,d,h=g.w,g.d,g.h
    g.cyl('weighted.base',0,0,2.3,w*.92,d*.98,4.6,EDGE,seg=24)
    g.cyl('column.shroud',0,0,h*k/2+1.5,12,14,h*k-2,METAL)
def panel_rails(g,width,y,z0,z1,mat):
    for x in (-width/2,width/2):g.rod('panel.stile',(x,y,z0),(x,y,z1),1.5,mat)
    for z in (z0,z1):g.rod('panel.rail',(-width/2,y,z),(width/2,y,z),1.5,mat)

def education(n,g):
    w,d,h,p,m=g.w,g.d,g.h,g.p,g.m
    if n==151:
        g.wall(.92)
        for j in range(13):
            x=(j-6)*w/13
            g.box('oak.slatted.wall',x,d/2-3.4,h/2,w/13-1.1,4,h,m)
            if j%2==0:
                z=h*(.69 if j%4==0 else .50)
                # One bent brass rod: neck and upturned tip are a single swept tube with a radiused bend.
                g.bent('hook.rod',[(x,d/2-4,z),(x,-d*.34,z-1),(x,-d*.44,z+4)],.9,'brass',1.6,28)
                # Screwed rosette on the slat face and a ball end.
                g.turned('hook.rosette',x,d/2-5.8,z,3.2,.9,3.2,[(0,0),(.5,0),(.8,.15),(1,.6),(1,1),(0,1)],'brass','Y',40)
                g.ell('hook.ball.end',x,-d*.4375,z+3.9,1.8,1.8,1.8,'brass')
    elif n in (152,167):stool(g,n==152)
    elif n==153:
        z=p['work_surface_height_cm'];workstation(g,z,3.2)
        g.box('pegboard.back',0,d*.45,(z+h)/2,w*.96,2,h-z,'wood')
        # The board is captured by two steel side posts and a shoe channel screwed to the worktop.
        for x in (-1,1):
            # Closed steel post (radiused edges, capped top) on a foot bracket narrower than the post,
            # so no bracket face is coplanar with a post face.
            g.box('pegboard.post',x*(w*.48+1.15),d*.45,(z+h)/2,2.3,3.2,h-z,METAL,.12)
            g.box('post.foot.bracket',x*(w*.48+1.15),d*.45,z+.6,1.9,5.5,1.2,METAL,.1)
        g.box('pegboard.shoe',0,d*.45,z+1.1,w*.96,3.4,2.2,METAL,.06)
        # Hook roots, holes and steel pegs are on the same face.
        for j in range(12):
            for k in range(4):
                x=(j-5.5)*w*.072;zz=z+8+k*(h-z-16)/3
                g.cyl('pegboard.hole',x,d*.45-1.1,zz,.86,.35,.86,EDGE,'Y',8)
                if (j+k)%5==1:
                    g.rod('hanging.peg',(x,d*.45-1,zz),(x,d*.45-9,zz+2),.55)
        for i in range(3):
            x=(i-1)*w*.23
            g.b.lathe('stationery.cup',g.q((x,d*.21,z+5)),g.q((11,10,10)),[(0,0),(.84,0),(.87,.015),(.985,.96),(1,.985),(.985,1),(.86,1),(.85,.985),(.75,.12),(0,.12)],'teal',48)
    elif n==154:
        sh=p['seat_height_cm'];sd=p['seat_depth_cm']
        seaty=-d*.07;rake=9;a=math.radians(rake);L=h-sh;zc=(h+sh)/2
        # Bent-tube side frames carry the arms and hold the seat pan and back between them. Their front
        # bends and the back's top edge form the depth envelope, so the arms stay close to the seat.
        backy=d*.4655-L/2*math.sin(a)-2.2*math.cos(a)
        spine=lambda z:backy+(z-zc)*math.tan(a)
        g.box('seat.shell',0,seaty,sh-5.2,w*.83,sd,2.4,EDGE,.1)
        g.box('seat.cushion',0,seaty-.2,sh-1.8,w*.80,sd-1,4.8,m,.42)
        g.slab('back.shell',(0,backy,zc),(w*.84,4.4,L),-rake,m,bev=.2)
        first=len(g.b.objects)
        g.box('back.cushion',0,backy-3.6,zc-1,w*.78,3.2,L-5,m,.45)
        g.rotate(g.b.objects[first:],'X',-rake,(0,backy,zc))
        g.cyl('swivel.base',0,0,2.2,53,53,4.4,METAL,seg=64)
        g.cyl('base.boss',0,0,5.2,12,12,2,METAL,seg=40)
        g.cyl('turntable.spindle',0,0,sh*.50,7,7,sh-5,'chrome',seg=32)
        g.cyl('underseat.turntable',0,0,sh-7.9,22,22,3.2,EDGE,seg=48)
        zt=sh+10.3;zb=sh-5.2;yf=-d*.4449;R=3;tube=1.45
        for x in (-w*.43,w*.43):
            # Each side frame is one continuous bent tube loop (radius-R bends at all four corners); it
            # starts and ends mid-way along the bottom run so the closing joint is a flush butt.
            mid=(x,(yf+spine(zb))/2,zb)
            g.bent('side.frame',[mid,(x,spine(zb),zb),(x,spine(zt),zt),(x,yf,zt),(x,yf,zb),mid],tube,METAL,R)
            rear=spine(sh+13)-2.25
            g.box('arm.pad',x,(yf+.5+rear)/2,sh+13,5,rear-yf-.5,3,m,.18)
    elif n==156:
        sh=p['seat_height_cm'];sd=p['seat_depth_cm']
        # Envelope depth = seat shell + rake projection of the back shell. The seat front edge and
        # the back's top rear edge follow depth; the back foot follows the seat rear, so the rake
        # (9 deg at the default size) takes up whatever depth the seat leaves.
        front=-d*.47625;rear=d*.47605;rise=h-sh
        run=rear-(front+sd-.9376)
        rake=math.degrees(math.asin(max(-1,min(1,run/math.hypot(rise,2.2))))-math.atan2(2.2,rise))
        rake=max(2,min(18,rake));a=math.radians(rake)
        backy=rear-rise/2*math.sin(a)-2.2*math.cos(a)
        seaty=front+sd/2;so=seaty+3.36;zc=(h+sh)/2
        g.box('seat.shell',0,seaty,sh-2.1,w*.83,sd,4.2,m,.22)
        g.slab('back.shell',(0,backy,zc),(w*.84,4.4,h-sh),-rake,m,bev=.2)
        # Back uprights run along the shell's side edges (seated into them), drop beside the seat and
        # turn forward as side rails fixed under the seat by blocks.
        local=lambda ly,lz:(backy+ly*math.cos(a)+lz*math.sin(a),zc-ly*math.sin(a)+lz*math.cos(a))
        knee=local(0,-rise/2+.6);top=local(0,-rise*.22);ux=w*.42+.8
        rail=sh-5.4
        for x in (-ux,ux):
            # Foot, riser and upright are one bent tube (radiused bends, no capped rods meeting); the
            # free top end is closed by a domed cap and the foot end is bolted under the seat.
            g.bent('back.upright',[(x,so+sd*.24,sh-5.2),(x,knee[0],sh-5.2),(x,*knee),(x,*top)],1.0,METAL,2.2,28)
            g.ell('back.upright.cap',x,*top,2.0,2.0,2.0,METAL)
            g.box('back.fixing.block',x-math.copysign(1.9,x),so+sd*.24,sh-4.9,3.4,4,1.4,METAL,.15)
            g.ell('back.fixing.bolt',x,so+sd*.24,sh-5.2,2.3,2.3,1.6,METAL)
        for x in (-1,1):
            for y in (-1,1):
                g.tube('stacking.leg',(x*w*.46,y*d*.43,1),(x*w*.34,so+y*sd*.36,rail),1.15,METAL,40)
                g.turned('floor.glide',x*w*.46,y*d*.43,1,2.9,2.9,2,[(0,0),(.88,0),(1,.2),(1,.75),(.9,1),(0,1)],RUBBER,'Z',40)
                g.ell('frame.corner',x*w*.34,so+y*sd*.36,rail,2.5,2.5,2.5,METAL)
            g.rod('side.stack.rail',(x*w*.34,so-sd*.36,rail),(x*w*.34,so+sd*.36,rail),1.2)
            g.cyl('stacking.bumper',x*w*.34,so,rail-1.6,3,3,1.6,RUBBER,seg=16)
    elif n==155:
        workstation(g,p['work_surface_height_cm'])
        g.box('book.tray',0,d*.05,h-13,w*.80,d*.62,1.5,'birch')
        for x in (-w*.39,w*.39):g.box('tray.cheek',x,d*.05,h-8,1.5,d*.62,10,'birch')
        g.box('bag.hook.bracket',w*.40,-d*.2,h-4.4,2.4,2.4,2.9,METAL,.1)
        g.bent('bag.hook',[(w*.40,-d*.2,h-6),(w*.47,-d*.2,h-9),(w*.49,-d*.2,h-6.8)],.7,METAL,1.2,28)
        g.ell('bag.hook.tip',w*.49,-d*.2,h-6.8,1.36,1.36,1.36,METAL)
    elif n==157:
        z=p['work_surface_height_cm'];t=p['panel_thickness_cm']
        # End panels run to the floor; the recessed plinth sits between them and a full-width base deck
        # closes the top of the plinth, so neither bay shows the plinth or a seam at the panel foot.
        top=z-3.6
        g.box('podium.plinth',0,0,4,w-2*t-.3,d*.96,8,EDGE)
        for x in (-w/2+t/2,w/2-t/2):g.box('podium.end',x,-t/2,top/2,t,d-t,top,m)
        g.box('audience.front',0,d/2-t/2,(h+8)/2,w,t,h-8,'walnut')
        g.box('lecturer.top',0,-t/2,z-1.8,w,d-t,3.6,m)
        g.box('storage.base.deck',0,-t/2+.3,8.8,w-2*t,d-t-.6,1.6,m)
        # The shelf runs from the divider face to the end panel; the divider stands on the base deck and
        # stops under the top.
        sw=w/2-1.5*t
        g.box('storage.shelf',(t/2+w/2-t)/2,-t/2,z*.50,sw,d*.89,1.6,m)
        g.box('storage.divider',0,-t/2,(top+9.6)/2,t,d-t,top-9.6,m)
        g.cable(-w*.38,d*.46,z-9)
    elif n==158:
        g.wall(.98)
        off=p.get('mount_offset_cm',1.6);y0=d*.30-.1;y1=d/2-off+.3
        for x in (-w*.35,w*.35):
            # Flat uprights sit just behind the rear board and tie the track fins to the wall rails.
            g.box('wall.to.track.vertical',x,(y0+y1)/2,h*.50,3.5,y1-y0,h*.96,METAL)
        for z in (2.3,h-2.3):
            # One extrusion web joins the three track fins (inset so no face is shared with a fin).
            g.box('track.web',0,d*.30-3,z,w-.4,7.3,1.2,'aluminium',0)
        for j in range(3):
            y=d*.30-3*j
            for z in (3,h-3):g.box('sliding.track',0,y,z,w,1.7,3,'aluminium')
            x=(j-1)*w*.275;bw=w*.43
            g.box('sliding.board',x,y-1.1,h*.50,bw,1.8,h-7,m)
            for xx in (x-bw/2,x+bw/2):g.box('extruded.board.edge',xx,y-1.2,h*.50,1,2.2,h-7,'aluminium')
            g.box('sliding.grip',x+bw*.43,y-2.4,h*.46,1.8,2,12,EDGE)
        for x in (-w*.493,w*.493):g.box('rail.stop',x,0,3,3,d*.83,5,RUBBER)
    elif n==159:
        z=g.wheels(8)
        g.box('rolling.chassis',0,0,z+2,w*.94,d*.96,4,EDGE)
        for x in (-30,30):
            g.box('display.column',x,0,(h+z-12)/2,5,6,h-z-12,m)
            g.box('column.base.plate',x,0,z+4.6,11,12,1.2,METAL,.08)
            g.rod('rear.brace',(x,d*.37,z+4.6),(x,3.6,h*.38),1.9)
            g.box('brace.foot.shoe',x,d*.37,z+4.8,5.2,7,1.6,METAL,.1)
            g.box('brace.column.clamp',x,3.4,h*.38+.6,5.8,1.2,7.5,METAL,.08)
        for zz in (.62*h,.80*h):g.box('vesa.beam',0,0,zz,w*.82,4,4,METAL)
        g.box('screen.bezel',0,-4,h*.75,w,5,h*.50,'black',.08)
        g.box('interactive.glass',0,-6.8,h*.75,w-4.4,.7,h*.50-4.4,'display')
        g.cable(30,3,h*.45)
    elif n==160:
        off=p['mount_offset_cm']
        g.box('ceiling.'+p['mount_type'],0,0,h-off/2,17,17,off,METAL,.06)
        # Four anchor bolts through the ceiling plate (heads on its exposed face) and a welded flange
        # where the column meets the plate.
        for sx in (-1,1):
            for sy in (-1,1):
                g.cyl('ceiling.anchor.washer',sx*5.9,sy*5.9,h-off-.15,2.6,2.6,.3,'steel',seg=32)
                g.turned('ceiling.anchor.head',sx*5.9,sy*5.9,h-off-.6,1.7,1.7,.7,[(0,0),(.75,0),(1,.35),(1,1),(0,1)],EDGE,'Z',6)
        g.turned('column.ceiling.flange',0,0,h-off-1.1,10,10,2.2,[(0,0),(.62,0),(.66,.4),(.9,.82),(1,.9),(1,1),(0,1)],'steel','Z',64)
        g.cyl('telescoping.upper',0,0,h*.74,5.8,5.8,h*.49,'steel',seg=64)
        g.cyl('telescope.lock.collar',0,0,h*.495,7.2,7.2,1.8,EDGE,seg=64)
        g.cyl('telescope.lock.screw',3.9,0,h*.495,1.4,1.2,1.2,EDGE,'X',24)
        g.cyl('drop.tube',0,0,h*.41,4.2,4.2,h*.34,'chrome',seg=64)
        g.cyl('pitch.pivot',0,0,h*.24,10,7,7,EDGE,'X',64)
        for x in (-5.9,5.9):g.box('pitch.yoke',x,0,(h*.24+4.6)/2,2,4.6,h*.24-1,METAL,.08)
        # Axle seated through both yoke cheeks: washers on the outer faces, a nut on one side and the
        # lock knob on the other.
        for x in (-7.05,7.05):g.cyl('pivot.axle.washer',x,0,h*.24,.3,4.2,4.2,'steel','X',40)
        g.turned('pivot.axle.nut',-7.55,0,h*.24,.8,3.0,3.0,[(0,0),(1,0),(1,1),(0,1)],EDGE,'X',6)
        g.cyl('pitch.lock.knob',7.9,0,h*.24,2.2,3.6,3.6,EDGE,'X',48)
        g.box('yoke.base.plate',0,0,3.1,15,7,.6,METAL,.1)
        g.box('equipment.tray',0,0,1.4,w,d,2.8,m)
        for y in (-d*.46,d*.46):g.box('tray.retainer',0,y,3.3,w-.8,1.3,3.2,m)
        # Retention: corner stops with clamp knobs hold the projector on the tray.
        for sx in (-1,1):
            for sy in (-1,1):
                cx,cy=sx*(w/2-3.2),sy*(d*.46-2.2)
                g.box('projector.corner.stop',cx,cy,3.9,3.4,3.0,2.4,EDGE,.15)
                g.cyl('retention.clamp.knob',cx,cy,5.6,2.2,2.2,1.0,'steel',seg=32)
        g.cable(1.9,0,h*.56)
    elif n in (161,163):
        g.box('recessed.plinth',0,0,3,w-6,d-5,6,EDGE)
        if n==163:
            g.grid(6,h,4,3,m)
            for j in range(4):
                for row in range(3):
                    # Plates sit on the shelf (or base deck) nosing, inside its height, proud of the face.
                    face=-d/2 if row==0 else -(d-3)/2;z=7 if row==0 else 6+row*(h-6)/3
                    g.box('nameplate',w*((j+.5)/4-.5),face-.05,z,10,.3,1.15,'brass',.2)
        else:
            g.shell(6,h,m)
            # Shelves are pitched up from the base deck (no slot under the lowest one) and stay
            # below the top deck for every count and spacing in range.
            count=p['shelf_count'];pitch=min(p['module_spacing_cm'],(h-10)/(count+.5))
            # One shelf per bay, butted to the divider faces.
            g.bay_shelves('low.shelf',[8+(j+1)*pitch for j in range(count)],[0],1.6,1.8,m)
            g.box('upright.divider',0,.2,(h+6)/2,1.6,d-3.4,h-10,m)
        for x in (-w*.34,w*.34):g.box('anti.tip.tab',x,d*.49,h*.93,3,2.3,6,METAL)
    elif n==162:
        z=g.wheels()
        g.grid(z,h-7,3,2,m)
        g.handlebar(h-1,d*.35,d*.46,w*.38)
        # The handle returns are screwed to the top deck through mounting blocks.
        for x in (-w*.38,w*.38):g.box('handle.mount.block',x,d*.35,h-6.1,4,4.4,2.2,EDGE,.12)
    elif n==164:
        width=65
        # Masts and top header are one bent tube (radiused upper corners); the header centreline sits
        # 0.2 low so its top stays where the thinner header rod used to end.
        g.bent('mast.header.frame',[(-w*.45,d*.43,2),(-w*.45,d*.43,h-.2),(w*.45,d*.43,h-.2),(w*.45,d*.43,2)],1.6,METAL,4.5,40)
        for x in (-w*.45,w*.45):
            g.box('side.skid',x,0,2,5,d,4,EDGE)
            g.tube('frame.diagonal',(x,-d*.45,3),(x,d*.43,h*.65),1.6,METAL,40)
        for j in range(p['shelf_count']):
            zz=9+j*p['module_spacing_cm']
            # Sides and front of each shelf frame are one bent rod; the rear cross bar runs to the masts.
            g.bent('drying.frame',[(-width/2,d*.43,zz),(-width/2,-d*.43,zz),(width/2,-d*.43,zz),(width/2,d*.43,zz)],.68,m,2.2,24)
            g.rod('drying.frame.cross',(-w*.45,d*.43,zz),(w*.45,d*.43,zz),.72,m)
            for k in range(1,7):
                x=width*(k/7-.5);g.rod('mesh.wire',(x,-d*.43,zz),(x,d*.43,zz),.19,m)
            for k in range(1,4):
                y=d*.86*(k/4-.5);g.rod('mesh.crosswire',(-width/2,y,zz),(width/2,y,zz),.19,m)
            for x in (-width/2,width/2):g.ell('frame.corner.weld',x,d*.43,zz,1.7,1.7,1.7,m)
            for x in (-w*.45,w*.45):
                # Swing bush on the rear mast; where the diagonal passes the shelf, a limit stop
                # reaches from the shelf side to a clamp on the diagonal.
                g.cyl('pivot.bush',x,d*.43,zz,4.2,4.2,1.8,EDGE,seg=40)
                yd=-d*.45+(zz-3)/(h*.65-3)*d*.88
                if -d*.40<yd<d*.38:
                    side=width/2 if x>0 else -width/2
                    g.rod('limit.stop',(side,yd,zz),(x,yd,zz),.45,m)
                    g.ell('limit.clamp',x,yd,zz,3.9,3.9,3.9,EDGE)
    elif n==165:
        for side in (-1,1):
            for x in (-w*.43,w*.43):
                g.rod('easel.leg',(x,side*d*.47,1),(x,0,h-1),2.6,'birch')
                # Flat rubber sole for full floor contact under the angled leg end.
                g.box('leg.sole',x,side*d*.462,.6,5.4,5.6,1.2,RUBBER,.15)
            # Folding spreader: two arms per side meet at a knuckle and hold the opening angle.
            zs=h*.22;ys=d*.47*(1-(zs-1)/(h-2))
            for x in (-w*.43,w*.43):
                inner=x-math.copysign(2.6,x)
                g.rod('spreader.arm',(inner,side*ys,zs),(inner,0,zs),.55,METAL)
                if side>0:g.cyl('spreader.knuckle',inner,0,zs,1.6,2.2,2.2,METAL,'X',20)
            angle=side*math.degrees(math.atan(d*.47/h))
            g.slab('drawing.board',(0,side*d*.173,h*.64),(w*.91,1.9,h*.67),angle,m)
            g.box('paint.trough',0,side*d*.35,h*.32,w,6,2.4,m)
        g.rod('hinge.spindle',(-w*.47,0,h-1),(w*.47,0,h-1),1.2)
        for x in (-w*.43,w*.43):g.box('hinge.strap',x+math.copysign(2.8,x),0,h-5,.5,7,8.5,METAL,.1)
    elif n in (166,195):
        # One-piece cut-out work surface; the sink drops into the opening from below.
        hole=42 if n==166 else w*.23;hx=-w*.20;dep=d*.40;z=h-3
        g.ring_plate('lab.worktop',h-3,h,(-w/2,w/2,-d/2,d/2),(hx-hole/2,hx+hole/2,-dep/2,dep/2),m)
        g.box('sink.bottom',hx,0,h-16,hole,dep,1.5,METAL)
        for x in (hx-hole/2,hx+hole/2):g.box('sink.wall',x,0,h-9,1.5,dep,15,METAL)
        for y in (-dep/2,dep/2):g.box('sink.wall',hx,y,h-9,hole+1.5,1.5,15,METAL)
        g.box('plinth',0,0,4,w*.94,d*.90,8,EDGE)
        # Carcass panels stand on the plinth, stop under the top and sit behind the door line.
        for x in (-w*.475,0,w*.475):g.box('base.divider',x,0,(h+5)/2,2.5,d*.89,h-11,'grey')
        g.box('cabinet.back',0,d*.44,(h+5)/2,w*.95,2,h-11,'grey')
        span=w*.95+2.5
        for j in range(3):
            x=-span/2+(j+.5)*span/3
            g.box('lab.cabinet.front',x,-d*.46,(h-.5)/2,span/3-.4,2,h-17.1,'lightblue')
            g.box('pull',x+w*.09,-d*.485,h*.69,7,2.5,1.3,METAL)
        # Keep fittings below the top datum by locating them on the recessed service fascia.
        # The fascia spans the full carcass width (flush with the outer panels) so no open slot shows
        # at its ends.
        g.box('service.fascia',0,-d*.465,h-5.5,span,2.3,6,METAL)
        for j,colour in enumerate(('blue','ochre','red') if n==166 else ('blue','white')):
            x=w*.18+j*6
            g.turned('service.coupling',x,-d*.49,h-5.3,3.5,2,3.5,[(0,0),(.82,0),(.97,.2),(1,.5),(1,1),(0,1)],colour,'Y',48)
        g.cable(w*.39,d*.44,h-12)
    elif n==168:
        g.bowl('eyewash.basin',(0,0,h*.31),(w*.95,d*.85,h*.57),m)
        g.box('wall.plate',0,d*.48,h*.42,w*.46,1.9,h*.74,METAL)
        # Rear flange bolts the basin to the wall plate; two triangular gussets carry it from below.
        g.box('bowl.wall.flange',0,(d*.41+d*.48-.75)/2,h*.455,w*.36,d*.07-.75,h*.19,METAL,.1)
        # Basin surfaces in cm: rho is the elliptical radius fraction of the basin footprint.
        bz,bh=h*.31,h*.57
        rho=lambda x,y:math.hypot(x/(w*.475),y/(d*.425))
        under=lambda x,y:bz-bh/2+bh*g.bowl_outer(min(1.,rho(x,y)))
        well=lambda x,y:bz-bh/2+bh*g.bowl_inner(min(.93,rho(x,y)))
        # Gusset top edge follows the basin underside (seated 0.3 into its wall) from the wall plate
        # to the front tip, sampled densely so it hugs the curved shell.
        ya=d*.48-.9
        for x in (-w*.16,w*.16):
            y0=d*.425*math.sqrt(max(0.,.985**2-(x/(w*.475))**2))
            prof=[(ya,h*.07),(ya,under(x,y0)+.3)]
            for j in range(13):
                y=y0+(d*.167-y0)*j/12;prof.append((y,under(x,y)+.3))
            k=len(prof)
            verts=[g.q((x+dx,y,z)) for dx in (-.6,.6) for y,z in prof]
            faces=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
            g.b.mesh('basin.gusset',verts,faces,METAL)
        for x in (-w*.25,w*.25):
            # Supply stems rise through the basin floor on a sealing boss seated on the well surface.
            fx,fy=x*.75,d*.15;zf=well(fx,fy)
            g.turned('stem.floor.boss',fx,fy,zf+.5,3.4,3.4,1.4,[(0,0),(1,0),(1,.45),(.8,.9),(.55,1),(0,1)],METAL,'Z',48)
            g.tube('eyewash.stem',(fx,fy,zf),(x,0,h*.78),1.0,METAL,32)
            g.ell('spray.nozzle',x,0,h*.84,4.8,4.8,4.2,'sage')
        g.cyl('waste.connection',0,0,2,3.2,3.2,4,METAL,seg=40)
        # Push flag: the pivot hub is let into the basin side wall; the lever ends in a round push paddle.
        g.cyl('lever.pivot.hub',w*.40,d*.20,h*.42,2.6,3,3,'green','X',40)
        g.tube('activation.lever',(w*.40,d*.20,h*.42),(w*.48,0,h*.61),1,'green',32)
        g.cyl('push.paddle',w*.48-.3,0,h*.61,1.2,6,6,'green','X',48)
    elif n==169:
        g.shell(0,h*.88,m,t=3.3)
        for x in (-w*.47,w*.47):g.box('sash.channel',x,-d*.45,h*.49,3.2,4,h*.72,'aluminium')
        g.box('sliding.glazed.sash',0,-d*.44,h*.64,w*.92,1.0,h*.39,'clear_glass')
        g.box('sash.handle',0,-d*.46,h*.45,w*.92,3.4,3,EDGE)
        # Fascia fits between the side panels and under the top deck (no shared outer faces).
        top=h*.88-3.3;fz0=h*.83-h*.05
        g.box('fume.hood.fascia',0,-d*.44,(fz0+top)/2,w-6.6,4,top-fz0,'white')
        for x in (-w*.25,w*.25):
            g.cyl('exhaust.collar',x,d*.18,h*.925,16,16,h*.115,METAL,seg=72)
            g.cyl('duct.flange',x,d*.18,h*.88+.6,21,21,1.2,METAL,seg=72)
            g.ring('collar.bead',(x,d*.18,h*.88+1.2+.7),(17.4,17.4,1.4),METAL,tube=.10)
        g.box('internal.baffle',0,d*.31,h*.45,w*.88,2.8,h*.63,'ivory')
        for x in (-w*.38,w*.38):
            g.box('baffle.bracket',x,d*.391,h*.57,3,d*.19,3.5,'steel')
        g.cable(w*.44,d*.48,h*.58)
    elif n==170:
        workstation(g,p['work_surface_height_cm'],5)
        for x in (-w*.42,w*.42):g.box('trestle.stretcher',x,0,h*.24,6,d*.84,7,EDGE)
        # The long rail is shallower than the trestle rails and lands on an end plate bolted flat to
        # each trestle rail's inner face (continuous joint, no coplanar faces, no loose gusset tabs).
        inner=w*.42-3
        g.box('central.long.stretcher',0,0,h*.24,2*(inner-.6),5.5,6,EDGE)
        for s in (-1,1):
            g.box('stretcher.end.plate',s*(inner-.6),0,h*.24,1.2,9.5,6.6,EDGE,.08)
            for y in (-3.7,3.7):g.cyl('end.plate.bolt',s*(inner-1.35),y,h*.24,.3,1.3,1.3,'steel','X',24)
        for x in (-w*.36,w*.36):
            for y in (-d*.30,d*.30):g.cyl('bench.dog.socket',x,y,h-.06,2,2,.15,EDGE,seg=32)
        g.cable(w*.37,d*.42,h-8)
    elif n==171:
        g.shell(0,h,'graphite')
        for row in range(6):
            dh=h*.86/6
            zz=h*(.08+(row+.5)*.86/6)-(dh-1.4)/2-.6
            g.box('drawer.slide.deck',0,0,zz,w-3,d-3,1.35,'aluminium',0)
        # Kick and header fascias close the open slots below the bottom row and above the top row,
        # flush with the drawer faces and fitted between the side panels.
        dh=h*.86/6;yk=-d*.415-1.4
        lo=h*.08+.7-1.875;hi=h*.94-.7+.4
        if lo-2.4>1:g.box('kick.fascia',0,yk,(2.2+lo)/2,w-4,1.2,lo-2.2,'graphite',.04)
        if h-2.2-hi>1:g.box('header.fascia',0,yk,(hi+h-2.2)/2,w-4,1.2,h-2.2-hi,'graphite',.04)
        for col in range(5):
            for row in range(6):
                x=(w-4)/5*(col-2);zz=h*(.08+(row+.5)*.86/6);dh=h*.86/6
                g.box('parts.drawer',x,-2,zz,(w-4)/5-.6,d*.83,dh-1.4,m,.012)
                # Card lies on the drawer face (no air gap behind the label).
                g.box('identification.card',x,-d*.42-1.97,zz+dh*.17,w*.093,.37,dh*.24,'paper',0)
                # Bridge pull: grip bar held off the face by two posts leaves finger clearance.
                pw=w*.082;face=-d*.415-2
                g.box('finger.pull',x,-d*.42-2.775,zz-dh*.16,pw,.95,1.15,EDGE,.3)
                for sx in (-1,1):g.box('finger.pull.post',x+sx*(pw/2-.55),face-.5,zz-dh*.16,1.0,1.1,1.0,EDGE,.15)
    elif n==172:
        g.turned('weighted.base',0,0,1.15,w*.91,d*.90,2.3,[(0,0),(.95,0),(.985,.06),(1,.2),(1,.68),(.985,.88),(.955,.98),(.92,1),(0,1)],EDGE,'Z',96)
        g.turned('stem.base.collar',0,0,2.8,3.4,3.4,1.4,[(0,0),(1,0),(1,.55),(.85,.9),(.66,1),(0,1)],METAL,'Z',48)
        g.tube('headset.stem',(0,0,2),(0,0,h-2.7),1.1,METAL,48)
        # One continuous padded saddle swept along the headband curve: a rounded-rectangle section
        # (soft edges instead of a sharp box), carried by a single bent rail beneath.
        span=w*.395;sec=32;T=2.62;zc=lambda x:h-2.2-(x/w)**2*15
        rc=1.0;arc=4;sect=[]
        for cy,cz,a0 in ((3-rc,1-rc*2/T,0),(-3+rc,1-rc*2/T,90),(-3+rc,-1+rc*2/T,180),(3-rc,-1+rc*2/T,270)):
            for k in range(arc+1):
                a=math.radians(a0+90*k/arc);sect.append((cy+rc*math.cos(a),cz+rc*2/T*math.sin(a)))
        nsec=len(sect);verts=[];faces=[]
        for i in range(sec+1):
            x=-span+2*span*i/sec;nx=30*x/w**2;l=math.hypot(nx,1);nx,nz=nx/l,1/l
            for sy,sz in sect:
                verts.append(g.q((x+nx*sz*T/2,sy,zc(x)+nz*sz*T/2)))
        for i in range(sec):
            for k in range(nsec):faces.append((nsec*i+k,nsec*i+(k+1)%nsec,nsec*i+nsec+(k+1)%nsec,nsec*i+nsec+k))
        faces+=[tuple(reversed(range(nsec))),tuple(range(nsec*sec,nsec*sec+nsec))]
        ob=g.b.mesh('band.saddle',verts,faces,m)
        mod=ob.modifiers.new('edge_softening','BEVEL');mod.width=.0035;mod.segments=4;mod.limit_method='ANGLE';mod.angle_limit=math.radians(50)
        pts=[(x,0,zc(x)-T/2-.35) for x in [span*.92*(j/12-1) for j in range(25)]]
        g.path('saddle.rail',pts,.45,METAL,20)
        for x in (pts[0][0],pts[-1][0]):g.ell('saddle.rail.end',x,0,zc(x)-T/2-.35,1.0,1.0,1.0,METAL)
        g.cyl('stem.head',0,0,h-3.9,3.0,3.0,2.2,METAL,seg=48)
        if p.get('cable_management'):
            g.cable(0,d*.31,3.2)  # cable fitting stands clear of the post collar
            # Moulded saddle foot: the ring sits in it, the foot is seated 2 mm into the base.
            g.turned('cable.guide.foot',0,d*.31,2.45,2.6,2.6,.7,[(0,0),(1,0),(1,.35),(.86,.75),(.62,1),(0,1)],'black','Z',48)
        tune(g.b.objects,'headset.stem',**{'Metallic':1.,'Roughness':.27})
        tune([ob],'',Roughness=.82)
        for node in ob.data.materials[0].node_tree.nodes:
            if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.40  # soft-touch pebble grain on the pad
        for loop in ob.data.uv_layers['authored_m'].data:loop.uv=(loop.uv[0]*3.5,loop.uv[1]*3.5)  # fine pebble grain
    elif n==173:
        for x in (-w*.43,w*.43):
            g.box('floor.runner',x,0,2.3,5,d,4.6,EDGE)
            g.rod('rack.post',(x,d*.30,2),(x,d*.30,h-1),2,METAL)
        for z in (h*.22,h*.81,h-2):g.rod('rack.crossbar',(-w*.45,d*.30,z),(w*.45,d*.30,z),1.9)
        for j in range(5):
            x=(j-2)*w*.175
            for s in (-1,1):
                g.rod('lined.neck.fork',(x+s*4,d*.31,h*.81),(x+s*5.5,-d*.14,h*.84),1.4,m)
                g.rod('body.cradle',(x+s*4,d*.31,h*.21),(x+s*5.5,-d*.31,h*.15),1.8,m)
    elif n==174:
        for j in range(3):
            angle=TWO_PI*j/3
            g.rod('folding.foot',(0,0,h*.18),(w*.47*math.cos(angle),d*.48*math.sin(angle),1),1.3)
        g.rod('telescoping.stem',(0,0,h*.13),(0,0,h*.79),1.55)
        g.cyl('height.collar',0,0,h*.57,5,5,5,EDGE)
        g.slab('music.tray',(0,0,h*.84),(w,2.3,h*.31),-12,m)
        g.box('page.lip',0,-5,h*.69,w,5.5,2,m)
        g.cyl('angle.lock',0,.8,h*.76,7,5,5,EDGE,'X')
    elif n==175:
        g.shell(0,h,METAL,back=False,t=2.4)
        opening=41
        for x in (-1,1):g.box('inset.side.flange',x*(w+opening)/4,-d*.44,h/2,(w-opening)/2,2.8,h,m)
        for zz in (h*.12,h*.88):g.box('slot.lintel',0,-d*.44,zz,opening,2.8,h*.24,m)
        g.slab('book.return.flap',(0,-d*.34,h*.59),(opening-1,1.4,h*.36),19,m)
        g.slab('return.chute',(0,d*.04,h*.27),(opening-1,d*.85,1.4),-17,'satin_steel')
        for x in (-opening*.39,opening*.39):
            g.box('chute.support.riser',x,d*.14,h*.14,3,5,h*.28,METAL)
        g.rod('flap.hinge',(-opening/2,-d*.41,h*.76),(opening/2,-d*.41,h*.76),1.0)
    elif n in (176,186,197):
        z=g.wheels()
        if n in (176,186):g.trolley_posts(z,(h*.78 if n==176 else h-11)-.3,h-1)
        else:lower_frame(g,z,h-4)
        if n==176:
            for zz in (z+2,h*.47,h*.78):
                g.rim_tray('two.sided.book.shelf',zz,w*.98,d*.99,m,1.5)
                g.box('central.book.spine',0,0,zz+6.8,w*.93,1.7,12.5,'steel',.2)
        else:
            levels=((z+3,h-11) if n==186 else (z+2,h*.48,h-12))
            for zz in levels:
                if n==186:g.rim_tray('instrument.tray',zz,w*.98,d*.98,m,2.5)
                else:g.tray('instrument.tray',zz,w*.94,d*.94,m,3)
        if n==197:g.handlebar(h-1,d*.426,d*.47,w*.44)
    elif n==177:
        workstation(g,p['work_surface_height_cm'])
        g.box('book.ledge',0,d*.39,h-4,w*.90,4.6,5,'oak')
        for x in (-w*.46,w*.46):g.box('desk.end.cheek',x,0,h*.61,2.8,d*.80,h*.55,'walnut')
        g.box('privacy.modesty',0,d*.39,h*.70,w*.9,2.3,h*.38,'walnut')
        g.cable(w*.33,d*.41,h-9)
    elif n in (178,182):
        open_base(g,.54)
        g.box('equipment.spine',0,d*.12,h*.52,w*.58,d*.47,h*.90,WHITE,.11)
        g.slab('touchscreen.bezel',(0,-d*.065,h*.80),(w*.93,4.8,h*.33),-13,EDGE)
        g.slab('touchscreen.glass',(0,-d*.065-2.45,h*.80+.6),(w*.83,.8,h*.29),-13,'display')
        if n==178:
            z=p['work_surface_height_cm'];g.box('keyboard.shelf',0,-d*.105,z-1.5,w*.94,d*.68,3,m)
            g.box('sealed.keypad',0,-d*.23,z+.45,w*.61,9,1.3,'black',.10)
            g.cable(w*.23,d*.35,z-7)
        else:
            g.face('service.compartment',0,-d*.121,h*.32,w*.53,h*.41,m,1.5)
            g.box('receipt.bezel',0,-d*.123,h*.59,13,1.8,3.6,EDGE)
            g.box('receipt.slot',0,-d*.144,h*.59,9,.6,.65,'black',0)
    elif n in (179,192):
        count=3 if n==192 else 4;angle=9 if n==192 else 14
        projected=(w-5)/count;fw=projected/math.cos(math.radians(angle))
        for j in range(count):
            x=w*(-.5)+(j+.5)*projected+2.5;turn=angle if j%2==0 else -angle
            first=len(g.b.objects)
            g.box('panel.infill',x,0,h*.53,fw-3,2.8,h*.89,m)
            for sx in (-1,1):g.box('panel.stile',x+sx*(fw/2-1),0,h*.52,2.3,3.4,h*.94,'aluminium')
            for zz in (.078*h,.976*h):g.box('panel.rail',x,0,zz,fw if n==192 else fw-4.3,3.4 if n==192 else 3.0,2.4,'aluminium')
            g.rotate(g.b.objects[first:],'Z',turn,(x,0,h*.5))
            # End columns carry the stabilising outriggers.
            xleft=x-projected/2;y=-math.sin(math.radians(turn))*fw/2
            # The free outer edge of 179 carries no hinge; only the joints between leaves do.
            for zz in () if n==179 and j==0 else (h*.20,h*.79):g.cyl('hinge.knuckle',xleft,y,zz,3.8,3.8,7,METAL,seg=14 if n==192 else 48)
            if j in (0,count-1):
                xx=xleft if j==0 else x+projected/2
                yy=y if j==0 else -y
                g.rod('foot.spigot',(xx,yy,1),(xx,yy,h*.12),1.4)
                g.box('stabiliser.foot',xx,0,1.5,4,d,3,EDGE)
    elif n==180:
        z=g.wheels();g.shell(z,h,m)
        for zz in (z+4,h*.52):
            g.box('device.tray',0,-1,zz,w-6,d-6,2,'steel')
            for j in range(13):
                x=(j-6)*3.8
                g.box('tablet.slot.fin',x,0,zz+8,.8,d*.72,16,'ivory')
        # Perforated lockable door; physical ventilation apertures between slats.
        for x in (-w*.46,w*.46):g.box('door.stile',x,-d*.47,(h+z)/2,4,2.4,h-z-3,m)
        for zz in (z+4,h-4):g.box('door.rail',0,-d*.47,zz,w*.90,2.4,5,m)
        for j in range(10):g.box('ventilated.door.slat',w*(j-4.5)*.085,-d*.47,(h+z)/2,w*.057,2.3,h-z-9,m)
        g.cyl('lock',w*.42,-d*.50,h*.61,3,2.2,3,'brass','Y',12)
        g.cable(w*.42,d*.47,h*.42)
    else:raise ValueError(n)

def consultation_lamp(n,g):
    w,d,h,m=g.w,g.d,g.h,g.m
    if n==185:
        for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)):
            x,y=dx*w*.39,dy*d*.40
            g.rod('rolling.base.arm',(-w*.13,0,9),(x,y,5),2.2)
            g.cyl('stand.glide',x,y,2.5,5,5,5,'rubber',seg=14)
        g.cyl('telescoping.column',-w*.13,0,h*.36,5.2,5.2,h*.65,'chrome')
        points=[(-w*.13,0,h*.68),(-w*.33,d*.12,h*.90),(w*.05,0,h*.97),(w*.29,-d*.12,h*.80)]
        dia=23
    else:
        g.cyl('ceiling.rosette',-w*.37,d*.23,h-2,22,22,4,m)
        g.cyl('suspension.post',-w*.37,d*.23,h*.84,6.4,6.4,h*.30,'aluminium')
        points=[(-w*.37,d*.23,h*.69),(0,d*.11,h*.69),(w*.26,-d*.07,h*.37),(w*.33,-d*.20,h*.22)]
        dia=min(w*.36,d*.59)
    for j,(a,b) in enumerate(zip(points,points[1:])):
        g.rod('balanced.arm',a,b,1.95 if n==185 else 2.6,m)
        if j==1:g.rod('parallelogram.link',(a[0],a[1]+2.7,a[2]),(b[0],b[1]+2.7,b[2]),.85,'chrome')
        for k in (a,b):g.cyl('articulated.pivot',*k,6,5.5,6,EDGE,'Y',16)
    xx,yy,zz=points[-1]
    g.b.lathe('lamp.reflector',g.q((xx,yy,zz-2.3)),g.q((dia,dia,6)),[(0,0),(.94,0),(1,.22),(.91,.6),(.6,.93),(0,1)],m,32)
    g.cyl('optical.lens',xx,yy,zz-5.35,dia*.84,dia*.84,.9,'diffuser',seg=28)
    for side in (-1,1):
        g.rod('lamp.handle.stay',(xx+side*dia*.34,yy,zz-3),(xx+side*dia*.55,yy,zz-7),.8)
        g.rod('lamp.handle.grip',(xx+side*dia*.55,yy-3,zz-7),(xx+side*dia*.55,yy+3,zz-7),1.0,'ivory')

def medical(n,g):
    w,d,h,p,m=g.w,g.d,g.h,g.p,g.m
    if n in (182,186,192,195,197):return education(n,g)
    if n in (185,200):return consultation_lamp(n,g)
    if n==181:
        # A U-shaped cutout is assembled from three glass panes sharing flush seams.
        opening=32;gap=13
        g.box('glazing.upper',0,0,(h+gap)/2,w,.95,h-gap,m,0)
        for s in (-1,1):
            g.box('glazing.return',s*(opening+w)/4,0,gap/2,(w-opening)/2,.95,gap,m,0)
            x=s*w*.34;g.box('counter.foot',x,0,.9,12,d,1.8,METAL)
            for y in (-1.15,1.15):g.box('glazing.clamp.jaw',x,y,4.3,7.2,1.4,7,METAL)
            g.cyl('clamp.screw',x,-1.95,4.6,2.2,.7,2.2,EDGE,'Y',12)
    elif n==183:
        sh=p['seat_height_cm'];sd=p['seat_depth_cm'];spacing=min(54,w*.248)
        g.box('beam',0,0,sh-8,w*.92,6,7,'aluminium')
        for x in (-w*.34,w*.34):
            g.box('beam.leg',x,0,(sh-8)/2,5,6,sh-8,METAL)
            g.box('floor.outrigger',x,0,2.5,7,d,5,EDGE)
        for j in range(4):
            x=(j-1.5)*spacing
            g.box('seat.bracket',x,0,sh-5,12,sd*.69,5,METAL)
            g.box('seat.shell',x,-d*.08,sh-2.2,spacing*.92,sd,4.4,m,.18)
            g.slab('backrest.shell',(x,sd*.40,(h+sh)/2),(spacing*.90,4,h-sh),-10,m,bev=.17)
            g.rod('backrest.spine',(x,0,sh-5),(x,sd*.42,sh+6),2)
    elif n in (184,199):
        head_end=d*.43
        g.box('anchoring.base',0,0,4.3,w*.72,d*.65,8.6,EDGE,.11)
        g.box('lift.base.housing',0,0,11,w*.52,d*.43,11,'ivory',.10)
        if n==184:
            deck=h*.73
            for x in (-w*.21,w*.21):
                for sign in (-1,1):
                    g.rod('scissor.lift',(x,sign*d*.21,13),(x,-sign*d*.22,deck-4),2.2)
                g.cyl('cross.pivot',x,0,(deck+9)/2,6,6,6,METAL,'X',14)
            g.box('mattress.deck',0,-d*.05,deck-2,w*.88,d*.73,4,'aluminium')
            backlen=65
            g.box('lower.mattress',0,-d*.18,deck+3,w,d-backlen-5,7,m,.14)
            angle=18
            hinge=d*.5-backlen*math.cos(math.radians(angle))
            z=deck+4+backlen*math.sin(math.radians(angle))/2
            g.slab('inclined.back.section',(0,hinge+backlen*math.cos(math.radians(angle))/2,z),(w,backlen,7),angle,m,bev=.14)
            g.cyl('back.hinge',0,hinge,deck+2,w*.75,4.6,4.6,METAL,'X')
        else:
            sh=p['seat_height_cm'];sd=p['seat_depth_cm']
            g.rod('chair.lift.link',(0,-d*.18,12),(0,0,sh-6),5.3,'chrome')
            g.ell('seat.frame',0,0,sh-6,w*.74,sd,9,'ivory')
            g.box('chair.seat',0,0,sh-3.3,w*.84,sd,6.6,m,.18)
            # The back spans from the seat rear to the head cushion: its rise follows height and its
            # run follows depth, so the rake (31 deg at the default size) is derived from the envelope.
            rise=h*1.01602-15.5-sh;run=d*.36224-sd*.44-8
            backlen=math.hypot(rise,run);tilt=math.degrees(math.atan2(run,rise))
            backy=sd*.44+backlen*math.sin(math.radians(tilt))/2
            backz=sh+backlen*math.cos(math.radians(tilt))/2
            g.slab('adjustable.back',(0,backy,backz),(w*.76,7,backlen),-tilt,m,bev=.19)
            g.cyl('back.axis',0,sd*.44,sh,w*.78,6,6,EDGE,'X')
            topy=sd*.44+backlen*math.sin(math.radians(tilt));topz=sh+backlen*math.cos(math.radians(tilt))
            g.rod('headrest.slide',(0,topy,topz-3),(0,topy+3,topz+5),1.9)
            g.ell('head.cushion',0,topy+3,topz+8,23,10,15,m)
            g.slab('leg.support',(0,-sd*.48-d*.148,sh*.74),(w*.68,d*.34,5),25,m)
            rest_y=-sd*.48-d*.292
            g.slab('heel.platform',(0,rest_y-3,sh*.49),(w*.61,d*.13,3.2),12,'black')
            for s in (-1,1):
                g.rod('arm.support',(s*w*.34,0,sh-4),(s*w*.45,0,sh+12),1.65)
                g.box('arm.cushion',s*w*.44,-3,sh+13,7,sd*.54,4,m,.19)
    elif n==187:
        g.wall(.67)
        g.box('wall.rail.cover',0,d*.42,h*.50,w*.84,d*.16,h*.68,'ivory')
        g.bowl('handwash.porcelain',(0,-d*.025,h*.39),(w,d*.90,h*.66),m)
        g.rod('sensor.tap.riser',(0,d*.32,h*.45),(0,d*.32,h*.94),1.8,'chrome')
        g.rod('sensor.tap.spout',(0,d*.32,h*.94),(0,d*.05,h*.86),1.8,'chrome')
        g.ell('infrared.sensor',0,d*.31-1.7,h*.76,1.8,.8,1.6,'black')
        g.cyl('trap.tail',0,0,h*.10,3,3,h*.20,METAL)
    elif n in (188,189):
        g.wall(.84)
        cols=3 if n==188 else 1
        g.box('rear.hanger',0,d*.36,h*.51,w*.94 if n==189 else w-2.6,2,h*.87,'steel')
        for j in range(cols):
            x=(j-(cols-1)/2)*w/cols;cw=w/cols-1.2
            if n==188:
                # Folded bin: sides stand behind the front panels and between floor and lid, so every edge is a
                # butt joint; neighbouring bins keep an even 3 mm joint.
                cw=w/cols-.3;yf=-d*.40;zl=h*.94-1;zb=h*.045
                for s in (-1,1):g.box('bin.side',x+s*(cw/2-.65),(yf+.7+d*.43)/2,(zb+zl)/2,1.3,d*.43-yf-.7,zl-zb,m,.1)
                g.box('bin.floor',x,(yf+.7+d*.43)/2,zb+1,cw-2.6,d*.43-yf-.7,2,m,0)
                g.box('dispensing.lip',x,yf,(zb+h*.185)/2,cw,1.4,h*.185-zb,m,.2)
                g.box('bin.face',x,yf,(h*.33+zl)/2,cw,1.4,zl-h*.33,m,.2)
                g.rotate([g.box('replenishment.lid',x,0,h*.94,cw,d*.92,2,WHITE,.2)],'X',-p.get('door_opening_deg',0),(x,d*.42,h*.94))
                continue
            for s in (-1,1):
                g.box('bin.side',x+s*(cw/2-.65),0,h*.49,1.3,d*.86,h*.89,m)
            g.box('bin.floor',x,0,h*.07,cw,d*.86,2,m)
            if n==188:
                g.box('dispensing.lip',x,-d*.40,h*.13,cw,1.4,h*.11,m)
                g.box('bin.face',x,-d*.40,h*.63,cw,1.4,h*.60,m)
            else:
                g.box('safety.container.front',x,-d*.40,h*.505,cw,1.6,h*.88,m)
                g.box('warning.medallion',0,-d*.40-1.0,h*.54,w*.40,.6,h*.22,'ochre')
            first=len(g.b.objects);z=h*.94
            if n==188:g.box('replenishment.lid',x,0,z,cw,d*.88,2,WHITE)
            else:
                for s in (-1,1):g.box('locking.lid.side',s*cw*.36,0,z,cw*.28,d*.92,3.5,'ochre')
                for s in (-1,1):g.box('locking.lid.cross',0,s*d*.34,z,cw*.44,d*.24,3.5,'ochre')
                g.box('lid.latch',0,-d*.46,z-1,6,1.8,4,'red')
            g.rotate(g.b.objects[first:],'X',-p.get('door_opening_deg',0),(x,d*.42,z))
    elif n in (190,191):
        base=7 if n==190 else h*.15
        g.box('cabinet.plinth',0,0,base/2,w*.92,d*.93,base,EDGE)
        g.shell(base,h,'ivory',t=2.8)
        for j in range(4):
            z=base+(j+1)*(h-base)/5
            g.box('adjustable.shelf',0,0,z,w-5.4,d-5.4,1.6,'clear_glass' if n==190 else METAL)
        if n==190:
            for s in (-1,1):g.face('medicine.glazed.door',s*w*.244,-d*.46,(h+base)/2,w*.478,h-base-4,m,2.2,True,-s)
            g.turned('key.lock',w*.035,-d*.49,h*.48,2.4,1,2.4,[(0,0),(.8,0),(.95,.08),(1,.25),(1,1),(0,1)],'brass','Y',48)
            g.cyl('key.lock.plug',w*.035,-d*.49-.52,h*.48,1.5,.08,1.5,'brushed_steel','Y',40)
            g.box('key.lock.keyway',w*.035,-d*.49-.57,h*.48,.24,.04,.95,'black',0)
            clear_glazing(g.b.objects,'adjustable.shelf',.10)  # doors and shelves share one glass
        else:
            g.face('cold.storage.door',0,-d*.46,(h+base)/2,w*.96,h-base-3,m,3.0,True)
            for j in range(5):g.box('compressor.grille',-w*.12,-d*.47,base*(j+1)/6,w*.54,1.2,.9,'silver',0)
            g.box('temperature.display',w*.31,-d*.47,base*.52,10,1.8,4,'display')
    elif n==193:
        sh=p['seat_height_cm'];sd=p['seat_depth_cm']
        g.feet(sh-5,.34)
        g.box('chair.seat.underframe',0,0,sh-5,w*.78,sd*.82,4.5,METAL)
        for side in (-1,1):
            g.box('stretcher.underframe',side*w*.34,0,sh-6,3.4,d*.86,3.5,METAL,.15)
            for e in (-1,1):g.box('stretcher.end.cap',side*w*.34,e*(d*.43+.25),sh-6,3.7,.9,3.8,EDGE,.3)
        g.pad(g.box('patient.seat',0,-3,sh-2.2,w*.75,sd,6.4,m,.36))
        g.pad(g.slab('adjustable.back',(0,sd*.40,(h+sh)/2),(w*.74,7,h-sh),-10,m,bev=.36))
        g.cyl('tilt.axis',0,sd*.39,sh,w*.66,5.4,5.4,EDGE,'X')
        for s in (-1,1):
            x=s*w*.385
            g.rod('arm.post',(x*.89,sd*.20,sh-4),(x,sd*.20,sh+15),1.8)
            g.rod('positioning.link',(x,sd*.20,sh+14),(x,-sd*.12,sh+16),1.8)
            g.pad(g.box('phlebotomy.arm.pad',x,-sd*.11,sh+18,17,sd*.72,5,m,.38))
            # Bolted carrier plate under the pad and a flange where the post leaves the seat frame.
            g.box('arm.pad.carrier',x,sd*.03,sh+15.6,6,sd*.42,.7,METAL,.2)
            g.ell('arm.post.knuckle',x,sd*.20,sh+14.5,4.4,4.4,4.4,METAL)
            g.cyl('arm.post.flange',x*.89,sd*.20,sh-4,5.6,5.6,1.2,METAL,seg=48)
    elif n==194:
        g.shell(0,h,m,back=False,t=3)
        for side in (-1,1):
            y=side*d*.46
            g.face('transfer.access.door',0,y,h*.5,w*.94,h*.93,METAL,3,True,side)
            for sx in (-1,1):g.box('partition.flange',sx*w*.47,y,h*.50,4,2.7,h*.99,METAL)
            g.box('interlock.indicator',w*.47,y+side*1.42,h*.80,2,.7,4,'sage')
    elif n==196:
        clear=w*.90
        for x in (-clear/2,clear/2):
            for y in (-d*.40,d*.40):g.rod('shelf.post',(x,y,0),(x,y,h-1),1.25)
            g.box('floor.foot',x,0,1.2,4,d,2.4,EDGE)
        for j in range(p['shelf_count']):
            z=h*.14+j*p['module_spacing_cm']
            g.tray('bottle.tray',z,clear+2.5,d*.89,m,3)
        for x in (-clear/2,clear/2):g.rod('frame.top.return',(x,-d*.4,h-1),(x,d*.4,h-1),1.25)
    elif n==198:
        g.box('tabletop.chassis',0,0,h*.52,w*.94,d*.94,h*.96,m,.15)
        for x in (-w*.37,w*.37):
            for y in (-d*.37,d*.37):g.cyl('rubber.foot',x,y,1.4,4,4,2.8,RUBBER,seg=12)
        x=-w*.10;y=-d*.465;z=h*.56
        g.cyl('chamber.reveal',x,y-1,z,33,1.7,33,EDGE,'Y',32)
        first=len(g.b.objects)
        g.cyl('pressure.door.exterior',x,y-2.1,z,30,3,30,m,'Y',32)
        g.ring('door.rim',(x,y-3.5,z),(28.8,1.4,28.8),METAL,'Y',tube=.06)
        g.rod('locking.handle',(x-2,y-4,z),(x+9,y-6,z+1.7),1.55,EDGE)
        g.rotate(g.b.objects[first:],'Z',-p.get('door_opening_deg',0),(x-15,y,z))
        g.box('cycle.display',w*.31,y-1,h*.74,10,2,5,'display')
        for j in range(3):g.cyl('control.key',w*.31,y-.52,h*.60-j*3.5,2.2,1.1,2.2,'teal','Y',12)
    else:raise ValueError(n)

def build(n,b):
    g=Parts(b)
    if n<=180:education(n,g)
    else:medical(n,g)
