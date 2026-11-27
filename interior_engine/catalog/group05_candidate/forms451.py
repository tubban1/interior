"""第五册 B451–500。坐标以宽、深、高归一，Z 向上，前方为 -Y。"""
import math
from math import sin,cos,pi
import random

def rim(b,name,z,w,d,height,mat,t=.075,xy=(0,0)):
    return b.torus(name,(*xy,z),(w,d,height),mat,'Z',t)

def shell(b,name,xy,bottom,dims,profile,mat,seg=32):
    return b.lathe(name,(*xy,bottom+dims[2]/2),dims,profile,mat,seg)

def slab(b,name,x,y,z,w,d,h,mat,bev=.025):
    return b.box(name,(x,y,z),(w,d,h),mat,bev)

def span(b,name,p,q,half,mat):
    return b.rod(name,p,q,half,mat)

def rail_loop(b,name,x,y,z,w,d,thick,mat):
    for s in (-1,1):
        slab(b,name+' transverse',x,y+s*(d-thick)/2,z,w,thick,thick,mat)
        slab(b,name+' side',x+s*(w-thick)/2,y,z,thick,d,thick,mat)

def casing(b,name,x,y,base,w,d,h,mat,t=.04):
    for s in (-1,1):
        slab(b,name+' cheek',x+s*(w-t)/2,y,base+h/2,t,d,h,mat)
    for level in (base+t/2,base+h-t/2):
        slab(b,name+' shelf',x,y,level,w-2*t,d,t,mat)
    slab(b,name+' back',x,y+(d-t)/2,base+h/2,w-2*t,t,h,mat)

def legs(b,name,w,d,lo,hi,wx,dy,mat):
    for x in (-w/2,w/2):
        for y in (-d/2,d/2):
            slab(b,name,x,y,(lo+hi)/2,wx,dy,hi-lo,mat)

def bent(b,name,pts,t,mat):
    for a,c in zip(pts,pts[1:]):
        span(b,name,a,c,t,mat)

def prism(b,name,poly,axis,lo,hi,mat):
    """挤出简单闭合轮廓，保持平整端面。"""
    axes={'x':lambda a,u,v:(a,u,v),'y':lambda a,u,v:(u,a,v),'z':lambda a,u,v:(u,v,a)}
    fn=axes[axis];n=len(poly)
    pts=[fn(a,u,v) for a in (lo,hi) for u,v in poly]
    b.mesh(name,pts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],mat)

def strip(b,name,rows,thickness,mat):
    """两条对应边构成有厚度的弯曲板。"""
    n=len(rows);verts=[(x,y,z-off) for off in (0,thickness) for row in rows for x,y,z in row]
    faces=[]
    for j in range(n-1):
        a=2*j
        faces.extend([(a,a+1,a+3,a+2),(a+2+2*n,a+3+2*n,a+1+2*n,a+2*n),(a,a+2,a+2+2*n,a+2*n),(a+1,a+1+2*n,a+3+2*n,a+3)])
    faces.extend([(0,2*n,2*n+1,1),(2*n-2,2*n-1,4*n-1,4*n-2)])
    return b.mesh(name,verts,faces,mat)

def foliage(b,name,leaves,mat):
    """成组有折脊、收尖的双面叶片，每叶封闭 8 个面。"""
    verts=[];faces=[]
    for x,y,z,lx,ly,lz,width in leaves:
        length=max(.001,math.hypot(lx,ly))
        nx,ny=-ly/length*width,lx/length*width
        j=len(verts);verts.extend([(x,y,z),(x+lx*.46+nx,y+ly*.46+ny,z+lz*.58),(x+lx,y+ly,z+lz),(x+lx*.46-nx,y+ly*.46-ny,z+lz*.58),(x+lx*.51,y+ly*.51,z+lz*.60+.009),(x+lx*.51,y+ly*.51,z+lz*.59-.004)])
        faces.extend(tuple(j+v for v in f) for f in [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
    if verts:b.mesh(name,verts,faces,mat)

def tree(b,base,top,rx,ry,count,mat='leaf',seed=1):
    rng=random.Random(seed);branches=12 if count<190 else 18
    span(b,'tapered principal stem',(0,0,base),(.012,0,top-.10),.025,'bark')
    leaves=[[],[]]
    for j in range(branches):
        u=j/max(1,branches-1);ang=j*2.39996
        z=base+(top-base)*(.25+.61*u)
        length=math.sin(pi*(.16+.73*u))**.8
        x,y=rx*cos(ang)*length,ry*sin(ang)*length
        tip=(x,y,min(top-.06,z+(top-base)*.16))
        elbow=(x*.49,y*.49,z+.065)
        bent(b,'ascending bough',[(.012*u,0,z-.06),elbow,tip],.013,'bark')
        for k in range(3):
            f=.4+.24*k
            sx,sy=x*f,y*f
            sz=z+.065*f
            ab=ang+(-1 if k%2 else 1)*.8
            end=(sx+.12*rx*cos(ab),sy+.12*ry*sin(ab),sz+.08)
            span(b,'leaf-bearing twig',(sx,sy,sz),end,.006,'bark')
        for k in range(count//branches+(j<count%branches)):
            f=(k+1)/(count//branches+2);side=(-1)**k
            a=ang+side*(.60+rng.random()*.68)
            x0=elbow[0]*(1-f)+tip[0]*f;y0=elbow[1]*(1-f)+tip[1]*f;z0=elbow[2]*(1-f)+tip[2]*f
            leaves[(k+j)%2].append((x0,y0,z0,cos(a)*rx*.45,sin(a)*ry*.45,.047+rng.random()*.06,.035))
    foliage(b,'sunlit blades',leaves[0],mat);foliage(b,'shaded blades',leaves[1],'leaf_dark')

def pot(b,w,d,h,mat,base=0,xy=(0,0)):
    shell(b,'tapered ceramic planter',xy,base,(w,d,h),[(0,0),(.72,0),(.79,.10),(.94,.86),(1,.90),(1,.99),(.88,1),(.85,.86),(.65,.13),(0,.13)],mat)
    b.cyl('growing medium',(*xy,base+.87*h),(w*.86,d*.86,h*.05),'soil','Z',24)

def polyline_curve(b, name, pts, rad, mat):
    bent(b,name,pts,rad,mat)

def build(n,b):
    p=b.params;w,d,h=b.dims
    material=next((p[k] for k in ('primary_material_ref','pot_finish_ref','surface_finish_ref','fabric_ref') if k in p),b.layout.get('material',{}).get('proposed_default','steel'))
    box=b.box;ell=b.ell;rod=b.rod;cyl=b.cyl
    if n==451:
        shell(b,'spa outer bladder',(0,0),0,(1,1,.98),[(0,0),(.92,0),(1,.11),(1,.84),(.98,.95),(.89,1),(.78,.94),(.755,.80),(.72,.20),(0,.16)],material,48)
        for z in (.22,.46,.69):rim(b,'welded tube seam',z,.999,.999,.019,'gray',.014)
        rim(b,'inflatable rolled top',.93,.99,.99,.14,material,.12)
        z=.16+p.get('water_depth_cm',48)/h
        cyl('water plane',(0,0,min(.85,z)),(.78,.78,.015),'water','Z',48)
        cyl('air valve',(0,-.49,.30),(.069,.046,.13),'gray','Y',18)
    elif n==452:
        shell(b,'buried irrigation body',(0,0),0,(1,1,.72),[(0,0),(.53,0),(.53,.12),(.75,.17),(.75,.83),(1,.86),(1,.97),(.88,1),(.55,1),(.55,.2),(0,.2)],material)
        cyl('water inlet boss',(0,0,.07),(.64,.64,.14),'black','Z',20)
        shell(b,'guide bushing',(0,0),.65,(.82,.82,.068),[(.48,0),(1,0),(1,.93),(.49,1),(.48,0)],'rubber',20)
        cyl('spring loaded riser',(0,0,.76),(.44,.44,.39),'black','Z',24)
        cyl('adjustable nozzle',(0,0,.955),(.65,.65,.09),material,'Z',24)
        slab(b,'spray aperture',0,-.30,.95,.20,.04,.03,'black')
        for j in range(10):
            a=j*2*pi/10;slab(b,'grip rib',.36*cos(a),.36*sin(a),.42,.055,.055,.42,'graphite')
    elif n==453:
        for x in (-.43,.43):
            bent(b,'reclining side frame',[(x,-.48,.29),(x,-.24,.35),(x,.12,.37),(x,.45,.97)],.028,'aluminium')
            bent(b,'folding foot',[(x,-.36,.30),(x,-.32,.035),(x,.32,.035),(x,.22,.53)],.025,'aluminium')
            span(b,'notched back support',(x,.34,.08),(x,.34,.77),.020,'steel')
        for y,z in ((-.47,.30),(.105,.39),(.45,.98)):
            span(b,'cross member',(-.43,y,z),(.43,y,z),.027,'aluminium')
        strip(b,'stretched foot sling',[((-.426,-.47,.31),(.426,-.47,.31)),((-.426,-.22,.34),(.426,-.22,.34)),((-.426,.11,.40),(.426,.11,.40))],.019,material)
        strip(b,'inclined back sling',[((-.426,.11,.40),(.426,.11,.40)),((-.426,.29,.67),(.426,.29,.67)),((-.426,.45,.98),(.426,.45,.98))],.022,material)
    elif n==454:
        legs(b,'free standing column',.88,.85,.01,.94,.036,.045,'wood')
        for sx in (-.44,.44):
            for sy in (-.425,.425):slab(b,'anchor shoe',sx,sy,.022,.078,.092,.044,'metal')
        rail_loop(b,'perimeter header',0,0,.94,.94,.93,.044,'wood')
        for j in range(9):
            x=-.43+j*.1075
            slab(b,'roof batten',x,0,.96,.03,.92,.045,'wood')
        rows=[((-.50,-.5+j/10,.998-.058*sin(pi*j/10)),(.5,-.5+j/10,.998-.058*sin(pi*j/10))) for j in range(11)]
        strip(b,'tensioned canopy',rows,.012,material)
    elif n==455:
        slab(b,'channel invert',0,0,.10,1,1,.14,'concrete')
        for y in (-.46,.46):slab(b,'channel wall',0,y,.50,1,.08,.88,'concrete')
        for y in (-.38,.38):slab(b,'grate bearer',0,y,.89,1,.09,.10,'steel')
        for j in range(27):slab(b,'removable grate rib',-.485+j*.0373,0,.957,.023,.94,.086,material)
        cyl('outlet socket',(.46,0,.40),(.08,.48,.52),'black','X',24)
    elif n==456:
        box('wall head cassette',(0,0,.955),(1,.80,.09),'anodized_aluminium',.08)
        cyl('wound upper barrel',(0,-.02,.90),(.945,.68,.065),'silver','X',20)
        for x in (-.485,.485):slab(b,'edge guide',x,.1,.46,.030,.36,.87,'aluminium')
        slab(b,'roller textile',0,-.04,.454,.956,.075,.85,material)
        slab(b,'weighted bottom rail',0,-.04,.031,.974,.44,.052,'metal')
        for j in range(16):slab(b,'weave edge seam',-.462+j*.061,-.082,.45,.002,.015,.83,'woven')
    elif n==457:
        box('rectangular moulded tank',(0,0,.46),(.94,.92,.88),material,.11)
        for z in (.15,.40,.64):rail_loop(b,'strengthening moulding',0,0,z,.97,.94,.031,material)
        cyl('inspection collar',(-.16,.05,.91),(.34,.49,.075),'graphite','Z',28)
        cyl('threaded access lid',(-.16,.05,.962),(.36,.52,.045),'graphite','Z',28)
        for x,z in ((.27,.17),(-.27,.81)):cyl('hose port',(x,-.465,z),(.097,.09,.073),'brass','Y',16)
        slab(b,'service tap handle',.27,-.48,.23,.17,.045,.026,'red')
    elif n==458:
        floor=[((-.5,-.42,.21),(-.5,.42,.21)),((.5,-.42,.10),(.5,.42,.10))]
        strip(b,'graded invert',floor,.085,material)
        for y in (-.46,.46):slab(b,'canal side',0,y,.5,1,.08,1,material)
        depth=p['water_depth_cm']/h
        strip(b,'flowing water top',[((-.5,-.421,.21+depth),(-.5,.421,.21+depth)),((.5,-.421,.1+depth),(.5,.421,.1+depth))],.014,'water')
        for j in range(1,5):
            for y in (-.46,.46):slab(b,'coping joint',-.50+j*.20,y,.997,.003,.077,.006,'slate')
    elif n==459:
        box('timer weather case',(0,0,.50),(.86,.80,.57),material,.12)
        for z in (.12,.87):
            cyl('threaded hose union',(0,0,z),(.56,.70,.23),'graphite','Z',18)
            rim(b,'union grip collar',z,.61,.74,.13,'black',.12)
        cyl('dial bezel',(0,-.405,.53),(.65,.12,.38),'graphite','Y',24)
        cyl('selector knob',(0,-.475,.53),(.31,.12,.18),'gray','Y',20)
        for j in range(10):
            a=j*2*pi/10;slab(b,'printed index',.265*cos(a),-.47,.53+.147*sin(a),.026,.018,.016,'white')
        slab(b,'battery access latch',.28,.38,.34,.13,.06,.06,'black')
    elif n==460:
        shell(b,'catch basin',(0,-.15),0,(1,.69,.32),[(0,0),(.8,0),(1,.70),(.99,1),(.85,1),(.82,.62),(0,.32)],'stone',26)
        cyl('basin water',(0,-.15,.21),(.84,.58,.017),'water','Z',32)
        rng=random.Random(460)
        for layer,(z,y,ww,dd,hh) in enumerate([(.23,.10,.75,.49,.35),(.44,.22,.72,.45,.36),(.66,.30,.63,.38,.36),(.84,.30,.55,.34,.32)]):
            for s in (-1,1):
                profile=[(.74,0),(1,.22),(.98,.64),(.74,.94),(.37,1),(0,1)]
                shell(b,'weathered ledge',(s*ww*.22,y+rng.uniform(-.02,.02)),z-hh/2,(ww*.67,dd,hh),[(0,0)]+profile,material,7)
        strip(b,'falling water ribbon',[((-.13,.24,.98),(.13,.24,.98)),((-.14,.11,.92),(.13,.11,.92)),((-.13,.03,.68),(.12,.03,.68)),((-.14,-.02,.62),(.15,-.02,.62)),((-.12,-.13,.22),(.14,-.13,.22))],.015,'water')
    elif n==461:
        casing(b,'weather shelter',0,0,.015,.97,.91,.91,material,.045)
        for x in (-.473,.473):
            for k in range(7):slab(b,'wall batten',x,-.4+.13*k,.47,.026,.047,.85,material)
        strip(b,'sloping roof',[((-.5,-.5,.99),(.5,-.5,.99)),((-.5,.5,.94),(.5,.5,.94))],.04,'metal')
        box('single wheelie bin',(0,0,.35),(.68,.66,.57),'forest',.13)
        box('hinged bin lid',(0,-.02,.651),(.71,.69,.052),'dark_molded_polymer',.095)
        slab(b,'bin pull grip',0,-.32,.61,.24,.08,.053,'black')
        for x in (-.32,.32):cyl('transport wheel',(x,.225,.105),(.065,.15,.13),'rubber','X',18)
    elif n==462:
        # Arched annulus with a continuous curved head and a thin mirror backing.
        def arch(rx,base,cy,rz):
            return [(-rx,base),(rx,base)]+[(rx*cos(j*pi/26),cy+rz*sin(j*pi/26)) for j in range(27)]
        frame=p['frame_width_cm'];ox=.50
        outer=arch(ox,0,.67,.33);inner=arch(ox-frame/w,frame/h,.67,.33-frame/h)
        verts=[(x,y,z) for y in (-.5,.39) for poly in (outer,inner) for x,z in poly];m=len(outer);faces=[]
        for j in range(m):
            k=(j+1)%m
            faces.extend([(j,k,m+k,m+j),(2*m+j,3*m+j,3*m+k,2*m+k),(j,2*m+j,2*m+k,k),(m+j,m+k,3*m+k,3*m+j)])
        b.mesh('arched routed frame',verts,faces,material)
        prism(b,'silvered mirror',inner,'y',-.32,.12,'mirror')
        prism(b,'rear panel',outer,'y',.29,.41,'wood')
        for x in (-.31,.31):slab(b,'hanging bracket',x,.45,.70,.09,.10,.075,'metal')
    elif n==463:
        thickness=p['frame_width_cm']/w
        outer=1-2*thickness
        b.surface('circular picture moulding',(0,-.18,.53),(1,.38,.94),[(outer,0),(1,.13),(1,.60),(.96,.89),(outer,1),(outer,0)],material,48,'Y',True)
        cyl('print backing',(0,-.08,.53),(.96,.08,.90),'paper','Y',48)
        cyl('artwork medallion',(0,-.13,.52),(.53,.024,.49),'sage','Y',36)
        # A stand touching the rear panel flares to a second support line.
        bent(b,'fold out easel',[(-.12,-.04,.60),(-.13,.40,.035),(.13,.40,.035),(.12,-.04,.60)],.035,'wood')
        for x in (-.21,.21):slab(b,'frame foot',x,-.14,.043,.13,.28,.086,'wood')
    elif n in (464,465,466,467):
        if n==464:
            casing(b,'open nightstand',0,.005,.13,.96,.96,.87,material,.057)
            legs(b,'recessed shoe',.76,.70,.005,.16,.080,.093,'wood')
            slab(b,'intermediate shelf',0,0,.54,.865,.92,.042,material)
        elif n==465:
            casing(b,'storage compartment',0,.015,.19,.95,.89,.70,'walnut',.053)
            legs(b,'splayed block foot',.78,.72,.0,.23,.07,.09,'wood')
            slab(b,'liftable lid',0,-.025,.958,1,.95,.082,material)
            for x in (-.37,.37):
                for y in (-.04,.15):
                    span(b,'four bar linkage',(x,y,.70),(x,y-.09,.932),.027,'steel')
                    cyl('link pivot',(x,y,.70),(.032,.067,.067),'steel','X',12)
                slab(b,'mechanism base plate',x,.02,.68,.073,.34,.058,'steel')
            slab(b,'recessed front finger pull',0,-.45,.848,.35,.045,.043,'graphite')
        elif n==466:
            legs(b,'tapered console leg',.87,.76,0,.85,.057,.10,'wood')
            casing(b,'console apron',0,0,.74,.945,.87,.20,'wood',.034)
            slab(b,'drawer face',0,-.449,.842,.88,.046,.151,material)
            for x in (-.095,.095):span(b,'handle standoff',(x,-.47,.847),(x,-.492,.847),.013,'brass')
            span(b,'drawer pull',(-.105,-.49,.847),(.105,-.49,.847),.018,'brass')
            slab(b,'overhanging console top',0,.0,.968,1,1,.064,'wood')
        else:
            legs(b,'side table leg',.84,.78,0,.91,.074,.088,'wood')
            rail_loop(b,'apron',0,0,.88,.90,.86,.08,'wood')
            slab(b,'rectangular top',0,0,.957,1,1,.086,material)
    elif n==468:
        rng=random.Random(468);leaves=[];heads=[]
        for j in range(9):
            a=j*2.39996;r=.12+.22*((j+2)%4)/3;z=.76+.14*rng.random()
            x,y=r*cos(a),r*sin(a)
            pts=[(-x*.20,-y*.18,.012),(x*.04,y*.04,.26),(x*.42,y*.42,.60),(x,y,z)]
            bent(b,'cut stem',pts,.012,'green')
            for f in (.46,.69):
                # Start every blade on the centreline of its supporting stem.
                q0,q1=(pts[1],pts[2]) if f<.6 else (pts[2],pts[3])
                t=(f-q0[2])/(q1[2]-q0[2]);u=q0[0]+t*(q1[0]-q0[0]);v=q0[1]+t*(q1[1]-q0[1]);ang=a+1.3
                leaves.append((u,v,f,.18*cos(ang),.18*sin(ang),.12,.041))
            for k in range(5):
                theta=k*2*pi/5
                b.surface('flower petal',(x+.057*cos(theta),y+.057*sin(theta),z+.021),(.13,.13,.075),[(0,0),(.81,.25),(1,.65),(.72,.9),(0,1)],'rose' if j%2 else 'ivory',9,'Z',True)
            cyl('flower centre',(x,y,z+.048),(.075,.08,.045),'ochre','Z',12)
        foliage(b,'paired lanceolate leaves',leaves,material)
        for z in (.245,.264):rim(b,'twine binding',z,.030,.030,.017,'tan',.22)
    elif n==469:
        pw=p['pot_diameter_cm']/w
        pot(b,pw,p['pot_diameter_cm']/d,.255,material)
        tree(b,.215,.98,min(.40,p['canopy_width_cm']/w*.43),.39,p.get('leaf_count',150),'leaf',469)
    elif n==470:
        def square(radius,z):return [(-radius,-radius,z),(radius,-radius,z),(radius,radius,z),(-radius,radius,z)]
        rings=[square(.07,0),square(.39,0),square(.50,.96),square(.50,1),square(.50-2/w,1),square(.35,.095),square(.07,.095)]
        faces=[];vs=[v for row in rings for v in row]
        for i in range(len(rings)):
            for j in range(4):
                a=4*i+j;next_ring=4*((i+1)%len(rings));k=(j+1)%4
                faces.append((a,4*i+k,next_ring+k,next_ring+j))
        b.mesh('tapered square vessel with drain',vs,faces,material)
        for side in (-1,1):
            slab(b,'raised ceramic foot strip',side*.267,0,.006,.08,.65,.019,material)
    elif n==471:
        cyl('stepped display plinth',(0,0,.072),(.98,.98,.14),'walnut','Z',40)
        cyl('planting soil',(0,0,.156),(.81,.81,.083),'soil','Z',32)
        shell(b,'open bottom cloche',(0,0),.12,(.90,.90,.81),[(.96,0),(1,.04),(1,.53),(.95,.69),(.77,.86),(.41,.97),(0,1),(0,.983),(.40,.94),(.74,.835),(.92,.66),(.965,.52),(.965,.032),(.94,.018),(.96,0)],material,40)
        ell('glass finial',(0,0,.948),(.14,.14,.104),material)
        tree(b,.185,.68,.22,.22,p.get('leaf_count',24),'moss',471)
        for j in range(5):
            a=j*2*pi/5;ell('terrarium pebble',(.25*cos(a),.25*sin(a),.18),(.12,.12,.08),'stone')
    elif n==472:
        pot(b,.56,.56,.25,material)
        rng=random.Random(472)
        span(b,'standard trunk',(0,0,.204),(0,0,.74),.029,'bark')
        rxy=p['canopy_cm']/w*.5;rz=.254
        crown_count=p.get('leaf_count',160);leaves=[[],[]]
        for j in range(22):
            u=-1+2*(j+.5)/22;a=j*2.39996;rho=math.sqrt(1-u*u)
            end=(rxy*.85*rho*cos(a),rxy*.85*rho*sin(a),.74+rz*.85*u)
            span(b,'pruned crown scaffold',(0,0,.72),end,.013,'bark')
            b.surface('compact foliage cluster',end,(.19,.19,.103),[(0,0),(.85,.21),(1,.48),(.81,.78),(0,1)],'moss' if j%2 else 'green',8,'Z',True)
            for k in range(crown_count//22+(j<crown_count%22)):
                az=a+rng.uniform(-1,1)
                leaves[j%2].append((*end,.095*cos(az),.095*sin(az),.025+rng.uniform(-.04,.05),.022))
        foliage(b,'crown surface leaves',leaves[0],'leaf');foliage(b,'crown surface highlights',leaves[1],'light_leaf')
    elif n==473:
        for j in range(5):
            a=j*2*pi/5
            span(b,'root flare',(.13*cos(a),.13*sin(a),.003),(0,0,.075),.024,'bark')
        tree(b,.012,.97,p['canopy_cm']/w*.42,.43,p.get('leaf_count',240),material,473)
    elif n==474:
        for j in range(7):
            x=(j-3)/6
            span(b,'fan upright',(x*.13,0,.007),(x,.0,.97-abs(x)*.09),p.get('design',3.5)/w*.55,material)
        for z in (.27,.48,.71,.90):
            reach=.065+.465*z
            slab(b,'horizontal tie',0,-.10,z,2*reach,.27,.025,material)
    elif n==475:
        mouth=8.5/w
        shell(b,'hollow glazed vessel',(0,0),0,(1,1,1),[(0,0),(.57,0),(.68,.08),(.98,.36),(1,.5),(.88,.64),(.55,.77),(mouth,.87),(mouth,.965),(mouth+.074,1),(mouth-.045,1),(mouth-.065,.92),(.49,.78),(.78,.64),(.91,.53),(.91,.38),(.59,.12),(0,.1)],material,48)
        rim(b,'glazed foot ring',.008,.59,.59,.022,material,.09)
    elif n==476:
        for x in (-.38,.38):slab(b,'mounting rail',x,.43,.50,.062,.10,1,'steel')
        leaves=[[],[]];rng=random.Random(476)
        for row in range(5):
            z=.04+row*.19
            for col in range(4):
                x=-.375+col*.25
                box('modular planting trough',(x,.12,z+.049),(.245,.58,.098),material,.05)
                slab(b,'exposed planting medium',x,.04,z+.103,.229,.46,.014,'soil')
                for j in range(5+(row+col)%2):
                    a=j*2.39996+rng.random()
                    leaves[(row+col+j)%2].append((x,.04,z+.102,.094*cos(a),-.27+.12*sin(a),.092+rng.random()*.052,.046))
            span(b,'irrigation manifold',(-.46,.344,z+.064),(.46,.344,z+.064),.011,'black')
        foliage(b,'planter vines',leaves[0],'leaf');foliage(b,'new shoots',leaves[1],'light_leaf')
    elif n==477:
        slab(b,'under book tongue',0,0,.037,1,1,.068,material)
        slab(b,'vertical restraint',-.455,0,.51,.083,.95,.98,material)
        for y in (-.3,.3):
            prism(b,'folded corner gusset',[(-.423,.06),(-.423,.36),(-.19,.06)],'y',y-.025,y+.025,material)
    elif n==478:
        for s in (-1,1):
            rows=[]
            for j in range(13):
                t=j/12;x=s*(.025+.475*t);z=.38+.42*sin(pi*t)**.7+.07*t
                rows.append(((x,-.49,z),(x,.49,z)))
            strip(b,'bound page block',rows,.29,'paper')
            for layer in range(3):
                strip(b,'curved sheet',[[ (x,y,z+.018*layer) for x,y,z in pair] for pair in rows],.010,material)
            slab(b,'cloth cover board',s*.255,0,.068,.491,1,.095,'navy')
        cyl('rounded book spine',(0,0,.24),(.104,1,.44),'navy','Y',24)
    elif n==479:
        slab(b,'mantel foot',0,0,.075,1,1,.15,material,.095)
        outline=[(-.43,.12),(.43,.12),(.43,.58)]+[(.43*cos(j*pi/22),.58+.40*sin(j*pi/22)) for j in range(1,23)]
        prism(b,'arched clock case',outline,'y',-.36,.36,material)
        cyl('dial bezel',(0,-.369,.59),(.67,.15,.68),'brass','Y',36)
        cyl('ivory dial',(0,-.443,.59),(.59,.02,.605),'ivory','Y',36)
        for j in range(12):
            a=j*2*pi/12
            span(b,'hour baton',(.25*sin(a),-.454,.59+.25*cos(a)),(.265*sin(a),-.454,.59+.27*cos(a)),.012,'black')
        bent(b,'clock hands',[(-.118,-.467,.695),(0,-.466,.59),(.15,-.466,.738)],.015,'graphite')
        cyl('winding knob',(0,.40,.58),(.13,.14,.16),'brass','Y',20)
    elif n==480:
        casing(b,'upright piano case',0,.15,.05,.98,.63,.92,material,.05)
        slab(b,'front soundboard',0,-.158,.64,.91,.045,.60,material)
        slab(b,'keyboard shelf',0,-.27,.49,.97,.44,.078,material)
        for x in (-.45,.45):
            slab(b,'keyboard cheek',x,-.27,.55,.079,.46,.13,material)
            slab(b,'front support',x,-.408,.263,.050,.071,.49,material)
        white=.827/52
        for j in range(52):
            x=-.4135+(j+.5)*white
            slab(b,'ivory key',x,-.29,.550,white*.97,.36,.027,'ivory',.012)
            if j<51 and j%7 not in (1,4):
                slab(b,'ebony accidental',x+white/2,-.206,.573,white*.67,.23,.027,'black',.012)
        slab(b,'removable music ledge',0,-.185,.673,.52,.11,.027,material)
        slab(b,'pedal board',0,-.02,.065,.61,.44,.09,material)
        for x in (-.075,0,.075):slab(b,'brass pedal',x,-.260,.09,.041,.19,.03,'brass',.14)
    elif n==481:
        slab(b,'pedestal',0,0,.063,.80,.86,.126,'stone',.10)
        # Twist a thick asymmetric annulus; the off-axis aperture is open through the sculpture.
        verts=[];segments=44;sides=10
        for j in range(segments):
            a=j*2*pi/segments
            cx=.30*cos(a)+.065*sin(2*a);cz=.553+.38*sin(a);cy=.19*sin(2*a)
            thickness=.096+.036*(1-sin(a))
            for k in range(sides):
                ang=k*2*pi/sides
                verts.append((cx+thickness*cos(ang)*cos(a),cy+.24*sin(ang),cz+.088*cos(ang)*sin(a)))
        faces=[(j*sides+k,j*sides+(k+1)%sides,((j+1)%segments)*sides+(k+1)%sides,((j+1)%segments)*sides+k) for j in range(segments) for k in range(sides)]
        obj=b.mesh('twisted pierced sculpture',verts,faces,material)
        for f in obj.data.polygons:f.use_smooth=True
    elif n==482:
        box('feed bed',(0,0,.115),(.99,.90,.225),material,.09)
        prism(b,'cast sewing arm',[(-.39,.96),(.36,.96),(.45,.85),(.44,.20),(.17,.20),(.17,.64),(-.27,.65),(-.28,.47),(-.42,.47),(-.45,.84)],'y',-.21,.22,material)
        cyl('hand wheel',(.451,.01,.785),(.091,.69,.33),'gray','X',24)
        span(b,'needle bar',(-.34,-.037,.49),(-.34,-.037,.24),.012,'chrome')
        slab(b,'presser foot',-.34,-.06,.245,.071,.19,.023,'metal')
        slab(b,'throat plate',-.34,0,.229,.16,.27,.012,'steel')
        cyl('spool pin',(.17,.03,.968),(.025,.041,.064),'steel','Z',12)
        for j in range(3):cyl('tension selector',(.27,-.23,.53+j*.11),(.078,.065,.09),'ivory','Y',16)
    elif n==483:
        shell(b,'drip tray',(0,0),0,(1,1,.10),[(0,0),(.90,0),(1,.30),(.99,1),(.89,1),(.86,.47),(0,.47)],material)
        rim(b,'umbrella collar',.966,.98,.98,.055,material,.09)
        rim(b,'mid-height retaining hoop',.48,.96,.96,.033,material,.08)
        for j in range(6):
            a=j*pi/3;x=.453*cos(a);y=.453*sin(a)
            span(b,'upright retainer',(x,y,.065),(x,y,.971),.023,material)
    elif n==484:
        # Complementary tab and socket outlines shared by adjacent tiles.
        for ix in range(3):
            for iy in range(3):
                x0=-.475+ix*.32;y0=-.475+iy*.32;s=.32
                corners=[(x0,y0),(x0+s,y0),(x0+s,y0+s),(x0,y0+s)]
                poly=[]
                for side in range(4):
                    a=corners[side];c=corners[(side+1)%4];dx=c[0]-a[0];dy=c[1]-a[1]
                    internal=([iy>0,ix<2,iy<2,ix>0][side])
                    sign=1 if side in (1,2) else -1
                    steps=[(0,0),(.31,0),(.31,.042),(.255,.054),(.255,.105),(.65,.105),(.65,.054),(.60,.042),(.60,0)] if internal else [(0,0)]
                    # Opposite edges traverse the pattern backwards for a mating joint.
                    if internal and side in (0,3):steps=[(1-u,q) for u,q in reversed(steps[1:])];steps.insert(0,(0,0))
                    for u,q in steps:poly.append((a[0]+dx*u+dy*q*sign,a[1]+dy*u-dx*q*sign))
                prism(b,'interlocking foam tile',poly,'z',0,.95,[material,'sage','ochre'][(ix+iy)%3])
    elif n==485:
        slab(b,'raised play deck',0,0,.045,.96,.96,.09,'wood')
        legs(b,'house corner posts',.82,.80,.07,.76,.062,.063,'wood')
        for x in (-.43,.43):
            for z,hh in ((.25,.37),(.667,.125)):slab(b,'side siding',x,0,z,.053,.81,hh,material)
            for y in (-.297,.297):slab(b,'window jamb panels',x,y,.515,.053,.22,.30,material)
            slab(b,'window sill',x,0,.437,.076,.41,.035,'wood')
        for x in (-.324,.324):slab(b,'front entry jamb',x,-.41,.40,.224,.054,.65,material)
        slab(b,'door lintel',0,-.41,.71,.86,.054,.095,'wood')
        slab(b,'rear wall',0,.41,.414,.865,.05,.67,material)
        for y in (-.41,.41):prism(b,'gable face',[(-.45,.74),(0,.965),(.45,.74)],'y',y-.025,y+.025,material)
        for side in (-1,1):
            strip(b,'overhanging pitched roof',[[(-.005,-.5,.995),(-.005,.5,.995)],[(side*.5,-.5,.75),(side*.5,.5,.75)]],.04,'cedar')
    elif n==486:
        # Hinged panels fold on alternating corner pins. Narrow inserts avoid side-to-side overlap.
        edges=[((-.47,-.47),(.47,-.47)),((.47,-.47),(.47,.47)),((.47,.47),(-.47,.47)),((-.47,.47),(-.47,-.47))]
        for a,c in edges:
            for z in (.074,.930):span(b,'rounded frame rail',(*a,z),(*c,z),.042,material)
            for j in range(1,8):
                u=j/8;x=a[0]+(c[0]-a[0])*u;y=a[1]+(c[1]-a[1])*u
                span(b,'fence spindle',(x,y,.09),(x,y,.92),.019,material)
            cyl('hinge upright',(*a,.49),(.062,.075,.94),'gray','Z',18)
            cyl('locking cap',(*a,.965),(.091,.098,.066),material,'Z',18)
            cyl('non slip foot',(*a,.034),(.095,.11,.068),'rubber','Z',16)
    elif n==487:
        slab(b,'liner',0,0,.08,.93,.91,.14,'graphite')
        for x in (-.468,.468):slab(b,'side beam',x,0,.49,.062,.97,.92,material)
        for y in (-.462,.462):slab(b,'end beam',0,y,.49,.88,.072,.92,material)
        for x in (-.46,.46):slab(b,'rounded sitting lip',x,0,.968,.082,1,.064,material,.12)
        for y in (-.46,.46):slab(b,'rounded sitting lip',0,y,.968,.84,.080,.064,material,.12)
        slab(b,'sand fill',0,0,.375,.89,.87,.53,'sand',.07)
    elif n==488:
        # Platform and curved chute share a tangent at the entry.
        slab(b,'landing',0,.265,.74,.72,.30,.055,'wood')
        legs(b,'platform support',.58,.18,.01,.73,.06,.034,'aluminium')
        for x in (-.342,.342):
            bent(b,'platform guard',[(x,.38,.745),(x,.38,.97),(x,.12,.97),(x,.12,.79)],.019,'metal')
            span(b,'ladder stringer',(x,.49,.025),(x,.37,.74),.024,'metal')
        for j in range(1,7):
            u=j/7;y=.49-.12*u;z=.025+.715*u
            span(b,'ladder tread',(-.342,y,z),(.342,y,z),.028,'metal')
        rows=[]
        for j in range(21):
            t=j/20;y=.13-.62*t;z=.762-.68*(3*t*t-2*t**3)
            rows.append(((-.28,y,z),(.28,y,z)))
        strip(b,'curved slide bed',rows,.027,material)
        for s in (-1,1):
            strip(b,'integral slide rim',[( (s*.278,pair[0][1],pair[0][2]),(s*.32,pair[0][1],pair[0][2]+.068)) for pair in rows],.026,material)
        for x in (-.22,.22):slab(b,'low chute shoe',x,-.44,.043,.09,.09,.085,'rubber')
    elif n==489:
        for x in (-.45,.45):
            for y in (-.46,.46):
                span(b,'A frame leg',(x,y,.016),(x,0,.958),.026,'cedar')
                slab(b,'foot mounting pad',x,y,.025,.075,.077,.05,'metal')
            span(b,'end tie',(x,-.293,.36),(x,.293,.36),.025,'cedar')
        span(b,'horizontal swing beam',(-.5,0,.965),(.5,0,.965),.034,'cedar')
        for x in (-.12,.12):
            cyl('hanger eye',(x,0,.944),(.035,.046,.066),'steel','Y',16)
            for y in (-.063,.063):span(b,'paired chain leg',(x,0,.924),(x,y,.287),.011,'metal')
        box('single swing seat',(0,0,.274),(.285,.186,.041),material,.17)
    elif n==490:
        rim(b,'tubular circular frame',.875,1,1,.10,'steel',.032)
        for j in range(6):
            a=j*pi/3;da=.16
            points=[(.473*cos(a-da),.473*sin(a-da),.875),(.473*cos(a-da),.473*sin(a-da),.048),(.473*cos(a+da),.473*sin(a+da),.048),(.473*cos(a+da),.473*sin(a+da),.875)]
            bent(b,'u stand',points,.033,'metal')
        cyl('woven jump bed',(0,0,.88),(.796,.796,.029),material,'Z',60)
        for j in range(42):
            a=j*2*pi/42
            span(b,'radial spring',(.395*cos(a),.395*sin(a),.884),(.482*cos(a),.482*sin(a),.90),.013,'metal')
        b.lathe('safety perimeter pad',(0,0,.947),(1,1,.104),[(.789,.18),(.97,0),(1,.42),(.985,.86),(.80,1),(.78,.56),(.789,.18)],'blue',64)
    elif n==491:
        qty=int(p['quantity']);steps=max(10,qty//3);path=[]
        for k in range(steps+1):
            a=pi*k/steps;path.append((.422*cos(a),0,.086+.82*sin(a)))
        bent(b,'balloon arch spine',path,.020,'metal')
        for s in (-1,1):slab(b,'weighted arch foot',s*.422,0,.044,.13,.68,.088,'metal')
        for j in range(qty):
            u=j/(qty-1);a=pi*u;dy=.19*sin(j*2.40);radial=.033*cos(j*2.40)
            x=(.422+radial)*cos(a);z=.086+(.82+radial)*sin(a)
            shell(b,'tied balloon',(x,dy),z-.048,(.108,.46,.135),[(0,0),(.25,.07),(.80,.23),(1,.60),(.86,.86),(.50,.97),(0,1)],[material,'rose','ivory','sage'][j%4],14)
    elif n==492:
        cyl('pole',(0,.10,.945),(1,.23,.029),'wood','X',18)
        rows=[]
        for j in range(21):
            u=j/20;x=-.44+.88*u;y=-.07+.22*sin(2*pi*u)
            rows.append(((x,y,.92),(x,y-.02,.055+.04*cos(pi*u))))
        pair_count=len(rows)
        verts=[(x,y+offset,z) for offset in (0,.030) for pair in rows for x,y,z in pair]
        faces=[]
        for j in range(pair_count-1):
            a=j*2;back=2*pair_count
            faces.extend([(a,a+1,a+3,a+2),(a+back+2,a+back+3,a+back+1,a+back),(a,a+2,a+back+2,a+back),(a+1,a+back+1,a+back+3,a+3)])
        faces.extend([(0,back,back+1,1),(back-2,back-1,2*back-1,2*back-2)])
        b.mesh('woven hanging flag',verts,faces,material)
        for x in (-.38,-.19,0,.19,.38):
            bent(b,'sewn pole loop',[(x,-.05,.904),(x,-.05,.949),(x,.17,.947),(x,.17,.903)],.043,material)
        bent(b,'hanging cord',[(-.46,.10,.95),(0,.10,1),(.46,.10,.95)],.033,'woven')
    elif n==493:
        casing(b,'storage bed carcass',0,0,.035,.97,.97,.68,material,.044)
        for s in (-1,1):
            slab(b,'split drawer face',s*.24,-.494,.32,.46,.03,.49,'wood')
            slab(b,'recessed pull',s*.24,-.509,.49,.24,.015,.044,'graphite')
        mattressw=p.get('sleep_width_cm',150)/w;mattressd=p.get('sleep_length_cm',200)/d
        box('upholstered mattress',(0,.0,.853),(mattressw,mattressd,.285),'ivory_linen',.16)
        for x in (-.445,.445):slab(b,'side retainer',x,0,.737,.036,.94,.072,material)
    elif n==494:
        cyl('cake board',(0,0,.035),(1,1,.065),'gold','Z',40)
        shell(b,'iced sponge',(0,0),.063,(.88,.88,.79),[(0,0),(.94,0),(1,.07),(1,.90),(.95,1),(0,1)],material,48)
        for j in range(16):
            a=j*2*pi/16
            shell(b,'piped frosting rosette',(.37*cos(a),.37*sin(a)),.815,(.135,.135,.18),[(0,0),(.97,.12),(1,.31),(.76,.46),(.81,.55),(.46,.72),(.30,.86),(0,1)],'ivory',10)
        for j in range(3):
            a=j*2*pi/3;ell('berry',(.104*cos(a),.104*sin(a),.91),(.13,.13,.16),'red')
    elif n==495:
        qty=int(p['quantity']);leaves=[]
        def curve(u):return (-.49+.98*u,.072*sin(u*2*pi),.86-.67*sin(pi*u))
        bent(b,'braided garland cord',[curve(j/36) for j in range(37)],.038,'woven')
        for j in range(qty):
            u=(j+.5)/qty;x,y,z=curve(u);s=(-1)**j
            leaves.append((x,y,z,.031,.30*s,-.19+.08*sin(j),.018))
            span(b,'leaf cluster stem',(x,y,z),(x+.013,y+.12*s,z-.06),.014,'green')
            leaves.append((x+.013,y+.12*s,z-.06,-.030,.18*s,.105,.016))
        foliage(b,'decorative garland leaves',leaves,material)
        for u in (0,1):
            x,y,z=curve(u);b.torus('end hanging loop',(x,y,z+.035),(.029,.11,.14),'woven','Y',.20)
    elif n==496:
        shell(b,'cylindrical gift box',(0,0),0,(.948,.948,.88),[(0,0),(.99,0),(1,.025),(1,.99),(.92,1),(.915,.07),(0,.07)],material,36)
        shell(b,'removable slip lid',(0,0),.778,(1,1,.15),[(.96,0),(1,0),(1,.88),(.97,1),(0,1),(0,.84),(.955,.84),(.96,0)],'ivory',36)
        slab(b,'lid ribbon',0,0,.931,.123,.997,.012,'rose')
        for s in (-1,1):
            b.torus('ribbon loop',(s*.113,0,.957),(.25,.075,.082),'rose','Y',.17)
        box('bow knot',(0,0,.954),(.088,.093,.07),'rose',.18)
    elif n==497:
        pot(b,.45,.45,.17,'terracotta')
        span(b,'festive tree trunk',(0,0,.13),(0,0,.95),.045,'bark')
        for j in range(6):
            bot=.21+j*.115;sz=.96-j*.128
            # Variable lobes create individual branch tips at each whorl.
            verts=[(0,0,bot+.32),(0,0,bot+.04)];m=28
            for k in range(m):
                a=k*2*pi/m;r=sz*.5*(1 if k%2==0 else .77)
                verts.append((r*cos(a),r*sin(a),bot+(.0 if k%2==0 else .06)))
            faces=[(0,2+k,2+(k+1)%m) for k in range(m)]+[(1,2+(k+1)%m,2+k) for k in range(m)]
            b.mesh('layer of fir branches',verts,faces,material if j%2 else 'forest')
        for j in range(int(p['quantity'])):
            tier=j%5;a=j*2.4;sz=(.96-tier*.128)*.447;z=.245+tier*.115
            ell('festive bauble',(sz*cos(a),sz*sin(a),z),(.09,.09,.059),['gold','red','ivory'][j%3])
    elif n==498:
        profile=[(.34,0),(.60,.07),(.82,.19),(.961,.34),(1,.50),(.961,.66),(.82,.81),(.60,.93),(.34,1),(.32,.988),(.58,.913),(.80,.79),(.94,.65),(.98,.50),(.94,.35),(.80,.21),(.58,.087),(.32,.012),(.34,0)]
        shell(b,'translucent paper shade',(0,0),.055,(1,1,.78),profile,material,32)
        for z,r in ((.055,.34),(.12,.60),(.206,.82),(.32,.955),(.445,1),(.57,.955),(.69,.82),(.78,.60),(.835,.34)):
            rim(b,'bamboo hoop',z,r,r,.018,'bamboo',.027)
        bent(b,'raised carrying bail',[(-.15,0,.835),(-.11,0,.948),(0,0,.99),(.11,0,.948),(.15,0,.835)],.018,'brass')
        span(b,'lamp suspension',(0,0,.99),(0,0,.50),.012,'metal')
        ell('inner diffuser',(0,0,.47),(.17,.17,.18),'diffuser')
    elif n==499:
        ell('blown ornament',(0,0,.398),(1,1,.79),material)
        cyl('crimped cap',(0,0,.785),(.26,.26,.13),'gold','Z',18)
        for j in range(8):
            a=j*pi/4
            slab(b,'cap finger',.12*cos(a),.12*sin(a),.748,.035,.035,.10,'brass')
        b.torus('wire eye',(0,0,.912),(.22,.058,.174),'gold','Y',.20)
    elif n==500:
        qty=13
        def catenary(u):return (-.495+.99*u,.05*sin(2*pi*u),.96-.58*sin(pi*u))
        path=[catenary(j/48) for j in range(49)]
        bent(b,'weather jacketed main cable',path,.06,material)
        for j in range(qty):
            x,y,z=catenary((j+.5)/qty)
            span(b,'drop cord',(x,y,z),(x,y,z-.095),.045,'graphite')
            cyl('sealed socket',(x,y,z-.12),(.010,.34,.095),material,'Z',16)
            shell(b,'festoon lamp',(x,y),z-.31,(.013,.55,.186),[(0,0),(.58,.11),(.95,.36),(1,.60),(.68,.84),(.43,1),(0,1)],'warm_led',20)
        for x,y,z in (path[0],path[-1]):b.torus('strain relief eye',(x,y,z),(.012,.20,.067),'black','Y',.25)
    else:
        raise ValueError(f'unknown form {n}')
