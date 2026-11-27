"""Local preview recipes for stairs, outdoor utilities, landscaping and pool equipment."""
from math import sin, cos, pi, sqrt, radians, tan
from mathutils import Vector

class Detail:
    def __init__(self,b):
        self.b=b
        self.w,self.d,self.h=b.dims
        self.p=b.params
        proposed=b.layout.get("material",{}).get("proposed_default","steel")
        self.mat=self.p.get("primary_material_ref",proposed)
        self.detail=b.layout.get("detail",{}).get("default",1)
    def box(self,name,x,y,z,w,d,h,mat,edge=.035):
        return self.b.box(name,(x,y,z),(w,d,h),mat,edge)
    def cyl(self,name,x,y,z,w,d,h,mat,axis='Z',seg=24):
        return self.b.cyl(name,(x,y,z),(w,d,h),mat,axis,seg)
    def lathe(self,name,x,y,z,w,d,h,path,mat,seg=32):
        return self.b.lathe(name,(x,y,z),(w,d,h),path,mat,seg)
    def oval(self,name,x,y,z,w,d,h,mat):
        return self.b.ell(name,(x,y,z),(w,d,h),mat)
    def mesh(self,name,points,faces,mat):
        return self.b.mesh(name,points,faces,mat)
    def bar(self,name,a,c,r_cm,mat):
        return self.b.rod(name,a,c,r_cm/min(self.b.dims),mat)
    def tube(self,name,points,r_cm,mat,sides=10):
        pts=[Vector(self.b.pos(p)) for p in points]
        clean=[pts[0]]
        for p in pts[1:]:
            if (p-clean[-1]).length>1.e-8:clean.append(p)
        pts=clean
        verts=[];faces=[];previous=None
        for i,c in enumerate(pts):
            axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if previous is None:
                guide=min((Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))),key=lambda a:abs(a.dot(axis)))
            else:guide=previous
            u=(guide-axis*guide.dot(axis)).normalized()
            v=axis.cross(u)
            previous=u
            for j in range(sides):
                ang=2*pi*j/sides
                verts.append(tuple(c+(u*cos(ang)+v*sin(ang))*(r_cm/100)))
            if i:
                for j in range(sides):
                    k=(j+1)%sides
                    faces.append(((i-1)*sides+j,(i-1)*sides+k,i*sides+k,i*sides+j))
        faces+= [tuple(reversed(range(sides))),tuple(range((len(pts)-1)*sides,len(pts)*sides))]
        return self.b.create(name,verts,faces,mat,True,recalc=True)
    def prism(self,name,polygon,axis,lo,hi,mat):
        pts=[]
        for end in (lo,hi):
            for a,c in polygon:
                pts.append((end,a,c) if axis=='X' else ((a,end,c) if axis=='Y' else (a,c,end)))
        n=len(polygon);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        return self.mesh(name,pts,faces,mat)
    def rim(self,name,x,y,z,w,d,h,t,mat):
        self.box(name+'.front',x,y-d/2+t/2,z,w,t,h,mat)
        self.box(name+'.rear',x,y+d/2-t/2,z,w,t,h,mat)
        for s in (-1,1):self.box(name+'.side',x+s*(w/2-t/2),y,z,t,d-2*t,h,mat)
    def socket(self,name,x,y,z,diam,height,mat='steel',axis='Z'):
        sizes=(diam/self.w,diam/self.d,height/self.h)
        if axis=='Y':sizes=(diam/self.w,height/self.d,diam/self.h)
        if axis=='X':sizes=(height/self.w,diam/self.d,diam/self.h)
        profile=[(.68,0),(1,0),(1,1),(.68,1),(.68,0)]
        return self.b.surface(name,(x,y,z),sizes,profile,mat,20,axis,True)
    def hoop(self,name,x,y,z,w,d,h,mat,axis='Z',tube=.065):
        return self.b.torus(name,(x,y,z),(w,d,h),mat,axis,tube)

def build(n,b):
    return globals()['f'+str(n)](Detail(b))

def f401(q):
    th=q.p['panel_thickness_cm']/q.d
    def foot(x):return .27*(x+.5)
    for i in range(3):
        x0=-.48+.32*i;x1=x0+.314
        q.prism('laminated_glass_panel',[(x0,.10+foot(x0)),(x1,.10+foot(x1)),(x1,.69+foot(x1)),(x0,.69+foot(x0))],'Y',-th/2,th/2,q.mat)
        for x in [x0+.055,x1-.055]:
            z=foot(x)
            q.box('stringer_side_mount_plate',x,.35,z+.095,.036,.15,.18,'stainless')
            q.box('stair_tread_return_bracket',x,0,z+.017,.046,1,.034,'stainless')
            q.box('glass_clamp',x,.1,z+.136,.027,.49,.06,'steel')
            q.cyl('clamp_bolt',x,-.13,z+.136,.014,.11,.023,'chrome','Y',12)
        q.bar('cap_spacer',(x0+.045,0,.68+foot(x0+.045)),(x0+.045,0,.728+foot(x0+.045)),1.45,'stainless')
    q.bar('continuous_inclined_handrail',(-.5,0,.73),(.5,0,1),2.15,'satin_stainless')

def f402(q):
    count=11;th=q.p['panel_thickness_cm']/q.h
    for j in range(count):
        z=(j+1)/count; y=-.5+(j+.5)/count
        q.box('ash_tread',0,y,z-th/2,1,1/count+.007,th,q.mat,.025)
        q.box('nonslip_nosing',0,y-.42/count,z+.0005,.94,.007,.002,'rubber')
        q.box('closed_riser',0,y-.42/count,z-.5/count-th/2,.945,.010,1/count-th,'oak')
    for x in [-.415,.415]:
        q.prism('inclined_load_stringer',[(-.5,0),(-.5,.075),(.5,.981),(.5,.88)],'X',x-.035,x+.035,'wood')

def f403(q):
    edge=q.detail/q.d
    q.prism('beveled_sill',[(-.5,.28),(-.5+edge,.99),(.5-edge,.99),(.5,.28),(.5,0),(-.5,0)],'X',-.5,.5,q.mat)
    for y in [-.17,0,.17]:
        q.box('inlaid_brushed_rib',0,y,1,.97,.024,.007,'brushed_stainless',0)

def f404(q):
    th=q.p['panel_thickness_cm']/q.d
    for x in [-.46,-.23,0,.23,.46]:q.box('upright_stave',x,.095,.515,.016,th,.97,q.mat)
    for j in range(8):q.box('trellis_transom',0,.095-th,.08+j*.126,.98,th,.014,q.mat)
    q.box('growing_trough',0,.0,.035,.97,.93,.07,'terracotta')
    q.box('soil_surface',0,0,.070,.93,.80,.012,'soil')
    for i in range(5):
        path=[(-.44+i*.214+.035*sin(k*.82+i),-.11,.07+k*.046) for k in range(20)]
        q.tube('climbing_stem',path,.48,'bark',7)
        for j in range(2,20,2):
            x,y,z=path[j];s=1 if j%4==0 else -1
            q.prism('pointed_ivy_leaf',[(x,z),(x+s*.025,z+.012),(x+s*.046,z+.046),(x+s*.014,z+.041)],'Y',y-.021,y-.009,'leaf' if j%4 else 'light_leaf')

def f405(q):
    th=q.p['panel_thickness_cm']/q.d
    q.box('black_acoustic_backing',0,.2,.5,1,.6,1,'charcoal_felt',0)
    for j in range(27):
        q.box('oak_fluted_batten',-.481+j*.037, .5-.60-th/2,.5,.028,th,1,q.mat,.08)

def f406(q):
    th=q.p['panel_thickness_cm']/q.d
    for y in [-.5+th/2,.5-th/2]:q.box('plaster_face',0,y,.5,1,th,1,q.mat,.005)
    for z in [.012,.988]:q.box('track',0,0,z,1,1-2*th,.024,'galvanized_steel')
    for x in [-.485,-.25,0,.25,.485]:
        q.box('stud_web',x,0,.5,.012,1-2*th,.96,'galvanized_steel')
        for s in [-1,1]:q.box('stud_return_flange',x+.005,s*(.5-th-.01),.5,.025,.018,.96,'metal')

def f407(q):
    th=q.p['finish_thickness_cm']/q.d
    q.box('ceramic_body',0,-.5+.054+(th-.054)/2,.5,1,th-.054,1,'terracotta',.015)
    q.box('fired_glazed_face',0,-.473,.5,.995,.054,.995,q.mat,.025)
    for j in range(7):q.box('mortar_key_ridge',-.43+j*.143,th/2-.001,.5,.042,1-th+.002,.94,'terracotta',.1)

def f408(q):
    core=q.detail/q.w
    q.lathe('kraft_core',0,0,.5,.86,.86,1,[(core/.86*.92,0),(core/.86,0),(core/.86,1),(core/.86*.92,1),(core/.86*.92,0)],'kraft_paper')
    q.lathe('rolled_wallcovering',0,0,.5,.86,.86,.99,[(core/.86,0),(1,0),(1,1),(core/.86,1),(core/.86,0)],q.mat,48)
    for r in [.46,.63,.8]:
        q.hoop('paper_end_layers',0,0,.996,r,r,.003,'sand',tube=.012)
    ribbon=[(.38,.20),(.41,.12),(.438,-.04),(.451,-.21),(.476,-.38),(.5,-.49)]
    q.prism('loose_paper_leading_edge',ribbon+[(x-.006,y) for x,y in reversed(ribbon)],'Z',.008,.993,q.mat)

def f409(q):
    q.box('moulded_pump_housing',0,0,.39,.68,.75,.62,q.mat,.22)
    for x in [-.34,.34]:
        q.cyl('treaded_wheel',x,.24,.153,.14,.49,.305,'rubber','X')
        q.cyl('wheel_hub',x+(.07 if x>0 else -.07),.24,.153,.025,.20,.126,'metal','X')
    q.tube('carry_handle',[(-.29,0,.58),(-.29,0,.89),(-.24,0,.96),(.24,0,.96),(.29,0,.89),(.29,0,.58)],1.6,'graphite_polymer')
    for j in range(6):q.box('motor_vent',-.19+j*.075,-.373,.40,.031,.015,.23,'black')
    for x,z in [(-.19,.26),(.18,.49)]:q.socket('coupling',x,-.39,z,5,5,'brass','Y')
    for i in range(2):q.hoop('hose_loop',.335,.02,.45,.07,.65-.07*i,.54-.05*i,'rubber','X',.095)
    q.box('rear_hose_bracket',.32,.06,.62,.16,.12,.10,'graphite_polymer')
    q.box('front_foot',0,-.23,.05,.56,.17,.10,'rubber')

def f410(q):
    q.box('shared_floor_rail',0,0,.052,1,.95,.104,'galvanized_steel')
    pitch=.485;bay=min(q.p['bay_width_cm']/q.w,.455)
    for j,x in enumerate([-.247,.247]):
        q.box('bin_drawer_front',x,-.46,.43,bay,.045,.72,q.mat)
        q.box('pull_handle',x,-.49,.70,.15,.04,.026,'stainless')
        q.rim('removable_bin_rim',x,0,.77,bay,.81,.025,.018,'polymer')
        q.box('bin_floor',x,0,.11,bay,.8,.03,'polymer')
        for s in [-1,1]:q.box('bin_wall',x+s*(bay/2-.01),0,.44,.02,.80,.64,'polymer')
        q.box('bin_rear',x,.39,.44,bay,.025,.64,'polymer')
        q.rim('top_aperture_surround',x,0,.91,pitch,.98,.12,.09,'blue' if j==0 else 'green')
        for s in [-1,1]:q.box('frame_upright',x+s*(pitch/2-.014),.45,.49,.025,.06,.81,'steel')
        q.cyl('lid_hinge',x,.46,.98,pitch*.75,.042,.026,'metal','X',16)

def f411(q):
    # The lid sets the outer width. Make the removable pail's finished mouth match the contract.
    lid_fraction=.97
    aperture=q.p['bay_width_cm']*lid_fraction/q.w
    lip=.22*lid_fraction/q.w
    if aperture+2*lip >= .94*.99:
        raise ValueError('Inner pail and rim must fit inside the bin shell')
    profile=[(0,0),(.84,0),(.91,.02),(.95,.12),(1,.94),(1,1),(.99,1),(.89,.08),(0,.08)]
    pail_width=aperture+2*lip
    inner=aperture/pail_width
    q.lathe('removable_inner_pail',0,.035,.516,pail_width,.76,.824,
            [(0,0),(.84,0),(.90,.09),(1,.98),(1,1),(inner,1),(inner,.98),(.82,.08),(0,.08)],
            'dark_molded_polymer')
    q.lathe('brushed_tapered_bin',0,.035,.50,.94,.86,.89,profile,q.mat)
    q.lathe('nonslip_plinth',0,.035,.057,.94,.86,.11,[(0,0),(.91,0),(1,.25),(1,.78),(.94,1),(0,1)],'rubber')
    q.lathe('hinged_lid',0,.035,.952,.97,.89,.084,[(0,0),(.95,0),(1,.25),(.95,.70),(.74,.93),(0,1)],'satin_stainless')
    q.box('pedal_plate',0,-.385,.083,.45,.23,.038,'graphite_polymer',.14)
    q.bar('pedal_to_rocker',(0,-.35,.081),(0,.34,.075),.9,'steel')
    q.bar('rising_pushrod',(0,.39,.075),(0,.46,.91),.68,'steel')
    q.cyl('rear_lid_pivot',0,.44,.917,.36,.09,.055,'graphite_polymer','X')

def f412(q):
    for x in [-.46,.46]:
        q.box('fixed_telescopic_rail',x,0,.05,.07,.99,.1,'galvanized_steel')
        q.box('moving_rail',x*.92,-.04,.114,.055,.89,.06,'stainless')
    q.box('pullout_carriage',0,0,.147,.94,.95,.084,'metal')
    for j,y in enumerate([-.225,.225]):
        bx=.425;by=.195
        q.box('pail_floor',0,y,.222,.81,.368,.075,'slate_polymer')
        for s in [-1,1]:
            q.prism('tapered_pail_side',[(s*.394,.225),(s*bx,.97),(s*(bx-.017),.97),(s*.374,.225)],'Y',y-by,y+by,q.mat)
            q.prism('tapered_pail_end',[(y+s*.175,.225),(y+s*by,.971),(y+s*(by-.019),.971),(y+s*.158,.225)],'X',-bx,bx,q.mat)
        q.rim('rolled_pail_lip',0,y,.966,.88,.415,.034,.018,'teal' if j else 'slate')
    q.tube('front_pull',[(-.24,-.46,.17),(-.24,-.5,.23),(.24,-.5,.23),(.24,-.46,.17)],.95,'stainless')

def f413(q):
    q.lathe('riveted_open_watering_vessel',-.13,0,.39,.55,.98,.71,[(0,0),(.72,0),(.93,.06),(1,.29),(.93,.74),(.73,1),(.67,1),(.86,.72),(.90,.14),(.70,.065),(0,.065)],q.mat)
    q.hoop('rolled_fill_lip',-.13,0,.745,.392,.695,.034,'metal')
    path=[(.05,0,.26),(.17,0,.34),(.27,0,.51),(.405,0,.706)]
    q.tube('sloping_spout',path,1.15,q.mat)
    q.oval('rose_spray_head',.434,0,.743,.113,.37,.127,'brass')
    for j in range(5):
        a=2*pi*j/5
        q.oval('rose_nozzle',.463+.005*cos(a),.074*sin(a),.762+.026*cos(a),.012,.02,.012,'black')
    q.tube('arched_carry_bail',[(-.39,0,.57),(-.41,0,.73),(-.37,0,.91),(-.25,0,.973),(-.12,0,.97),(.015,0,.88),(.072,0,.68)],1.05,'satin_stainless')
    for s in [-1,1]:q.cyl('handle_rivet',-.207,s*.413,.56,.033,.07,.046,'brass','Y',12)

def f414(q):
    q.lathe('dust_drum',0,0,.41,.87,.81,.63,[(0,0),(.78,0),(.96,.07),(1,.83),(.99,1),(.92,1),(.88,.12),(0,.12)],q.mat)
    q.lathe('detachable_motor_head',0,0,.777,.92,.87,.19,[(0,0),(.98,0),(1,.25),(.93,.57),(.68,1),(0,1)],'graphite_polymer')
    q.hoop('lid_gasket',0,0,.706,.92,.88,.031,'rubber')
    q.tube('lift_handle',[(-.20,0,.82),(-.19,0,.96),(.19,0,.96),(.20,0,.82)],1.4,'black')
    q.socket('vacuum_hose_inlet',0,-.40,.53,8,6,'graphite_polymer','Y')
    for s in [-1,1]:
        q.box('toggle_latch',s*.426,0,.683,.035,.105,.139,'steel')
        for y in [-.27,.27]:
            q.cyl('castor_tyre',s*.34,y,.07,.08,.158,.14,'rubber','X',16)
            q.box('castor_fork',s*.34,y,.139,.10,.09,.083,'metal')

def f415(q):
    edge=min(.46,q.detail/q.d)
    shape=[(-.5,.1),(-.5+edge,.92),(0,1),(.5-edge,.92),(.5,.1),(.49,0),(0,.54),(-.49,0)]
    q.prism('feather_edge_transition',shape,'X',-.5,.5,q.mat)
    q.box('retaining_keel',0,0,.29,.96,.073,.57,'aluminum',.015)
    for x in [-.39,0,.39]:
        q.cyl('flush_fastener',x,0,1,.012,.155,.02,'stainless',seg=16)

def f416(q):
    q.box('sign_backing',0,0,.33,1,1,.66,q.mat,.05)
    half=q.detail/q.w*.5
    arrow=[(-half,-.34),(half,-.34),(half,.06),(.266,.06),(0,.387),(-.266,.06),(-half,.06)]
    q.prism('directional_arrow',arrow,'Z',.65,.99,'ochre')
    for x in [-.392,.392]:
        for j in range(4):q.box('edge_tactile_bar',x,-.28+j*.18,.76,.045,.105,.19,'graphite_polymer',.1)

def f417(q):
    width=q.p['passage_clear_cm']/q.w
    shape=[(-.5,0),(.5,0),(.5,.80),(.37,.80),(-.45,.045),(-.5,.045)]
    q.prism('inclined_ramp_deck',shape,'X',-.5,.5,q.mat)
    for x in [-.5,width/2]:
        q.prism('raised_wheel_edge',[(-.5,.02),(-.45,.046),(.37,.8),(.5,.8),(.5,1),(.37,1),(-.45,.20),(-.5,.04)],'X',x,x+(.5-width/2),'aluminum')
    for j in range(13):
        y=-.42+j*.062
        z=.045+(y+.45)*(.755/.82)
        q.box('transverse_traction_insert',0,y,z+.005,width,.007,.015,'graphite_elastomer',0)

def f418(q):
    for x in [-.33,.33]:
        for y in [-.31,.31]:q.prism('splayed_cast_foot',[(y-.06,0),(y+.06,0),(y+.035,.25),(y-.024,.25)],'X',x-.036,x+.036,'dark_cast')
    q.box('firebox_case',0,0,.552,.96,.87,.62,'dark_cast',.095)
    q.box('stove_hearth_plate',0,0,.235,1,.92,.045,'dark_cast')
    # The door rails enclose a distinct firebox viewing panel.
    for x in [-.331,.331]:q.box('door_side_stile',x,-.456,.56,.069,.064,.445,q.mat)
    for z in [.35,.77]:q.box('door_crossrail',0,-.456,z,.73,.064,.06,q.mat)
    q.box('fire_window',0,-.451,.557,.60,.028,.36,'smoke_glass')
    q.box('door_pull',.414,-.49,.612,.105,.073,.032,'brass')
    q.box('ash_drawer',0,-.447,.288,.72,.05,.06,'dark_cast')
    for j in range(5):q.box('air_slider_slot',-.18+j*.088,-.476,.287,.045,.01,.014,'black',0)
    q.box('cast_top',0,0,.868,1,.93,.038,'dark_cast')
    q.socket('flue_collar',0,.12,.938,q.p['duct_diameter_cm'],q.h*.124,'dark_cast')

def f419(q):
    th=q.p['thickness_cm']/q.h
    for j in range(5):
        cx=(-1 if j%2==0 else 1)*.144; cy=-.394+j*.195
        profile=[]
        for k in range(10):
            a=2*pi*k/10
            rel=1+.13*sin(2*a+1.4*j)+.075*cos(3*a-.25*j)
            profile.append((cx+.31*rel*cos(a),cy+.091*rel*sin(a)))
        q.prism('compacted_bedding',[(cx+(x-cx)*.88,cy+(y-cy)*.9) for x,y in profile],'Z',0,1-th,'gravel')
        q.prism('individual_stepping_stone',profile,'Z',1-th,1,q.mat)

def f420(q):
    th=q.p['thickness_cm']/q.h
    for j in range(3):
        y=-.5+(j+.5)/3; top=(j+1)/3
        q.box('stone_riser_core',0,y,(top-th)/2,.95,.325,top-th,'concrete',.01)
        q.box('slab_tread',0,y,top-th/2,1,.345,th,q.mat,.025)
        for k in range(2):q.box('grooved_nosing',0,y-.13+.02*k,top,.92,.006,.004,'slate',0)

def cloth_grid(q,name,rows,cols,point,thick,mat):
    top=[point(i/cols,j/rows) for j in range(rows+1) for i in range(cols+1)]
    size=len(top); verts=top+[(x,y,z-thick) for x,y,z in top]; faces=[]
    def idx(i,j):return j*(cols+1)+i
    for j in range(rows):
        for i in range(cols):
            f=(idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1))
            faces+= [f,tuple(k+size for k in reversed(f))]
    bound=[idx(i,0) for i in range(cols)]+[idx(cols,j) for j in range(rows)]+[idx(i,rows) for i in range(cols,0,-1)]+[idx(0,j) for j in range(rows,0,-1)]
    for a,b in zip(bound,bound[1:]+bound[:1]):faces.append((a,b,b+size,a+size))
    return q.mesh(name,verts,faces,mat)

def f421(q):
    q.cyl('wall_flange',0,.454,.51,.97,.092,.42,'brass','Y')
    q.socket('threaded_shank',0,.30,.51,2.4,4,'brass','Y')
    q.oval('bib_valve_body',0,.06,.51,.65,.45,.30,q.mat)
    q.tube('bent_spout',[(0,.04,.51),(0,-.19,.51),(0,-.29,.485),(0,-.36,.41),(0,-.376,.326)],q.p['pipe_diameter_cm']/2,q.mat)
    q.socket('hose_thread',0,-.376,.269,2.7,2.0,'brass')
    q.cyl('spindle',0,.07,.766,.26,.095,.334,'brass')
    q.hoop('crosswheel',0,.07,.891,.88,.314,.115,'red',tube=.25)
    for a in [0,pi/3,2*pi/3]:
        q.bar('wheel_spoke',(-.37*cos(a),.07-.135*sin(a),.891),(.37*cos(a),.07+.135*sin(a),.891),.24,'red')
    q.cyl('spindle_nut',0,.07,.943,.26,.097,.11,'stainless',seg=8)

def f422(q):
    shape=[(0,0),(.80,0),(.90,.035),(.98,.12),(1,.93),(.97,1),(.90,1),(.89,.12),(.79,.061),(0,.061)]
    q.lathe('outdoor_bin_shell',0,0,.51,.96,.96,.96,shape,q.mat)
    q.lathe('liftout_inner_pail',0,0,.506,.86,.86,.83,[(0,0),(.79,0),(.97,.1),(1,1),(.94,1),(.88,.15),(0,.055)],'galvanized_steel')
    q.hoop('top_lip',0,0,.974,.99,.99,.052,'graphite_powder_coat')
    q.cyl('vandal_resistant_foot',0,0,.037,.87,.87,.074,'graphite_elastomer')
    for j in range(16):
        a=2*pi*j/16
        q.bar('shell_stiffener',(.465*cos(a),.465*sin(a),.13),(.477*cos(a),.477*sin(a),.86),.51,'dark_anodized_aluminum')

def f423(q):
    sag=min(.55,q.detail/q.h)
    def surface(u,v):
        x=u-.5;y=v-.5
        z=.72+.20*x+.31*y-sag*(sin(pi*u)**.8+sin(pi*v)**.8)*.65
        return (x*.955,y*.955,z)
    cloth_grid(q,'tensioned_square_canopy',12,12,surface,.011,q.mat)
    for axis in [0,1]:
        for s in [0,1]:
            pts=[surface(k/18,s) if axis==0 else surface(s,k/18) for k in range(19)]
            q.tube('edge_webbing',pts,.82,'sand_weave',6)
    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
        x,y,z=surface(u,v);q.bar('corner_lashing',(x,y,z),(x*1.045,y*1.045,z+.04),1,'tan')
        q.hoop('anchor_eye',x*1.035,y*1.035,z+.035,.023,.023,.026,'stainless',tube=.18)

def f424(q):
    # Centerline spacing is the specified aperture plus wall width.
    pitch=(q.detail+.65)/q.w
    grid=max(3,round(1/pitch)); wall=.012; usable=.94;step=usable/grid
    for i in range(grid+1):
        pos=-usable/2+i*step
        q.box('longitudinal_grid_wall',pos,0,.5,wall,usable+wall,1,q.mat,.012)
        q.box('transverse_grid_wall',0,pos,.5,usable+wall,wall,1,q.mat,.012)
    for i in range(1,grid,2):
        x=-usable/2+i*step
        q.box('interlocking_side_tab',x,-.478,.44,.058,.055,.30,'graphite_polymer',.03)
        q.box('interlocking_side_tab',.479,x,.44,.055,.058,.30,'graphite_polymer',.03)

def f425(q):
    radius=q.detail; samples=22
    # The bottom cells at the outlet are omitted on both skins; bridge the cut edge.
    xs=[-.5,.35,.399,.5]; verts=[]; faces=[]
    def ind(s,k,j):return (s*4+k)*(samples+1)+j
    for s in range(2):
        r=radius+(.32 if s==0 else 0)
        for x in xs:
            for j in range(samples+1):
                a=pi*j/samples
                verts.append((x,r*cos(a)/q.d,.94-.045*(x+.5)-r*sin(a)/q.h))
    for k in range(3):
        for j in range(samples):
            if k==1 and 9<=j<13:continue
            for s in [0,1]:
                f=(ind(s,k,j),ind(s,k+1,j),ind(s,k+1,j+1),ind(s,k,j+1))
                faces.append(f if s else tuple(reversed(f)))
    for k in range(3):
        for j in [0,samples]:faces.append((ind(0,k,j),ind(1,k,j),ind(1,k+1,j),ind(0,k+1,j)))
    for k in [0,3]:
        for j in range(samples):faces.append((ind(0,k,j),ind(1,k,j),ind(1,k,j+1),ind(0,k,j+1)))
    for k in [1,2]:
        for j in range(9,13):faces.append((ind(0,k,j),ind(1,k,j),ind(1,k,j+1),ind(0,k,j+1)))
    for j in [9,13]:faces.append((ind(0,1,j),ind(1,1,j),ind(1,2,j),ind(0,2,j)))
    q.mesh('pitched_half_round_gutter',verts,faces,q.mat)
    for x in [-.407,0,.285]:
        pts=[(x,(radius+.55)*cos(pi*j/16)/q.d,.935-.045*(x+.5)-(radius+.55)*sin(pi*j/16)/q.h) for j in range(17)]
        q.tube('support_cradle',pts,.40,'galvanized_steel',8)
        q.box('fascia_fixing',x,.471,.86,.024,.06,.25,'metal')
    q.socket('open_downpipe_outlet',.374,0,.197,q.p.get('pipe_diameter_cm',8),q.h*.31,'aluminum')
    for s in [-1,1]:q.bar('rolled_gutter_bead',(-.5,s*radius/q.d,.94),(.5,s*radius/q.d,.895),.32,q.mat)

def f426(q):
    rad=q.p['pipe_diameter_cm']/2
    q.bar('supply_header',(-.477,-.456,.43),(.477,-.456,.43),rad,q.mat)
    for j in range(6):
        x=-.45+.18*j
        q.tube('emitter_lateral',[(x,-.456,.43),(x,-.392,.42),(x+.007,-.34,.3),(x+.009,-.27,.27),(x+.009,.47,.27)],.43,'black_polymer',8)
        q.bar('tee_connector',(x-.017,-.456,.43),(x+.017,-.456,.43),rad*1.48,'teal')
        q.cyl('terminal_plug',x+.009,.466,.27,.007,.028,.36,'teal','Y',12)
        for k in range(4):
            y=-.21+.18*k
            q.cyl('button_dripper',x+.009,y,.39,.006,.019,.36,'ochre',seg=12)
    q.bar('coupling_hose_liner',(-.487,-.456,.43),(-.468,-.456,.43),rad*1.80,'rubber')
    q.socket('supply_adapter',-.481,-.456,.43,3.9,6.3,'brass','X')

def f427(q):
    q.lathe('buried_valve_housing',0,0,.475,.99,.99,.94,[(0,0),(1,0),(.91,.77),(.90,1),(.80,1),(.84,.10),(0,.1)],'graphite_polymer')
    q.hoop('cover_seat',0,0,.924,.96,.96,.065,'rubber')
    q.lathe('inset_lid_support_ledge',0,0,.916,.94,.94,.023,[(.76,0),(1,0),(1,1),(.76,1),(.76,0)],'graphite_polymer')
    q.cyl('removable_inspection_lid',0,0,.956,q.detail/q.w,q.detail/q.d,.073,q.mat,seg=36)
    for k in range(3):q.hoop('moulded_lid_ring',0,0,.994,.25+.2*k,.25+.2*k,.013,'dark_molded_polymer')
    q.box('lifting_key_inset',0,0,.993,.119,.041,.015,'black')
    for s in [-1,1]:q.socket('service_pipe_stub',s*.443,0,.25,q.p.get('pipe_diameter_cm',3.2)*1.25,4.2,'graphite_polymer','X')

def f428(q):
    for x in [-.465,.465]:
        for y in [-.425,.425]:
            z=.916 if y<0 else .985
            q.box('shelter_post',x,y,z/2,.045,.085,z,'cedar')
    for j in range(9):
        q.box('slatted_raised_floor',-.43+j*.108,0,.119,.087,.91,.035,'cedar')
    for s in [-1,1]:
        q.box('floor_bearer',0,s*.38,.081,.97,.09,.063,'oak')
        for k in range(7):q.box('ventilated_side_board',s*.467,0,.22+.088*k,.039,.87,.058,q.mat)
    for k in range(7):q.box('rear_ventilated_board',0,.432,.22+.092*k,.94,.055,.058,q.mat)
    q.prism('sloping_roof',[(-.5,.899),(.5,.963),(.5,1),(-.5,.937)],'X',-.5,.5,'graphite_coating')
    for level,n in [(0,6),(1,5),(2,4)]:
        for i in range(n):
            x=(i-(n-1)/2)*.108
            q.cyl('split_billet',x,-.045,.178+level*.084,.119,.66,.107,'bark','Y',9)
            q.cyl('exposed_end_grain',x,-.379,.178+level*.084,.11,.008,.099,'wood','Y',9)

def f429(q):
    q.rim('interlocking_base',0,0,.27,.94,.94,.4,.032,'graphite_polymer')
    for j in range(5):
        q.box('draining_deck_strip',-.37+.185*j,0,.716,.167,.94,.53,q.mat,.055)
    for y in [-.39,0,.39]:q.box('underside_bridge',0,y,.268,.94,.052,.51,'graphite_polymer',.015)
    wt=q.detail/q.w
    for i in range(3):
        x=-.3+i*.3
        q.box('projecting_click_tongue',x,-.473,.39,wt,.061,.22,q.mat)
        q.box('projecting_click_tongue',.473,x,.39,.061,wt,.22,q.mat)

def f430(q):
    q.box('wall_mount_backplate',0,.345,.52,1,.16,.96,q.mat,.04)
    for z in [.20,.78]:q.box('formed_rail',0,.205,z,.98,.16,.115,'graphite_coating')
    pitch=q.p.get('module_spacing_cm',15)/q.w
    count=max(2,int(.9/pitch)+1)
    for j in range(count):
        x=(j-(count-1)/2)*pitch
        q.box('hook_shoe',x,.197,.48,.067,.15,.49,'metal')
        q.tube('upturned_tool_hook',[(x,.159,.39),(x,.145,.27),(x,-.32,.23),(x,-.436,.28),(x,-.45,.39)],.85,'stainless')
        q.tube('rubber_hook_tip',[(x,-.437,.30),(x,-.45,.39)],1.12,'rubber',8)
    for x in [-.455,.455]:
        for z in [.12,.9]:q.cyl('wall_bolt_head',x,.25,z,.028,.09,.079,'brass','Y',12)

def canopy_panel(q, point, mat):
    """Close a thick umbrella wedge around a single vertex on each pole."""
    tip = point(0, 0)
    top = [tip]
    rings = []
    for radial_step in range(1, 6):
        ring = []
        for cross_step in range(4):
            ring.append(len(top))
            top.append(point(radial_step / 5, cross_step / 3))
        rings.append(ring)

    upper_faces = [(0, a, b) for a, b in zip(rings[0], rings[0][1:])]
    for inner, outer in zip(rings, rings[1:]):
        for j in range(3):
            upper_faces.append((inner[j], outer[j], outer[j + 1], inner[j + 1]))

    offset = len(top)
    vertices = top + [(x, y, z - 0.002) for x, y, z in top]
    faces = upper_faces + [tuple(idx + offset for idx in reversed(face)) for face in upper_faces]
    rim = [0] + [ring[0] for ring in rings] + rings[-1][1:]
    rim.extend(ring[-1] for ring in reversed(rings[:-1]))
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces.append((b, a, a + offset, b + offset))
    return q.mesh('sewn_canopy_gore', vertices, faces, mat)


def f431(q):
    angle=radians(q.p['deploy_angle_deg']); n=8; peak=.965
    reach=min(.495,.495*sin(angle)/sin(radians(68)))
    drop=(reach*q.w/q.h)/tan(angle)
    z_tip=peak-drop
    q.lathe('weighted_umbrella_base',0,0,.046,.22,.22,.092,[(0,0),(.82,0),(1,.18),(.97,.68),(.79,.9),(.22,1),(0,1)],'gray_stone')
    q.bar('mast',(0,0,.052),(0,0,.97),2.4,'brushed_stainless')
    q.socket('sliding_runner',0,0,.668,7.3,10,'graphite_polymer')
    for k in range(n):
        a=k*2*pi/n;c=(k+1)*2*pi/n
        def gore(u,v):
            # Interpolate across each rib pair; the middle of the fabric drops away.
            x=reach*u*((1-v)*cos(a)+v*cos(c));y=reach*u*((1-v)*sin(a)+v*sin(c))
            z=peak-drop*(.68*u+.32*u*u)-.03*u*sin(pi*v)
            return x,y,z
        canopy_panel(q, gore, q.mat)
        pts=[gore(u,0) for u in [0,.25,.5,.75,1]]
        q.tube('umbrella_rib',[(x,y,z-.004) for x,y,z in pts],.62,'metal',8)
        x,y,z=gore(.52,0)
        q.bar('runner_strut',(0,0,.675),(x,y,z-.004),.78,'aluminum')
    q.oval('top_finial',0,0,.981,.031,.031,.041,'wood')

def f432(q):
    q.box('raised_mounting_back',0,.452,.5,.89,.09,.93,'galvanized_steel')
    for s in [-1,1]:q.box('side_skin',s*.474,0,.49,.041,.91,.958,'graphite_coating')
    q.box('floor_pan',0,0,.025,.95,.91,.05,'graphite_coating')
    q.prism('rain_shedding_top',[(-.5,.942),(.48,.971),(.48,1),(-.5,.972)],'X',-.50,.50,'graphite_coating')
    q.box('lower_collection_door',0,-.45,.327,.913,.052,.57,q.mat,.043)
    q.box('inward_drop_flap',0,-.432,.77,.91,.047,.254,q.mat,.03)
    q.box('outward_finger_lip',0,-.468,.661,.78,.063,.034,'brushed_stainless')
    q.cyl('upper_hinge',0,-.445,.899,.845,.055,.027,'stainless','X')
    q.cyl('key_cylinder',.336,-.488,.544,.077,.028,.058,'brass','Y',16)
    for z in [.16,.49]:q.cyl('door_pivot',-.455,-.448,z,.039,.046,.095,'steel')

def f433(q):
    th=q.p['thickness_cm']/q.h
    q.box('pitched_bedding_layer',0,0,(1-th)/2,.99,.99,1-th,'gravel',.005)
    for j in range(3):
        cuts=[-.5,0,.5] if j%2==0 else [-.5,-.25,.25,.5]
        for a,b in zip(cuts,cuts[1:]):
            y=-.5+(j+.5)/3;z=1-th/2-(.5-y)*.018
            q.box('staggered_stone_slab',(a+b)/2,y,z,b-a-.007,1/3-.007,th,q.mat,.018)

def f434(q):
    q.rim('perimeter_gutter_beam',0,0,.54,1,1,.66,.054,'graphite_powder_coat')
    angle=radians(q.p['deploy_angle_deg']); blades=13; pitch=.90/blades; chord=pitch*1.08
    for j in range(blades):
        y=-.45+(j+.5)*pitch
        dy=chord*cos(angle)/2;dz=chord*q.d/q.h*sin(angle)/2
        blade=[(y-dy,.51-dz),(y+dy,.51+dz),(y+dy+.007,.51+dz-.012),(y-dy+.007,.51-dz-.045)]
        q.prism('tilted_airfoil_louver',blade,'X',-.457,.457,q.mat)
        for s in [-1,1]:q.bar('pivot_journal',(s*.445,y,.51),(s*.48,y,.51),1,'stainless')
    q.box('actuation_tie_rod',.464,0,.53,.017,.915,.082,'metal')
    for x in [-.468,.468]:
        for y in [-.468,.468]:q.box('mount_pad',x,y,.17,.072,.072,.29,'steel')

def f435(q):
    for x in [-.41,.41]:
        for y in [-.37,.37]:
            q.box('adjustable_stand_leg',x,y,.184,.043,.065,.35,'stainless')
            q.cyl('rubber_foot',x,y,.021,.061,.092,.042,'rubber')
    q.box('basin_floor',0,0,.354,.95,.90,.055,q.mat)
    for s in [-1,1]:q.box('raised_side_wall',s*.468,0,.548,.031,.92,.41,q.mat)
    q.box('rear_splashguard',0,.445,.67,.965,.03,.648,q.mat)
    for x,w in [(-.354,.244),(.342,.267)]:q.box('entry_side_cheek',x,-.445,.511,w,.035,.34,q.mat)
    q.box('low_step_entry_sill',0,-.445,.396,.52,.038,.088,q.mat,.07)
    q.hoop('drain_ring',.10,.12,.384,.078,.13,.014,'brushed_stainless')
    for j in range(3):q.box('drain_grate',.10+(.022*j-.022),.12,.383,.006,.125,.009,'steel')
    q.socket('sprayer_wall_boss',.30,.421,.83,4.5,3,'chrome','Y')
    q.cyl('sprayer_hose_nipple',.30,.406,.83,.034,.069,.046,'brass','Y')
    q.tube('handshower_hose',[(.30,.4,.83),(.31,.30,.7),(.34,.21,.53),(.38,.21,.505),(.396,.30,.65),(.366,.36,.852)],.65,'rubber')
    q.oval('sprayer_head',.359,.355,.877,.053,.044,.105,'chrome')

def f436(q):
    n=44
    def outline(a):return .92+.05*sin(3*a+.6)+.041*cos(5*a-.25)
    # Contiguous exterior and inner surfaces with a broad compressible lip.
    profile=[(.04,.03),(.63,.03),(.86,.41),(1,.94),(.987,1),(.90,.97),(.79,.61),(.62,.18),(.40,.105),(.04,.105)]
    pts=[]
    for r,z in profile:
        for j in range(n):
            a=j*2*pi/n;f=r*outline(a)
            pts.append((.5*f*cos(a),.5*f*sin(a),z))
    faces=[]
    for k in range(len(profile)):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n;c=((k+1)%len(profile))*n+(j+1)%n;d=((k+1)%len(profile))*n+j
            faces.append((a,b,c,d))
    q.mesh('formed_pond_liner',pts,faces,q.mat)
    level=min(.92,.105+q.p['water_depth_cm']/q.h)
    r=.79+(level-.61)*(.9-.79)/(.97-.61)
    water=[(.5*r*outline(j*2*pi/n)*cos(j*2*pi/n),.5*r*outline(j*2*pi/n)*sin(j*2*pi/n)) for j in range(n)]
    q.prism('translucent_water_surface',water,'Z',level-.003,level,'pond_water_glass')
    for j in range(19):
        a=2*pi*j/19;r=.96*outline(a)
        q.oval('rounded_edge_stone',.49*r*cos(a),.49*r*sin(a),.965,.062+.014*(j%3),.084,.08+.022*(j%2),'gray_stone' if j%3 else 'slate')

def f437(q):
    inner=min(.90,q.p['basin_width_cm']/q.w)
    q.box('pool_floor',0,0,.035,1,1,.07,q.mat)
    wall=(1-inner)/2
    for s in [-1,1]:
        q.box('tiled_pool_side',s*(.5-wall/2),0,.435,wall,1,.87,q.mat)
        q.box('tiled_pool_end',0,s*(.5-wall/2),.435,inner,wall,.87,q.mat)
    q.rim('coping',0,0,.854,1,1,.064,wall+.016,'gray_stone')
    for j in range(3):
        y=.30-.115*j;z=.62-j*.18
        q.box('entry_step',-.19,y,z/2,.39,.14,z,'gray_glaze')
    level=min(.94,.070+q.p['water_depth_cm']/q.h)
    q.box('pool_water_surface',0,0,level,inner-.005,inner-.005,.005,'pool_water_glass',0)
    for x in [-.30,-.12]:
        q.tube('pool_entry_handrail',[(x,.474,.868),(x,.468,.965),(x,.438,.985),(x,.386,.96),(x,.25,.59)],1.8,'stainless')

def f438(q):
    q.cyl('filter_base',0,0,.034,.88,.88,.068,'graphite_polymer')
    q.lathe('filter_pressure_shell',0,0,.456,.80,.80,.78,[(0,0),(.71,0),(.96,.08),(1,.16),(1,.89),(.96,1),(0,1)],q.mat)
    q.lathe('removable_domed_head',0,0,.864,.82,.82,.18,[(0,0),(.98,0),(1,.18),(.94,.5),(.68,.82),(.24,1),(0,1)],q.mat)
    q.hoop('head_locking_band',0,0,.809,.85,.85,.042,'satin_stainless',tube=.055)
    q.box('band_clamp',.395,-.07,.813,.10,.15,.078,'brass')
    for s,z in [(-1,.25),(1,.54)]:q.socket('union_port',s*.416,0,z,7.8,8.8,'black_polymer','X')
    q.cyl('pressure_gauge_case',0,-.12,.94,.205,.065,.103,'metal','Y',24)
    q.cyl('gauge_dial',0,-.158,.94,.169,.015,.086,'ivory','Y',24)
    q.bar('dial_pointer',(0,-.167,.941),(.041,-.167,.964),.17,'red')
    q.socket('air_bleed_valve',0,.055,.955,2.5,4.3,'brass')

def f439(q):
    # The upper loop straddles the coping; low ends bear against the pool wall.
    for x in [-.412,.412]:
        path=[(x,.44,.574),(x,.44,.79),(x,.402,.922),(x,.318,.983),(x,.19,.996),(x,.093,.963),(x,.018,.884),(x,-.037,.75),(x,-.286,.124),(x,-.347,.058),(x,-.433,.041)]
        q.tube('bent_stainless_handrail',path,2.05,q.mat,14)
        q.cyl('coping_socket_trim',x,.44,.585,.171,.133,.021,'chrome')
        q.cyl('bottom_wall_bumper',x,-.435,.04,.108,.048,.042,'rubber','Y',16)
    pitch=q.detail/q.h
    for j in range(4):
        z=.13+j*pitch;y=-.286+(z-.124)*.398
        q.box('pool_ladder_tread',0,y,z,.82,.121,.018,'stainless',.05)
        for k in range(3):q.box('non_slip_tread_pad',0,y-.039+.039*k,z+.011,.74,.020,.008,'rubber',.05)

def f440(q):
    q.box('mounting_skid',0,0,.05,.90,.86,.1,'graphite_polymer')
    q.box('motor_saddle',.20,0,.179,.42,.59,.20,'dark_cast')
    q.cyl('motor_housing',.175,0,.491,.46,.72,.61,'steel','X',32)
    for j in range(8):
        a=2*pi*j/8
        q.bar('motor_cooling_fin',(-.011,.35*cos(a),.491+.299*sin(a)),(.38,.35*cos(a),.491+.299*sin(a)),.72,'graphite_coating')
    q.cyl('motor_end_fan_cowl',.417,0,.49,.12,.78,.65,'dark_molded_polymer','X')
    q.lathe('strainer_chamber',-.27,0,.417,.395,.81,.68,[(0,0),(.70,0),(.93,.15),(1,.85),(.97,1),(0,1)],q.mat)
    q.hoop('strainer_lid_collar',-.27,0,.773,.409,.85,.066,'graphite_polymer')
    q.cyl('clear_inspection_dome',-.27,0,.802,.338,.697,.066,'smoked_glass')
    q.cyl('pump_volute',-.045,0,.49,.184,.92,.76,q.mat,'X')
    q.socket('suction_union',-.445,0,.43,q.detail*1.32,6.1,'black_polymer','X')
    q.socket('return_union',-.046,0,.879,6.9,6.9,'black_polymer')
    q.box('electrical_terminal_box',.18,0,.856,.232,.38,.14,'graphite_polymer')

def f441(q):
    pitch=max(2,round(q.d/q.detail)); span=1/pitch
    for x in [-.475,.475]:
        q.box('coping_support_rail',x,0,.228,.05,1,.42,'anodized_aluminum')
    for i in range(pitch):
        y=-.5+(i+.5)*span
        q.box('rigid_cover_segment',0,y,.665,.997,span*.974,.64,q.mat,.025)
        for x in [-.439,.439]:q.box('under_edge_stiffener',x,y,.397,.055,span*.90,.17,'anodized_aluminum')
        for x in [-.471,.471]:
            if i%3==0 or i==pitch-1:
                q.cyl('edge_lock_head',x,y,.985,.026,.016,.029,'brass',seg=12)
                q.box('lock_keyway',x,y,1,.011,.002,.015,'graphite_polymer',0)

def f442(q):
    q.lathe('skimmer_chamber',0,.154,.456,.72,.60,.85,[(0,0),(.56,0),(.85,.12),(.99,.83),(1,1),(.91,1),(.83,.19),(.55,.10),(0,.10)],q.mat)
    q.socket('bottom_pipe_tail',0,.15,.082,7.0,7.2,'graphite_polymer')
    opening=min(.78,q.detail/q.w); w=opening+.095
    for x in [-w/2,w/2]:q.box('throat_cheek',x,-.218,.669,.044,.53,.28,q.mat)
    for z in [.517,.816]:q.box('throat_flange',0,-.218,z,w+.042,.53,.041,q.mat)
    for s in [-1,1]:q.box('throat_installation_flange',s*.25*(1+opening),-.478,.67,(1-opening)/2,.042,.408,'ivory_polymer')
    for z in [.487,.846]:q.box('horizontal_installation_flange',0,-.478,z,1,.042,.048,'ivory_polymer')
    q.prism('floating_weir',[(-.439,.539),(-.414,.54),(-.299,.733),(-.316,.744)],'X',-opening/2,opening/2,'warm_white_polymer')
    q.hoop('service_access_rim',0,.153,.901,.79,.651,.055,'ivory_polymer')
    q.cyl('liftout_lid',0,.15,.93,.755,.627,.052,q.mat)
    q.box('lift_recess',0,.15,.957,.158,.039,.009,'charcoal')
    for j in range(3):q.box('lid_grip_ridge',0,.018+j*.038,.96,.31,.009,.014,'polymer')

def f443(q):
    ang=radians((180-q.p['deploy_angle_deg'])/2)
    panels=3; pitch=.944/panels; nodes=[(-.472+i*pitch,(-1 if i%2==0 else 1)*pitch*q.w/q.d*tan(ang)/2) for i in range(panels+1)]
    def slat(name,a,b,low,high,th,mat):
        x,y=a;xx,yy=b
        length=sqrt(((xx-x)*q.w)**2+((yy-y)*q.d)**2)
        dx=-(yy-y)*q.d/length*th/q.w/2;dy=(xx-x)*q.w/length*th/q.d/2
        q.prism(name,[(x+dx,y+dy),(xx+dx,yy+dy),(xx-dx,yy-dy),(x-dx,y-dy)],'Z',low,high,mat)
    for x,y in nodes:q.box('hinge_stile',x,y,.504,.035,.085,.96,q.mat)
    for j,(a,b) in enumerate(zip(nodes,nodes[1:])):
        for z in [.073,.899]:slat('panel_crossrail',a,b,z,z+.051,3.35,q.mat)
        for k in range(11):
            lo=.13+k*.068
            slat('overlapping_screen_board',a,b,lo,lo+.061,1.7,q.mat)
        if j<2:
            x,y=b
            for z in [.25,.77]:q.cyl('brass_butt_hinge',x,y-.023,z,.027,.085,.071,'brass')
    for x,y in [nodes[0],nodes[-1]]:q.box('screen_stabiliser_foot',x,y,.021,.053,.64,.042,'graphite_coating')

def f444(q):
    q.lathe('round_rain_barrel',0,.015,.497,.94,.94,.949,[(0,0),(.85,0),(.94,.04),(.97,.24),(1,.46),(.98,.72),(.95,.96),(.88,1),(0,1)],q.mat)
    for z,r in [(.11,.91),(.29,.938),(.72,.932),(.9,.903)]:
        q.hoop('barrel_moulded_band',0,.014,z,r,r,.033,'graphite_polymer',tube=.029)
    q.cyl('inlet_lid',0,.014,.966,.88,.88,.052,'graphite_polymer')
    q.socket('downpipe_entry',-.12,.15,.977,11.5,5,'rubber')
    q.socket('overflow_spigot',.447,.06,.841,q.p['pipe_diameter_cm'],6.3,'polymer','X')
    q.tube('bottom_draw_tap',[(0,-.417,.148),(0,-.481,.148),(0,-.496,.130),(0,-.496,.111)],.92,'brass')
    q.bar('tap_lever',(-.064,-.461,.177),(.069,-.461,.177),.50,'ochre')
    q.bar('tap_stem',(0,-.461,.142),(0,-.461,.18),.55,'brass')

def f445(q):
    pitch=q.detail/q.h;count=int(.98/pitch)
    # Nested ellipses alternate between orthogonal planes as in a physical link chain.
    links=count*2+1; dz=.94/(links-1)
    for j in range(links):
        z=.032+j*dz
        pts=[]
        for k in range(21):
            a=2*pi*k/20
            pts.append((.112*cos(a) if j%2 else 0,.112*cos(a) if j%2==0 else 0,z+.51*dz*sin(a)))
        q.tube('interlinked_chain',pts,.24,'bronze',7)
    for j in range(count):
        z=.08+j*pitch
        q.lathe('funnel_cup',0,0,z,1,1,.056,[(.19,0),(.32,.18),(.72,.55),(.96,.87),(1,.96),(.98,1),(.90,.94),(.65,.55),(.24,.15),(.15,0),(.19,0)],q.mat,24)
        q.bar('cup_crosspin',(-.148,0,z-.019),(.148,0,z-.019),.27,'bronze')
    q.tube('gutter_hook',[(0,0,.961),(0,0,.986),(.07,0,1),(.18,0,.996),(.23,0,.985)],.39,'stainless',8)

def f446(q):
    th=q.p['thickness_cm']/q.h
    for x in [-.443,0,.443]:
        for y in [-.4,0,.4]:
            q.box('post_block',x,y,.195,.05,.074,.39,'cedar')
            q.box('ground_pad',x,y,.044,.073,.10,.08,'concrete')
    for x in [-.443,0,.443]:q.box('main_bearer',x,0,.425,.047,.99,.27,'wood')
    for j in range(8):q.box('deck_joist',0,-.456+j*.13,.711,.98,.027,.452,'cedar')
    boards=16
    for j in range(boards):q.box('deck_plank',-.5+(j+.5)/boards,0,1-th/2,.975/boards,1,th,q.mat,.035)
    for x in [-.494,.494]:q.box('perimeter_fascia',x,0,.790,.012,1,.347,'wood')

def f447(q):
    proj=q.p['projection_cm']/q.d
    yfront=.43-proj
    for x in [-.37,.37]:
        q.box('wall_heavy_bracket',x,.46,.78,.08,.06,.44,'graphite_coating')
    q.cyl('wall_cassette',0,.411,.821,1,.078,.35,'clear_anodized_aluminum','X',32)
    q.cyl('fabric_reel',0,.379,.777,.944,.055,.235,q.mat,'X')
    def fabric(u,v):return ((u-.5)*.955,.379+(yfront-.379)*v,.810-.548*v-.045*sin(pi*v))
    cloth_grid(q,'awning_fabric',9,8,fabric,.011,q.mat)
    q.cyl('front_rail',0,yfront,.247,.976,.024,.16,'anodized_aluminum','X')
    for s in [-1,1]:
        p0=(s*.37,.423,.719);p1=(s*.23,(.41+yfront)/2,.438);p2=(s*.391,yfront,.219)
        q.bar('folding_arm_upper',p0,p1,2.7,'anodized_aluminum')
        q.bar('folding_arm_lower',p1,p2,2.35,'anodized_aluminum')
        for x,y,z in [p0,p1,p2]:q.cyl('fold_arm_pivot',x,y,z,.022,.033,.103,'steel')

def f448(q):
    exp=q.detail/q.h
    q.lathe('broad_support_foot',0,0,.181,1,1,.36,[(0,0),(.86,0),(1,.06),(.96,.24),(.58,.38),(.51,.55),(.51,.98),(.43,1),(0,1)],'graphite_polymer')
    q.cyl('adjustment_thread_core',0,0,.56,.42,.42,exp+.07,'black_polymer')
    turns=5;points=[]
    for j in range(91):
        a=2*pi*turns*j/90
        points.append((.22*cos(a),.22*sin(a),.345+exp*j/90))
    q.tube('continuous_helical_thread',points,.39,'warm_gray_molded_polymer',7)
    q.lathe('levelling_head',0,0,.819,.83,.83,.17,[(0,0),(.44,0),(.47,.32),(.72,.54),(1,.73),(.99,1),(0,1)],q.mat)
    for a in [0,pi/2,pi,3*pi/2]:
        x=.232*cos(a);y=.232*sin(a)
        q.box('joint_spacer_fin',x,y,.952,.225 if abs(x)>.01 else .024,.024 if abs(x)>.01 else .225,.095,'graphite_polymer')
    for a in [pi/4,3*pi/4,5*pi/4,7*pi/4]:
        q.bar('foot_radial_gusset',(.224*cos(a),.224*sin(a),.263),(.415*cos(a),.415*sin(a),.101),.48,'graphite_polymer')

def f449(q):
    # Barycentric sail with concave free edges and downward catenary-like sag.
    n=14;sag=q.detail/q.h
    corners=[(-.48,-.46,1),(.48,-.29,.81),(-.13,.48,.22)]
    def sail(a,b,c):
        x=sum(w*p[0] for w,p in zip((a,b,c),corners));y=sum(w*p[1] for w,p in zip((a,b,c),corners));z=sum(w*p[2] for w,p in zip((a,b,c),corners))
        pull=1-.18*(a*b+b*c+c*a)*3
        return x*pull,y*pull,z-3.05*sag*(a*b+b*c+c*a)
    coords={};pts=[]
    for i in range(n+1):
        for j in range(n+1-i):
            coords[i,j]=len(pts)
            pts.append(sail(i/n,j/n,1-(i+j)/n))
    faces=[]
    for i in range(n):
        for j in range(n-i):
            faces.append((coords[i,j],coords[i+1,j],coords[i,j+1]))
            if i+j<n-1:faces.append((coords[i+1,j],coords[i+1,j+1],coords[i,j+1]))
    v=len(pts);boundary=[coords[i,0] for i in range(n)]+[coords[n-j,j] for j in range(n)]+[coords[0,j] for j in range(n,0,-1)]
    shell=pts+[(x,y,z-.014) for x,y,z in pts]
    fs=faces+[tuple(i+v for i in reversed(f)) for f in faces]
    fs.extend((a,b,b+v,a+v) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
    q.mesh('sagging_triangular_shade',shell,fs,q.mat)
    for k in range(3):
        samples=[]
        for j in range(17):
            weights=[0,0,0];weights[k]=j/16;weights[(k+1)%3]=1-j/16
            samples.append(sail(*weights))
        q.tube('reinforced_sail_hem',samples,.67,'woven',7)
        x,y,z=corners[k];q.hoop('corner_tension_eye',x*1.012,y*1.012,z,.035,.042,.037,'stainless',tube=.17)

def f450(q):
    cols=7;rows=4
    for z in [.038,.506,.956]:
        for j in range(cols):q.box('horizontal_grid_longitudinal',-.475+.95*j/(cols-1),0,z,.019,.988,.054,q.mat,.02)
        for j in range(rows):q.box('horizontal_grid_crossmember',0,-.475+.95*j/(rows-1),z,.982,.029,.054,q.mat,.02)
    for x in [-.475,-.3167,0,.3167,.475]:
        for y in [-.47,0,.47]:q.box('interlocked_crate_column',x,y,.49,.030,.048,.96,q.mat,.035)
    for s in [-1,1]:
        for j in range(4):
            xf=-.47+j*.235
            # An opening in the forward bay leaves the inlet as the only penetration.
            if s<0 and j==2:continue
            q.bar('wall_crossbrace',(xf,s*.47,.08),(xf+.235,s*.47,.92),.88,'dark_molded_polymer')
            q.bar('wall_crossbrace',(xf,s*.47,.92),(xf+.235,s*.47,.08),.88,'dark_molded_polymer')
    q.socket('intake_sleeve',.12,-.47,.47,q.p['pipe_diameter_cm'],6.9,'black_polymer','Y')
    q.box('geotextile_wrap_strip',-.38,-.482,.495,.07,.014,.93,'charcoal_fabric',0)
