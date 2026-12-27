"""Group 04. Fitness storage, warehouse machinery and exhibition furniture B251–300."""
import math
from .geometry import tune, clear_glazing

def positions(count,lo,hi):
    return [(lo+hi)/2] if count==1 else [lo+(hi-lo)*j/(count-1) for j in range(count)]

def panel(b,name,corners,thickness,material):
    # Four corners of the top plane, with a parallel underside.
    verts=list(corners)+[(x,y,z-thickness) for x,y,z in corners]
    faces=[(0,1,2,3),(4,7,6,5)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    return b.mesh(name,verts,faces,material)

def plate(b,name,x,y,z,w,d,h,mat):return b.box(name,(x,y,z),(w,d,h),mat)
def wheels(b,diam,deck,main):
    w,d,h=b.dims;r=diam/2;ax=r/w;az=r/h;dy=diam/d
    count=b.params.get('wheel_count',4)
    for x in positions(count//2,-.42+ax/2,.42-ax/2):
        for y in (-.39,.39):
            b.cyl('castor.tyre',(x,y,az),(2*ax,.25*dy,2*az),'rubber','Y',16)
            b.cyl('castor.axle',(x,y,az),(.57*ax,.36*dy,.57*az),'steel','Y',12)
            for sign in (-1,1):b.rod('fork.cheek',(x,y+sign*.15*dy,az),(x,y+sign*.15*dy,deck),.012,'steel')
            plate(b,'castor.mount',x,y,deck,.095,.12,.018,main)
def upright(b,x,y,lo,hi,mat):plate(b,'frame.post',x,y,(lo+hi)/2,.032,.045,hi-lo,mat)
def cabinet(b,lo,hi,mat,back=True):
    for x in (-.482,.482):plate(b,'case.gable',x,0,(hi+lo)/2,.036,.97,hi-lo,mat)
    for z in (lo+.016,hi-.016):plate(b,'case.cap',0,0,z,.95,.97,.032,mat)
    if back:plate(b,'case.back',0,.466,(hi+lo)/2,.95,.03,hi-lo,mat)
def stand(b,mat,x=0,y=0,top=.65):
    b.cyl('floor.plinth',(x,y,.031),(.65,.77,.062),mat,segments=24)
    b.cyl('post.flange',(x,y,.072),(.24,.27,.035),'steel',segments=16)
    b.cyl('stand.column',(x,y,(.08+top)/2),(.095,.11,top-.08),mat,segments=16)
def wallplate(b,x,z,w,h,mat):
    plate(b,'backplate',x,.46,z,w,.08,h,mat)
    for a in (-1,1):
        for c in (-1,1):
            b.cyl('fastener', (x+a*w*.32,.413,z+c*h*.34),(.024,.023,.022),'chrome','Y',10)
def board(b,z,w,d,mat):plate(b,'shelf.deck',0,0,z,w,d,.025,mat)
def build(n,b):
    p=b.params;w,d,h=b.dims
    m=next(p[k] for k in p if k.endswith('_material_ref') or k.endswith('_finish_ref'))
    part=b.resolved['parts'];levels=part.get('层面局部标高_cm',[])
    deck=(p.get('wheel_diameter_cm',0)+3)/h
    if n==251:
        for i in range(3):
            z=.12+i*.37;span=.96-i*.17
            for y in (-.38+i*.13,-.12+i*.13):
                plate(b,'bell.rest.channel',0,y,z,span,.09,.052,m)
            for x in (-span/2+.02,span/2-.02):
                plate(b,'channel.return',x,-.25+i*.13,z,.035,.37,.10,'steel')
                b.rod('pyramid.strut',(x*1.04,-.3,0),(x,-.25+i*.13,z),.021,'steel')
        for x in (-.43,.43):
            plate(b,'side.sled',x,0,.022,.11,1,.044,'black')
            b.rod('rear.brace',(x,.46,.04),(x*.73,.1,.88),.025,'steel')
    elif n==252:
        wallplate(b,0,.5,.94,.96,'steel')
        for x in (-.24,.24):
            plate(b,'clevis.lug',x,.22,.49,.12,.43,.30,'steel')
        b.cyl('clevis.pin',(0,.06,.49),(.62,.12,.10),'chrome','X',16)
        b.torus('rope.anchor.ring',(0,-.16,.49),(.65,.62,.16),m,'Z',.21)
    elif n==253:
        for x in (-.38,.38):
            wallplate(b,x,.5,.16,.95,'steel')
            b.rod('upper.arm',(x,.43,.83),(x,-.42,.85),.038,'steel')
            b.rod('diagonal.brace',(x,.43,.13),(x,-.40,.84),.034,'steel')
        b.cyl('pullup.crossbar',(0,-.42,.85),(1,.09,.088),m,'X',20)
        for x in (-.37,.37):b.cyl('grip',(x,-.42,.85),(.20,.116,.11),'rubber','X',16)
    elif n in (254,255):
        if n==255:
            for x in (-.43,.43):wallplate(b,x,.5,.1,1,'steel')
        for zcm in levels:
            z=zcm/h
            for x in (-.45,.45):
                b.rod('cantilever.end',(x,.42,z),(x,-.44,z),.018,'steel')
                if n==255:b.rod('toe.stop',(x,-.44,z),(x,-.44,z+.075),.021,m)
            if n==254:
                for y in (-.18,.18):b.rod('ball.cradle',(-.47,y,z),(.47,y,z),.036,m)
            else:
                plate(b,'foamroller.cradle',0,-.02,z,.96,.86,.025,m)
                plate(b,'front.retainer',0,-.45,z+.04,.95,.045,.09,m)
        if n==254:
            for x in (-.46,.46):
                for y in (-.43,.43):upright(b,x,y,0,1,'steel')
                for z in (.03,.97):plate(b,'side.tie',x,0,z,.035,.91,.034,'steel')
    elif n==256:
        wallplate(b,0,.49,1,.92,'steel')
        for x in (-.3,.3):
            b.cyl('mat.hanging.peg',(x,-.01,.5),(.048,.89,.18),m,'Y',20)
            b.cyl('peg.endstop',(x,-.46,.51),(.065,.055,.24),'rubber','Y',18)
    elif n==257:
        # The built depth -.43..+.48 is the full envelope depth: the wall connector keeps the backing
        # mount_offset_cm off the wall and the mirror build-up takes the remaining depth.
        rear=.48-.91*p['mount_offset_cm']/d;s=(rear+.43)/.66;seat=.09*s
        def body(y):return -.43+(y+.43)*s
        for z in (.055,.945):
            if p['mount_type']=='wall_rail':plate(b,'rear.hanger',0,(.48+rear-seat)/2,z,.97,.48-rear+seat,.07,'metal')
            else:
                for x in positions(4,-.42,.42):
                    b.cyl('wall.standoff.barrel',(x,(.48+rear-seat)/2,z),(3.2/w,.48-rear+seat,3.2/h),'metal','Y',16)
                    b.cyl('standoff.wall.rosette',(x,.48-.137/d,z),(6/w,.273/d,6/h),'metal','Y',20)
        for x in (-1/3,0,1/3):
            plate(b,'mirror.backing',x,body(.06),.50,1/3-.001,.34*s,1,'black')
            plate(b,'mirror.panel',x,body(-.19),.5,1/3-.0015,.14*s,.995,m)
        for z in (.008,.992):plate(b,'perimeter.trim',0,body(-.12),z,1,.62*s,.016,'silver')
    elif n==258:
        for x in (-.39,.39):
            wallplate(b,x,.53,.10,.9,'steel')
            for z in (.39,.83):
                b.rod('barre.return',(x,.45,z-.13),(x,-.29,z-.03),.029,'steel')
                b.cyl('barre.saddle',(x,-.29,z-.023),(.07,.21,.075),'steel',segments=16)
        for z in (.39,.83):b.cyl('dance.barre',(0,-.29,z),(1,.15,.043),m,'X',24)
    elif n==259:
        panel(b,'overhang.plywood',[(-.49,.33,.045),(.49,.33,.045),(.49,-.43,1),(-.49,-.43,1)],.019,m)
        for x in (-.43,.43):
            upright(b,x,.45,0,.98,'steel')
            b.rod('wall.standoff',(x,.45,.98),(x,-.40,.98),.023,'steel')
            b.rod('wall.truss',(x,.45,.08),(x,-.40,.98),.023,'steel')
        for row in range(7):
            for j in range(3):
                z=.14+row*.122+((row+j)%2)*.038;x=(j-1)*.29+.045*math.sin(4*j+row)
                y=.33-(z-.045)*.796
                b.ell('bolt-on.hold',(x,y-.032,z),(.060+.019*((j+row)%3),.095,.035+.013*(j%2)),['ochre','teal','terracotta','blue'][(row+2*j)%4])
    elif n==260:
        z=p['seat_height_cm']/h;sd=p['seat_depth_cm']/d
        for x in (-.45,0,.45):
            plate(b,'bench.trestle',x,-.5+sd/2,z/2,.046,sd*.88,z,'metal')
        plate(b,'seating.slat',0,-.5+sd/2,z-.014,.98,sd,.028,m)
        plate(b,'integrated.sill',0,.025,.037,.991,.34,.074,'graphite')
        for x in (-1/3,0,1/3):
            plate(b,'locker.carcass',x,.25,.49,.331,.48,.98,'graphite')
            plate(b,'hinged.locker.front',x,.004,.51,.319,.025,.94,'oak')
            plate(b,'recess.handle',x+.11,-.015,.56,.035,.018,.07,'black')
            for j in range(3):plate(b,'vent.slot',x,-.011,.88+j*.025,.19,.01,.008,'graphite')
    elif n in (261,262,263,264):
        count=p['module_count']; spans=positions(count+1,-.475,.475)
        # Bay members stop module_spacing_cm apart at every shared upright; the outer ends keep their reach.
        seam=p.get('module_spacing_cm',0)/w
        def bays(reach):
            return [(spans[j]+seam/2 if j else -reach,spans[j+1]-seam/2 if j<count-1 else reach) for j in range(count)] if seam else [(-reach,reach)]
        for x in spans:
            if n==262:
                upright(b,x,.37,.02,1,'blue');plate(b,'cantilever.foot',x,-.01,.025,.078,1,.05,'blue')
            else:
                for y in (-.43,.43):
                    upright(b,x,y,0,1,'blue')
                    plate(b,'column.baseplate',x,y,.009,.062,.075,.018,'steel')
                b.rod('end.diagonal',(x,-.43,.09),(x,.43,.9),.011,'steel')
        if n==262:
            # Rear ties are per-bay channels wider than the column section, so they stand proud of the column
            # front and back and the module_spacing_cm seam between two bay ties shows on every shared column.
            # They sit clear of every arm and knee brace level.
            for z in (.19,.80):
                for a,c in bays(.485):plate(b,'rear.rack.tie',(a+c)/2,.37,z,c-a,.085,.035,'steel')
        for j,zcm in enumerate(levels):
            z=zcm/h
            if n==262:
                for x in spans:
                    plate(b,'cantilever.arm',x,-.04,z,.049,.83,.035,m)
                    plate(b,'cantilever.endstop',x,-.45,z+.025,.053,.04,.07,'amber')
                    b.rod('arm.knee',(x,.37,max(.005,z-.065)),(x,.08,z),.018,'steel')
            else:
                for y in (-.43,.43):
                    for a,c in bays(.485):plate(b,'shelf.crossbeam',(a+c)/2,y,z,c-a,.065,.033,m if n!=264 else 'amber')
                if n==261:
                    for x in positions(6,-.39,.39):plate(b,'pallet.support',x,0,z+.009,.029,.88,.022,'steel')
                if n==263:
                    board(b,z+.018,.96,.88,m)
                    for x in positions(count,-.32,.32):
                        plate(b,'bin.floor',x,-.03,z+.042,.76/count,.67,.023,'blue')
                        for s in (-1,1):plate(b,'bin.sidewall',x+s*.37/count,-.03,z+.1,.018,.67,.133,'blue')
                        plate(b,'bin.back',x,.29,z+.1,.76/count,.025,.136,'blue')
                        plate(b,'bin.pick.lip',x,-.36,z+.065,.76/count,.025,.06,'blue')
                if n==264:
                    for x in spans:b.rod('gravity.roller.track',(x,-.45,z+.02),(x,.45,z+.071),.012,m)
                    for y in positions(10,-.4,.4):
                        for a,c in bays(.4625):b.cyl('gravity.roller',((a+c)/2,y,z+.038+(y+.4)*.052),(c-a,.045,.026),'steel','X',12)
                    plate(b,'pick.endstop',0,-.46,z+.071,.96,.033,.064,m)
    elif n==265:
        wheels(b,p['wheel_diameter_cm'],deck,m)
        for x in (-.43,.43):
            for y in (-.39,.39):upright(b,x,y,deck,.98,'steel')
        for zcm in part['四层托板标高_cm']:
            z=zcm/h;board(b,z,.98,.95,m)
            for x in (-.475,.475):plate(b,'shelf.edge',x,0,z+.019,.03,.95,.04,m)
        b.rod('push.handle',(-.43,.39,.98),(.43,.39,.98),.027,'rubber')
    elif n in (266,267):
        top=.78 if n==266 else .96
        for x in (-.46,.46):
            for y in (-.43,.43):upright(b,x,y,.012,top,'steel')
        board(b,top,.99,.99,m)
        if n==266:
            plate(b,'scale.pan',-.19,-.04,top+.016,.34,.68,.026,'brushed_steel')
            b.rod('indicator.mast',(-.30,.38,top),(-.30,.38,.96),.018,'steel')
            plate(b,'indicator.housing',-.30,.38,.961,.19,.10,.078,'black')
            plate(b,'weight.display',-.30,.324,.965,.14,.012,.043,'display')
        else:
            for z in levels:board(b,min(.8,z/h),.94,.83,m)
            for x in (-.31,.31):plate(b,'roll.bracket',x,.28,.80,.033,.23,.34,'metal')
            b.cyl('label.spool',(0,.28,.77),(.63,.22,.15),'paper','X',20)
            plate(b,'rear.cable.tray',0,.39,.87,.66,.16,.11,'black')
    elif n in (268,269,270):
        for x in (-.42,.42):
            for y in (-.37,.37):
                high=.68 if n!=270 else .84-(y+.37)*.51
                upright(b,x,y,.015,high,'steel')
                plate(b,'levelling.pad',x,y,.012,.078,.10,.024,'rubber')
        if n==268:
            for y in (-.44,.44):plate(b,'straight.sidebeam',0,y,.83,1,.055,.17,m)
            for x in positions(23,-.475,.475):b.cyl('conveyor.roller',(x,0,.92),(.04,.84,.096),'steel','Y',14)
            for x in (-.42,.42):
                plate(b,'underframe',x,0,.69,.055,.94,.19,'steel')
        elif n==269:
            # Quarter-annular belt with two continuous curved guide edges.
            for j in range(16):
                a=math.pi*j/32;t=math.pi*(j+1)/32
                def pt(rad,ang,z):return (-.48+rad*math.cos(ang),-.48+rad*math.sin(ang),z)
                panel(b,'arc.belt.segment',[pt(.42,a,.85),pt(.98,a,.85),pt(.98,t,.85),pt(.42,t,.85)],.085,'rubber')
                for rad in (.42,.98):panel(b,'curved.guide',[pt(rad-.012,a,.94),pt(rad+.012,a,.94),pt(rad+.012,t,.94),pt(rad-.012,t,.94)],.18,m)
            for x in (-.42,.42):plate(b,'arc.transom',x,0,.69,.065,.94,.17,'steel')
            plate(b,'motor.frame',.13,-.43,.72,.18,.12,.14,'steel')
            b.cyl('gearmotor',(.13,-.43,.66),(.22,.16,.16),'blue','X',18)
        else:
            for x in (-.46,.46):
                panel(b,'chute.side',[(x-.018,-.49,1),(x+.018,-.49,1),(x+.018,.49,.48),(x-.018,.49,.48)],.18,m)
            panel(b,'chute.bed',[(-.46,-.49,.85),(.46,-.49,.85),(.46,.49,.33),(-.46,.49,.33)],.028,m)
    elif n in (271,272):
        if n==271:
            for x in (-.27,.27):
                panel(b,'tapered.pallet.fork',[(x-.116,-.49,.068),(x+.116,-.49,.068),(x+.116,.28,.145),(x-.116,.28,.145)],.044,m)
                b.cyl('fork.load.roller',(x,-.38,.037),(.18,.061,.074),'rubber','X',16)
            plate(b,'fork.bridge',0,.23,.148,.78,.18,.095,'ochre')
            b.cyl('hydraulic.pump',(0,.31,.21),(.21,.13,.22),'steel',segments=18)
            b.cyl('steering.wheel',(0,.34,.088),(.23,.16,.176),'rubber','X',18)
            b.rod('drawbar.stem',(0,.31,.29),(0,.43,.81),.034,m)
            for x in (-.21,.21):b.rod('grip.leg',(0,.43,.81),(x,.46,.96),.029,m)
            b.rod('drawbar.grip',(-.21,.46,.96),(.21,.46,.96),.036,'rubber')
        else:
            for x in (-.38,.38):
                b.cyl('truck.tyre',(x,.28,.12),(.17,.47,.24),'rubber','X',20)
                b.rod('truck.stile',(x*.80,.05,.09),(x*.8,.36,.96),.029,m)
                b.rod('rear.kickbrace',(x*.80,.05,.14),(x,.28,.14),.032,m)
            b.cyl('through.axle',(0,.28,.12),(.81,.055,.033),'steel','X',16)
            for z in (.27,.49,.73,.965):
                y=.05+(z-.09)*.36
                b.rod('back.crossrail',(-.30,y,z),(.30,y,z),.032,'rubber' if z>.9 else m)
            panel(b,'toe.blade',[(-.47,-.5,.022),(.47,-.5,.022),(.47,.10,.09),(-.47,.10,.09)],.018,m)
    elif n==273:
        dz=p['wheel_diameter_cm']/h;wheels(b,p['wheel_diameter_cm'],dz+.014,m)
        for x in (-.41,.41):
            plate(b,'rolling.chassis',x,0,dz+.018,.067,.93,.05,'steel')
            b.rod('inclined.stringer',(x,-.45,dz+.05),(x,.23,.66),.032,m)
            b.rod('platform.rear.leg',(x,.43,dz),(x,.43,.66),.031,m)
            b.rod('platform.guardrail',(x,.12,.65),(x,.12,.98),.022,m)
            b.rod('rear.guard.post',(x,.43,.64),(x,.43,.98),.022,m)
            b.rod('guard.top',(x,.12,.98),(x,.43,.98),.022,m)
            b.rod('stair.handrail',(x,-.43,.41),(x,.12,.98),.022,m)
        plate(b,'platform.deck',0,.29,.655,.90,.38,.035,'metal')
        b.rod('rear.guard',(-.41,.43,.98),(.41,.43,.98),.022,m)
        for j in range(4):
            z=dz+.11+j*.124;y=-.40+j*.145
            plate(b,'anti-slip.tread',0,y,z,.84,.17,.028,'metal')
    elif n==274:
        plate(b,'anchor.flange',0,0,.025,1,1,.05,m)
        b.cyl('bollard.shaft',(0,0,.51),(.58,.58,.93),m,segments=32)
        for x in (-.37,.37):
            for y in (-.37,.37):b.cyl('anchor.bolt',(x,y,.06),(.11,.11,.055),'steel',segments=6)
        for z in (.74,.85):b.cyl('reflective.band',(0,0,z),(.59,.59,.048),'amber',segments=32)
        b.ell('weather.cap',(0,0,.975),(.58,.58,.05),m)
    elif n==275:
        plate(b,'mounting.backplate',0,.39,.5,1,.20,1,'steel')
        for x in (-.41,.41):b.cyl('fixing.bolt',(x,.22,.5),(.08,.18,.14),'steel','Y',6)
        for x in positions(6,-.32,.32):b.box('laminated.rubber.pad',(x,-.08,.5),(.122,.83,.91),m,.12)
        for z in (.17,.83):b.cyl('clamp.tie',(0,-.01,z),(.86,.16,.07),'metal','X',12)
    elif n==276:
        for x in (-.455,.455):plate(b,'pit.sideframe',x,0,.25,.07,.99,.5,'steel')
        for y in (-.42,.42):plate(b,'pit.crossframe',0,y,.09,.93,.09,.18,'steel')
        panel(b,'dock.deck',[(-.49,-.28,.87),(.49,-.28,.87),(.49,.49,1),(-.49,.49,1)],.065,m)
        panel(b,'hinged.lip',[(-.48,-.5,.81),(.48,-.5,.81),(.48,-.28,.87),(-.48,-.28,.87)],.044,m)
        plate(b,'ram.crossmember',0,.28,.13,.93,.09,.10,'steel')
        for x in (-.455,.455):plate(b,'rear.trunnion',x,.44,.70,.068,.11,.52,'steel')
        b.cyl('lip.hinge.pin',(0,-.28,.84),(.97,.032,.088),'steel','X',16)
        for x in (-.26,.26):b.rod('lift.ram',(x,.28,.13),(x,-.17,.82),.049,'chrome')
    elif n==277:
        wheels(b,p['wheel_diameter_cm'],deck,m);board(b,deck,.98,.95,'metal')
        for x in (-.46,.46):
            for y in (-.43,.43):upright(b,x,y,deck,1,m)
            for y in positions(8,-.42,.42):b.rod('side.mesh.wire',(x,y,deck),(x,y,.99),.005,m)
            for z in positions(10,deck+.035,.99):b.rod('side.horizontal',(x,-.43,z),(x,.43,z),.005,m)
        for y in (-.43,.43):
            for x in positions(10,-.45,.45):b.rod('door.or.back.wire',(x,y,deck),(x,y,.99),.005,m)
            for z in positions(10,deck+.03,.99):b.rod('mesh.crosswire',(-.46,y,z),(.46,y,z),.006,m)
        for z in (deck+.15,.83):b.cyl('gate.hinge',(-.46,-.43,z),(.047,.055,.05),'steel',segments=12)
        plate(b,'gate.latch',.43,-.465,.61,.092,.073,.045,'amber')
    elif n==278:
        # Tapered injection moulding with hollow interior and removable overhanging lid.
        for s in (-1,1):
            panel(b,'bin.long.side',[(s*.46,-.45,.09),(s*.46,.45,.09),(s*.49,.48,.9),(s*.49,-.48,.9)],.03,m)
            panel(b,'bin.end.wall',[(-.46,s*.45,.09),(.46,s*.45,.09),(.49,s*.48,.9),(-.49,s*.48,.9)],.03,m)
        board(b,.062,.928,.914,m);plate(b,'nesting.lid',0,0,.925,1,1,.092,m)
        for y in (-.43,.43):plate(b,'stack.locator',0,y,.982,.89,.037,.036,m)
        for x in (-.49,.49):plate(b,'hand.grip',x,0,.74,.018,.33,.094,'black')
    elif n==279:
        for x in (-.38,0,.38):
            plate(b,'runner.bottom',x,0,.084,.21,1,.168,m)
            for y in (-.38,0,.38):plate(b,'spacer.block',x,y,.47,.20,.19,.61,m)
        for y in (-.39,0,.39):plate(b,'transverse.bearer',0,y,.79,1,.21,.12,m)
        for x in positions(7,-.43,.43):plate(b,'deck.plank',x,0,.925,.12,1,.15,m)
    elif n==280:
        plate(b,'stand.base',0,0,.025,.96,.95,.05,m)
        upright(b,0,.25,.05,1,m)
        for z in (.27,.78):
            b.rod('spindle.arm',(0,.25,z),(0,-.19,z),.036,'steel')
        b.cyl('roll.mandrel',(0,-.19,.53),(.085,.085,.54),'steel',segments=16)
        for z in (.32,.73):b.cyl('roll.flange',(0,-.19,z),(.35,.36,.034),'graphite',segments=20)
        b.cyl('stretch.film',(0,-.19,.526),(.32,.33,.39),'clear_glass',segments=28)
        b.rod('crank',(0,.25,.88),(.31,.25,.88),.024,'steel')
        b.cyl('crank.grip',(.31,.10,.88),(.071,.32,.033),'rubber','Y',16)
    elif n==281:
        xs=positions(p['module_count']+1,-.475,.475)
        for x in xs:
            plate(b,'post.footplate',x,0,.025,.052,1,.05,'metal')
            plate(b,'guard.post',x,0,.5,.042,.52,1,m)
            for y in (-.34,.34):b.cyl('anchor.head',(x,y,.06),(.012,.13,.032),'steel',segments=6)
        for j in range(len(xs)-1):
            for z in (.37,.77):plate(b,'guardrail.segment',(xs[j]+xs[j+1])/2,-.20,z,xs[j+1]-xs[j],.31,.09,m)
    elif n==282:
        plate(b,'weigh.frame',0,.09,.37,.94,.73,.37,'steel')
        for x in (-.39,.39):
            for y in (-.24,.40):b.cyl('load.cell',(x,y,.15),(.084,.084,.30),'rubber',segments=16)
        for x in (-.39,.39):
            for y in (-.24,.40):b.cyl('load.button',(x,y,.57),(.054,.054,.14),'metal',segments=12)
        plate(b,'weighing.platform',0,.09,.805,.98,.79,.39,m)
        panel(b,'entry.ramp',[(-.49,-.5,.036),(.49,-.5,.036),(.49,-.30,.99),(-.49,-.30,.99)],.031,m)
    elif n==283:
        cols=p['module_count']; cabinet(b,.03,.99,'metal')
        for zcm in levels:
            z=zcm/h;board(b,z,.97,.94,'steel')
            for x in positions(cols,-.47+.47/cols,.47-.47/cols):
                wid=.9/cols
                for sign in (-1,1):plate(b,'tote.wall',x+sign*wid*.48,-.035,z+.105,.012,.80,.19,m)
                plate(b,'tote.base',x,-.035,z+.022,wid,.80,.031,m)
                plate(b,'tote.front',x,-.42,z+.061,wid,.035,.085,m)
                plate(b,'label.holder',x,-.445,z+.06,wid*.60,.012,.036,'paper')
    elif n==284:
        wallplate(b,0,.46,.90,.89,'steel')
        b.box('charger.housing',(0,.045,.55),(.88,.73,.85),m,.12)
        plate(b,'status.screen',0,-.33,.75,.49,.025,.16,'display')
        for j in range(6):plate(b,'vent.louvre',-.21,-.319,.34+j*.034,.28,.018,.014,'graphite')
        pts=[(.24,-.34,.36),(.3,-.42,.13),(.10,-.43,.04),(-.15,-.42,.06),(-.23,-.4,.27)]
        for i in range(len(pts)-1):b.rod('charging.lead',pts[i],pts[i+1],.026,'rubber')
        b.box('connector.dock',(-.23,-.37,.33),(.17,.20,.20),'graphite',.10)
    elif n==285:
        plate(b,'aisle.sign',0,0,.29,1,.33,.58,m)
        for x in (-.37,.37):
            b.rod('hanger',(x,0,.58),(x,0,.98),.031,'metal')
            plate(b,'ceiling.shoe',x,0,.98,.075,1,.04,'metal')
        for x in (-.23,-.03,.18):plate(b,'marker.glyph',x,-.18,.3,.08,.035,.21,'ivory')
    elif n in (286,287,300):
        lo=.38 if n==286 else .08 if n==287 else .12
        if n==286:plate(b,'exhibit.pedestal',0,0,lo/2,.96,.94,lo,m)
        if n==300:plate(b,'cabinet.plinth',0,0,lo/2,.95,.94,lo,'graphite')
        posts=(-.473,.473)
        for x in posts:
            for y in (-.46,.46):upright(b,x,y,lo,.99,m if n!=287 else 'metal')
        board(b,lo+.011,.97,.96,'walnut' if n==286 else m)
        board(b,.981,.98,.98,m if n!=287 else 'metal')
        glass='smoked_glass' if p.get('glass_transmission')=='slight_tint' else 'clear_glass'
        door_parts=[plate(b,'glazed.front',0,-.467,(1+lo)/2,.92,.012,.94-lo,glass)]
        if n!=300:
            # Framed door leaf: the pane sits in slim stiles and rails, and the knob is fixed to the lock stile.
            fin='black_anodized' if n==286 else 'satin_steel';sw,dt,z0,z1=3.,1.2 if n==286 else 1.,lo+.027,.965
            for s in (-1,1):door_parts.append(plate(b,'door.stile',s*(.4565-sw/2/w),-.467,(z0+z1)/2,sw/w,dt/d,z1-z0,fin))
            for z in (z0+sw/2/h,z1-sw/2/h):door_parts.append(plate(b,'door.rail',0,-.467,z,.913-(2*sw-.2)/w,(dt-.2)/d,sw/h,fin))
        if n==286:
            for z in (lo+.0235+.4/h,.9685-.4/h):  # glazing beads seat the fixed panes on the deck and under the top
                for x in posts:plate(b,'glazing.bead',x,0,z,1.4/w,.877,.9/h,'black_anodized')
                plate(b,'glazing.bead',0,.467,z,.916,1.4/d,.9/h,'black_anodized')
        plate(b,'cabinet.back',0,.467,(1+lo)/2,.93,.018,.95-lo,m if n==287 else glass)
        for x in posts:plate(b,'side.glazing',x,0,(1+lo)/2,.011,.90,.95-lo,'metal' if n==287 else glass)
        floor=lo+.02;ceiling=.96
        for j in range(p['shelf_count']):
            z=floor+(j+1)*(ceiling-floor)/(p['shelf_count']+1)
            if n!=300 and p.get('module_spacing_cm'):
                first=.08
                if n==287:  # lift the lowest shelf to a usable exhibit height whenever the stack leaves room
                    first=max(.08,min(.30,ceiling-floor-.20-(p['shelf_count']-1)*p['module_spacing_cm']/h))
                z=min(ceiling-.035,floor+(first+j*p['module_spacing_cm']/h))
            # 286: white opal glass decks. Two more clear layers inside a four-sided glass case left the
            # decks invisible and stacked more see-through faces than a renderer resolves (dark band).
            deck_h=.025 if n==300 else 1.6/h if n==286 else 1./h
            plate(b,'shelf.deck',0,0,z,.91,.86,deck_h,'opal' if n==286 else glass)
            if n==287:  # polished edge of the pane: the green line that makes a clear shelf readable
                t=.5;ey,ex=.43+(t/2-.1)/d,.455+(t/2-.1)/w
                for s in (-1,1):
                    b.box('shelf.polished_edge',(0,s*ey,z),(.91+(2*t-.2)/w,t/d,1.1/h),'edge_glass',.25)
                    b.box('shelf.polished_edge',(s*ex,0,z),(t/w,.86-.2/d,1.1/h),'edge_glass',.25)
            if n==300:
                for x in (-.44,.44):plate(b,'shelf.clip',x,0,z-.022,.06,.07,.036,'chrome')
            elif n==286:  # a steel rail on each side, let into the front and rear posts, carries the deck
                for x in (-1,1):plate(b,'shelf.support.rail',x*(.457-.25/w),0,z-deck_h/2-.8/h,2.4/w,.877,1.6/h,'black_anodized')
            else:  # slim shelf pins at the four corners
                for x in (-.452,.452):
                    for y in (-.36,.36):b.cyl('shelf.pin',(x,y,z-deck_h/2-.45/h),(2.6/w,.9/d,.9/h),'chrome','X',24)
        for z in (lo+.10,.86):
            if n==300:b.cyl('showcase.hinge',(-.45,-.47,z),(.036,.05,.055),'chrome',segments=12)
            else:
                b.cyl('showcase.hinge',(-.4555,-.472,z),(1.2/w,1.2/d,6/h),'chrome',segments=32)
                b.box('showcase.hinge.leaf',(-.4555+1.8/w,-.4755,z),(3/w,.35/d,5/h),'chrome',.3)
        if n==300:door_parts.append(b.cyl('door.lock',(.42,-.476,.55),(.038,.041,.043),'metal','Y',16))
        else:
            # Turned knob: domed grip, neck and rose, seated on the lock stile.
            y1=-.467-dt/2/d;ln=1.35
            grip=[(.88*math.sin(a*math.pi/16),.30*(1-math.cos(a*math.pi/16))) for a in range(9)]
            grip+=[(.86,.40),(.70,.50),(.52,.60),(.50,.80),(.97,.82),(1,.86),(1,1),(0,1)]
            door_parts.append(b.surface('door.knob',(.4565-sw/2/w,y1-(ln/2-.02)/d,.62),(2.7/w,ln/d,2.7/h),grip,'satin_steel',64,'Y',True))
        seat=lambda y:y
        if n==287:
            # Recessed mounting. The front plane is the wall-face datum; the whole case body sits
            # mount_offset_cm behind it in the niche, and the fixing surround or lugs bridge that stand-off.
            from mathutils import Matrix
            front,back=-.4965,.49;keep=1-p['mount_offset_cm']/d/(back-front)
            seat=lambda y:back+(y-back)*keep
            rear=b.pos((0,back,0))[1]
            xf=Matrix.Translation((0,rear,0))@Matrix.Diagonal((1,keep,1,1))@Matrix.Translation((0,-rear,0))
            for ob in b.objects:ob.data.transform(xf)
        if n!=300:clear_glazing([o for o in b.objects if o.data.materials[0].name==glass],'',.15 if n==286 else .12,(.32,.42,.40,1))
        if n==287:tune(b.objects,'shelf.polished_edge',Alpha=.55,Roughness=.05)
        if n==286:
            # Every veneered face is its own sheet: shift the grain per face so no figure repeats.
            tops=[o for o in b.objects if o.name.startswith(('exhibit.pedestal','shelf.deck')) and o.data.materials[0].name==m]
            for part_no,ob in enumerate(tops):
                uv=ob.data.uv_layers['authored_m'].data
                for poly in ob.data.polygons:
                    axis=max(range(3),key=lambda j:abs(poly.normal[j]));k=part_no*3+axis*2+(poly.normal[axis]>0)
                    for i in poly.loop_indices:uv[i].uv=(uv[i].uv[0]+.6*(k*.381966%1),uv[i].uv[1]+.6*(k*.618034%1))
        angle=p.get('door_opening_deg',0)
        if angle:
            from mathutils import Matrix,Vector
            pivot=Vector(b.pos((-.45,seat(-.47),.55)))
            xf=Matrix.Translation(pivot)@Matrix.Rotation(-math.radians(angle),4,'Z')@Matrix.Translation(-pivot)
            for ob in door_parts:ob.data.transform(xf)
        if n==300:
            # The mullion fills the seam between neighbouring display bays, so its face width is the seam.
            for x in positions(p['module_count']+1,-.47,.47)[1:-1]:
                plate(b,'frame.post',x,-.46,(lo+.98)/2,p['module_spacing_cm']/w,.045,.98-lo,m)
        if n==287:
            # The connector runs from the wall-face datum back to the set-back post faces, so its exposed
            # return depth follows mount_offset_cm. It stays outside the door leaf and hinge barrels.
            face=seat(-.4825);sill,head=(.0785,.108),(.972,.9915)
            if p['mount_type']=='recess_frame':
                # Four-sided boxed surround: two stiles, head and sill.
                for x in (-.4795,.4795):plate(b,'recess.frame.stile',x,(front+face)/2,.536,.021,face-front,.915,'black_anodized')
                for name,(z0,z1) in (('recess.frame.sill',sill),('recess.frame.head',head)):
                    plate(b,name,0,(front+face)/2,(z0+z1)/2,.938,face-front,z1-z0,'black_anodized')
            else:
                # Discrete fixing lugs, each with one exposed screw head on the wall-face datum.
                cap=.2/d;lug=8
                spots=[(x,z,.028,lug/h) for x in (-.476,.476) for z in (.27,.536,.78)]
                spots+=[(x,(z0+z1)/2,lug/w,z1-z0) for z0,z1 in (sill,head) for x in (-.25,.25)]
                for x,z,sx,sz in spots:
                    plate(b,'recess.fixing.lug',x,(front+cap+face)/2,z,sx,face-front-cap,sz,'black_anodized')
                    b.cyl('lug.screw',(x,front+.15/d,z),(1.4/w,.3/d,1.4/h),'chrome','Y',12)
    elif n==288:
        board(b,.0935,.93,.91,'wood')
        plate(b,'recessed.toe',0,0,.0405,.87,.84,.081,'charcoal')
        # Front and back lap the sides; all four stop on the underside of the cap (one tight, even joint).
        for x in (-.475,.475):plate(b,'plinth.side',x,0,.516,.04,.91,.872,m)
        for y in (-.475,.475):plate(b,'plinth.frontback',0,y,.516,.99,.04,.872,m)
        plate(b,'display.cap',0,0,.976,1,1,.048,m)
    elif n==289:
        stand(b,'steel',top=.855)
        panel(b,'tilted.label.tray',[(-.49,-.49,.73),(.49,-.49,.73),(.49,.46,1),(-.49,.46,1)],.035,m)
        panel(b,'printed.label.area',[(-.44,-.41,.755),(.44,-.41,.755),(.44,.38,.98),(-.44,.38,.98)],.003,'paper')
        for j in range(4):
            y=.13-j*.08;z=.755+(y+.41)*(.98-.755)/(.38+.41)+.0003
            b.rod('label.rule',(-.32,y,z),(.22-.045*j,y,z),.004,'graphite')
    elif n==290:
        xs=positions(p['module_count']+1,-.415,.415)
        for x in xs:
            b.cyl('queue.base',(x,0,.036),(.17,.94,.072),m,segments=28)
            b.cyl('stanchion',(x,0,.5),(.035,.16,.91),m,segments=20)
            b.ell('finial',(x,0,.954),(.059,.28,.092),'brass')
        for left,right in zip(xs,xs[1:]):
            points=[(left+(right-left)*j/12,0,.87-.23*math.sin(math.pi*j/12)) for j in range(13)]
            for a,c in zip(points,points[1:]):b.rod('velvet.rope',a,c,.037,'navy_fabric')
    elif n==291:
        plate(b,'ground.shoe',0,0,.027,.87,.78,.054,'metal')
        plate(b,'kiosk.service.column',0,.05,.36,.63,.55,.65,m)
        panel(b,'screen.console',[(-.49,-.46,.66),(.49,-.46,.66),(.49,.47,1),(-.49,.47,1)],.11,m)
        panel(b,'touch.glass',[(-.42,-.38,.696),(.42,-.38,.696),(.42,.38,.973),(-.42,.38,.973)],.008,'display')
        plate(b,'service.hatch',0,.335,.34,.43,.024,.43,'graphite')
    elif n==292:
        for x in (-.43,.43):wallplate(b,x,.95,.065,.09,'steel')
        b.cyl('roller.housing',(0,.06,.955),(1,.78,.09),m,'X',24)
        plate(b,'projection.fabric',0,-.13,.485,.944,.042,.905,'ivory')
        b.cyl('weighted.hem',(0,-.13,.028),(.96,.20,.031),'black','X',16)
        b.torus('pull.ring',(0,-.13,.015),(.017,.06,.029),'metal','Y',.14)
    elif n==293:
        b.box('track.shoe',(0,.08,.945),(.56,.60,.11),'graphite',.1)
        for x in (-.32,.32):
            b.rod('adjustable.yoke',(0,.08,.92),(x,.08,.76),.037,m)
            b.rod('yoke.arm',(x,.08,.76),(x,.02,.47),.038,m)
        b.cyl('tilt.axle',(0,.02,.47),(.75,.12,.10),'metal','X',16)
        b.cyl('spot.head',(0,-.04,.42),(.82,.94,.66),m,'Y',24)
        b.cyl('reflector.lens',(0,-.518,.42),(.69,.025,.53),'opal_diffuser','Y',24)
        for x in positions(5,-.26,.26):plate(b,'heat.sink.fin',x,.38,.42,.025,.17,.42,'graphite')
    elif n in (294,296):
        count=p['module_count'];bay=1/count
        # mount_offset_cm is the floor stand-off: the stile shoe sits that far above the floor, carried either
        # by a cross foot on levelling glides or by a bolted base plate of that thickness.
        lift=p['mount_offset_cm']/h
        for x in positions(count+1,-.49,.49):
            if p['mount_type']=='floor_feet':
                b.box('floor.foot',(x,0,(lift+.034)/2),(.045,1,.034-lift),'steel',.2 if n==294 else .02)
                for y in (-.42,.42):b.cyl('levelling.glide',(x,y,lift/2),(4/w,4/d,lift),'rubber',segments=16)
            else:
                px=max(-.4675,min(.4675,x))
                plate(b,'floor.base.plate',px,0,lift/2,.09,1,lift,'steel')
                for y in (-.4,.4):b.cyl('anchor.bolt',(px,y,lift+.4/h),(1.8/w,1.8/d,.8/h),'chrome',segments=6)
            b.box('joining.stile',(x,0,(lift+1)/2),(.027,.17,1-lift),'metal',.2 if n==294 else .02)
        for j in range(count):
            x=-.5+(j+.5)*bay
            if n==294:
                plate(b,'demountable.panel',x,0,.518,bay-.023,.125,.961,m)
                for z in (.18,.82):plate(b,'panel.clip',x+bay*.4,.075,z,.034,.044,.045,'steel')
            else:
                for z in (.12,.51,.92):plate(b,'slat.batten',x,.057,z,bay,.112,.038,'metal')
                slats=max(4,round(w*bay/9))
                for sx in positions(slats,x-bay*.43,x+bay*.43):plate(b,'booth.slat',sx,-.015,.519,4.5/w,p['panel_thickness_cm']/d,.96,m)
    elif n==295:
        count=p['module_count']
        for x in (-.47,.47):
            for y in (-.43,.43):  # posts stand between the lower and upper ring beams, on rubber pads
                upright(b,x,y,.07,.95,'graphite')
                b.cyl('frame.foot',(x*.985,y,.01),(4.4/w,4.4/d,.02),'rubber',segments=32)
            for z in (.045,.975):plate(b,'track.sidebeam',x,0,z,.04,.808,.05,'steel')
        for z in (.045,.975):
            for y in (-.43,.43):plate(b,'track.transom',0,y,z,.98,.052,.05,'steel')
        # Frame lanes follow the resolved module centres: lane width plus module_spacing_cm is the pitch.
        for j,xcm in enumerate(part['模块中心X_cm']):
            x=xcm/w
            for z in (.081,.938):plate(b,'roller.track',x,0,z,.044,.8078,.046,'metal')
            yy=-.08 if j==0 else .05
            for y in (yy-.38,yy+.38):upright(b,x,y,.099,.923,m)
            # Rollers sit inboard of the end posts, so both stay on the track in the extended position too.
            for y in (yy-.27,yy+.27):b.cyl('frame.roller',(x,y,.107),(.040,.063,.027),'steel','X',32)
            for z in (.30,.72):b.cyl('frame.rear_buffer',(x,yy+.4059,z),(2.4/w,.0113,2.4/h),'rubber','Y',32)  # soft stop when pushed home
            for z in (.111,.903):plate(b,'picture.rail',x,yy,z,.029,.795,.033,m)
            for z in positions(7,.17,.84):b.rod('hanging.grid',(x,yy-.37,z),(x,yy+.37,z),.005,'metal')
            for y in positions(6,yy-.32,yy+.32):b.rod('hanging.grid',(x,y,.117),(x,y,.89),.005,'metal')
            plate(b,'pull.grip',x,yy-.413,.51,.048,.073,.13,'rubber')
    elif n==297:
        for x in (-.36,.36):
            wall=.40
            b.rod('suspension.wire',(x,0,.81),(x,0,1),.012,'steel')
            b.cyl('cable.gripper',(x,0,.825),(.018,.092,.047),'chrome',segments=12)
        for x in (-.49,.49):plate(b,'lightbox.end',x,0,.405,.022,.98,.81,'aluminium')
        for z in (.018,.792):plate(b,'lightbox.rail',0,0,z,.958,.98,.036,'aluminium')
        for y in (-.46,.46):plate(b,'backlit.display.face',0,y,.405,.963,.036,.754,m)
        tune(b.objects,'backlit.display.face',**{'Emission Strength':.9})
    elif n==298:
        for x in positions(p['module_count']+1,-.48,.48):plate(b,'counter.gable',x,0,.497,.029,.94,.994,'wood')
        board(b,.069,.98,.92,'wood')
        plate(b,'guest.front',0,-.45,.4828,.98,.052,.9656,'wood')
        z=p['work_surface_height_cm']/h
        plate(b,'staff.worktop',0,.122,z,.965,.664,.034,m)
        plate(b,'guest.write.ledge',0,-.32,.983,1,.36,.034,m)
        for zcm in levels:board(b,min(z-.08,zcm/h),.96,.89,'walnut')
        for x in (-.32,.32):plate(b,'toe.recess',x,0,.033,.24,.79,.066,'graphite')
    elif n==299:
        stand(b,'steel',top=.98)
        for zcm in levels:
            z=zcm/h
            b.cyl('pocket.hub',(0,0,z+.062),(.64,.64,.12),'aluminium',segments=24)
            for j in range(4):
                a=j*math.pi/2;cx=.32*math.cos(a);cy=.32*math.sin(a)
                def at(k,t,dz):return (cx+math.cos(a)*k-math.sin(a)*t,cy+math.sin(a)*k+math.cos(a)*t,z+dz)
                panel(b,'brochure.pocket.floor',[at(-.05,-.19,.006),at(.15,-.19,.006),at(.15,.19,.006),at(-.05,.19,.006)],.012,m)
                for side in (-.18,.18):
                    b.rod('pocket.retainer',at(.15,side,.004),at(.15,side,.095),.013,m)
                    b.rod('pocket.side',at(-.07,side,.16),at(.15,side,.092),.013,m)
                b.rod('pocket.front.lip',at(.15,-.18,.09),at(.15,.18,.09),.015,m)
                face=[at(-.033,-.16,.028),at(-.033,.16,.028),at(-.086,.16,.166),at(-.086,-.16,.166)]
                panel(b,'sample.brochure',face,.005,'ochre' if j%2 else 'paper')
    else:raise ValueError(n)
