"""Original local-preview recipes for INT-B-351..400. Width X, front -Y, height +Z."""
from .finishes import upholstered_seat
from math import pi, sin, cos, sqrt, radians, ceil
from random import Random


def frame(b,name,x,y,z,w,d,h,t,mat):
    """Four rails around an aperture in XY, normalized sizes."""
    box=b.box
    for sign in (-1,1):
        box(name+'.cross',(x,y+sign*(d-t[1])/2,z),(w,t[1],h),mat)
        box(name+'.side',(x+sign*(w-t[0])/2,y,z),(t[0],d-2*t[1],h),mat)


def extrusion(b,name,outline,axis,lo,hi,mat):
    """Solid extrusion of a simple polygon; coordinates of its cross section use the other two axes."""
    axes=[a for a in range(3) if a!=axis]
    vs=[]
    for at in (lo,hi):
        for u,v in outline:
            q=[0.,0.,0.];q[axis]=at;q[axes[0]]=u;q[axes[1]]=v;vs.append(tuple(q))
    n=len(outline)
    fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    fs.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    return b.mesh(name,vs,fs,mat)


def solid_grid(b,name,nx,ny,point,offset,mat):
    """Thin double-sided sheet with actual closed hems."""
    vs=[]
    for layer in (0,1):
        for j in range(ny+1):
            for i in range(nx+1):
                p=point(i/nx,j/ny);vs.append(tuple(x+layer*s for x,s in zip(p,offset)))
    span=(nx+1)*(ny+1);faces=[]
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;c=a+nx+1
            faces.extend(((a,a+1,c+1,c),(a+span,c+span,c+1+span,a+1+span)))
    ring=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]+[ny*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(ny-1,0,-1)]
    for a,c in zip(ring,ring[1:]+ring[:1]):faces.append((a,c,c+span,a+span))
    return b.mesh(name,vs,faces,mat)


def path(b,name,points,r,mat):
    for j,(a,c) in enumerate(zip(points,points[1:])):b.rod(f'{name}.{j:02}',a,c,r,mat)


def seat_group(n,b):
    box=b.box;rod=b.rod;cyl=b.cyl
    p=b.params;w,d,h=b.dims
    wood=p.get('frame_finish_ref','oiled_ash');cloth=p.get('upholstery_ref','sand_weave')
    sh=p.get('seat_height_cm',.52*h)/h
    sd=p.get('seat_depth_cm',.78*d)/d
    if n==351:
        box('recessed.toe.kick',(0,.025,.055),(.93,.84,.11),wood)
        box('upholstery.plinth',(0,.015,(sh-.105+.11)/2),(.99,.94,sh-.105-.11),wood)
        box('back.carcase',(0,.444,.53),(.966,.112,.94),wood,.04)
        box('upholstered.back.ledger',(0,.283,sh-.015),(.966,.17,.12),cloth,.2)
        for side in (-1,1):
            box('end.cap',(side*.482,.372,(sh+1)/2),(.031,.16,1-sh),wood,.14)
        for j in range(3):
            center=(j-1)/3
            upholstered_seat(b, f'seat.cushion.{j}', (center,-.5+sd/2,sh-.055), (.328,sd,.11),cloth)
            box(f'back.mount.{j}',(center,.387,(sh+1)/2),(.29,.05,1-sh-.04),wood,.10)
            box(f'back.pad.{j}',(center,.32,(sh+1)/2-.012),(.318,.176,1-sh+.024),cloth,.32)
    elif n==352:
        for sign in (-1,1):
            # Wide trestles are joined by a stretcher which passes through each transverse leg.
            extrusion(b,'trestle.end', [(-.48,0),(-.34,0),(-.245,sh-.1),(.245,sh-.1),(.34,0),(.48,0),(.33,sh-.05),(-.33,sh-.05)],0,sign*.352-.027,sign*.352+.027,wood)
            box('trestle.transverse.tie',(sign*.352,0,.30),(.057,.83,.105),wood)
            box('wedged.tenon',(sign*.392,0,.30),(.022,.15,.14),'smoked_oak')
        box('through.stretcher',(0,0,.30),(.80,.13,.13),wood)
        for sign in (-1,1):
            box('bench.seat.plank',(0,sign*sd*.252,sh-.044),(1,sd*.49,.088),wood,.06)
            box('end.breadboard.cap',(sign*.483,0,sh-.032),(.034,sd,.065),'smoked_oak')
        box('raised.rear.bead',(0,sd*.47,(1+sh)/2),(.98,.045,1-sh),wood,.16)
    elif n==353:
        rear = max(sd - .5, min(.385, sd - .5 + .055))
        leg_paths={}
        for x in (-1,1):
            for y in (-1,1):
                upper_y=min(rear+.052,.449) if y>0 else rear-sd+.075
                foot=(x*.44,y*.46);upper=(x*.355,upper_y);verts=[];faces=[]
                for t,scale in [(0,.97),(.009,1),(.98,1),(1,.97)]:
                    cx=foot[0]+t*(upper[0]-foot[0]);cy=foot[1]+t*(upper[1]-foot[1])
                    rx=(.036+.014*t)*scale;ry=(.040+.009*t)*scale
                    for k in range(20):
                        a=2*pi*k/20;verts.append((cx+rx*cos(a),cy+ry*sin(a),t*(sh-.05)))
                faces.append(tuple(reversed(range(20))))
                for level in range(3):
                    for k in range(20):
                        j=(k+1)%20;o=level*20
                        faces.append((o+k,o+j,o+j+20,o+k+20))
                faces.append(tuple(range(60,80)))
                ob=b.mesh('tapered.leg',verts,faces,wood)
                for face in list(ob.data.polygons)[1:-1]:face.use_smooth=True
                t=.37
                leg_paths[x,y]=(foot[0]+t*(upper[0]-foot[0]),foot[1]+t*(upper[1]-foot[1]),t*(sh-.05))
            rod('side.stretcher',leg_paths[x,-1],leg_paths[x,1],.021,wood)
            rod('back.stile',(x*.330,rear+.052,sh-.078),(x*.36,.442,.941),.032,wood)
        rod('rear.stretcher',leg_paths[-1,1],leg_paths[1,1],.023,wood)
        frame(b,'seat.apron',0,rear-sd/2,sh-.075,.87,sd-.038,.070,(.055,.055),wood)
        upholstered_seat(b,'upholstered.seat',(0,rear-sd/2,sh-.022),(.96,sd,.044),cloth)
        box('back.socket.rail',(0,rear+.052,sh-.068),(.744,.068,.085),wood,.06)
        for x in (-1,1):
            box('rear.apron.bridge',(x*.34,rear+.005,sh-.085),(.06,.12,.052),wood,.05)
        # The swept crest follows a shallow concave arc across the back.
        vs=[];fs=[];segments=24
        for j in range(segments+1):
            u=2*j/segments-1;cy=.460-.024*u*u;bottom=.720+.036*u*u;top=.988+.012*u*u
            for yy,zz in [(cy-.036,bottom+.006),(cy-.030,bottom),(cy+.030,bottom),(cy+.036,bottom+.006),(cy+.036,top-.006),(cy+.030,top),(cy-.030,top),(cy-.036,top-.006)]:
                vs.append((.419*u,yy,zz))
        fs.append(tuple(reversed(range(8))))
        for j in range(segments):
            for k in range(8):
                t=(k+1)%8;o=8*j;fs.append((o+k,o+t,o+t+8,o+k+8))
        fs.append(tuple(range(segments*8,(segments+1)*8)))
        b.mesh('shaped.backrest',vs,fs,wood)
        for j in range(3):
            rod('lumbar.spindle',((j-1)*.207,rear+.052,sh-.051),((j-1)*.222,.441,.753),.018,wood)
    elif n==354:
        mat=b.material(cloth)
        from .ottoman_textile import finish_cover
        finish_cover(mat)
        panel=mat.copy()
        panel.name='Interior/seat_panel_'+cloth

        # All visible cover panels share a continuous shell. The material slot
        # identifies the physical centre-seat faces after GLB reimport.
        loops=[]
        def ring(hw,hd,radius,level):
            verts=[]
            for corner,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for k in range(13):
                    a=(corner+k/12)*pi/2
                    z=level(abs(cos(a))) if callable(level) else level
                    verts.append((sx*(hw-radius)+radius*cos(a),sy*(hd-radius)+radius*sin(a),z))
            loops.append(verts)
        for hw,hd,r,z in [(.393,.435,.065,.165),(.423,.484,.070,.182),(.430,.498,.074,.22),(.432,.5,.077,sh-.085)]:
            ring(hw,hd,r,z)
        ring(.427,.5,.073,sh-.042)
        # A narrow compression seam encircles the seat. It is sewn into the
        # outer panel instead of forming a second raised cushion or lid.
        ring(.417,(sd/2+.5)/2,.056,sh-.028)
        ring(.405,sd/2,.05,sh-.018)
        seam=len(loops)-1
        ring(.395,sd*.485,.048,sh-.009)
        ring(.350,sd*.425,.042,sh-.002)
        verts=[v for row in loops for v in row];size=len(loops[0]);faces=[tuple(reversed(range(size)))]
        for j in range(len(loops)-1):
            for k in range(size):
                a=j*size+k;t=j*size+(k+1)%size
                faces.append((a,t,t+size,a+size))
        middle=len(verts);verts.append((0,0,sh));j=len(loops)-1
        for k in range(size):faces.append((j*size+k,j*size+(k+1)%size,middle))
        body=b.create('tailored.cover',[b.pos(v) for v in verts],faces,cloth,smooth=True)
        body.data.materials.append(panel)
        body.data.polygons[0].use_smooth=False
        for i,poly in enumerate(body.data.polygons):
            if i>=1+seam*size:poly.material_index=1
        # Two side grips carry the stool without raising the seating surface.
        for side in (-1,1):
            box('carry.grip',(side*.478,0,.968),(.044,.44,.064),cloth,.40)
            for end in (-1,1):
                rod('carry.mount',(side*.405,end*.193,sh-.147),(side*.478,end*.193,.956),.035,wood)
                box('carry.anchor',(side*.427,end*.193,sh-.141),(.035,.090,.078),wood,.18)
        for x in (-.330,.330):
            for y in (-.387,.387):
                b.lathe('turned.foot',(x,y,.077),(.175,.175,.154),[(0,0),(.78,0),(.84,.04),(.88,.22),(1,.88),(.96,1),(0,1)],wood,36)
                cyl('foot.socket',(x,y,.154),(.192,.192,.042),wood,'Z',40)
                for sign in (-1,1):
                    cyl('socket.fastener',(x+sign*.073,y,.136),(.018,.018,.012),'brushed_stainless','Z',12)
    elif n==355:
        for x in (-.414,.414):
            for y in (-.373,.373):box('plinth.foot',(x,y,.057),(.036,.064,.114),wood)
        box('foldout.base',(0,.01,.226),(.92,.91,.24),wood,.05)
        box('upholstered.back.support',(0,.39,.416),(.865,.178,.235),cloth,.07)
        for k in range(3):
            box('folded.mattress.slat',(0,-.361+.29*k,.364),(.815,.275,.045),'birch')
            box('hinged.rail',(0,-.355+.29*k,.331),(.85,.036,.065),'steel')
        for j in (-1,1):
            box('arm.upholstery',(j*.459,-.01,.42),(.082,.96,.60),cloth,.19)
            box('seat.cushion',(j*.204,-.46+sd/2,sh-.065),(.405,sd,.13),cloth,.20)
            box('back.cushion',(j*.205,.349,.728),(.408,.246,.544),cloth,.22)
            cyl('fold.hinge',(j*.414,-.35,.316),(.018,.10,.105),'steel','X',16)
        path(b,'foldout.web.loop',[(-.027,-.451,.41),(-.024,-.474,.31),(.024,-.474,.31),(.027,-.451,.41)],.008,'black')
    elif n==356:
        for a in range(4):
            x=cos(pi/4+a*pi/2);y=sin(pi/4+a*pi/2)
            rod('splayed.leg',(.60*x,.60*y,0),(.39*x,.39*y,sh-.045),.038,wood)
        b.torus('foot.rest',(0,0,.34),(.965,.965,.045),'brass','Z',.055)
        cyl('round.seat',(0,0,sh-.030),(.95,sd,.061),wood,'Z',36)
        box('low.back.lip',(0,.353,(1+sh)/2),(.58,.10,1-sh),wood,.22)
        for x in (-.26,.26):rod('back.pin',(x,.30,sh-.055),(x,.352,sh+.036),.025,'brass')


def light_table(n,b):
    box=b.box; rod=b.rod; cyl=b.cyl; p=b.params
    w,d,h=b.dims
    m=p.get('primary_material_ref',b.layout['material']['proposed_default'])
    if n==357:
        b.lathe('poured.wax.pillar',(0,0,.46),(1,1,.92),[(0,0),(.96,0),(1,.02),(.998,.86),(.98,.98),(.93,1),(.70,.973),(.44,.923),(.20,.911),(0,.914)],m,40)
        z=p['light_position_cm']/h
        rod('charred.wick',(0,0,.83),(.006,.01,z),.016,'charcoal')
        b.lathe('flame.luminous',(0,.012,(z+.995)/2),(.105,.105,1-z+.01),[(0,0),(.8,.13),(1,.35),(.57,.69),(0,1)],'ember_glow',20)
    elif n==358:
        shade=p['shade_material_ref']; z=p['light_position_cm']/h
        cyl('wall.rose',(0,.458,.47),(.53,.084,.39),'brass','Y',32)
        cyl('cable.bushing',(0,.405,.50),(.15,.07,.13),'black','Y',18)
        path(b,'gooseneck.arm',[(0,.43,.49),(0,.35,.49),(0,.30,.655),(0,.22,.833),(0,.12,.90),(0,-.015,.91),(0,-.08,.86),(0,-.08,.79)],.043,'brass')
        cyl('shade.fitter',(0,-.08,.775),(.25,.21,.12),'brass')
        b.lathe('open.bell.shade',(0,-.08,.455),(1,.84,.64),[(1,.02),(.985,0),(.94,.015),(.855,.20),(.64,.55),(.24,.95),(.23,1),(.27,1),(.29,.96),(.70,.57),(.90,.20),(1,.02)],shade,40)
        b.ell('frost.bulb',(0,-.08,z),(.32,.28,.26),'diffuser')
        cyl('socket',(0,-.08,.724),(.25,.2,.12),'brass')
        b.add_source('sconce.spot',(0,-.08,z),(0,0,-1),'3000',p['light_spread_deg'])
    elif n==359:
        def z(x):return .72+1.10*x*x
        for j in range(32):
            a=-.5+j/32;c=a+1/32
            rod('festoon.flex',(a,0,z(a)),(c,0,z(c)),.027,'graphite')
        for j in range(9):
            x=-.46+.92*j/8;top=z(x)
            rod('pendant.tail',(x,0,top),(x,0,top-.16),.019,'black')
            cyl('pendant.socket',(x,0,top-.18),(.008,.27,.072),'black','Z',16)
            b.lathe('filament.globe',(x,0,top-.335),(.019,.70,.25),[(0,0),(.58,.03),(.93,.19),(1,.44),(.82,.7),(.38,.94),(.32,1),(0,1)],p['shade_material_ref'],24)
            b.ell('filament.pearl',(x,0,top-.31),(.007,.22,.083),'warm_led')
            if j in (1,4,7):b.add_source('festoon.spot',(x,0,top-.36),(0,0,-1),'2700',p['light_spread_deg'])
        for sign in (-1,1):b.torus('anchor.eye',(sign*.494,0,.965),(.014,.12,.066),'steel','Y',.17)
    else:
        wood=m;topw=p['top_width_cm']/w;topd=p['top_depth_cm']/d
        for j in range(3):
            box('table.plank',(0,(j-1)*topd/3,.968),(topw,topd/3-.003,.064),wood,.05)
        frame(b,'breadboard.trim',0,0,.966,1,1,.057,((1-topw)/2,(1-topd)/2),'smoked_oak')
        frame(b,'under.table.apron',0,0,.878,.87,.82,.118,(.025,.042),wood)
        for sign in (-1,1):
            for face in (-1,1):
                rod('splayed.turned.leg',(sign*.459,face*.442,.016),(sign*.416,face*.383,.911),.041,wood)
                cyl('floor.glide',(sign*.459,face*.442,.014),(.029,.054,.028),'graphite','Z',12)
            box('trestle.crossbar',(sign*.438,0,.235),(.036,.84,.073),wood)
        box('wedged.stretcher',(0,0,.235),(.90,.050,.077),wood)


def build(n,b):
    if n<=356: seat_group(n,b)
    elif n<=360: light_table(n,b)
    elif n<=370: home_objects(n,b)
    elif n<=380: equipment(n,b)
    elif n<=390: architecture(n,b)
    else: outdoor(n,b)


def home_objects(n,b):
    box=b.box;cyl=b.cyl;rod=b.rod;p=b.params
    m=p.get('primary_material_ref',p.get('fabric_ref',b.layout['material']['proposed_default']))
    w,d,h=b.dims
    if n==361:
        neck=min(.70,b.layout['detail']['default']/w)
        belly=p['diameter_cm']/w
        # Curve back down the inner wall, ending at the upper surface of the thick glass base.
        profile=[(0,0),(.80,0),(.92,.02),(1,.065),(belly,.15),(belly,.52),(.73,.65),(neck+.065,.78),(neck+.065,.915),(neck+.17,.979),(neck+.16,1),(neck+.09,1),(neck+.065,.975),(neck,.922),(neck,.78),(.68,.64),(belly-.055,.51),(belly-.055,.15),(.80,.075),(0,.075)]
        b.lathe('glass.carafe.open.vessel',(0,0,.50),(1,1,1),profile,m,56)
        b.torus('heel.refractive.bead',(0,0,.048),(.96,.96,.045),m,'Z',.034)
    elif n==362:
        dia=p['diameter_cm']
        b.lathe('dinner.plate',(-.048,-.097,.066),(dia/w,dia/d,.132),[(0,.16),(.55,.16),(.59,0),(.65,0),(.67,.17),(.86,.49),(1,.89),(.996,1),(.95,.97),(.73,.46),(.55,.34),(0,.34)],m,48)
        # Cup is open inside and behind the plate, not fused to it.
        b.lathe('water.goblet',(.205,.34,.50),(.16,.21,1),[(0,0),(.85,0),(.88,.028),(.24,.055),(.13,.10),(.13,.39),(.45,.47),(.85,.64),(1,.995),(.91,1),(.74,.66),(.35,.505),(0,.48)],'clear_glass',32)
        for x in (-.418,.335):
            box('flatware.handle',(x,-.195,.020),(.035,.35,.035),'stainless',.24)
        box('fork.shoulder',(-.418,.038,.023),(.061,.15,.031),'stainless',.15)
        for j in range(4):
            box('fork.tine',(-.444+j*.017,.15,.025),(.010,.119,.025),'stainless',.18)
        extrusion(b,'knife.blade',[(.314,-.032),(.355,-.035),(.374,.211),(.369,.265),(.339,.28),(.319,.213)],2,.004,.035,'stainless')
        box('spoon.handle',(.439,-.2,.019),(.030,.36,.032),'brushed_stainless',.26)
        b.ell('spoon.bowl',(.438,.084,.028),(.075,.24,.055),'stainless')
    elif n==363:
        box('tray.deck',(0,0,.082),(.98,.965,.164),m,.055)
        for y in (-.479,.479):box('long.rim',(0,y,.271),(.997,.042,.53),m,.08)
        for sign in (-1,1):
            x=sign*.473
            box('handle.lower.sill',(x,0,.25),(.054,.962,.32),m)
            for yy in (-.323,.323):box('handle.cheek',(x,yy,.65),(.054,.31,.70),m,.16)
            box('raised.grip.bridge',(x,0,.9),(.058,.97,.20),m,.28)
    elif n==364:
        count=p['fold_count'];thick=max(.008,p['thickness_cm']/d)
        def rippled(u,v):
            y=.406*cos(2*pi*count*u)*(.68+.32*v)
            return (u-.5,y,.946*(1-v)+.012*v*(1+cos(2*pi*count*u)))
        solid_grid(b,'pleated.fabric',count*8,5,rippled,(0,thick,0),m)
        rod('curtain.track',(-.498,0,.985),(.498,0,.985),.064,'brushed_stainless')
        for k in range(count+1):
            x=k/count-.5
            rod('carrier.hook',(x,0,.982),(x,.28,.94),.025,'brass')
        for j in range(count*4):
            a=j/(count*4);c=(j+1)/(count*4)
            rod('weighted.hem',rippled(a,.994),rippled(c,.994),.021,'woven')
    elif n==365:
        # Smooth cylindrical envelope with flattened underside and puckered ends.
        rings=[(-.5,.68),(-.48,.84),(-.435,.985),(-.30,1),(.30,1),(.435,.985),(.48,.84),(.5,.68)]
        versus=[];faces=[];segs=32
        for x,r in rings:
            for j in range(segs):
                ang=2*pi*j/segs
                versus.append((x,.50*r*cos(ang),max(.013,.49+.51*r*sin(ang))))
        for i in range(len(rings)-1):
            for j in range(segs):a=i*segs+j;c=i*segs+(j+1)%segs;faces.append((a,c,c+segs,a+segs))
        faces+=[tuple(reversed(range(segs))),tuple(range((len(rings)-1)*segs,len(rings)*segs))]
        b.mesh('bolster.sewn.tube',versus,faces,m)
        for sign in (-1,1):
            b.torus('end.piping',(sign*.46,0,.502),(.015,.907,.925),'woven','X',.026)
            cyl('button.tuft',(sign*.499,0,.491),(.016,.155,.155),'woven','X',16)
    elif n==366:
        box('anti.slip.latex.backing',(0,0,.15),(1,1,.30),'rubber',.24)
        box('bound.terry.field',(0,0,.49),(.99,.99,.64),m,.20)
        frame(b,'cotton.edge.binding',0,0,.74,.985,.982,.14,(.02,.029),'linen')
        pitch=p['pattern_pitch_cm']/w
        count=max(5,min(40,int(.90/pitch)))
        for j in range(count):
            box('tufted.absorbent.rib',((j+.5)*.90/count-.45,0,.855),(.48*.90/count,.85,.29),m,.24)
    elif n==367:
        count=80
        def shape(ang):
            r=.86+.115*sin(3*ang+.5)+.05*cos(5*ang)
            return (.5*r*cos(ang),.5*r*sin(ang))
        rim=[shape(2*pi*j/count) for j in range(count)]
        extrusion(b,'organic.cut.pile',rim,2,0,.89,m)
        # Narrow inset annulus follows the actual concave perimeter.
        # Continuous annulus; reuse the first cross section at the closing seam.
        sections = [(.91,.89),(.985,.89),(.985,1),(.91,1)]
        vertices = [(x*r,y*r,z) for x,y in rim for r,z in sections]
        faces = [(4*j+k,4*j+(k+1)%4,4*((j+1)%count)+(k+1)%4,4*((j+1)%count)+k)
                 for j in range(count) for k in range(4)]
        b.mesh('inset.woven.border',vertices,faces,'ochre')
        inner=[(x*.62,y*.62) for x,y in rim]
        extrusion(b,'tonal.medallion',inner,2,.89,.93,'woven')
        # A woven lozenge repeats along the medallion. The irregular rim spans
        # only part of normalized X, so convert finished pitch to recipe space.
        rim_span=max(x for x,y in rim)-min(x for x,y in rim)
        step=p['pattern_pitch_cm']*rim_span/w
        repeats=int(.18/step)
        for j in range(-repeats,repeats+1):
            cx=j*step
            outline=[(cx-.17*step,0),(cx,.018),(cx+.17*step,0),(cx,-.018)]
            extrusion(b,'woven.lozenge',outline,2,.93,.95,'ochre')
    elif n==368:
        def runner(u,v):
            edge=abs(2*u-1)
            drop=max(0,(edge-.924)/.076)
            return (u-.5,v-.5,.69-.62*drop**1.3+.045*sin(6*pi*v)*drop)
        solid_grid(b,'table.runner.draped',64,6,runner,(0,0,max(.1,p['thickness_cm']/h)),m)
        for sign in (-1,1):
            u=.088 if sign<0 else .912
            solid_grid(b,'woven.end.stripe',2,6,lambda a,v:tuple(runner(u+.012*a,v)[0:2])+(runner(u+.012*a,v)[2]+.245,),(0,0,.045),'ochre')
    elif n==369:
        def blanket(u,v):
            fold=.22*(1+cos((v*4+u*.27)*pi))+.21*abs(2*u-1)**4
            return (u-.5,(v-.5)*(.94+.06*cos(2*pi*u)),.085+fold)
        solid_grid(b,'knitted.blanket',30,28,blanket,(0,0,min(.33,p['thickness_cm']/h)),m)
        for j in range(35):
            u=(j+.5)/35;x,y,z=blanket(u,0)
            rod('knotted.fringe',(x,y,z+.1),(x+.001,y-.038,z-.025),.068,'woven')
    else:
        box('wallbox.backplate',(0,.410,.49),(.87,.18,.88),'graphite',.11)
        box('thermostat.enclosure',(0,-.02,.50),(1,.70,1),m,.19)
        sw=p['screen_width_cm']/w
        box('screen.lens',(0,-.395,.60),(sw,.064,.395),'display',.10)
        # Physical seven-segment display, readable even in a viewer without fonts.
        segments=[(0,.148,.12,.018),(.057,.071,.015,.122),(.057,-.072,.015,.122),(0,-.14,.12,.018),(-.057,-.073,.015,.122),(-.057,.073,.015,.122),(0,0,.12,.018)]
        for x,active in [(-.119,(0,1,6,4,3)),(.066,(0,1,2,3,6))]:
            for seg in active:
                dx,dz,ww,hh=segments[seg];box('lcd.segment',(x+dx,-.433,.60+dz),(ww,.014,hh),'diffuser',.05)
        for x in (-.21,0,.21):box('touch.key',(x,-.385,.215),(.095,.046,.045),'aluminium',.12)
        for i in range(7):box('vent.shadow',(.498,-.045,.27+.068*i),(.006,.30,.023),'graphite')


def equipment(n,b):
    box=b.box;rod=b.rod;cyl=b.cyl;p=b.params
    m=p.get('primary_material_ref',b.layout['material']['proposed_default'])
    w,d,h=b.dims
    if n==371:
        cyl('post.foot',(0,0,.031),(.58,.58,.062),m)
        b.lathe('post.cast.pole',(0,0,.335),(.20,.20,.58),[(0,0),(1,0),(.91,.09),(.69,.12),(.65,.90),(.82,.935),(.82,1),(0,1)],m,28)
        cyl('lantern.lower.pan',(0,0,.635),(.76,.76,.076),m)
        b.lathe('glazed.lantern.chimney',(0,0,.761),(.68,.68,.225),[(.89,0),(1,.87),(1,1),(.94,1),(.94,.86),(.82,0),(.89,0)],'clear_glass',30)
        cyl('frosted.emitter',(0,0,.735),(.30,.30,.16),'diffuser','Z',26)
        for sign in (-1,1):
            for j in (-1,1):
                rod('lantern.corner.stay',(sign*.25,j*.25,.63),(sign*.30,j*.30,.89),.022,m)
        box('cap.plate',(0,0,.892),(.85,.85,.045),m,.07)
        pv_slope=sin(radians(p['tilt_deg']))*d/h
        def panel(a,c):return (a-.5,c-.5,.912+pv_slope*c)
        for x in (-.28,.28):
            extrusion(b,'pv.tilt.bracket',[(-.285,.902),(.29,.902),(.29,.922+pv_slope*.79),(-.285,.922+pv_slope*.215)],0,x-.018,x+.018,m)
        solid_grid(b,'tilted.pv.lid',1,1,panel,(0,0,.018),m)
        for j in range(3):
            for k in range(3):
                solid_grid(b,'pv.cell',1,1,lambda u,v,j=j,k=k:((j+.09+.82*u)/3-.5,(k+.09+.82*v)/3-.5,.931+pv_slope*(k+.09+.82*v)/3),(0,0,.003),'navy')
    elif n==372:
        # Installed roof projection is shallow. The panel backslope sits on two rail elevations.
        slope=min(.77,max(.15,sin(radians(p['tilt_deg']))*d/h))
        def z(y): return .15+slope*(y+.5)
        for x in (-.36,.36):
            for y in (-.415,.415):
                top=z(y)
                box('roof.mount.foot',(x,y,.021),(.13,.070,.042),'stainless')
                box('standoff',(x,y,top/2),(.043,.047,top),m)
        for y in (-.414,.414):box('mount.cross.rail',(0,y,z(y)-.025),(.89,.035,.054),m)
        def pane(u,v):return (u-.5,v-.5,z(v-.5))
        solid_grid(b,'panel.aluminium.tray',1,1,pane,(0,0,.12),m)
        for j in range(6):
            for k in range(10):
                x=-.469+.938*j/6;y=-.474+.948*k/10
                solid_grid(b,'photovoltaic.cell',1,1,lambda u,v,x=x,y=y:(x+.151*u,y+.091*v,z(y+.091*v)+.122),(0,0,.009),'navy')
        box('junction.box',(0,-.20,z(-.20)-.025),(.18,.083,.06),'black')
    elif n==373:
        box('pump.foot',(0,.073,.061),(.90,.79,.122),'rubber',.17)
        cyl('submersible.motor',(.065,.11,.41),(.63,.64,.67),m,'X',30)
        cyl('intake.strainer',(-.29,.112,.42),(.26,.62,.60),m,'X',28)
        for j in range(7):
            z=.24+.060*j
            box('inlet.slot',(-.425,.112,z),(.018,.29*(1.4-abs(3-j)*.14),.028),'black',.16)
        cyl('outlet.riser',(.20,.11,.775),(.206,.26,.43),m,'Z',20)
        b.torus('outlet.lip',(.20,.11,.971),(.215,.285,.045),'black')
        # Photovoltaic element shares the pump mounting sled; cable reaches its rear socket.
        extrusion(b,'pv.mounting.wedge',[(-.49,.13),(-.25,.13),(-.25,.44),(-.49,.24)],0,-.48,.48,'graphite')
        for j in range(4):
            solid_grid(b,'solar.cell',1,1,lambda u,v,j=j:(-.46+.23*j+.21*u,-.478+.212*v,.247+.176*v),(0,0,.006),'navy')
        path(b,'pv.lead',[(.36,.12,.33),(.46,.065,.25),(.465,-.14,.20),(.405,-.25,.25)],.022,'rubber')
    elif n==374:
        for x in (-.37,.37):
            for y in (-.35,.35):cyl('rubber.isolator',(x,y,.040),(.116,.11,.080),'rubber','Z',16)
        # A real octagonal opening in the baffle surrounds the cone and bass port.
        box('speaker.rear',(0,.457,.526),(.99,.082,.947),m)
        for sign in (-1,1):box('cabinet.side',(sign*.472,.018,.524),(.056,.88,.95),m)
        for z in (.095,.962):box('cabinet.deck',(0,.014,z),(.898,.895,.076),m)
        # Front baffle with circular driver aperture and rectangular bass reflex slot.
        N=40;vv=[];faces=[]
        for yy in (-.483,-.424):
            for j in range(N):
                a=2*pi*j/N;ca,sa=cos(a),sin(a)
                outer=1/max(abs(ca),abs(sa))
                vv.extend([(.50*ca*outer,yy,.575+.419*sa*outer),(.344*ca,yy,.59+.32*sa)])
        for j in range(N):
            k=(j+1)%N
            for l in (0,2*N):faces.append((l+2*j,l+2*k,l+2*k+1,l+2*j+1))
            for j0 in (0,1):faces.append((2*j+j0,2*k+j0,2*N+2*k+j0,2*N+2*j+j0))
        b.mesh('machined.speaker.baffle',vv,faces,'graphite')
        b.surface('woofer.cone',(0,-.433,.59),(.675,.122,.627),[(1,0),(.90,.10),(.56,.68),(.12,.94),(0,.95),(0,1),(.20,.96),(.75,.42),(1,.05),(1,0)],'rubber',40,'Y',True)
        b.torus('driver.surround',(0,-.478,.59),(.707,.064,.657),'black','Y',.084)
        cyl('terminal.cup',(0,.497,.39),(.21,.015,.23),'black','Y',20)
        for x,mat in [(-.055,'red'),(.055,'black')]:cyl('binding.post',(x,.505,.40),(.04,.026,.04),mat,'Y',12)
    elif n==375:
        box('roof.anchor.plate',(0,0,.020),(.43,.43,.04),'stainless')
        cyl('weather.mast',(0,0,.40),(.085,.095,.78),'aluminium')
        for s in (-1,1):rod('mount.brace',(s*.18,s*.16,.033),(0,0,.315),.021,'steel')
        rod('sensor.crossarm',(-.33,0,.64),(.355,0,.64),.027,'aluminium')
        for i in range(5):
            b.lathe('temperature.radiation.shield',(-.32,0,.65+.031*i),(.30,.32,.045),[(0,0),(.70,.07),(1,.30),(.86,.70),(.43,1),(0,1)],m,24)
        cyl('anemometer.hub',(.355,0,.725),(.075,.075,.20),'stainless','Z',14)
        for j in range(3):
            a=2*pi*j/3
            rod('cup.arm',(.355,0,.81),(.355+.110*cos(a),.145*sin(a),.81),.012,'black')
            b.ell('wind.cup',(.355+.13*cos(a),.16*sin(a),.815),(.105,.118,.078),'graphite')
        cyl('vane.pivot',(0,0,.845),(.070,.072,.20),'brass','Z',16)
        angle=radians(p['orientation_deg']-180)
        direction=(.36*cos(angle),.36*sin(angle))
        ax,ay=direction;rod('vane.arrow.shaft',(-ax,-ay,.935),(ax,ay,.935),.013,'steel')
        tri=[(-ax,-ay,.935),(-.62*ax,-.62*ay,.935),(-ax,-ay,1)]
        b.mesh('vane.tail',tri+[(x+.002,y+.009,z) for x,y,z in tri],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'graphite')
    elif n==376:
        b.lathe('extinguisher.cylinder',(-.075,.008,.400),(.665,.88,.80),[(0,.008),(.78,0),(.95,.035),(1,.09),(1,.795),(.98,.855),(.82,.914),(.46,.963),(.27,.97),(.27,1),(0,1)],m,40)
        b.lathe('fire.red.identification.band',(-.075,.008,.47),(.671,.887,.13),[(.99,0),(1,0),(1,1),(.99,1),(.99,0)],'red',36)
        cyl('valve.neck',(-.075,.008,.815),(.25,.33,.088),'brass')
        extrusion(b,'carrying.handle',[(-.11,.845),(.345,.90),(.34,.924),(-.122,.879)],1,-.1,.09,'black')
        extrusion(b,'squeeze.lever',[(-.19,.893),(-.083,.917),(.36,.984),(.372,.957),(-.098,.867)],1,-.074,.09,'red')
        cyl('pressure.dial',(-.10,-.144,.857),(.19,.095,.090),'ivory','Y',20)
        path(b,'delivery.hose',[(-.18,.01,.855),(-.315,.045,.859),(-.445,.044,.796),(-.479,.05,.65),(-.447,.057,.52),(-.410,.077,.415)],.027,'rubber')
        rod('hose.nozzle',(-.411,.076,.431),(-.406,.085,.23),.039,'black')
        box('nozzle.clip',(-.37,.078,.405),(.122,.075,.030),'steel')
    elif n==377:
        for x in (-.464,.464):
            box('bearing.shoe',(x,.466,.07),(.065,.053,.14),'stainless')
            box('roller.stanchion',(x,.467,.317),(.037,.038,.55),'aluminium')
            cyl('end.bearing',(x,.467,.60),(.040,.029,.81),'graphite','X',20)
        cyl('rolled.pool.cover',(0,.467,.60),(.928,.033,.80),m,'X',40)
        count=max(18,min(65,round(d/12)))
        for i in range(count):
            y=-.5+(i+.5)*.947/count
            box('interlocking.pool.slat',(0,y,.102),(.922,.947/count*.987,.118),m,.10)
        for x in (-.32,.32):
            box('articulated.slat.backing',(x,-.026,.059),(.014,.944,.039),'rubber')
            path(b,'web.to.reel',[(x,.442,.12),(x,.45,.20),(x,.453,.44),(x,.463,.80)],.010,'rubber')
    elif n==378:
        for x,width in [(-.146,.705),(.370,.255)]:
            box('sensor.base',(x,.409,.50),(width,.18,.995 if x<0 else .68),'graphite',.09)
            box('transmitter.shell' if x<0 else 'reed.magnet.shell',(x,-.015,.50),(width-.015,.72,1 if x<0 else .67),m,.22)
            box('alignment.tick',(x+(width*.35 if x<0 else -width*.32),-.38,.50),(.027,.036,.083),'grey')
        b.ell('status.led',(-.26,-.375,.762),(.059,.04,.057),'light_green')
        box('battery.catch',(-.144,-.366,.105),(.163,.047,.027),'graphite')
    elif n==379:
        cyl('ceiling.socket',(0,0,.927),(.98,.98,.146),m)
        b.lathe('detector.body',(0,0,.52),(.96,.96,.73),[(0,0),(.70,.045),(.80,.12),(.91,.25),(.96,.56),(1,.92),(.99,1),(0,1)],m,40)
        cyl('dark.vent.plenum',(0,0,.215),(.806,.806,.18),'black','Z',36)
        cyl('sensing.chamber.cover',(0,0,.105),(.76,.76,.162),m,'Z',36)
        for j in range(18):
            a=2*pi*j/18
            rod('intake.louver',(.373*cos(a),.373*sin(a),.14),(.416*cos(a+.035),.416*sin(a+.035),.30),.025,m)
        cyl('test.button',(0,0,.032),(.33,.33,.064),'ivory','Z',24)
        b.ell('annunciator.LED',(.20,-.20,.045),(.068,.068,.040),'red')
    else:
        b.lathe('ceiling.escutcheon',(0,0,.865),(1,1,.27),[(.37,0),(.76,.09),(.97,.33),(1,.60),(1,.79),(.93,.91),(.53,.94),(.44,1),(.37,.97),(.37,0)],m,36)
        cyl('inlet.body',(0,0,.718),(.354,.35,.31),'brass','Z',18)
        for s in (-1,1):
            path(b,'yoke.arm',[(s*.162,0,.70),(s*.232,0,.46),(s*.19,0,.228),(0,0,.14)],.047,'brass')
        b.ell('thermal.bulb',(0,0,.419),(.086,.086,.39),'red')
        cyl('deflector.hub',(0,0,.105),(.26,.26,.135),'brass','Z',20)
        cyl('deflector.plate',(0,0,.075),(.51,.51,.046),'brass','Z',32)
        for j in range(12):
            a=j*pi/6
            rod('deflector.tooth',(.225*cos(a),.225*sin(a),.077),(.332*cos(a),.332*sin(a),.025),.025,'brass')


def architecture(n,b):
    p=b.params;w,d,h=b.dims; box=b.box;rod=b.rod;cyl=b.cyl
    m=b.layout['material']['proposed_default']
    if n==381:
        panel=p['panel_thickness_cm']/d
        for sign in (-1,1):
            box('pillar',(sign*.479,0,.489),(.04,.79,.978),m)
            box('pier.cap',(sign*.479,0,.984),(.044,.94,.032),'graphite')
            box('post.foot',(sign*.479,0,.025),(.043,1,.05),'steel')
            for z in (.21,.78):
                cyl('hinge.pin',(sign*.449,-.153,z),(.010,.125,.105),'brass','Z',16)
                box('hinge.leaf',(sign*.438,-.103,z),(.032,.158,.047),'steel')
                box('hinge.pillar.strap',(sign*.461,-.13,z+.03),(.035,.125,.038),'steel')
            for x in [sign*.444,sign*.013]:
                box('gate.leaf.stile',(x,0,.484),(.018,panel,.894),m)
            for z in (.080,.469,.877):
                box('gate.leaf.rail',(sign*.228,0,z),(.448,panel,.047),m)
            for k in range(10):
                x=sign*(.028+k*.0438)
                box('picket',(x,0,.494),(.012,panel*.63,.865),m,.09)
            box('latch.plate',(sign*.016,-panel*.57,.49),(.023,.045,.081),'brass')
        rod('latch.spindle',(-.020,-.072,.516),(-.020,-.213,.516),.022,'brass')
        box('lever.handle',(-.022,-.204,.516),(.050,.088,.018),'brass')
    elif n==382:
        spacing=p['post_spacing_cm']/w
        for x in (-spacing/2,spacing/2):
            for y in (-.407,.407):
                box('stone.pier',(x,y,.035),(.071,.071,.07),'stone')
                box('gazebo.post',(x,y,.382),(.046,.046,.627),m)
                for axis in range(2):
                    end=(x-(.105 if x>0 else -.105),y,.71) if axis==0 else (x,y-(.105 if y>0 else -.105),.71)
                    rod('knee.brace',(x,y,.57),end,.018,m)
        frame(b,'perimeter.beam',0,0,.718,.88,.88,.085,(.052,.052),m)
        for x in (-.41,.41):
            for y in (-.41,.41):
                box('roof.bearing.block',(x,y,.763),(.052,.052,.072),m)
        corners=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
        roofth=p['panel_thickness_cm']/h
        for j,(a,c) in enumerate(zip(corners,corners[1:]+corners[:1])):
            vs=[(*a,.734),(*c,.734),(0,0,1)];vs+= [(x,y,z-roofth) for x,y,z in vs[:]]
            b.mesh('pyramid.roof.facet',vs,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m)
            rod('hip.cap',(*a,.738),(0,0,1),.009,'smoked_oak')
            for k in range(1,6):
                t=k/6
                rod('roof.batten',(a[0]*(1-t),a[1]*(1-t),.738+.266*t),(c[0]*(1-t),c[1]*(1-t),.738+.266*t),.006,'smoked_oak')
    elif n==383:
        t=p['panel_thickness_cm']/d
        nx=max(3,round(w/20));nz=max(3,round(h/20));sx=.98/nx;sz=.975/nz
        for x in (-.495,.495):box('jamb.channel',(x,0,.50),(.01,.98,1),'clear_anodized_aluminum')
        for iz in range(nz+1):
            box('cement.bed.joint',(0,0,.012+iz*sz),(.982,.84,.010),'mortar',.015)
        for ix in range(nx+1):
            box('vertical.mortar',(sx*ix-.49,0,.5),(.006,.80,.98),'mortar',.012)
        for ix in range(nx):
            for iz in range(nz):
                x=-.49+(ix+.5)*sx;z=.012+(iz+.5)*sz
                box('pressed.glass.block',(x,0,z),(sx-.005,t,sz-.008),m,.14)
                # A small concave-looking inset creates a separate refractive line while preserving the joints.
                box('pressed.glass.face',(x,-t*.501,z),((sx-.005)*.84,.08,(sz-.008)*.84),m,.030)
    elif n==384:
        t=p['panel_thickness_cm']/d
        for sign in (-1,1):box('base.channel.upstand',(0,sign*.21,.048),(.99,.07,.086),'brushed_stainless')
        box('base.floor.flange',(0,0,.009),(1,1,.018),'stainless')
        box('glass.setting.block',(0,0,.024),(.95,.34,.027),'rubber')
        box('fixed.glazing',(0,0,.515),(.994,t,.97),m,.006)
        for s in (-1,1):box('rubber.dryglaze.seal',(0,s*(t/2+.018),.080),(.986,.045,.022),'rubber')
    elif n==385:
        post=p['post_spacing_cm']/w;cols=max(3,round(1/post));thin=p['panel_thickness_cm']/d
        for y,zmax in [(-.478,.70),(.477,.985)]:
            for i in range(cols+1):
                x=-.478+.956*i/cols
                box('wall.glazing.bar',(x,y,zmax/2),(.012,.019,zmax),'clear_anodized_aluminum')
            for z in (.035,zmax-.015):
                box('wall.transom',(0,y,z),(.975,.022,.022),'aluminium')
        for i in range(cols):
            x=-.478+.956*(i+.5)/cols
            box('front.glass.panel',(x,-.474,.357),(.956/cols-.011,thin,.626),m,.002)
            for j in range(2):
                y0=-.479+.48*j
                solid_grid(b,'roof.glass.sheet',1,1,lambda a,c,x=x,y0=y0:(x+(a-.5)*(.956/cols-.010),y0+.48*c,.702+.285*((y0+.48*c)+.48)/.96),(0,0,.003),m)
        for i in range(cols+1):
            x=-.478+.956*i/cols
            rod('roof.glazing.rafter',(x,-.48,.70),(x,.48,.986),.006,'aluminium')
        for sx in (-1,1):
            xx=sx*.476
            # Side tolerates a higher back wall and follows the slope at its head.
            extrusion(b,'trapezoidal.end.pane',[(-.47,.04),(.47,.04),(.47,.965),(-.47,.69)],0,xx-.002,xx+.002,m)
            for y in (-.30,.26):box('door.jamb',(xx,y,.35),(.012,.018,.70),'aluminium')
            box('door.head',(xx,-.02,.69),(.012,.57,.018),'aluminium')
        box('handle',( .489,-.25,.37),(.022,.073,.013),'graphite')
        box('wall.flashing',(0,.489,.99),(1,.025,.018),'stainless')
    elif n==386:
        rand=Random(386)
        box('soil.planting.bed',(0,0,.045),(.994,.92,.09),'soil',.15)
        nplants=max(3,round(w/b.layout['detail']['default']))
        leaves=[];faces=[];leaves2=[];faces2=[]
        for j in range(nplants):
            x=-.50+(j+.5)/nplants
            rod('rooted.trunk',(x,0,.07),(x+.006,.012,.85),.037,'bark')
            for sprig in range(12):
                yy=rand.uniform(-.35,.35);xx=x+rand.uniform(-.085,.085);z=rand.uniform(.48,.97)
                rod('growing.shoot',(x,0,.15+.25*rand.random()),(xx,yy,z),.008,'bark')
                for k in range(11):
                    t=.28+.70*k/10
                    px=x+(xx-x)*t+rand.uniform(-.014,.014);py=yy*t+rand.uniform(-.041,.041);pz=.24+(z-.24)*t
                    v,f=(leaves,faces) if (sprig+k)%3 else (leaves2,faces2)
                    base=len(v);s=1 if k%2 else -1;a=rand.uniform(-.039,.039)
                    v.extend([(px,py,pz),(px+a*.5-.015,py+s*.055,pz+.035),(px+a,py+s*.13,pz+.05),(px+a*.5+.014,py+s*.05,pz+.039),(px+a*.5,py+s*.053,pz+.065)])
                    f.extend(tuple(base+t for t in tri) for tri in [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)])
        b.mesh('living.leaf.clusters',leaves,faces,m);b.mesh('new.tip.leaves',leaves2,faces2,'light_leaf')
    elif n==387:
        # Offset two contiguous half-depths for stepped lap edges.
        edge=b.layout['detail']['default']/w
        box('rigid.foam.core.face',(-edge/2,-.245,.491),(1-edge,.50,.982),m,.005)
        box('rigid.foam.rebated.core',(edge/2,.249,.509),(1-edge,.50,.982),m,.005)
        box('foil.face',(-edge/2,-.499,.491),(1-edge,.003,.982),'aluminium',0)
        for j in range(3):
            x=-.27+.27*j
            box('factory.position.mark',(x,-.502,.48),(.003,.003,.13),'graphite',0)
    elif n==388:
        ox=p['opening_width_cm']/w;oy=p['opening_height_cm']/d;t=p['panel_thickness_cm']/h
        frame(b,'hatch.fixed.lining',0,0,.61,1,1,.78,((1-ox)/2,(1-oy)/2),'wood')
        frame(b,'architrave',0,0,.19,1,1,.13,((1-ox)/2+.014,(1-oy)/2+.014),'ivory')
        box('hinged.insulated.lid',(0,0,.15+t/2),(ox-.009,oy-.009,t),m,.025)
        box('lid.thermal.backing',(0,0,.36+t/2),(ox-.044,oy-.047,.28),'light_gray_foam')
        for x in (-.27,.27):cyl('pivot.hinge',(x,oy*.49,.23),(.14,.047,.13),'brass','X',16)
        b.torus('fold.flat.pull',(0,-.29,.095),(.105,.092,.078),'brass','Z',.15)
        box('pull.setplate',(0,-.29,.14),(.141,.126,.04),'brass')
        box('spring.catch',(0,-oy*.492,.30),(.074,.045,.19),'brass')
    elif n==389:
        t=p['panel_thickness_cm']/d
        cyl('post.foot',(0,.045,.025),(.58,.43,.05),'graphite')
        box('square.mail.post',(0,.045,.365),(.24,.17,.68),'smoked_oak',.03)
        box('underbox.mounting.saddle',(0,0,.707),(.76,.85,.044),m)
        profile=[(-.48,.728),(.48,.728),(.48,.874)]
        profile += [(.48*cos(i*pi/20),.874+.126*sin(i*pi/20)) for i in range(1,21)]
        inner=[(x*.969,z-.007 if z>.74 else z+.008) for x,z in profile]
        vs=[];fs=[];length=len(profile)
        for y in (-.474,.49):
            for poly in [profile,inner]:vs.extend((x,y,z) for x,z in poly)
        for j in range(length):
            k=(j+1)%length
            for a,c in [(0,length),(2*length,3*length),(0,2*length),(length,3*length)]:
                fs.append((a+j,a+k,c+k,c+j))
        b.mesh('arched.mailbox.shell',vs,fs,m)
        extrusion(b,'rear.closure',inner,1,.479,.490,m)
        extrusion(b,'front.hinged.panel',inner,1,-.492,-.492+t,m)
        box('letter.slot',(0,-.494,.860),(.58,.006,.040),'black')
        box('flap.grip',(0,-.507,.89),(.25,.030,.019),'brass')
        cyl('door.hinge',(0,-.481,.74),(.71,.045,.024),'brass','X',16)
    else:
        t=p['finish_thickness_cm']/d
        # Backplanes meet at the ceiling and wall, with a stepped ogee exposed toward the room.
        profile=[(.49,1),(-.49,1),(-.49,.925),(-.44,.91),(-.42,.85),(-.37,.82),(-.32,.82),(-.29,.74),(-.24,.70),(-.18,.69),(-.11,.64),(-.055,.55),(.015,.44),(.10,.32),(.18,.27),(.22,.25),(.225,.17),(.29,.15),(.29,.07),(.37,.063),(.38,0),(.49,0),(.49,.12),(.42,.14),(.42,.34)]
        # Keep inside the task envelope at the wall return.
        profile.extend([(.49-t*.70,.82),(.49-t*.70,.90),(.49,.90)])
        extrusion(b,'crown.ogee.cornice',profile,0,-.5,.5,m)
        extrusion(b,'ceiling.bead',[(-.50,.955),(-.482,.948),(-.468,.965),(-.468,.984),(-.50,.982)],0,-.5,.5,m)


def outdoor(n,b):
    p=b.params;w,d,h=b.dims;box=b.box;rod=b.rod;cyl=b.cyl
    m=b.layout['material']['proposed_default']
    if n==391:
        steps=max(4,round(h/18));rise=1/steps;run=1/steps;th=p['panel_thickness_cm']/h
        # Cut stringer top follows tread undersides, including the low first-step notch.
        for x in (-.37,0,.37):
            verts=[]; faces=[]; index={}
            def vi(point):
                key=tuple(round(v,9) for v in point)
                if key not in index:
                    index[key]=len(verts); verts.append(point)
                return index[key]
            for j in range(steps):
                y0=j/steps-.5; y1=(j+1)/steps-.5
                z0=.78*j/steps; z1=.78*(j+1)/steps; top=(j+1)/steps-th
                profile=[(y0,z0),(y1,z1),(y1,top),(y0,top)]
                if j: profile.append((y0,j/steps-th))
                left=[vi((x-.022,y,z)) for y,z in profile]
                right=[vi((x+.022,y,z)) for y,z in profile]
                # Triangulate side caps around an interior point to preserve the riser seam.
                for ring,side in [(left,x-.022),(right,x+.022)]:
                    center=vi((side,(y0+y1)/2,(.5*(z0+z1)+top)/2))
                    for k in range(len(ring)): faces.append((center,ring[k],ring[(k+1)%len(ring)]))
                for k in [0,2,3]+([1] if j==steps-1 else []):
                    k2=(k+1)%len(left)
                    faces.append((left[k],left[k2],right[k2],right[k]))
            b.mesh('notched.stair.stringer',verts,faces,'smoked_oak')
        for j in range(steps):
            for xx in (-.37,0,.37):
                box('tread.clasp.bearer',(xx,-.50+(j+.5)*run,(j+1)*rise-th-.012),(.059,.96*run,.043),'smoked_oak')
            for a in range(2):
                y=-.50+(j+(a+.5)/2)*run
                box('paired.wood.tread.plank',(0,y,(j+1)*rise-th/2),(1,run*.487,th),m,.04)
        for s in (-1,1):
            box('landing.fascia',(s*.36,.486,.833),(.047,.028,.29),'smoked_oak')
    elif n==392:
        # Four framed leaves fold alternately; the outer vertices coincide at each hinge line.
        t=p['panel_thickness_cm']/d
        for j in range(4):
            x0=-.49+j*.245;x1=x0+.245;y0=-.429 if j%2==0 else .429;y1=-y0
            def coord(s,off,z):return (x0+(x1-x0)*s,y0+(y1-y0)*s+off,z)
            def panel(name,a,c,lo,hi,front,back,mat):
                pts=[coord(s,o,z) for o in (front,back) for z in (lo,hi) for s in (a,c)]
                return b.mesh(name,pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
            for a,c in [(0,.063),(.937,1)]:panel('screen.stile',a,c,0,1,-t/2,t/2,m)
            for lo,hi in [(.03,.08),(.415,.447),(.945,1)]:panel('screen.rail',.06,.94,lo,hi,-t/2,t/2,m)
            panel('opaque.lower.panel',.059,.941,.075,.42,-t*.19,t*.19,m)
            panel('linen.upper.inset',.058,.942,.442,.952,-t*.16,t*.16,'woven')
            if j<3:
                for z in (.20,.76):cyl('hinge.knuckle',(x1,y1,z),(.019,.059,.105),'brass','Z',16)
    elif n==393:
        sp=p['post_spacing_cm']/w
        for x in (-sp/2,sp/2):
            for y in (-.373,.373):
                box('post.shoe',(x,y,.035),(.057,.080,.07),'graphite')
                box('cedar.post',(x,y,.454),(.044,.062,.842),m)
                for end in [(x-.09*(1 if x>0 else -1),y,.875),(x,y-.13*(1 if y>0 else -1),.873)]:
                    rod('post.knee',(x,y,.718),end,.018,m)
        for y in (-.39,.39):
            box('double.main.beam',(0,y,.862),(.99,.048,.085),'smoked_oak')
        for j in range(10):
            x=-.461+j*.922/9
            box('pergola.rafter',(x,0,.922),(.030,1,.082),m)
        for k in range(7):
            y=-.464+k*.928/6
            box('top.purlin',(0,y,.966),(1,.024,p['panel_thickness_cm']/h),'cedar')
    elif n==394:
        sp=p['post_spacing_cm']/w
        for x in (-sp/2,sp/2):
            box('screen.upright',(x,.17,.50),(.050,.56,1),'smoked_oak')
            box('post.foot',(x,.13,.026),(.069,.73,.052),'steel')
        for z in (.12,.53,.92):box('rear.batten',(0,.19,z),(.988,.245,.034),'smoked_oak')
        nslats=max(8,round(w/11))
        for i in range(nslats):
            x=(i+.5)/nslats-.5
            box('privacy.slatted.screen',(x,.086-p['panel_thickness_cm']/d/2,.521),(.77/nslats,p['panel_thickness_cm']/d,.958),m,.04)
    elif n==395:
        sp=p['post_spacing_cm']/w;t=p['panel_thickness_cm']/d
        for x in (-sp/2,sp/2):
            box('grooved.fencepost',(x,0,.477),(.055,.76,.954),'smoked_oak')
            b.lathe('post.cap.finial',(x,0,.973),(.070,1,.054),[(0,0),(1,0),(1,.28),(.48,.67),(0,1)],'graphite',4)
        for z in (.16,.86):box('fence.rail',(0,.064,z),(sp,.42,.058),'smoked_oak')
        ct=max(9,round(w/14))
        for j in range(ct):
            x=sp*((j+.5)/ct-.5)
            box('tongue.groove.board',(x,-.14,.515),(sp/ct*1.002,t,.868),m,.02)
        box('board.weather.cap',(0,-.128,.953),(sp+.018,.42,.035),'smoked_oak')
    elif n==396:
        t=min(.52,p['panel_thickness_cm']/h)
        # Concrete substrate and sloping finish layer share a continuous inclined interface.
        extrusion(b,'concrete.slope.base',[(-.5,0),(.5,0),(.5,1-t),(-.46,.018)],0,-.495,.495,'gray_cast_concrete')
        outline=[(-.5,0),(-.46,.018),(.5,1-t),(.5,1),(.455,1),(-.5,.04)]
        extrusion(b,'sloping.ramp.surface',outline,0,-.50,.50,m)
        for j in range(1,14):
            y=-.46+.85*j/14;z=.04+(y+.5)/.955*.96
            box('broom.finish.band',(0,y,z-.001),(.975,.003,.012),'gray_cast_concrete',.015)
    elif n==397:
        count=max(3,round((h-6)/b.layout['detail']['default']));cw=.165;ch=.91/count
        for j in range(1,count+1):
            box('mortar.bed',(0,.012*max(0,j-1),j*ch),(.995,.84-.016*j,.04*ch),'mortar',.01)
        for j in range(count):
            shift=-cw*.5 if j%2 else 0
            for i in range(8):
                lo=max(-.5,-.5+shift+i*cw);hi=min(.5,-.5+shift+(i+1)*cw)
                if hi-lo<.016:continue
                box('staggered.block',((lo+hi)/2,.012*j,(j+.5)*ch),((hi-lo)-.002,.905-.016*j,ch*.985),m,.065)
        for i in range(6):
            box('coping.stone',((i+.5)/6-.5,0,.955),(1/6-.0025,1,.09),'gray_cast_concrete',.045)
    elif n==398:
        ox=p['opening_width_cm']/w;oy=p['opening_height_cm']/d;gt=p['panel_thickness_cm']/h
        frame(b,'apron.flashing',0,0,.025,1,1,.05,((1-ox)/2,(1-oy)/2),'graphite')
        frame(b,'insulated.curb',0,0,.46,ox+.092,oy+.075,.83,(.045,.036),'smoked_oak')
        frame(b,'weather.gasket',0,0,.865,ox+.089,oy+.071,.055,(.047,.039),'rubber')
        box('insulating.glass.unit',(0,0,.88),(ox+.064,oy+.052,gt),m,.008)
        frame(b,'retaining.glazing.cap',0,0,.935,ox+.112,oy+.089,.13,(.041,.033),'clear_anodized_aluminum')
    elif n==399:
        dia=b.layout['detail']['default']/w
        cyl('ground.baseplate',(0,0,.021),(1,1,.042),m,'Z',36)
        b.lathe('bollard.tube',(0,0,.511),(dia,dia,.977),[(0,0),(.98,0),(1,.04),(1,.937),(.97,.963),(.78,.985),(.38,.998),(0,1)],m,40)
        for j in range(4):
            a=pi/4+j*pi/2
            cyl('anchor.bolt',(.41*cos(a),.41*sin(a),.055),(.088,.088,.036),'stainless','Z',6)
        b.lathe('reflective.alert.band',(0,0,.86),(dia*1.012,dia*1.012,.036),[(.985,0),(1,0),(1,1),(.985,1),(.985,0)],'amber',32)
    else:
        edge=b.layout['detail']['default']/h
        # Reveal routed in the front face, bevelled crown and two rear relief grooves.
        outline=[(-.50,0),(-.50,.72),(-.41,.737),(-.41,.761),(-.50,.777),(-.50,1-edge),(-.29,1),(.50,1),(.50,.66),(.40,.647),(.40,.617),(.50,.61),(.50,.38),(.40,.373),(.40,.343),(.50,.334),(.50,0)]
        extrusion(b,'skirting.routed.profile',outline,0,-.5,.5,m)
        extrusion(b,'lower.edge.fillet',[(-.502,.049),(-.51,.054),(-.51,.068),(-.502,.074),(-.49,.07),(-.49,.05)],0,-.5,.5,'smoked_oak')

