"""Clinical, personal-care, spa and fitness equipment, INT-B-201 through 250."""
import math
from mathutils import Matrix, Vector

TAU = math.tau
M = 'satin_steel'
DARK = 'graphite'
PAD = 'blue_vinyl'
SIDE = (-1,1)


def feature(b, key, fallback):
    return b.resolved.get('parts',{}).get(key,fallback)


def rail(b,name,points,r=.025,mat=M):
    for j,(a,z) in enumerate(zip(points,points[1:])):
        b.rod(f'{name}.{j+1}',a,z,r,mat)


def bent_seat(b,name,y0,z0,y1,z1,w,th,mat):
    """A radiused pad whose top and bottom follow a measured sagittal incline."""
    a,bp = Vector(b.pos((0,y0,z0))),Vector(b.pos((0,y1,z1)))
    delta=bp-a
    angle=math.atan2(delta.z,delta.y)
    ob=b.box(name,(0,(y0+y1)/2,(z0+z1)/2),(w,delta.length/b.scale[1],th),mat,.19)
    centre=(a+bp)/2
    ob.data.transform(Matrix.Translation(centre)@Matrix.Rotation(angle,4,'X')@Matrix.Translation(-centre))
    return ob


def seam_band(b,name,z,w,d,r,t,mat,seg=8):
    """Welt running round a cushion: a thin plate whose corners follow the cushion corner radius r (cm)."""
    W,D,H=b.dims;hx,hy=w*W/2,d*D/2;ring=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(seg+1):
            a=math.pi/2*(q+i/seg);ring.append(((sx*(hx-r)+r*math.cos(a))/W,(sy*(hy-r)+r*math.sin(a))/D))
    m=len(ring);verts=[(x,y,z+s*t/2/H) for s in (-1,1) for x,y in ring]
    faces=[list(reversed(range(m))),list(range(m,2*m))]+[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]
    return b.mesh(name,verts,faces,mat)


def crowned_pillow(b,name,c,size,mat,nu=28,nv=18):
    """Soft pillow: crowned top, flatter underside, both falling to one rounded edge line."""
    verts=[];top={};low={}
    fall=lambda a:(1-abs(a)**3.2)**.62 if abs(a)<1 else 0.
    for i in range(nu+1):
        for j in range(nv+1):
            u,v=(-math.cos(math.pi*k/n) for k,n in ((i,nu),(j,nv)))
            r=fall(u)*fall(v);x,y=c[0]+size[0]*u*.5,c[1]+size[1]*v*.5
            top[i,j]=len(verts);verts.append((x,y,c[2]+size[2]*(.62*r-.12)))
            if i in (0,nu) or j in (0,nv):low[i,j]=top[i,j]
            else:low[i,j]=len(verts);verts.append((x,y,c[2]+size[2]*(-.38*r-.12)))
    faces=[]
    for i in range(nu):
        for j in range(nv):
            q=((i,j),(i+1,j),(i+1,j+1),(i,j+1));faces.append([top[k] for k in q])
            f=list(dict.fromkeys(low[k] for k in reversed(q)))
            if set(f)!=set(faces[-1]):faces.append(f)
    return b.mesh(name,verts,faces,mat)


def wheelset(b,base_z,w=.39,d=.36):
    p=b.params
    diam=p.get('wheel_diameter_cm',b.dims[2]*.075)
    r=diam/2
    for i,(x,y) in enumerate([(s*w,t*d) for s in SIDE for t in SIDE]+([(0,-d),(0,d)] if p.get('wheel_count',4)==6 else [])):
        z=r/b.dims[2]
        name=f'caster{i+1}'
        b.cyl(name+'.tyre',(x,y,z),(r*.64/b.dims[0],diam/b.dims[1],2*z),'rubber','X',18)
        b.cyl(name+'.axle',(x,y,z),(r*.96/b.dims[0],r*.62/b.dims[1],z*.62),M,'X',12)
        for s in SIDE:
            dx=s*r*.46/b.dims[0]
            b.box(name+f'.fork{s}',(x+dx,y,(z+base_z)/2),(.011,.026,base_z-z),M)
        b.box(name+'.mount',(x,y,base_z),(.085,.09,.025),M)


def star(b,mat=M,post_top=.70,casters=False):
    W,depth,h=b.dims
    wheel_cm=min(6,W*.095) if casters else 0
    end=wheel_cm/h
    z=.13+end*.25
    for i in range(5):
        a=i*TAU/5-math.pi/2
        x,y=.455*math.cos(a),.455*math.sin(a)
        b.rod(f'base.spoke.{i}',(0,0,z),(x,y,end+.025),.026,mat)
        if casters:
            b.cyl(f'base.roller.{i}',(x,y,end/2),(wheel_cm*.6/W,wheel_cm/depth,end),'rubber','X',14)
            b.box(f'base.fork.{i}',(x,y,(end*.5+end+.029)/2),(.067,.043,end*.5+.029),M)
        else:
            b.cyl(f'base.glide.{i}',(x,y,.023),(.09,.09,.046),'rubber',segments=14)
    b.cyl('base.lift_socket',(0,0,(z+post_top)/2),(.104,.104,post_top-z+.04),mat,segments=18)


def cabinet(b,z0,z1,wood='ivory',w=.94,d=.90,y=0):
    t=.035
    for s in SIDE:b.box('case.side'+str(s),(s*(w-t)/2,y,(z0+z1)/2),(t,d,z1-z0),wood)
    b.box('case.back',(0,y+(d-t)/2,(z0+z1)/2),(w,t,z1-z0),wood)
    for nm,z in [('base',z0+.015),('cap',z1-.015)]:b.box('case.'+nm,(0,y,z),(w,d,.03),wood)


def door(b,name,x,y,z,w,h,mat,angle=0):
    start=len(b.objects)
    b.box(name+'.leaf',(x,y,z),(w,.034,h),mat)
    b.box(name+'.latch',(x+w*.37,y-.027,z+h*.27),(.044,.033,.10),'chrome')
    for s in SIDE:b.cyl(name+f'.hinge{s}',(x-w*.48,y,z+s*h*.35),(.025,.05,.09),M,segments=12)
    if angle:
        pt=Vector(b.pos((x-w*.5,y,z)))
        rot=Matrix.Translation(pt)@Matrix.Rotation(-math.radians(angle),4,'Z')@Matrix.Translation(-pt)
        for ob in b.objects[start:]:ob.data.transform(rot)


def drawer(b,name,x,y,z,w,h,mat):
    b.box(name+'.front',(x,y,z),(w,.05,h),mat,.06)
    tray_d=min(.71,.41-y)
    b.box(name+'.tray',(x,y+tray_d/2,z-h*.34),(w*.95,tray_d,.023),'stainless')
    for s in SIDE:
        b.box(name+f'.slide{s}',(x+s*w*.47,(.440+y)/2,z-h*.34),(.025,.440-y,.035),M)
    for s in SIDE:b.rod(name+f'.handle_post{s}',(x+s*w*.18,y,z),(x+s*w*.18,y-.047,z),.009,M)
    b.rod(name+'.pull',(x-w*.18,y-.047,z),(x+w*.18,y-.047,z),.012,M)


def recessed_bowl(b,name,x,y,z,w,d,h,material,neck=False):
    """A closed shell with an open basin and a formed rim; z is the underside."""
    verts=[];faces=[]
    rings=[(.05,.05),(.54,0),(.84,.22),(1,.82),(.99,.97),(.94,1),(.87,.94),(.76,.60),(.50,.30),(.16,.22),(.05,.22)]
    for radius,lh in rings:
        for i in range(32):
            a=TAU*i/32
            notch=max(0,(-math.sin(a)-.75)/.25) if neck else 0
            verts.append((x+w*.5*radius*math.cos(a),y+d*.5*radius*math.sin(a),z+h*(lh-.24*notch*max(0,(lh-.6)/.4))))
    for j in range(len(rings)):
        k=(j+1)%len(rings)
        for i in range(32):faces.append((j*32+i,j*32+(i+1)%32,k*32+(i+1)%32,k*32+i))
    b.mesh(name,verts,faces,material)
    b.cyl(name+'.drain',(x,y,z+h*.20),(w*.075,d*.075,h*.04),'stainless',segments=14)


def shelf_heights(b,base=.08):
    p=b.params
    return [base+j*p['module_spacing_cm']/b.dims[2] for j in range(p['shelf_count'])]


def cable(b):
    style=b.params.get('cable_management')
    if not style:return
    # Bracket is attached to the envelope of its parent-specific component.
    o=b.objects[0]
    corners=[v.co for v in o.data.vertices]
    if not corners:return
    xs=[v.x for v in corners];ys=[v.y for v in corners];zs=[v.z for v in corners]
    x=(min(xs)+max(xs))/2/b.scale[0];y=max(ys)/b.scale[1];z=(min(zs)+max(zs))/2/b.scale[2]
    if style=='rear_clip':
        b.box('wiring.open_retainer',(x,y,z),(.075,.018,.015),DARK)
        for s in SIDE:b.box('wiring.clip_jaw'+str(s),(x+s*.032,y+.008,z+.007),(.011,.022,.024),DARK)
    else:b.box('wiring.covered_channel',(x,y,z),(.15,.027,.03),DARK)


def medical(n,b,mat):
    box=b.box;rod=b.rod;cyl=b.cyl;w,d,h=b.dims;p=b.params
    if n==201:
        box('case.toe_recess',(0,.035,.045),(.88,.82,.09),DARK)
        cabinet(b,.08,.95,'ivory')
        box('hygiene.countertop',(0,0,.974),(1,.97,.052),'stainless')
        for j in range(4):drawer(b,'instrument_bin'+str(j),-.13,-.453,.20+j*.20,.63,.186,mat)
        for j in range(2):drawer(b,'sterile_narrow'+str(j),.327,-.453,.30+j*.39,.253,.377,mat)
    elif n==202:
        base=.076;box('chassis.floor',(0,0,base),(.75,.84,.115),DARK,.14)
        for s in SIDE:
            for t in SIDE:box('chassis.foot',(s*.30,t*.33,.032),(.14,.14,.064),'rubber')
            for t in SIDE:rod('folding.scissor',(s*.23,t*.29,.124),(s*.23,-t*.29,.806),.026,M)
            cyl('lift.scissor_pin',(s*.23,0,.465),(.10,.065,.08),'chrome','X',16)
        box('upper.carrier',(0,0,.825),(.82,.95,.065),M)
        head=feature(b,'头段长度',48)/d
        for label,a,z in [('lower',-.5,-.09),('mid',-.085,.5-head-.006),('head',.5-head,.5)]:
            box('pad.'+label,(0,(a+z)/2,.925),(.98,z-a,.145),mat,.19)
        cyl('head.pivot',(0,.5-head,.853),(.84,.027,.045),'chrome','X',16)
    elif n==203:
        gx=feature(b,'双杠内侧间距',55)/w*.5+.02
        for y in (-.415,.415):
            box('floor.crossfoot',(0,y,.026),(1,.14,.052),DARK)
            for s in SIDE:
                x=s*gx;box('mast.flange',(x,y,.06),(.17,.085,.03),'chrome')
                cyl('lift.outer',(x,y,.32),(.086,.025,.55),DARK,segments=16)
                cyl('lift.inner',(x,y,.75),(.059,.017,.47),M,segments=18)
                cyl('adjust.pin',(x+s*.054,y,.55),(.066,.018,.045),'black','X',14)
        for s in SIDE:rod('handrail.continuous',(s*gx,-.5,.975),(s*gx,.5,.975),.026,mat)
    elif n==204:
        steps=4;going=feature(b,'单级踏深',28)/d;top=.43
        for j in range(steps+1):
            a=-.5+j*going;z=-.5+(j+1)*going if j<steps else .5
            height=top*(j+1)/(steps+1)
            box(f'step.{j}.riser',(0,(a+z)/2,height/2),(.90,z-a,height),'oak')
            box(f'step.{j}.grip',(0,(a+z)/2,height),(.92,z-a,.018),mat)
        for s in SIDE:
            x=s*.46
            for y,z in [(-.47,.09),(-.5+steps*going+.03,top),(.47,top)]:
                rod('rail.standard',(x,y,z),(x,y,z+.55),.021,M)
            rail(b,'rail.upper',[(x,-.47,.64),(x,-.5+steps*going+.03,top+.55),(x,.47,top+.55)],.025,'maple')
    elif n==205:
        box('wall.spine',(0,.43,.5),(.74,.12,1),mat)
        for z in (.06,.94):
            for x in (-.28,.28):cyl('mount.bolt',(x,.36,z),(.064,.052,.016),'chrome','Y',12)
        for x in (-.26,.26):
            rod('guide',(x,.16,.13),(x,.16,.87),.025,'chrome')
            for z in (.13,.87):rod('standoff',(x,.16,z),(x,.41,z),.035,M)
        rr=feature(b,'导轮直径',9)
        for x,z in [(-.16,.86),(.16,.75)]:
            box('wheel.yoke',(x,.18,z),(.10,.49,.07),M)
            cyl('rope.sheave',(x,-.04,z),(rr/w,.085,rr/h),DARK,'Y',20)
        rail(b,'traction.cord',[(-.24,-.06,.30),(-.24,-.06,.86),(-.16,-.06,.885),(.16,-.06,.775),(.24,-.06,.75),(.24,-.06,.40)],.01,'linen')
        for x,z in [(-.24,.30),(.24,.40)]:rail(b,'handgrip',[(x,-.06,z),(x-.08,-.13,z-.07),(x+.08,-.13,z-.07),(x,-.06,z)],.019,'rubber')
    elif n==206:
        inside=feature(b,'轮位内净宽',78)/w*.5
        for s in SIDE:
            box('floor.position_stripe',(s*.474,0,.014),(.047,1,.028),'yellow')
            box('wheel.locator',(s*(inside+.018),.22,.13),(.036,.46,.26),mat)
        box('floor.end_stripe',(0,.465,.014),(.95,.06,.028),'yellow')
        for s in SIDE:
            cyl('bolt.pad',(s*.34,.38,.055),(.13,.095,.10),M,segments=14)
        rail(b,'wheel.stop',[(-.34,.38,.06),(-.34,.38,.86),(-.29,.38,.94),(.29,.38,.94),(.34,.38,.86),(.34,.38,.06)],.02,M)
    elif n in (207,208):
        base=(p.get('wheel_diameter_cm',8)+4)/h if n==207 else .055
        if n==207:wheelset(b,base)
        else:box('base.plinth',(0,.018,.028),(.90,.88,.056),DARK)
        cabinet(b,base,.98,'ivory')
        for z in (.32,.55,.78):
            box('inner.supply_shelf',(0,0,z),(.87,.81,.022),'stainless')
        y=-.447
        if n==207:
            for x in (-.27,-.09,.09,.27):box('file.divider',(x,-.01,.64),(.012,.65,.40),M)
            rail(b,'push.handle',[(-.40,.35,.91),(-.40,.48,.99),(.40,.48,.99),(.40,.35,.91)],.026,M)
        door(b,'secure.front',0,y,(base+.955)/2,.87,.95-base,mat,p['door_opening_deg'])
        if n==208:
            # First-aid symbol and pull seal move with the leaf.
            a=math.radians(-p['door_opening_deg']);hinge=-.435
            group=[]
            for width,height in [(.22,.042),(.068,.136)]:
                group.append(box('first_aid.cross',(-.07,y-.022,.74),(width,.008,height),'green'))
            group.append(box('tamper.seal',(.32,y-.021,.52),(.035,.028,.09),'red'))
            c=Vector(b.pos((hinge,y,0)))
            for ob in group:ob.data.transform(Matrix.Translation(c)@Matrix.Rotation(a,4,'Z')@Matrix.Translation(-c))
    elif n==209:
        base=(p['wheel_diameter_cm']+5)/h;wheelset(b,base)
        box('mobile.base',(0,0,base),(.87,.78,.069),mat,.18)
        box('equipment.trunk',(0,.06,.375),(.58,.65,.50),mat,.16)
        box('control.deck',(0,-.095,.62),(.91,.71,.07),mat,.17)
        for j in range(6):cyl('gain.dial',(j*.073-.25,-.27,.675),(.046,.04,.045),'graphite',segments=12)
        b.ell('trackball',(.22,-.23,.662),(.105,.085,.046),'blue')
        for x in (-.43,.43):b.torus('probe.cup',(x,.015,.651),(.11,.11,.052),'rubber',tube=.22)
        rod('display.arm',(0,.20,.65),(0,.20,.85),.046,M)
        box('monitor.frame',(0,.19,.85),(.82,.055,.285),DARK,.14)
        box('monitor.glass',(0,.157,.85),(.76,.014,.245),'display')
    else:
        star(b,'stainless',.55,True)
        cyl('height.upper_stage',(0,0,.74),(.054,.054,.41),mat,segments=16)
        cyl('height.collar',(0,0,.54),(.11,.11,.035),DARK,segments=18)
        cyl('hook.head',(0,0,.94),(.11,.11,.055),M,segments=16)
        reach=feature(b,'挂钩外伸',9)
        for i in range(4):
            a=i*TAU/4
            def at(rad,z):return (rad*math.cos(a)/w,rad*math.sin(a)/d,z)
            rail(b,'bag.hook',[at(0,.96),at(reach*.6,.992),at(reach,.98),at(reach*.95,.948),at(reach*.69,.949),at(reach*.66,.966)],.015,M)


def pedestal(b,end):
    b.lathe('hydraulic.bell_base',(0,0,.07),(.84,.67,.14),[(0,0),(.91,0),(1,.12),(.97,.28),(.34,.80),(.27,1),(0,1)],'chrome',28)
    b.cyl('hydraulic.outer',(0,0,end*.43),(.20,.16,end*.81),'chrome',segments=20)
    b.cyl('hydraulic.piston',(0,0,end*.70),(.13,.12,end*.6),M,segments=18)
    b.rod('foot_pump.lever',(0,0,.15),(.22,.14,.145),.019,'chrome')
    b.box('foot_pump.pedal',(.22,.14,.15),(.12,.10,.021),'rubber')


def chairpad(b,mat,z,seatdepth,yfront=-.28,backtop=.94,head=False):
    rear=yfront+seatdepth
    b.box('seat.cushion',(0,yfront+seatdepth/2,z-.04),(.73,seatdepth,.08),mat,.21)
    b.box('seat.pan',(0,yfront+seatdepth/2,z-.092),(.66,seatdepth*.91,.042),DARK,.12)
    back_y=min(.47,rear+.15)
    bent_seat(b,'back.contoured',rear-.02,z,back_y,backtop,.71,.09,mat)
    for s in SIDE:
        x=s*.407
        rail(b,'arm.frame',[(s*.32,yfront+seatdepth*.25,z-.075),(x,yfront+seatdepth*.28,z+.13),(x,rear-.016,z+.13),(s*.33,rear-.02,z-.06)],.022,M)
        b.box('arm.pad',(x,yfront+seatdepth*.61,z+.14),(.12,seatdepth*.75,.046),mat,.18)
    if head:
        b.rod('headrest.stem',(0,back_y,backtop-.08),(0,back_y,.95),.026,'chrome')
        b.box('headrest.pad',(0,back_y-.025,.95),(.40,.12,.10),mat,.18)


def framed_table(b,z,mat):
    b.box('top.work_surface',(0,0,z-.025),(.99,.99,.05),mat,.07)
    for x in (-.432,.432):
        for y in (-.407,.407):
            b.box('frame.tube',(x,y,(z-.05)/2),(.05,.06,z-.05),M)
            b.box('foot.glide',(x,y,.014),(.076,.083,.028),DARK)
        b.box('frame.apron_long',(x,0,z-.077),(.048,.85,.058),M)
    for y in (-.407,.407):b.box('frame.apron_cross',(0,y,z-.077),(.88,.052,.058),M)


def bowl_station(b,mat,z):
    # Countertop pierced with a circular opening formed by a rectangular outer ring.
    w,d,h=b.dims
    cx=.19;cy=-.02;radius=feature(b,'碗座凹口直径',13)/2
    pierced_top(b,'counter',0,0,z-.045,.99,.98,.045,cx,cy,radius/w,radius/d,mat)
    recessed_bowl(b,'mixing.insert',cx,cy,z-.09,2.1*radius/w,2.1*radius/d,.10,'stainless')
    cabinet(b,.065,z-.045,'white')
    b.box('toe.kick',(0,.02,.033),(.86,.84,.066),DARK)
    door(b,'under_counter.left',-.22,-.455,z*.48,.425,z*.75,'ivory')
    for j in range(3):drawer(b,'tool.drawers',.22,-.455,.18+j*.245,.415,.228,'ivory')
    b.box('splash.back',(0,.466,z-.017),(.98,.04,.075),mat)


def pierced_top(b,name,x,y,z,width,depth,height,cx,cy,rx,ry,material):
    """Closed perforated slab with true elliptical opening. Rays intersect its rectangular perimeter."""
    outer=[];inner=[]
    halfx=width/2;halfy=depth/2
    angles={j*TAU/32 for j in range(32)}
    for sx in SIDE:
        for sy in SIDE:angles.add(math.atan2(y+sy*halfy-cy,x+sx*halfx-cx)%TAU)
    for angle in sorted(angles):
        a=math.cos(angle);c=math.sin(angle)
        dx=(x+(halfx if a>0 else -halfx)-cx)/a if abs(a)>1e-10 else math.inf
        dy=(y+(halfy if c>0 else -halfy)-cy)/c if abs(c)>1e-10 else math.inf
        r=min(dx,dy);outer.append((cx+r*a,cy+r*c))
        t=1/math.sqrt((a/rx)**2+(c/ry)**2);inner.append((cx+t*a,cy+t*c))
    count=len(outer)
    rings=[[(a,c,z) for a,c in outer],[(a,c,z+height) for a,c in outer],
           [(a,c,z+height) for a,c in inner],[(a,c,z) for a,c in inner]]
    faces=[]
    for j in range(4):
        for i in range(count):faces.append((j*count+i,j*count+(i+1)%count,((j+1)%4)*count+(i+1)%count,((j+1)%4)*count+i))
    b.mesh(name,sum(rings,[]),faces,material)


def arch_shell(b,mat):
    verts=[];faces=[];n=25
    for y in (-.45,.45):
        for rx,rz in [(.5,.88),(.445,.70)]:
            for j in range(n):
                a=math.pi*j/(n-1);verts.append((rx*math.cos(a),y,.11+rz*math.sin(a)))
    for a,c in [(0,1),(1,3),(3,2),(2,0)]:
        for j in range(n-1):faces.append((a*n+j,a*n+j+1,c*n+j+1,c*n+j))
    for j in (0,n-1):faces.append((j,n+j,3*n+j,2*n+j))
    b.mesh('arch.curing_shell',verts,faces,mat)
    b.box('arch.bottom_tray',(0,0,.075),(.99,.92,.12),'ivory',.13)
    for i in range(1,6):
        a=i*math.pi/6
        for y in (-.21,.17):b.ell('curing.emitter',(.436*math.cos(a),y,.11+.685*math.sin(a)),(.038,.048,.045),'opal_polycarbonate')
    b.box('timer.window',(0,.02,.993),(.19,.15,.016),'display',.06)


def salon(n,b,mat):
    p=b.params;w,d,h=b.dims
    box=b.box;cyl=b.cyl;rod=b.rod
    if n==211:
        z=p['work_surface_height_cm']/h
        cabinet(b,.05,z-.04,'walnut',d=.70,y=.13)
        box('base.kick',(0,.14,.029),(.83,.63,.058),DARK)
        box('vanity.shelf',(0,.10,z-.019),(1,.77,.048),mat)
        for x in (-.25,.25):drawer(b,'vanity.drawer',x,-.227,z-.115,.47,.145,'walnut')
        box('mirror.substrate',(0,.40,(z+1)/2),(.96,.075,1-z),'walnut',.07)
        box('mirror.silvered',(0,.352,(z+.97)/2),(.78,.024,.96-z),'mirror')
        for x in (-.443,.443):box('mirror.vertical_light',(x,.344,(z+.98)/2),(.045,.044,.97-z),'diffuser',.12)
    elif n==212:
        z=p['seat_height_cm']/h;dep=p['seat_depth_cm']/d
        # The backrest and footrest are placed on the envelope; the seat (a fixed cm depth) is hung
        # from the backrest, so a deeper envelope lengthens the leg reach instead of pulling the back in.
        front=47/90-.22-dep
        pedestal(b,z-.087);chairpad(b,mat,z,dep,front,.86,True)
        for x in (-.24,.24):rail(b,'foot.support',[(x,front+.08,z-.1),(x,-.34,z-.2),(x,-.40,.20)],.023,'chrome')
        box('foot.rest',(0,-.405,.205),(feature(b,'脚踏宽',42)/w,.18,.05),DARK,.08)
    elif n==213:
        box('basin.pedestal',(0,.27,.375),(.68,.40,.75),'graphite',.13)
        box('seat.pedestal',(0,-.13,.187),(.59,.43,.374),DARK,.14)
        chairpad(b,'grey_vinyl',.43,.35,-.39,.70)
        recessed_bowl(b,'neck_notch.basin',0,.30,.73,.91,.40,.27,mat,True)
        rail(b,'mixing.spout',[(.26,.42,.89),(.26,.42,.98),(.26,.32,.98)],.017,'chrome')
        for s in SIDE:cyl('valve.knob',(s*.30,.39,.949),(.067,.049,.05),'chrome',segments=14)
    elif n==214:
        star(b,'chrome',.53,True)
        rod('adjust.mast',(0,0,.49),(0,.16,.91),.033,M)
        box('hood.yoke',(0,.16,.85),(.38,.035,.06),M)
        for s in SIDE:rod('hood.trunnion',(s*.18,.16,.85),(s*.28,0,.83),.023,M)
        b.lathe('dryer.open_hood',(0,-.05,.824),(.71,.76,.35),[(.96,0),(1,.12),(.99,.50),(.85,.82),(.51,.96),(0,1),(0,.90),(.41,.86),(.74,.72),(.88,.43),(.89,0),(.96,0)],mat,32)
        b.torus('hood.rim',(0,-.05,.653),(.70,.74,.034),DARK,tube=.08)
    elif n==215:
        base=(p['wheel_diameter_cm']+2.5)/h
        wheelset(b,base);cabinet(b,base,.92,'graphite')
        for j in range(5):drawer(b,'beauty.tool_bin',0,-.455,base+.09+j*(.89-base)/5,.85,(.88-base)/5-.012,mat)
        box('tray.top',(0,0,.937),(.97,.91,.035),DARK)
        for s in SIDE:
            b.torus('hot_tool.sleeve',(s*.38,.20,.965),(.16,.17,.055),'stainless',tube=.24)
            box('tray.long_edge',(s*.475,0,.966),(.027,.91,.067),DARK)
    elif n==216:bowl_station(b,mat,p['work_surface_height_cm']/h)
    elif n==217:
        for x in (-.37,.37):
            for y in (-.33,.33):box('countertop.foot',(x,y,.035),(.13,.13,.07),'rubber')
        cabinet(b,.068,.99,'ivory');box('sealed.chamber_gasket',(0,-.45,.51),(.88,.055,.83),DARK)
        for j in range(2):
            zh=.29+j*.39
            box('chamber.basket',(0,0,zh),(.77,.68,.028),'stainless')
            for sign in SIDE:box('basket.side_guide',(sign*.414,0,zh),(.098,.68,.026),M)
        door(b,'warming.door',-.079,-.48,.53,.67,.77,mat)
        cyl('temp.dial',(.35,-.468,.66),(.115,.061,.125),DARK,'Y',18)
        box('power.indicator',(.35,-.472,.47),(.095,.042,.045),'amber')
    elif n in (218,223,230):
        levels=shelf_heights(b,.13)
        backing='walnut' if n in (218,223) else 'stainless'
        for x in (-.395,.395):box('wall.mounting_standard',(x,.455,.50),(.047,.081,1),backing)
        for j,z in enumerate(levels):
            box('display.deck.'+str(j),(0,.001,z),(.98,.92,.026),mat)
            for s in SIDE:
                rail(b,'wall.bracket',[(s*.394,.44,z-.10),(s*.394,-.35,z-.012),(s*.394,.44,z-.012)],.014,'stainless')
            if n in (223,230):
                rise=(feature(b,'护栏距层面高度',3.5)/h if n==230 else .047)
                for x in (-.46,.46):rod('retainer.upright',(x,-.413,z),(x,-.413,z+rise),.013,'brass')
                rod('retainer.front',(-.46,-.413,z+rise),(.46,-.413,z+rise),.013,'brass')
            else:box('backlight.strip',(0,.37,z+.019),(.88,.045,.016),'diffuser')
        if n==218:
            off=p['mount_offset_cm']/d
            for x in (-.38,.38):
                for z in (.21,.81):
                    if p['mount_type']=='wall_rail':box('mount.horizontal_cleat',(x,.44+off*.3,z),(.20,off,.046),'aluminium')
                    else:cyl('mount.spacer',(x,.44+off*.3,z),(.06,off,.048),M,'Y',14)
        elif n==223:
            for x in (-.24,0,.24):box('grid.vertical',(x,.456,.53),(.018,.048,.89),'brass')
            for z in (.22,.44,.67,.86):box('grid.horizontal',(0,.450,z),(.785,.033,.017),'brass')
    elif n==219:
        z=p['seat_height_cm']/h;sd=p['seat_depth_cm']/d
        for x in (-.38,.38):
            for y in (-.33,.33):rod('leg',(x,y,.015),(x*.92,y*.9,z-.13),.034,'oak')
        box('seat.frame',(0,-.016,z-.105),(.93,.84,.078),'oak')
        for s in SIDE:
            box('seat.individual_pad',(s*.244,-.045,z-.047),(.477,sd,.096),mat,.22)
            box('seat.individual_back',(s*.244,.355,(z+1)/2),(.477,.18,1-z),mat,.21)
    elif n==220:
        z=p['work_surface_height_cm']/h
        # Segment the curved public fascia along a circular arc and cap every segment.
        points=[(.47*math.sin(a),.38-.76*math.cos(a)) for a in [(-.91+i*1.82/12)*math.pi/2 for i in range(13)]]
        for j,((x1,y1),(x2,y2)) in enumerate(zip(points,points[1:])):
            verts=[(x,y*sgn+off,z0) for z0 in (0,1) for sgn,off in [(1,0),(1,.032)] for x,y in [(x1,y1),(x2,y2)]]
            faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
            b.mesh('curved.public_fascia.'+str(j),verts,faces,'walnut')
            rod('fascia.counter_lip',(x1,y1,.992),(x2,y2,.992),.023,mat)
        box('staff.counter',(0,.09,z-.022),(.90,.61,.044),mat)
        for x in (-.408,.408):box('staff.pedestal',(x,.10,z*.5),(.075,.65,z),'walnut')
    elif n==221:
        z=p['work_surface_height_cm']/h
        framed_table(b,z,mat)
        box('extractor.filter_housing',(0,-.02,z-.15),(.32,.55,.22),DARK)
        width=feature(b,'集尘格栅宽',20)/w
        box('extractor.inlet',(0,-.055,z+.004),(width,.37,.012),DARK,.04)
        for j in range(8):box('inlet.slat',(0,-.21+j*.045,z+.012),(width*.96,.018,.012),'stainless')
        box('extractor.service_handle',(0,-.302,z-.14),(.15,.032,.055),'chrome')
    elif n==222:
        z=p['seat_height_cm']/h
        star(b,'chrome',z-.09,True)
        cyl('lift.piston',(0,0,z*.62),(.12,.12,z*.62),'chrome',segments=20)
        seatw=feature(b,'座盘直径',35)/w;sd=p['seat_depth_cm']/d
        b.lathe('stool.seat',(0,0,z-.055),(seatw,sd,.12),[(0,0),(.8,.02),(.98,.26),(1,.48),(.93,.82),(.68,.99),(0,1)],mat,28)
        rod('back.support',(0,.29,z-.09),(0,.35,.92),.027,M)
        box('lumbar.half_back',(0,.34,.94),(.54,.095,.12),mat,.18)
    elif n==224:arch_shell(b,mat)
    elif n==225:
        z=p['seat_height_cm']/h
        box('chair.base',(0,.11,z*.44),(.79,.60,z*.88),DARK,.14)
        chairpad(b,mat,z,p['seat_depth_cm']/d,-.12,.91,True)
        box('spa.basin_plinth',(0,-.32,.14),(.77,.36,.28),'ivory',.18)
        recessed_bowl(b,'foot.bath',0,-.32,.22,.71,.32,.13,'white_glaze')
        box('leg.pad',(0,-.13,.345),(.48,.13,.074),mat,.19)
    elif n in (226,228):
        z=p['work_surface_height_cm']/h
        for x in (-.33,.33):
            box('floor.skid',(x,0,.038),(.12,.81,.076),DARK,.12)
            if n==228:
                for s in SIDE:rod('lift.scissor',(x,s*.34,.075),(x,-s*.31,z-.14),.036,M)
                cyl('scissor.axle',(x,0,z*.47),(.13,.043,.08),'chrome','X',16)
            else:
                for y in (-.34,.34):rod('bed.leg',(x,y,.049),(x*.91,y*.94,z-.12),.031,M)
            box('upper.long_rail',(x,0,z-.13),(.075,.83,.065),M)
        for y in (-.32,.33):box('upper.cross_rail',(0,y,z-.13),(.71,.05,.065 if n==228 else .058),M)
        if n==226:
            box('bed.lash_cushion',(0,0,z-.115),(.98,.99,.13),mat,.34).modifiers['edge_softening'].segments=6
            # Both welts sit on the straight part of the side wall and share the cushion's own corner
            # radius, so they wrap the corners unbroken instead of standing off where the edge curves in.
            rr=.5*.13*h*.68+.16
            for dz in (-.0165,.0165):seam_band(b,'cushion.edge_seam',z-.115+dz,.984,.9916,rr,.45,mat,12)
            # Head pad: a separate raised cushion resting on the couch, welted round its middle.
            pw=feature(b,'头枕宽',38)/w
            box('head.pillow',(0,.33,z-.0215),(pw,.19,.061),'ivory_vinyl',.42).modifiers['edge_softening'].segments=6
            welt=seam_band(b,'head.pillow_welt',z-.0215,pw+.0045,.19+.0018,.5*.061*h*.84+.17,.40,'ivory_vinyl',12)
            welt.data.transform(Matrix.Translation((0,.33*d/100,0)))  # seam_band builds around the origin
            for x in (-.33,.33):
                for y in (-.34,.34):box('leg.mount_plate',(x*.95,y*.94,z-.184),(.15,.055,.013),M,.2)
        else:pierced_top(b,'massage.cushion_with_face_port',0,0,z-.13,.98,.99,.13,0,.34,.094,feature(b,'头孔长轴',19)/d*.50,mat)
    elif n==227:
        star(b,'chrome',.57,True)
        points=[(0,0,.53),(-.11,.18,.72),(.09,.11,.984),(.17,-.20,.88)]
        rail(b,'spring_arm',points,.032,'stainless')
        for a,q in zip(points[1:],points[2:]):
            rail(b,'parallel_link',[(a[0]-.06,a[1],a[2]-.018),(q[0]-.06,q[1],q[2]-.018)],.018,M)
        for x,y,z in points[1:]:cyl('angle.lock',(x,y,z),(.11,.08,.055),DARK,'X',14)
        rx=feature(b,'镜片净径',13)/w
        b.torus('magnifier.lamp_ring',(.17,-.30,.88),(rx*1.60,rx*1.60*w/d,.06),mat,tube=.23)
        b.ell('magnifier.optic',(.17,-.30,.88),(rx,rx*w/d,.036),'clear_glass')
        b.torus('magnifier.led',(.17,-.30,.862),(rx*1.43,rx*1.43*w/d,.024),'diffuser',tube=.10)
    elif n==229:
        for x in (-.37,.37):
            for y in (-.32,.32):cyl('foot',(x,y,.044),(.12,.12,.086),'rubber',segments=12)
        cabinet(b,.082,.85,mat)
        box('heater.control_fascia',(0,-.444,.468),(.91,.037,.737),mat,.08)
        box('lid.rim',(0,0,.867),(.97,.91,.064),M,.12)
        for x in (-.13,.13):rod('lid.grip.post',(x,0,.893),(x,0,.968),.025,DARK)
        rod('lid.grip',(-.145,0,.976),(.145,0,.976),.033,DARK)
        cyl('thermostat.knob',(.15,-.478,.50),(.20,.073,.24),DARK,'Y',20)
        box('indicator',(-.24,-.461,.50),(.082,.027,.054),'amber')
    elif n==231:
        for s in SIDE:
            x=s*.39
            rail(b,'recliner.side_frame',[(x,-.45,.26),(x,-.19,.45),(x,.07,.37),(x,.40,.95)],.038,'oak')
            for y,z in ((-.23,.43),(.24,.65)):rod('recliner.leg',(x,y,.012),(x,y,z),.037,'oak')
            rail(b,'recliner.arm',[(x,-.11,.43),(x,-.08,.58),(x,.18,.63),(x,.23,.65)],.031,'oak')
        for a,z in [((-.47,.24),(-.19,.47)),((-.19,.47),(.06,.40)),((.06,.40),(.43,.97))]:
            bent_seat(b,'chaise.pad',*a,*z,.86,.074,mat)
    elif n==232:
        cabinet(b,.045,1,mat,w=.995,d=.98)
        box('robe.kick',(0,.02,.025),(.87,.86,.05),DARK)
        for x in (-.162,.162):box('robe.cubby_divider',(x,.01,.52),(.025,.86,.90),mat)
        for z in (.35,.66):box('robe.cubby_shelf',(0,0,z),(.96,.92,.025),mat)
        for x in (-.32,0,.32):box('cubby.label_holder',(x,-.465,.35),(.12,.024,.018),'brass')
    elif n==233:
        lo=p['seat_height_cm']/h;depth=p['seat_depth_cm']/d
        for x in (-.42,.42):box('tier.base_stringer',(x,0,.024),(.035,.91,.047),'cedar')
        for j,(yc,z) in enumerate([(-.5+depth/2,lo),(.48-depth/2,.985)]):
            for x in (-.42,0,.42):
                for y in (yc-depth*.41,yc+depth*.41):box('bench.tier_post',(x,y,z*.48),(.035,.071,z*.96),'cedar')
                box('bench.transverse_bearer',(x,yc,z-.045),(.052,depth,.055),'cedar')
            for k in range(5):box('bench.tier_slat',(0,yc-depth/2+(k+.5)*depth/5,z-.014),(.99,depth*.182,.028),mat,.12)
    elif n==234:
        thick=feature(b,'围栏立条宽',4)
        for s in SIDE:
            for t in SIDE:box('corner.post',(s*.45,t*.45,.50),(thick*1.55/w,thick*1.55/d,1),mat,.07)
        for k in range(3):
            # Front and both returns leave access on the concealed service side.
            for z in (.19,.85):
                if k==0:box('fence.rail',(0,-.45,z),(.854,.045,.067),mat)
                else:box('fence.rail',((1 if k==1 else -1)*.45,0,z),(.045,.92,.067),mat)
            for j in range(7):
                a=(j-3)*.11
                x,y=(a,-.475) if k==0 else ((1 if k==1 else -1)*.475,a)
                box('guard.picket',(x,y,.52),(thick/w,thick/d,.87),mat,.06)
    elif n==235:
        cabinet(b,.05,.99,'oak',w=.98,d=.96);box('case.kick',(0,.02,.03),(.88,.88,.06),DARK)
        for z in (.34,.65):box('inside.shelf',(0,0,z),(.92,.82,.023),'oak')
        for z in (.073,.962):box('door.track',(0,-.442,z),(.92,.071,.031),M)
        overlap=feature(b,'门板交叠量',3)/w
        for j,(x,y) in enumerate([(-.215,-.47),(.215,-.426)]):
            box('sliding.leaf',(x,y,.52),(.46+overlap,.028,.87),mat,.045)
            box('recessed.edge_pull',(x+(-.17 if j==0 else .17),y-.018,.55),(.033,.013,.11),DARK)
    cable(b)


def stabilizers(b,ys=(-.35,.34),width=.87):
    for y in ys:
        b.box('chassis.crossfoot',(0,y,.035),(width,.085,.066),DARK,.12)
        for s in SIDE:b.box('foot.end_cap',(s*width*.46,y,.024),(.097,.108,.048),'rubber',.12)


def rotor(b,name,x,y,z,r_cm,th,mat,open_spokes=False):
    w,d,h=b.dims
    if open_spokes:
        b.torus(name+'.rim',(x,y,z),(th,2*r_cm/d,2*r_cm/h),mat,axis='X',tube=.065)
        for j in range(10):
            a=j*TAU/10
            b.rod(name+'.spoke',(x,y,z),(x,y+r_cm/d*math.cos(a),z+r_cm/h*math.sin(a)),.009,M)
    else:b.cyl(name+'.disc',(x,y,z),(th,2*r_cm/d,2*r_cm/h),mat,'X',30)
    b.cyl(name+'.axle',(x,y,z),(th*1.7,.06,.05),'chrome','X',16)


def stationary_bike(b,n,mat):
    w,d,h=b.dims;rod=b.rod;box=b.box
    stabilizers(b,(-.40,.35),.93)
    crank=(0,-.03,.29);nose=(0,-.32,.50);tail=(0,.32,.085)
    for start,end in [((0,-.40,.06),nose),(nose,crank),(crank,tail),(tail,(0,.18,.61)),((0,.18,.61),crank),((0,.32,.06),tail)]:
        rod('bike.frame_member',start,end,.041,mat)
    if n==238:
        # Upright stationary frame with enclosed drive at the forward axle.
        b.ell('drive.enclosure',(0,-.15,.275),(.38,.51,.33),'graphite')
        rotor(b,'flywheel',0,-.255,.265,20,.20,mat)
    else:
        for x in (-.12,.12):rod('fork.blade',(x,-.32,.49),(x,-.325,.255),.031,mat)
        rotor(b,'studio.flywheel',0,-.325,.25,23,.18,'chrome')
        rod('resistance.screw',(0,-.20,.51),(0,-.28,.42),.027,'graphite')
        b.cyl('resistance.dial',(0,-.20,.53),(.13,.10,.045),'red',segments=18)
        rail(b,'belt.guard',[(.145,-.03,.31),(.145,-.315,.31),(.145,-.315,.22),(.145,-.03,.23)],.018,DARK)
    rod('crank.spindle',(-.205,crank[1],crank[2]),(.205,crank[1],crank[2]),.033,'chrome')
    for s in SIDE:
        y=crank[1]+s*(feature(b,'曲柄中心距',17)/d)*.83
        z=crank[2]-s*.075
        rod('crank.arm',(s*.19,crank[1],crank[2]),(s*.19,y,z),.021,'chrome')
        box('pedal.platform',(s*.28,y,z),(.19,.115,.035),'rubber',.13)
    rod('seat.slider',(0,.17,.55),(0,.21,.75),.029,'chrome')
    b.ell('cycle.saddle',(0,.18,.763),(.38,.23,.089),'black')
    rod('stem.slider',nose,(0,-.36,.887),.034,M)
    rail(b,'bars.cross',[(-.32,-.36,.90),(0,-.36,.885),(.32,-.36,.90)],.024,DARK)
    for x in (-.32,.32):
        rail(b,'bars.grip',[(x,-.36,.90),(x,-.27,.985),(x,-.18,.99)],.032,'rubber')
    if n==238:box('console.display',(0,-.355,.935),(.35,.075,.090),'display',.14)
    else:box('class.bottle_cradle',(0,-.17,.432),(.18,.085,.13),'slate',.10)


def weight_tower(b,x,y,wide,deep,top,mat):
    box=b.box
    for s in SIDE:
        box('stack.frame_post',(x+s*wide*.46,y,top*.5),(wide*.095,deep*.23,top),mat)
    for z in (.045,top-.035):
        box('stack.cross_tie',(x,y,z),(wide,deep*.42,.065),mat)
    for sx in (-.24,.24):
        b.rod('stack.vertical_guide',(x+sx*wide,y, .07),(x+sx*wide,y,top-.055),.013,'chrome')
    for j in range(10):
        box('stack.plate',(x,y,.098+j*top*.045),(wide*.74,deep*.68,top*.038),DARK,.08)
    box('stack.rear_shield',(x,y+deep*.32,top*.47),(wide*.91,deep*.055,top*.88),mat,.08)
    b.rod('stack.selector',(x,y-deep*.30,.29),(x,y-deep*.48,.29),.014,'yellow')


def rack_post(b,x,y,pitch,mat):
    """Extruded rectangular post with true pin bores across its depth."""
    coords=[];indices={};faces=[]
    def vertex(xp,yp,zp):
        key=(round(xp,9),round(yp,9),round(zp,9))
        if key not in indices:
            indices[key]=len(coords);coords.append(key)
        return indices[key]
    width=.059;thick=.065;lo=.02;hi=1.0
    centers=[.24+j*pitch for j in range(int(.70/pitch))]
    for j,zc in enumerate(centers):
        bot=lo if j==0 else zc-pitch/2
        top=hi if j==len(centers)-1 else zc+pitch/2
        angles={k*TAU/12 for k in range(12)}
        for end in (bot,top):
            for sx in SIDE:angles.add(math.atan2(end-zc,sx*width*.5)%TAU)
        rings=[[] for k in range(4)];bound=[]
        for a in sorted(angles):
            ux,uz=math.cos(a),math.sin(a)
            tx=abs(width*.5/ux) if abs(ux)>1e-9 else math.inf
            tz=(top-zc if uz>0 else bot-zc)/uz if abs(uz)>1e-9 else math.inf
            r=min(tx,tz);px,pz=x+r*ux,zc+r*uz
            r=1/math.sqrt((ux/.0095)**2+(uz/.0055)**2)
            ix,iz=x+r*ux,zc+r*uz
            bound.append((px,pz))
            for ring,(cx,cy,cz) in zip(rings,[(px,y-thick/2,pz),(ix,y-thick/2,iz),(ix,y+thick/2,iz),(px,y+thick/2,pz)]):
                ring.append(vertex(cx,cy,cz))
        # Remove coincident rays at vertices before assembling the walls.
        m=len(rings[0])
        for k in range(m):
            k1=(k+1)%m
            for e in range(3):
                face=list(dict.fromkeys([rings[e][k],rings[e][k1],rings[e+1][k1],rings[e+1][k]]))
                if len(face)>=3:faces.append(face)
            p0,p1=bound[k],bound[k1]
            if (abs(p0[0]-p1[0])<1e-8 or (abs(p0[1]-p1[1])<1e-8 and (abs(p0[1]-lo)<1e-8 or abs(p0[1]-hi)<1e-8))):
                face=list(dict.fromkeys([rings[3][k],rings[3][k1],rings[0][k1],rings[0][k]]))
                if len(face)>=3:faces.append(face)
    b.mesh('rack.perforated_post',coords,faces,mat)


def gym(n,b,mat):
    p=b.params;w,d,h=b.dims;box=b.box;rod=b.rod;cyl=b.cyl
    if n==236:
        bw=feature(b,'跑带净宽',52)/w
        box('deck.chassis',(0,0,.104),(.94,.96,.14),'graphite',.13)
        box('belt.running_loop',(0,.034,.183),(bw,.83,.052),'graphite',.10)
        for s in SIDE:
            step=(.95-bw)/2
            box('deck.side_step',(s*(bw/2+step/2),.02,.177),(step,.90,.060),mat,.06)
            for j in range(9):box('step.fluting',(s*(bw/2+step/2),-.31+j*.080,.209),(step*.82,.012,.007),'rubber')
            rod('incline.actuator',(s*.36,-.37,.035),(s*.36,-.29,.139),.033,M)
            rod('handle.stanchion',(s*.405,-.31,.174),(s*.392,-.24,.79),.041,'graphite')
            rail(b,'jogging.handhold',[(s*.392,-.24,.79),(s*.392,-.08,.76),(s*.392,.08,.74)],.039,'rubber')
        box('motor.hood',(0,-.38,.227),(.84,.21,.115),'graphite',.18)
        box('console.bridge',(0,-.23,.823),(.84,.16,.085),'graphite',.12)
        rod('display.neck',(0,-.23,.86),(0,-.25,.94),.045,M)
        box('dashboard.monitor',(0,-.25,.934),(.46,.059,.13),'display',.08)
    elif n==237:
        stabilizers(b,(-.39,.39))
        rod('floor.spine',(0,-.39,.06),(0,.39,.06),.064,'graphite')
        b.ell('flywheel.cover',(0,-.27,.245),(.49,.36,.37),'graphite')
        for s in SIDE:
            y=-.255+s*.068
            rotor(b,'drive.crank',s*.22,-.27,.25,12,.06,'chrome')
            rod('pivot.crankarm',(s*.24,-.27,.25),(s*.24,y,.225),.025,'graphite')
            rail(b,'reciprocating.foot_link',[(s*.24,y,.225),(s*.25,.12,.19),(s*.25,.36,.11)],.028,M)
            box('pedal.footbed',(s*.25,.11,.212),(.28,feature(b,'踏板有效长度',39)/d,.041),mat,.12)
            rail(b,'moving.handle',[(s*.25,y,.225),(s*.35,-.18,.66),(s*.40,-.23,.88),(s*.40,-.16,.98)],.029,'graphite')
        rod('console.mast',(0,-.29,.32),(0,-.18,.79),.041,M)
        box('console',(0,-.17,.804),(.36,.098,.095),'display',.13)
    elif n in (238,239):stationary_bike(b,n,mat)
    elif n==240:
        stabilizers(b,(-.39,.41))
        for x in (-.31,.31):rod('fan.fork',(x,-.39,.06),(x*.55,-.31,.50),.039,'graphite')
        rotor(b,'air_rotor',0,-.31,.51,min(w*.55,h*.38),.33,mat,True)
        for x in (-.15,.15):
            for j in range(10):
                a=TAU*j/10
                rod('impeller.vane',(x,-.31,.51),(x,-.31+.124*math.cos(a),.51+.30*math.sin(a)),.021,'graphite')
        rod('rail.front_leg',(0,-.25,.066),(0,-.15,.294),.054,M)
        rod('rail.rear_leg',(0,.41,.052),(0,.40,.294),.045,M)
        box('seat.slide_rail',(0,.136,.298),(.19,.711,.072),mat)
        box('seat.roller_truck',(0,.17,.35),(.26,.097,.057),M,.12)
        b.ell('rowing.saddle',(0,.17,.408),(.53,.13,.103),'rubber')
        for x in (-.24,.24):
            box('foot.stretcher',(x,-.13,.307),(.27,.13,.052),'rubber',.12)
            box('foot.strap',(x,-.145,.342),(.28,.034,.044),'black')
        rail(b,'rowing.tape',[(0,-.29,.64),(0,-.12,.56),(0,-.085,.51)],.011,'black')
        rod('rowing.handle',(-.28,-.085,.51),(.28,-.085,.51),.032,'rubber')
        rod('monitor.arm',(0,-.31,.69),(0,-.24,.91),.019,M)
        box('monitor.lcd',(0,-.24,.935),(.27,.043,.13),'display')
    elif n==241:
        levels=shelf_heights(b,.20)
        for x in (-.46,.46):
            box('rack.side_foot',(x,.015,.035),(.073,.93,.070),DARK)
            for y in (-.30,.32):rod('rack.side_upright',(x,y,.056),(x,y+.065,.992),.028,M)
        for j,z in enumerate(levels):
            yc=-.22+j*.13
            for y in (yc-.115,yc+.115):box('cradle.beam',(0,y,z),(.94,.041,.055),mat,.07)
            for x in (-.46,.46):box('shelf.end_support',(x,.025,z),(.065,.72,.043),M)
            bays=max(2,int(.90*w/feature(b,'单个哑铃搁位宽',23)))
            for k in range(bays):
                x=(k-(bays-1)/2)*.84/bays
                for y in (yc-.115,yc+.115):box('cradle.rubber_rest',(x,y,z+.03),(.56/bays,.055,.034),'rubber',.13)
    elif n==242:
        grip=feature(b,'单根握把有效长',13)/w
        for row in range(2):
            for j in range(2):
                x=(j-.5)*.49;y=(row-.5)*.49
                hz=.64 if row==0 else .96;z=hz/2
                cyl('dumbbell.knurled_handle',(x,y,z),(grip+.04,.11,.15),'chrome','X',16)
                for s in SIDE:
                    cx=x+s*(grip/2+.052)
                    b.surface('dumbbell.hex_head',(cx,y,z),(.134,.41 if row else .35,hz/math.cos(math.pi/6)),[(0,0),(.80,0),(1,.16),(1,.82),(.80,1),(0,1)],mat,6,'X',False)
    elif n==243:
        stabilizers(b,(-.34,.34),.86)
        box('plate_tree.runner',(0,0,.064),(.124,.76,.09),DARK)
        box('plate_tree.mast',(0,0,.53),(.13,.12,.94),mat)
        for z in (.27,.55,.83):
            for s in SIDE:
                rod('storage.horn',(s*.04,0,z),(s*(.07+feature(b,'挂角有效长',20)/w),0,z+.028),.030,'chrome')
                cyl('plate.bump_stop',(s*.10,0,z+.005),(.062,.14,.088),'rubber','X',14)
        for s in SIDE:rod('mast.gusset',(0,s*.31,.072),(0,0,.30),.030,M)
    elif n in (244,245):
        gx=.42 if n==244 else feature(b,'左右导轨轴距',112)/w*.5
        for s in SIDE:
            box('rack.runner',(s*gx,0,.022),(.092,.99,.044),DARK)
            for y in (-.36,.36):
                if n==244:
                    rack_post(b,s*gx,y,feature(b,'立柱孔列节距',5)/h,mat)
                else:box('rack.upright',(s*gx,y,.51),(.059,.065,.98),mat)
            box('roof.side_tie',(s*gx,0,.973),(.061,.76,.052),mat)
        box('rear.crossbar',(0,.36,.975),(2*gx+.05,.060,.05),mat)
        rod('chin.bar',(-gx,-.36,.97),(gx,-.36,.97),.019,'rubber')
        if n==244:
            for s in SIDE:
                rod('safety.spotter',(s*gx,-.36,.38),(s*gx,.36,.38),.024,'chrome')
                rail(b,'J_cup',[(s*gx,-.36,.66),(s*gx,-.42,.63),(s*gx,-.45,.66)],.020,'black')
        else:
            for s in SIDE:
                rod('vertical.guide_rod',(s*gx,-.22,.048),(s*gx,-.22,.967),.019,'chrome')
                cyl('vertical.runner_sleeve',(s*gx,-.22,.59),(.065,.073,.098),'stainless',segments=16)
                rail(b,'bar.lock_hook',[(s*gx,-.22,.59),(s*gx,-.33,.62),(s*gx,-.35,.59)],.014,'steel')
                for j in range(8):rod('bar.index_pin',(s*gx,-.34,.28+.078*j),(s*gx*.82,-.34,.28+.078*j),.012,M)
            rod('smith.bar',(-.49,-.22,.59),(.49,-.22,.59),.016,'chrome')
            for s in SIDE:rod('plate.sleeve',(s*.33,-.22,.59),(s*.49,-.22,.59),.027,'stainless')
    elif n==246:
        z=p['seat_height_cm']/h;sd=p['seat_depth_cm']/d
        stabilizers(b,(-.36,.35),.88)
        rod('bench.spine',(0,-.36,.074),(0,.35,.074),.047,M)
        for y in (-.30,.02):rod('seat.riser',(0,y,.071),(0,y,z-.077),.043,M)
        bent_seat(b,'seat.pad',-.27-sd/2,z-.016,-.27+sd/2,z-.037,.79,.085,mat)
        length=feature(b,'靠背垫长度',75);rise=(.966-z)*h
        run=math.sqrt(max(1,length**2-rise**2))/d;start=-.27+sd/2
        bent_seat(b,'back.incline_pad',start,z-.04,start+run,.955,.74,.083,mat)
        cyl('back.hinge',(0,start,z-.087),(.68,.049,.073),'chrome','X',16)
        rod('back.prop',(0,.30,.079),(0,start+run*.64,z+(.90-z)*.64),.033,'chrome')
        for j in range(6):box('rack.incline_tooth',(0,.10+j*.045,.14),(.092,.016,.095),DARK)
    else:
        stabilizers(b,(-.39,.39),.92)
        for s in SIDE:box('chassis.side_runner',(s*.39,0,.044),(.061,.85,.060),DARK)
        if n==247:
            for s in SIDE:
                x=s*.38;weight_tower(b,x,.08,.23,.50,.97,mat)
                rod('carriage.guide',(x,-.19,.063),(x,-.19,.934),.022,'chrome')
                box('adjustable.carriage',(x,-.19,.58),(.105,.12,.112),M)
                rr=feature(b,'滑轮直径',10)
                cyl('carriage.pulley',(x,-.25,.58),(.047,rr/d,rr/h),DARK,'X',18)
                rail(b,'cable.path',[(x,.05,.51),(x,.05,.926),(x,-.17,.926),(x,-.25,.59),(x*.77,-.36,.46)],.009,'black')
                rail(b,'D_handle',[(x*.77,-.36,.46),(x*.77-.047,-.38,.40),(x*.77+.047,-.38,.40),(x*.77,-.36,.46)],.016,'rubber')
            box('portal.top_bridge',(0,.11,.97),(.87,.083,.06),M)
        elif n==248:
            weight_tower(b,0,.29,.62,.42,.96,'graphite')
            rail(b,'overhead.cantilever',[(0,.30,.92),(0,.28,.97),(0,-.14,.97)],.038,M)
            cyl('lat.pulley',(0,-.15,.94),(.12,.095,.066),'black','X',18)
            rail(b,'cable.overhead',[(0,.29,.51),(0,.29,.98),(0,-.15,.98),(0,-.17,.818)],.010,'black')
            breadth=feature(b,'拉杆有效宽',90)/w
            rail(b,'lat.bar',[(-breadth/2,-.17,.75),(-.27,-.17,.814),(0,-.17,.817),(.27,-.17,.814),(breadth/2,-.17,.75)],.023,'chrome')
            box('seat.beam',(0,-.17,.092),(.13,.53,.086),M)
            rod('seat.post',(0,-.20,.074),(0,-.20,.245),.05,M)
            box('lat.seat',(0,-.19,.25),(.42,.29,.071),mat,.16)
            rod('thigh.support',(0,-.04,.092),(0,-.04,.35),.034,M)
            for s in SIDE:cyl('thigh.roller',(s*.11,-.04,.35),(.21,.095,.077),PAD,'X',16)
        elif n==249:
            for s in SIDE:
                x=s*.30
                rail(b,'press.mast',[(x,-.37,.08),(x,.30,.91),(x,.37,.08)],.040,M)
                rod('carriage.track',(x,-.32,.12),(x,.25,.90),.024,'chrome')
                rail(b,'sled.arm',[(x,.08,.56),(x,.09,.62),(s*.21,.03,.64)],.036,DARK)
                cyl('sled.guide_bearing',(x,.08,.60),(.092,.06,.072),DARK,'X',14)
            bent_seat(b,'sled.footplate',-.02,.49,.13,.77,feature(b,'踏板有效宽',60)/w,.070,mat)
            bent_seat(b,'seat.pan',-.24,.29,-.05,.31,.49,.076,PAD)
            bent_seat(b,'seat.back',-.45,.64,-.24,.29,.49,.088,PAD)
            for s in SIDE:rail(b,'seat.support',[(s*.23,-.36,.069),(s*.23,-.28,.32),(s*.23,-.05,.27),(s*.23,-.05,.065)],.03,M)
        else:
            weight_tower(b,0,.32,.59,.39,.975,'graphite')
            for s in SIDE:
                x=s*.41
                rail(b,'upper.arm_link',[(0,.32,.952),(x,.19,.952),(x,.17,.77),(s*.35,-.13,.70)],.032,M)
                cyl('pivot.head',(x,.17,.83),(.09,.08,.115),DARK,segments=16)
                box('arm.press_pad',(s*.35,-.13,.634),(.11,.105,feature(b,'扶臂垫长度',28)/h),mat,.17)
                rod('vertical.grip',(s*.35,-.20,.61),(s*.35,-.20,.76),.018,'rubber')
                rod('grip.connector',(s*.35,-.12,.70),(s*.35,-.20,.70),.018,M)
            rod('seat.support',(0,-.16,.07),(0,-.16,.28),.056,M)
            box('chestfly.seat',(0,-.13,.29),(.42,.28,.075),PAD,.17)
            bent_seat(b,'chestfly.back',.015,.31,.125,.71,.39,.086,PAD)
            rod('back.carrier',(0,.20,.07),(0,.12,.60),.041,M)


def build(n,b):
    if not 201<=n<=250:raise ValueError(n)
    material=next(v for k,v in b.params.items() if k.endswith('_ref'))
    if n<=210:medical(n,b,material)
    elif n<=235:salon(n,b,material)
    else:gym(n,b,material)
