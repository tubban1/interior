"""Commercial public forms 301–350; component dimensions and positions in centimetres."""
from .finishes import upholstered_seat
import math


class Shop:
    def __init__(self,b):
        self.b=b
        self.w,self.d,self.h=b.dims
        self.p=b.params
        self.m=next((self.p[k] for k in ('front_material_ref','surface_finish_ref','upholstery_ref') if k in self.p),'stainless')
    def q(self,point):
        return tuple(v/s for v,s in zip(point,self.b.dims))
    def box(self,n,x,y,z,w,d,h,m,bevel=.035):
        return self.b.box(n,self.q((x,y,z)),self.q((w,d,h)),m,bevel)
    def cyl(self,n,x,y,z,w,d,h,m,axis='Z',seg=20):
        return self.b.cyl(n,self.q((x,y,z)),self.q((w,d,h)),m,axis,seg)
    def rod(self,n,a,e,r,m):
        return self.b.rod(n,self.q(a),self.q(e),r/min(self.b.dims),m)
    def path(self,n,pts,r,m):
        for j,(a,e) in enumerate(zip(pts,pts[1:])):self.rod(n+str(j),a,e,r,m)
    def shell(self,n,x,y,z,w,d,h,t,m):
        for f in (-1,1):self.box(n+'.side',x+f*(w-t)/2,y,z+h/2,t,d,h,m)
        for a in (t/2,h-t/2):self.box(n+'.deck',x,y,z+a,w-2*t,d,t,m)
        self.box(n+'.back',x,y+(d-t)/2,z+h/2,w-2*t,t,h-2*t,m)
    def xy(self,n,xy,lo,hi,m):
        k=len(xy)
        verts=[self.q((x,y,z)) for z in (lo,hi) for x,y in xy]
        faces=[list(reversed(range(k))),list(range(k,2*k))]+[[j,(j+1)%k,(j+1)%k+k,j+k] for j in range(k)]
        return self.b.mesh(n,verts,faces,m)
    def yz(self,n,lo,hi,yz,m):
        k=len(yz);v=[self.q((x,y,z)) for x in (lo,hi) for y,z in yz]
        return self.b.mesh(n,v,[list(reversed(range(k))),list(range(k,2*k))]+[[j,(j+1)%k,(j+1)%k+k,j+k] for j in range(k)],m)
    def pull(self,n,x,y,z,l=9):
        self.path(n,[(x-l/2,y,z),(x-l/2,y-2,z),(x+l/2,y-2,z),(x+l/2,y,z)],.52,'stainless')
    def frame(self,n,x,y,z,w,d,t,m):
        for s in (-1,1):
            self.box(n+'.end',x+s*(w-t)/2,y,z,t,d,t,m)
            self.box(n+'.rail',x,y+s*(d-t)/2,z,w-2*t,t,t,m)
    def legs(self,n,x,y,w,d,lo,hi,t,m):
        for sx in (-1,1):
            for sy in (-1,1):self.box(n,x+sx*(w-t)/2,y+sy*(d-t)/2,(lo+hi)/2,t,t,hi-lo,m)
    def door(self,n,x,y,z,w,h,m):
        self.box(n+'.face',x,y,z,w,1.5,h,m)
        self.pull(n+'.pull',x+w*.23,y-.75,z+h*.27,min(9,w*.22))
        for zz in (-.3,.3):self.cyl(n+'.hinge',x-w*.47,y-.5,z+h*zz,1.3,1.3,4,'brushed_steel')
    def cable(self,z):
        if 'cable_management' not in self.p:return
        # Place the grommet on the actual case skin at the edited exit side.
        import bpy
        from mathutils import Vector
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        rear=self.p['cable_management']=='rear_exit'
        for frac in (0,.32,-.32,.42,-.42):
            anchor=(frac*self.w,self.d,z) if rear else (-self.w,frac*self.d,z)
            direction=(0,-1,0) if rear else (1,0,0)
            hit,loc,_,_,_,_=bpy.context.scene.ray_cast(dg,Vector(anchor)/100,Vector(direction))
            if hit:
                x,y,zz=100*loc
                if rear:self.cyl('rear.cable_gland',x,y+.17,zz,2.5,.7,2.5,'black','Y',16)
                else:self.cyl('left.cable_gland',x-.17,y,zz,.7,2.5,2.5,'black','X',16)
                return
        raise ValueError('no mounting surface for cable exit at selected height')
    def levelers(self,x,y,w,d,base):
        for sx in (-1,1):
            for sy in (-1,1):
                a=x+sx*(w/2-3);c=y+sy*(d/2-3)
                self.cyl('level.foot',a,c,.6,5,5,1.2,'rubber')
                self.cyl('level.screw',a,c,(base+1.2)/2,1.65,1.65,base-1.1,'stainless')

def event(n,s):
    w,d,h,p,m=s.w,s.d,s.h,s.p,s.m
    count=p.get('module_count',1); pitch=w/count
    for j in range(count):
        x=-w/2+(j+.5)*pitch
        if n==301:
            s.levelers(x,0,pitch-4,d-4,6)
            s.shell('display.cabinet',x,0,6,pitch-.25,d-2,h-8.4,1.8,'ash')
            s.box('display.top',x,0,h-1.2,pitch-.12,d,2.4,'ash')
            s.box('drawer.front',x,-d/2+.8,h-7.6,pitch-1.8,1.5,9.6,m)
            s.pull('drawer.handle',x,-d/2+.1,h-7.6)
            s.door('service.door',x,-d/2+1.6,(h-12.8+6.8)/2,pitch-1.8,h-19.6,m)
            for k in range(p['shelf_count']):
                z=7.8+(h-21)*(k+1)/(p['shelf_count']+1)
                s.box('storage.adjustable_shelf',x,0,z,pitch-4,d-5,1.8,'ash')
            if j<count-1:s.box('module.draw_latch',x+pitch/2,d*.30,h*.65,4,4,2,'metal')
            for z in (h*.32,h*.72):
                s.cyl('latch.socket',x+pitch/2-.3,0,z,.6,2,2,'stainless','X')
        elif n==302:
            th=p['panel_thickness_cm']
            for a in (-1,1):
                xx=x+a*(pitch/2-1.5)
                s.box('frame.stile',xx,0,h/2+1,3,th,h-2,'aluminium')
                s.box('frame.foot',xx,0,1,6,d,2,'graphite')
                for top in (4,h-4):s.box('corner.bracket',xx,-th/2,top,2.4,.4,5,'stainless')
            for top in (3,h-1.5):s.box('frame.rail',x,0,top,pitch-6,th,3,'aluminium')
            s.box('tension.textile',x,0,(h+1)/2,pitch-5.8,.8,h-6.3,m,.008)
            for xx in (x-pitch*.3,x+pitch*.3):s.box('tension.lug',xx,-th*.45,4.7,3,1.6,4.2,'graphite')
        elif n==303:
            # Split sweep forms a three-channel cross section and a separately removable lid.
            half=7; yy=d/2; lo=x-pitch/2;hi=x+pitch/2
            s.box('base.web',x,0,.38,pitch,d,.76,'rubber')
            s.yz('entry.ramp',lo,hi,[(-yy,.44),(-half,h),(-half,.48)],m)
            s.yz('exit.ramp',lo,hi,[(half,.48),(half,h),(yy,.44)],m)
            for a in (-6.7,-2.3,2.3,6.7):s.box('channel.divider',x,a,h*.48,pitch,.65,h*.72,'rubber')
            s.box('flexible.lid',x,0,h-.35,pitch-.25,14,.7,'ochre')
            for k in range(10):
                xx=lo+(k+.5)*pitch/10
                s.box('lid.tread',xx,0,h-.06,.65,11,.12,'charcoal')
        elif n==304:
            s.box('deck.panel',x,0,h-1.5,pitch-.15,d,3,m)
            s.frame('platform.perimeter',x,0,h-5,pitch-.5,d-1,4,'aluminium')
            for yy in (-d*.2,d*.2):s.box('joist',x,yy,h-5,pitch-5,3,4,'aluminium')
            for xx in (x-pitch*.42,x+pitch*.42):
                for yy in (-d*.42,d*.42):
                    s.cyl('adjust.pad',xx,yy,.8,7,7,1.6,'rubber')
                    s.cyl('foot.leg',xx,yy,(h-6+1.5)/2,4.2,4.2,h-7.5,'aluminium')
            wh=p['wheel_diameter_cm'];wc=p['wheel_count']
            for k in range(wc):
                xx=x+(-.33+.66*(k//2)/max(1,(wc//2-1)))*pitch; yy=(-1 if k%2==0 else 1)*d*.30
                s.cyl('transport.tyre',xx,yy,2+wh/2,wh,wh*.48,wh,'rubber','Y')
                for sign in (-1,1):s.box('caster.drop_fork',xx,yy+sign*wh*.26,(h-7+2+wh/2)/2,2,.7,h-9-wh/2,'metal')
                s.cyl('caster.axle',xx,yy,2+wh/2,1.4,wh*.64,1.4,'steel','Y')
            if j<count-1:s.box('module.bridge_clamp',x+pitch/2,0,h-2.1,4,8,2,'steel')
            for xx in (x-pitch*.42,x+pitch*.42):
                s.box('leg.socket_rail',xx,0,h-5,5,d*.88,4.7,'aluminium')
            for k in range(wc):
                xx=x+(-.33+.66*(k//2)/max(1,(wc//2-1)))*pitch; yy=(-1 if k%2==0 else 1)*d*.30
                s.box('caster.mount_shoe',xx,yy,h-5,5,wh*.72,4.8,'metal')
            for yy in (-d*.23,d*.23):s.box('edge.latch',x+pitch/2-.8,yy,h-5,1.2,6,3,'graphite')
        elif n==305:
            run=d/4;rise=h/4
            for k in range(4):
                yy=-d/2+(k+.5)*run;top=(k+1)*rise
                s.box('riser.face',x,yy-run/2+.65,top-rise/2,pitch-1,1.3,rise,'aluminium')
                s.box('tread.deck',x,yy,top-1.25,pitch-.25,run,2.5,'charcoal')
                s.box('tread.nosing',x,yy-run/2+1.1,top-.25,pitch,2.2,.5,m)
                for sign in (-1,1):
                    xx=x+sign*(pitch/2-2)
                    s.box('stringer.step_support',xx,yy,top-3,3,run,3,'galvanised')
                    s.box('stringer.vertical',xx,yy+run*.35,(top-4)/2,3,3,top-4,'steel')
            for sign in (-1,1):s.box('stringer.sole',x+sign*(pitch/2-2),0,1.2,4,d,2.4,'steel')
        elif n==308:
            r=2.0;lo=x-pitch/2;hi=x+pitch/2
            for yy in (-d/2+r,d/2-r):
                for z in (r,h-r):s.rod('chord.tube',(lo,yy,z),(hi,yy,z),r,m)
            bays=max(2,round(pitch/max(h,15)))
            for k in range(bays):
                xa=lo+pitch*k/bays;xb=lo+pitch*(k+1)/bays
                za,zb=(r,h-r) if k%2==0 else (h-r,r)
                for yy in (-d/2+r,d/2-r):s.rod('diagonal.web',(xa,yy,za),(xb,yy,zb),1.05,m)
                for zz in (r,h-r):s.rod('lateral.web',(xa,-d/2+r,zz),(xb,d/2-r,zz),1.05,m)
            for xx in (lo+.8,hi-.8):
                for yy in (-d/2+r,d/2-r):s.rod('end.upright',(xx,yy,r),(xx,yy,h-r),1.5,m)
                for zz in (r,h-r):s.rod('end.cross',(xx,-d/2+r,zz),(xx,d/2-r,zz),1.5,m)
        elif n==309:
            for sign in (-1,1):
                xx=x+sign*(pitch/2-6)
                s.box('swivel.foot',xx,0,1.2,6,d,2.4,'galvanised')
                s.cyl('foot.socket',xx,0,5,5,5,8,'metal')
                s.rod('barrier.upright',(xx,0,2),(xx,0,h-2),2,m)
            for zz in (h*.20,h-2):s.rod('barrier.rail',(x-pitch/2+6,0,zz),(x+pitch/2-6,0,zz),2,m)
            div=max(3,round(pitch/16))
            for k in range(1,div):
                xx=x-pitch/2+6+(pitch-12)*k/div
                s.rod('barrier.picket',(xx,0,h*.20),(xx,0,h-2),.9,m)
            for zz in (h*.3,h*.78):
                s.path('end.hook',[(x+pitch/2-6,0,zz),(x+pitch/2-1.1,0,zz),(x+pitch/2-1.1,0,zz-4)],.95,'stainless')
                s.path('end.eye',[(x-pitch/2+6,0,zz),(x-pitch/2+1,0,zz),(x-pitch/2+1,3,zz),(x-pitch/2+6,3,zz),(x-pitch/2+6,0,zz)],.8,'stainless')
    if n==306:
        t=p['panel_thickness_cm'];s.box('podium.foot',0,0,2,w*.96,d,4,'graphite')
        s.shell('lectern.pedestal',0,0,4,w*.72,d*.68,h*.75-4,t,m)
        for j in range(p['shelf_count']):
            s.box('lectern.shelf',0,0,(h*.7)*(j+1)/(p['shelf_count']+1),w*.72-2*t,d*.68-1,t,m)
        y1=-d*.44;y2=d*.44;z1=h-2.8-(y2-y1)*math.tan(math.radians(12));z2=h-2.8
        s.yz('reading.board',-w/2,w/2,[(y1,z1-2),(y2,z2-2),(y2,z2),(y1,z1)],m)
        for xx in (-w*.30,w*.30):s.yz('incline.gusset',xx-1.3,xx+1.3,[(-d*.25,h*.74),(d*.24,h*.74),(d*.24,z2-3.3),(-d*.25,z1-.2)],'metal')
        s.box('reading.lip',0,y1+1,z1+.8,w-1,2,1.7,'wood')
        s.cyl('mic.socket',w*.34,y2-3,z2+.7,3.4,3.4,1.8,'black')
    if n==307:
        feet=[(-(w-4)/2,(d-4)/3),((w-4)/2,(d-4)/3),(0,-2*(d-4)/3)]
        for xx,yy in feet:
            s.cyl('rubber.foot',xx,yy,1,4,4,2,'rubber')
            s.rod('tripod.leg',(xx,yy,1.5),(0,0,h*.38),1.65,m)
            s.rod('folding.brace',(xx*.56,yy*.56,h*.175),(0,0,h*.20),.95,'metal')
        s.cyl('outer.mast',0,0,h*.4,4.6,4.6,h*.43,m)
        s.cyl('telescoping.mast',0,0,h*.78,3.4,3.4,h*.38,'silver')
        s.cyl('split.collar',0,0,h*.60,6,6,5,'graphite')
        s.rod('lock.pin',(-3.2,0,h*.6),(3.7,0,h*.6),.55,'stainless')
        s.cyl('speaker.spigot',0,0,h-3.2,3.5,3.5,6.4,m)
    if n==310:
        lane=(w-(count+1)*14)/count
        for k in range(count+1):
            x=-w/2+7+k*(14+lane)
            s.box('plinth',x,0,1.4,14,d,2.8,'stainless')
            s.box('pedestal.body',x,0,h*.50,13.5,d-1.1,h*.97,'aluminium',.10)
            s.box('head.cap',x,0,h-2,14,d,4,m,.10)
            s.box('reader.window',x,-d/2+.23,h-12,9,1.5,9.5,'display',.12)
            s.box('lane.indicator',x,-d/2+.38,h-5,7.3,.75,1.5,'green')
            s.box('service.cover',x,d/2-.1,h*.40,10.5,.8,h*.5,'graphite')
            s.cyl('cover.lock',x+3,d/2+.2,h*.50,1.6,.6,1.6,'chrome','Y')
            
def build(n,b):
    s=Shop(b)
    if n<=310:event(n,s)
    elif n<=320:public_lobby(n,s)
    elif n<=330:public_service(n,s)
    elif n<=340:workstations(n,s)
    else:residential(n,s)

def dig(s,code,x,y,z,height,col='diffuser'):
    """Seven-segment display, centred integer label on the real display surface."""
    digits={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg'}
    dx=height*.27; dz=height*.23; width=max(.1,height*.075)
    segments={'a':(0,2*dz,2*dx,width),'g':(0,0,2*dx,width),'d':(0,-2*dz,2*dx,width),
              'b':(dx,dz,width,2*dz),'c':(dx,-dz,width,2*dz),'e':(-dx,-dz,width,2*dz),'f':(-dx,dz,width,2*dz)}
    for j,c in enumerate(str(code)):
        xx=x+(j-(len(str(code))-1)/2)*height*.76
        for letter in digits[c]:
            px,pz,sw,sh=segments[letter]
            s.box('display.segment',xx+px,y,z+pz,sw,max(.09,width*.16),sh,col,.01)

def console_screen(s,x,y,z,w,h,t,mat,rake=.14):
    """Display facing -Y with its upper edge tilted away from the reader."""
    a=y-h*rake*.5;b=y+h*rake*.5
    s.yz('screen.housing',x-w/2,x+w/2,[(a,z-h/2),(a+t,z-h/2),(b+t,z+h/2),(b,z+h/2)],mat)
    lo=z-h*.43;hi=z+h*.43;ya=y-h*.43*rake;yb=y+h*.43*rake
    s.yz('touch.glass',x-w*.44,x+w*.44,[(ya-.18,lo),(ya+.05,lo),(yb+.05,hi),(yb-.18,hi)],'display')
    for j in range(3):
        zz=z+h*(.22-.18*j);yy=y+(zz-z)*rake
        s.yz('interface.band',x-w*.32,x+w*(.22-j*.05),[(yy-.36,zz),(yy-.10,zz),(yy-.10+h*.025*rake,zz+h*.025),(yy-.36+h*.025*rake,zz+h*.025)],'teal' if j else 'lightblue')

def slotface(s,x,y,z,w,h,mat,opening,lip):
    span,opening_h=opening
    for sign in (-1,1):
        s.box('slot.side',x+sign*(w+span)/4,y,z,(w-span)/2,lip,h,mat)
        s.box('slot.edge',x,y,z+sign*(h+opening_h)/4,span,lip,(h-opening_h)/2,mat)

def counter_window(n,s):
    w,d,h,m=s.w,s.d,s.h,s.m;z=s.p['work_surface_height_cm']
    s.shell('counter.lower',0,1,4,w*.96,d*.84,z-7,2,'oak')
    s.box('toe.plinth',0,0,2,w*.92,d*.76,4,'graphite')
    for xx in (-w*.24,w*.24):s.door('counter.front',xx,-d*.42+.6,(z-4)/2+3,w*.47,z-9,'wood')
    # Construct a real pass-through depression from four plates around the void.
    tw=w*.32;td=d*.34;th=3;cy=-d*.05
    for sign in (-1,1):
        s.box('top.wing',sign*(w+tw)/4,0,z-th/2,(w-tw)/2,d,th,m)
    s.box('top.front_rail',0,(-d/2+cy-td/2)/2,z-th/2,tw,d/2+cy-td/2,th,m)
    s.box('top.rear_rail',0,(d/2+cy+td/2)/2,z-th/2,tw,d/2-cy-td/2,th,m)
    s.box('transfer.tray',0,cy,z-4.3,tw,td,1,'stainless')
    for a in (-1,1):
        s.box('transfer.tray_side',a*(tw-1)/2,cy,z-2.5,1,td,4,'stainless')
        s.box('transfer.tray_end',0,cy+a*(td-1)/2,z-2.5,tw-2,1,4,'stainless')
    sub=z+10;gy=0
    for a in (-1,1):
        s.box('screen.mullion',a*(w/2-2),gy,(h+z)/2,4,6,h-z,'aluminium')
        s.box('glazing.lower_wing',a*w*.345,gy,(sub+z)/2,w*.27,1.2,sub-z,'clear_glass')
    s.box('glass.barrier',0,gy,(h-3+sub)/2,w-7.6,1.2,h-3-sub,'clear_glass')
    s.box('head.channel',0,gy,h-1.5,w,6,3,'aluminium')
    if n==321:
        s.cyl('intercom.ring',0,-.8,z+(h-z)*.54,13,.8,13,'stainless','Y')
        for j in (-2,-1,0,1,2):s.box('intercom.perforation',0,-1.26,z+(h-z)*.54+j*1.4,8-abs(j),.25,.48,'charcoal')
    s.cable(z*.23)

def public_lobby(n,s):
    w,d,h,p,m=s.w,s.d,s.h,s.p,s.m
    if n==311:counter_window(n,s)
    elif n in (312,320):
        s.box('kiosk.foot',0,0,2,w,d,4,'graphite',.13)
        s.yz('kiosk.pedestal',-w*.40,w*.40,[(-d*.34,4),(d*.32,4),(d*.30,h*.74),(-d*.16,h*.72)],m)
        headz=h*.83;hh=h*.34
        console_screen(s,0,-d*.18,headz,w*.95,hh,d*.31,m,.20)
        if n==312:
            z=p['work_surface_height_cm']
            s.box('ticket.printer_bezel',0,-d*.255,z-4,w*.56,d*.17,10,'graphite')
            s.box('ticket.paper_slot',0,-d*.343,z-3,w*.44,.45,2,'black')
            s.box('ticket.paper_tip',0,-d*.365,z-4,w*.29,2.5,.45,'paper')
            s.box('ticket.tray',0,-d*.32,z-8,w*.56,d*.22,1.8,'stainless')
        else:
            s.box('reader.nfc_trim',w*.19,-d*.255,h*.65,9,3,8,'graphite')
            s.box('reader.nfc_face',w*.19,-d*.288,h*.65,6,.5,5,'teal')
            s.box('accessibility.button',-w*.2,-d*.27,h*.65,5,2,5,'chrome')
        s.box('service.hatch',0,d*.309,h*.36,w*.58,1,h*.49,'charcoal')
        for j in range(5):s.box('vent.blade',0,d*.309+.54,h*.23+j*2,w*.40,.48,.62,'metal')
        s.cable(10)
    elif n==313:
        s.box('wall.back_plate',0,d*.42,h/2,w*.49,d*.16,h*.48,'graphite')
        s.box('mount.cleat',0,d*.25,h*.55,w*.52,d*.24,h*.12,'steel')
        s.box('monitor.shell',0,-d*.12,h/2,w,d*.63,h,m,.13)
        s.box('monitor.glass',0,-d*.45,h/2,w*.95,d*.05,h*.90,'display',.08)
        s.box('division',0,-d*.48,h*.45,w*.78,.18,.3,'teal')
        dig(s,'026',-w*.13,-d*.49,h*.64,h*.26,'lightblue')
        dig(s,'04',w*.30,-d*.49,h*.65,h*.22,'green')
        for j in range(3):s.box('queue.row',-w*.11,-d*.48,h*(.35-.07*j),w*(.58-.08*j),.15,.52,'lightblue')
        s.cable(h*.22)
    elif n==314:
        seat=p['seat_height_cm'];sd=p['seat_depth_cm'];span=w/5
        s.box('beam',0,0,seat-11,w*.94,7,8,'steel')
        for frac in (-.38,0,.38):
            xx=frac*w
            for sign in (-1,1):
                s.rod('leg.raked',(xx,0,seat-9),(xx,sign*d*.41,2.5),2.5,'aluminium')
                s.box('leg.pad',xx,sign*d*.41,1.2,8,8,2.4,'rubber')
        for j in range(5):
            x=-w/2+(j+.5)*span;sw=span*.87
            s.box('seat.saddle',x,0,seat-6,sw*.45,sd*.65,7,'aluminium')
            s.yz('molded.shell',x-sw/2,x+sw/2,[(-sd*.58,seat-2),(-sd*.58,seat),(sd*.32,seat),(d*.37,h-2),(d*.43,h),(d*.42,h-5),(sd*.41,seat-3)],m)
            for zz in (.46,.57,.68):s.box('back.relief',x,sd*.32+(d*.38-sd*.32)*zz-.7,seat+(h-seat)*zz,sw*.52,1.2,.8,'graphite')
        for sign in (-1,1):
            xx=sign*w*.48
            s.path('end.arm',[(xx,0,seat-10),(xx,d*.17,seat+14),(xx,-d*.28,seat+14),(xx,-d*.25,seat-9),(xx,0,seat-9)],1.8,'aluminium')
    elif n==315:
        z=p['work_surface_height_cm'];left=-w/2;split=w*.06;lw=split-left;rw=w/2-split
        s.box('lowered.top',(split+left)/2,0,z-2,lw,d,4,m)
        s.box('accessible.end_panel',left+2,0,(z-4)/2,4,d*.92,z-4,'oak')
        s.box('rear.modesty',(split+left)/2,d*.39,z*.70,lw-4,2,z*.31,'oak')
        s.shell('higher.pedestal',(split+w/2)/2,0,3,rw,d*.91,h-6,2,'oak')
        s.box('high.top',(split+w/2)/2,0,h-1.6,rw,d,3.2,m)
        s.box('base.toe',(split+w/2)/2,0,1.5,rw*.94,d*.79,3,'graphite')
        s.door('locking.door',(split+w/2)/2,-d*.455,h*.48,rw-3,h*.82,'oak')
        s.cable(z*.86)
    elif n==316:
        z=p['work_surface_height_cm'];s.box('writing.foot',0,0,2,w*.90,d*.89,4,'steel')
        for xx in (-w*.30,w*.30):s.box('stand.upright',xx,0,z/2,5,d*.22,z-4,'metal')
        low=z-2;high=h-1.6
        s.yz('writing.slope',-w/2,w/2,[(-d*.5,low),(-d*.5,z),(d*.5,high),(d*.5,high-2)],m)
        s.box('paper.stop',0,-d*.48,z+.47,w*.93,1.3,1.4,'oak')
        for yy in (d*.32,d*.44):s.box('pencil.trough_edge',w*.28,yy,high-.4,w*.31,1.2,2,'aluminium')
        for xx in (-w*.30,w*.30):
            s.yz('desk.top_bracket',xx-2,xx+2,[(-d*.19,z*.96),(d*.26,z*.96),(d*.26,high-2.4),(-d*.19,z+.3)],'metal')
        s.box('back.skirt',0,d*.22,z*.81,w*.70,3,z*.37,'oak')
    elif n==317:
        s.shell('drop_box',0,.5,4,w,d-1,h-4,2,m)
        s.box('plinth',0,0,2,w*.88,d*.86,4,'rubber')
        z=h*.78;slotface(s,0,-d/2,z,w-3,h*.34,'graphite',(w*.64,4),2)
        s.yz('chute.deflector',-w*.32,w*.32,[(-d*.48,z-2),(-d*.25,z-12),(-d*.25,z-13),(-d*.48,z-3)],'stainless')
        s.door('collection.hatch',0,-d/2,h*.38,w-3,h*.55,m)
        s.cyl('lock',w*.31,-d*.53,h*.46,2.8,1.2,2.8,'chrome','Y')
    elif n==318:
        s.box('wall.backboard',0,d*.42,h/2,w,d*.16,h,m)
        for xx in (-w*.38,w*.38):s.cyl('mount.screw',xx,d*.32,h*.94,2,1,2,'stainless','Y')
        for j in range(p['shelf_count']):
            zz=5+j*p['module_spacing_cm']
            s.box('pocket.bottom',0,-d*.03,zz,w-3,d*.83,1.2,m)
            for xx in (-w*.48,w*.48):
                s.yz('pocket.cheek',xx-.6,xx+.6,[(-d*.46,zz),(d*.37,zz),(d*.37,zz+20),(-d*.46,zz+10)],m)
            s.yz('pocket.front',-w*.47,w*.47,[(-d*.40,zz),(-d*.47,zz+11),(-d*.40,zz+11),(-d*.33,zz)],'clear_glass')
            for k in range(3):
                xx=(k-1)*w*.29
                s.yz('brochure',xx-w*.105,xx+w*.105,[(-d*.22,zz+.4),(d*.18,zz+18+k%2*2),(d*.24,zz+18+k%2*2),(-d*.16,zz+.4)],('teal','linen','ochre')[k])
    elif n==319:
        s.shell('cabinet',0,0,3,w,d-3,h-3,2,m)
        s.box('toe.kick',0,0,1.5,w*.96,d*.91,3,'graphite')
        cols,rows=4,3;pw=(w-4)/cols;ph=(h-7)/rows
        for j in range(1,cols):s.box('divider',-w/2+2+j*pw,0,h*.51,1.6,d-6,h-7,'ash')
        for j in range(1,rows):s.box('tier',0,0,5+j*ph,w-4,d-6,1.6,'ash')
        for row in range(rows):
            for col in range(cols):
                xx=-w/2+2+(col+.5)*pw;zz=5+(row+.5)*ph
                if (row,col)==(1,2):continue
                s.box('compartment.door',xx,-d*.47,zz,pw-1,1.5,ph-1.3,m)
                s.box('door.jamb',xx-pw*.46,-d*.40,zz+ph*.43,3,d*.16,ph*.16,'metal')
                s.box('id.plate',xx,-d*.49,zz+ph*.28,10,1.6,4,'steel')
                dig(s,1+col+cols*row,xx,-d*.49-.80,zz+ph*.28,2.7,'black')
                s.cyl('lock.face',xx+pw*.31,-d*.49,zz,2.5,1.7,2.5,'stainless','Y')

def public_service(n,s):
    w,d,h,p,m=s.w,s.d,s.h,s.p,s.m
    if n==321:counter_window(n,s)
    elif n==322:
        s.shell('recess.liner',0,3,0,w*.92,d*.89,h*.96,2.0,'steel')
        for a in (-1,1):
            s.box('wall.flange',a*w*.47,-d*.40,h/2,w*.06,3,h,m)
            s.box('flange.cross',0,-d*.40,h*.5+a*h*.48,w,3,h*.04,m)
        s.yz('terminal.body',-w*.41,w*.41,[(-d*.44,h*.1),(-d*.46,h*.48),(-d*.32,h*.68),(-d*.28,h*.94),(d*.2,h*.94),(d*.2,h*.1)],'graphite')
        console_screen(s,-w*.04,-d*.34,h*.78,w*.66,h*.24,3,'silver',.12)
        s.box('cash.dispenser_bezel',0,-d*.457,h*.38,w*.54,2.5,8,'steel')
        s.box('cash.dispenser_slot',0,-d*.48,h*.38,w*.46,1,2.1,'black')
        for a in range(3):
            for j in range(4):
                zz=h*.54+j*1.9;yy=-d*.46+(zz-h*.48)*.42
                s.box('keypad.button',-w*.14+a*2.5,yy,zz,1.9,1.1,1.5,'stainless')
        s.box('card.reader',w*.21,-d*.424,h*.53,w*.14,4,5,'black')
        s.box('card.slot',w*.21,-d*.46,h*.53,w*.11,1,1,'green')
        s.box('terminal.base_mount',0,0,h*.055,w*.73,d*.55,h*.105,'steel')
        s.cable(h*.14)
    elif n==323:
        z=p['work_surface_height_cm']
        s.shell('drop.counter',0,0,3,w,d*.94,z-3,2,'oak')
        s.box('toe.plinth',0,0,1.5,w*.92,d*.87,3,'graphite')
        s.box('writing.recess',0,0,z-1,w-5,d-3,2,m)
        s.box('raised.back',0,d*.47,(h+z)/2,w,3,h-z,'oak')
        for xx in (-w*.48,w*.48):
            s.yz('raised.cheek',xx-1.5,xx+1.5,[(-d*.49,z),(d*.45,z),(d*.45,h),(-d*.49,z+4)],'oak')
        s.box('envelope.bin_bottom',-w*.27,d*.27,z+1,w*.26,d*.27,2,'aluminium')
        for xx in (-w*.40,-w*.14):s.box('envelope.cheek',xx,d*.27,z+5,1,d*.27,10,'aluminium')
        s.box('envelope.face',-w*.27,d*.14,z+3,w*.26,1.4,6,'aluminium')
        for xx in (-w*.39,w*.39):s.box('hatch.jamb',xx,-d*.45,z*.46,4,d*.09,z*.88,'oak')
        s.door('supply.hatch',0,-d*.475,z*.5,w*.80,z*.76,'wood')
        s.cable(z*.85)
    elif n==324:
        z=p['work_surface_height_cm'];t=p['panel_thickness_cm']
        s.box('booth.floor',0,0,1.5,w,d,3,'oak')
        s.box('privacy.acoustic_back',0,d*.49,h*.51,w,t,h*.98,'slate_weave')
        for a in (-1,1):
            xx=a*(w/2-t/2);s.box('privacy.side',xx,0,h*.49,t,d,h*.98,'slate_weave',.10)
            s.box('bench.plinth',a*w*.34,0,h*.13,w*.26,d*.79,h*.23,'oak')
            for j in (-1,1):
                s.box('banquette.cushion',a*w*.34,j*d*.2,h*.26,w*.26,d*.39,h*.07,'olive_weave',.18)
                s.box('banquette.back',a*w*.445,j*d*.2,h*.4,w*.06,d*.39,h*.31,'olive_weave',.18)
        s.box('table.surface',0,0,z-1.7,w*.37,d*.7,3.4,m,.10)
        for yy in (-d*.2,d*.2):
            s.box('pedestal.base',0,yy,4,w*.22,d*.19,2,'steel')
            s.cyl('pedestal.column',0,yy,(z+1)/2,6,6,z-7,'metal')
        s.cable(z*.2)
    elif n==325:
        s.box('tabletop.base',0,0,1.6,w,d,3.2,m,.16)
        s.cyl('stand.column',0,d*.08,h*.33,w*.24,w*.24,h*.58,'metal')
        s.cyl('tilt.axle',0,0,h*.59,w*.55,4,4,'steel','X')
        console_screen(s,0,-d*.13,h*.78,w*.91,h*.42,d*.26,m,.52)
        s.cable(2.3)
    elif n==326:
        z=p['work_surface_height_cm']
        s.shell('book.station_base',0,0,4,w*.85,d*.82,z-6,2,'oak')
        s.box('plinth',0,0,2,w*.79,d*.75,4,'graphite')
        s.box('return.worktop',0,0,z-1.2,w,d,2.4,m)
        s.box('rfid.reader',-w*.12,-d*.10,z+.25,w*.53,d*.51,.5,'graphite')
        for sign in (-1,1):
            s.box('rfid.corner',-w*.12+sign*w*.23,-d*.29,z+.54,4,.8,.1,'teal')
        s.box('display.bracket',0,d*.32,(z+h*.88)/2,7,5,h*.88-z,'metal')
        console_screen(s,0,d*.25,(h+z+5)/2,w*.60,h-z-5,3.3,'graphite',.19)
        for xx in (-w*.34,w*.34):s.box('access.jamb',xx,-d*.38,z*.47,3,d*.10,z*.85,'oak')
        s.door('return.service_panel',0,-d*.42,z*.49,w*.7,z*.72,'wood')
        s.cable(12)
    elif n==327:
        s.box('kick_plate',0,0,2,w*.93,d*.9,4,'graphite')
        s.shell('appliance.carcass',0,0,4,w,d-5,h-4,2.5,m)
        for j in range(3):s.box('removable.shelf',0,1,h*(.19+.21*j),w-7,d-8,1.5,'stainless')
        dh=h*.80;zz=dh/2+5;yy=-d/2+1.5
        for a in (-1,1):
            s.box('glazed_door.stile',a*w*.43,yy,zz,w*.10,2.7,dh,m)
            s.box('glazed_door.rail',0,yy,zz+a*(dh/2-3),w*.77,2.7,6,m)
            s.cyl('door.hinge',-w*.475,yy+1,zz+a*dh*.32,3,3,7,'stainless')
        s.box('door.inspection_glass',0,yy,zz,w*.77,1.2,dh-11,'smoked_glass')
        s.pull('door.pull',w*.41,yy-1,zz,6)
        s.box('status.fascia',0,yy,h*.92,w-3,2.5,h*.12,'graphite');dig(s,'15',0,yy-1.35,h*.92,5,'green')
        s.cable(12)
    elif n==328:
        s.box('wall.mounting_shell',0,d*.43,h/2,w,d*.14,h,m,.19)
        for x in (-w*.34,w*.34):
            for z in (h*.14,h*.88):s.cyl('wall.cover',x,d*.35,z,3,1,3,'polymer','Y')
        z=h*.22
        s.box('folding.tray',0,-d*.06,z,w*.94,d*.87,4,m,.15)
        s.box('changing.pad',0,-d*.075,z+3,w*.78,d*.66,2.6,'cream',.18)
        for a in (-1,1):
            s.yz('side.bolster',a*w*.43-2.5,a*w*.43+2.5,[(-d*.45,z),(-d*.4,z+6),(d*.31,z+8),(d*.35,z)],m)
            s.rod('operating.stay',(a*w*.445,d*.36,h*.58),(a*w*.445,-d*.22,z+2),1,'stainless')
        s.cyl('hinge.axis',0,d*.34,z,w*.91,4.3,4.3,'steel','X')
        s.box('restraint.strap',0,-d*.07,z+4.38,w*.79,4,.52,'navy')
        s.box('strap.buckle',2,-d*.07,z+4.8,4.5,5,.85,'graphite')
    elif n==329:
        s.cyl('mount.flange',0,d*.32,.65,w,w,1.3,m)
        s.cyl('mixing.body',0,d*.32,h*.43,w*.86,w*.86,h*.84,m)
        s.path('spout',[(0,d*.32,h*.74),(0,d*.23,h*.92),(0,-d*.1,h*.92),(0,-d*.40,h*.75)],w*.38,m)
        s.cyl('aerator',0,-d*.40,h*.72,w*.69,w*.69,h*.10,'stainless')
        s.cyl('aerator.mesh',0,-d*.40,h*.672,w*.57,w*.57,.2,'graphite')
        s.box('ir.window',0,d*.32-w*.44,h*.51,w*.49,.45,2.5,'display',.15)
        s.cyl('thread.collar',0,d*.32,1.9,w*.84,w*.84,1,'chrome')
        # Sensor lead exits through a separate ferrule with a retaining clip on the selected face.
        rear=p['cable_management']=='rear_exit'
        face_w=w*.43
        x,y=(0,d*.32+face_w) if rear else (-face_w,d*.32)
        axis='Y' if rear else 'X'
        s.b.torus('lead.exit.ferrule',s.q((x,y,h*.24)),s.q((w*.18,w*.06,w*.18) if rear else (w*.06,w*.18,w*.18)),'graphite',axis,.24)
        start=(x,y,h*.24)
        mid=(x,y+.18,h*.24) if rear else (x-.18,y,h*.24)
        s.path('sensor.lead',[start,mid,(mid[0],mid[1],h*.16)],w*.023,'black')
        s.box('lead.retainer',mid[0],mid[1],h*.18,w*.11 if rear else w*.065,w*.065 if rear else w*.11,.22,'stainless',.03)
    elif n==330:
        count=3;module=w/count
        s.box('continuous.plinth',0,0,1.6,w*.96,d*.94,3.2,'graphite')
        for j in range(count):
            x=-w/2+(j+.5)*module;col=('blue','green','ochre')[j]
            # Open top: a separate ring of four plates surrounds the real inlet.
            for a in (-1,1):
                s.box('casing.side',x+a*(module/2-1),0,h*.51,1.6,d-2,h*.96,m)
                s.box('top.side_lip',x+a*module*.43,0,h-1,module*.14,d,2,col)
                s.box('top.end_lip',x,a*d*.39,h-1,module*.72,d*.22,2,col)
            s.box('casing.back',x,d*.46,h*.51,module-3,2,h*.96,m)
            s.box('liner.bottom',x,0,4.5,module*.73,d*.67,3,'charcoal')
            for a in (-1,1):
                s.box('liner.side',x+a*module*.37,0,(h*.885+5.8)/2,1.2,d*.70,h*.885-5.8,'charcoal')
                s.box('liner.wall',x,a*d*.34,(h*.885+5.8)/2,module*.75,1.2,h*.885-5.8,'charcoal')
            s.door('bin.access_door',x,-d*.465,h*.50,module-2.7,h*.85,m)
            s.box('stream.label',x,-d*.49,h*.71,module*.34,1.3,5,col)

def workstations(n,s):
    w,d,h,p,m=s.w,s.d,s.h,s.p,s.m
    if n==331:
        s.box('anchor.plate',0,0,1.5,w*.53,d,3,'graphite')
        for xx in (-w*.21,w*.21):
            for yy in (-d*.33,d*.33):s.cyl('anchor.nut',xx,yy,3.5,2.4,2.4,1,'stainless',seg=6)
        s.cyl('sign.mast',0,0,h*.48,7,7,h*.94,'aluminium')
        s.box('sign.case',0,0,h*.76,w,8,h*.48,m,.11)
        for a in (-1,1):
            s.box('direction.panel',0,a*4.1,h*.76,w*.94,1,h*.445,'navy')
            for j in range(3):
                z=h*(.62+.125*j)
                s.box('wayfinding.text',-a*w*.1,a*4.72,z,w*.42,.25,2,'white')
                x=a*w*.3
                s.path('arrow',[(x-a*3,a*4.9,z+3),(x,a*4.9,z),(x-a*3,a*4.9,z-3)],.7,'white')
    elif n==332:
        s.box('wall.mount',0,d*.46,h*.58,w*.81,3,h*.79,'metal')
        for a in (-1,1):
            x=a*w*.31
            s.yz('support.gusset',x-1,x+1,[(d*.43,h*.12),(d*.43,h*.75),(-d*.30,h*.75)],'metal')
        profile=[(0,.06),(.38,.1),(.80,.42),(.99,.81),(1,.94),(.94,.98),(.84,.72),(.56,.40),(.22,.22),(0,.21)]
        s.b.lathe('bowl.pressed',s.q((0,-d*.045,h*.62)),s.q((w,d*.89,h*.5)),profile,m,40)
        s.cyl('bowl.drain',0,-d*.045,h*(.62-.25+.5*.22),3.8,3.8,.45,'graphite')
        s.rod('drain.tail',(0,-d*.045,h*.48),(0,-d*.045,h*.18),1.65,'silver')
        s.path('waste.trap',[(0,-d*.045,h*.18),(0,-d*.045,h*.12),(0,d*.15,h*.10),(0,d*.25,h*.22),(0,d*.44,h*.22)],1.8,'metal')
        s.rod('tap.base',(w*.27,d*.18,h*.73),(w*.27,d*.18,h*.95),2.1,'stainless')
        s.rod('tap.nozzle',(w*.27,d*.18,h*.92),(w*.23,d*.11,h*.96),1.8,'stainless')
        s.cyl('actuator',-w*.30,d*.16,h*.78,4.5,4.5,2.4,'chrome')
    elif n==333:
        z=p['work_surface_height_cm']
        s.box('counter.foot',0,-d*.11,2,w*.94,d*.68,4,'graphite')
        s.shell('ticket.counter',0,-d*.12,4,w*.96,d*.64,z-6,2,'wood')
        s.box('transaction.top',0,-d*.09,z-1.5,w,d*.82,3,m)
        for a in (-1,1):s.rod('garment.rail_post',(a*w*.46,d*.38,0),(a*w*.46,d*.38,h-1.6),2,'steel')
        for xx in (-w*.46,w*.46):s.box('rail.frame_tie',xx,d*.27,4,4,d*.31,5,'steel')
        s.rod('garment.rail',(-w*.48,d*.38,h-1.6),(w*.48,d*.38,h-1.6),1.6,'stainless')
        for j in range(5):
            x=(j-2)*w*.13
            s.path('hanger.hook',[(x,d*.36,h-4),(x,d*.38,h-1.5),(x,d*.401,h-3),(x,d*.405,h-7)],.55,'metal')
            s.path('hanger.frame',[(x,d*.405,h-7),(x-7,d*.405,h-11),(x+7,d*.405,h-11),(x,d*.405,h-7)],.65,'wood')
        s.box('number.slip',w*.25,-d*.26,z+.4,12,7,.8,'paper')
    elif n==334:
        z=p['work_surface_height_cm'];r=3
        for yy in (-d*.46,d*.46):
            s.box('conveyor.frame',0,yy,z-3,w,4.4,7,'galvanised')
            s.box('guide.lip',0,yy,h-2,w,2.4,4,'aluminium')
            for xx in (-w*.42,0,w*.42):s.box('guide.standoff',xx,yy,(h+z-4)/2,2,2,h-z,'steel')
        s.legs('leg',0,0,w*.84,d*.88,0,z-5,4.5,'metal')
        s.frame('low.brace',0,0,z*.31,w*.84,d*.88,3,'metal')
        N=max(6,int(w/8))
        for j in range(N):
            xx=-w/2+(j+.5)*w/N
            s.cyl('conveyor.roller',xx,0,z-r,2*r,d*.85,2*r,m,'Y',20)
            s.cyl('roller.axle',xx,0,z-r,1.3,d*.94,1.3,'graphite','Y',12)
    elif n==335:
        s.box('wall.spacer',0,d*.45,h*.54,w*.65,p['mount_offset_cm']+1,h*.72,'galvanised')
        s.shell('aid.cabinet',0,0,0,w,d*.86,h,1.4,m)
        for z in (h*.29,h*.56):s.box('kit.shelf',0,0,z,w-3,d*.77,1.2,'white')
        s.box('door',0,-d*.46,h/2,w-1,d*.10,h-1,'ivory',.06)
        for a in (-1,1):s.cyl('door.hinge',-w*.45,-d*.43,h*.5+a*h*.30,1.7,1.7,5,'stainless')
        s.box('firstaid.cross_h',0,-d*.516,h*.59,w*.44,.4,w*.12,'green')
        s.box('firstaid.cross_v',0,-d*.52,h*.59,w*.12,.4,w*.43,'green')
        s.box('seal.lug',w*.425,-d*.53,h*.44,3.3,1.7,4,'chrome')
        s.box('seal.tag',w*.43,-d*.59,h*.38,2,.55,4,'ochre')
    elif n==336:
        arm=p['worktop_depth_cm'];t=3.6;length=p['worktop_width_cm'];cx=w*.5-length/2
        # Main wing and the return meet on the full inside seam.
        s.box('main.wing',cx,d*.5-arm/2,h-t/2,length,arm,t,m)
        foot_w=w*.36
        # Tile the L without a collapsed edge when the rear wing spans the full width.
        seam_x = w / 2 - length
        if math.isclose(length, w, rel_tol=0, abs_tol=1e-9):
            return_depth = d - arm
            s.box('return.wing', -w / 2 + foot_w / 2, -d / 2 + return_depth / 2,
                  h - t / 2, foot_w, return_depth, t, m)
        elif math.isclose(length, w - foot_w, rel_tol=0, abs_tol=1e-9):
            s.box('return.wing', -w / 2 + foot_w / 2, 0, h - t / 2, foot_w, d, t, m)
        else:
            s.xy('return.wing', [(-w/2, -d/2), (-w/2+foot_w, -d/2),
                 (-w/2+foot_w, d/2-arm), (seam_x, d/2-arm), (seam_x, d/2),
                 (-w/2, d/2)], h-t, h, m)
        # Join the two worktop wings with a continuous frame. All post centres
        # are four centimetres in from their respective supported edges.
        inset = 4.0
        left, right = -w/2+inset, w/2-inset
        inner = -w/2 + foot_w-inset
        front, back = -d/2+inset, d/2-inset
        elbow = d/2-arm+inset
        rail_top = h-t
        rail_bottom = min(rail_top, p['legroom_cm'])
        for x,y in [(left,front),(inner,front),(left,back),(right,back),(right,elbow),(inner,elbow)]:
            s.box('desk.post',x,y,rail_top/2,4.5,4.5,rail_top,'metal')
        def rail(name,x1,y1,x2,y2,bottom):
            height=rail_top-bottom
            if height<=0:return
            # Rail ends meet the inner faces of the four-centimetre posts.
            sx=abs(x2-x1)-4.5 if x1!=x2 else 2.8
            sy=abs(y2-y1)-4.5 if y1!=y2 else 2.8
            s.box(name,(x1+x2)/2,(y1+y2)/2,(rail_top+bottom)/2,sx,sy,height,'metal')
        rail('knee.opening.rail',inner,elbow,right,elbow,rail_bottom)
        shallow=max(rail_bottom,rail_top-5)
        rail('main.rail',left,back,right,back,shallow)
        rail('return.rail',left,front,left,back,shallow)
        rail('return.inner.rail',inner,front,inner,elbow,shallow)
        rail('return.end.rail',left,front,inner,front,shallow)
        rail('main.end.rail',right,elbow,right,back,shallow)
        # Gussets below the elbow bolt both rails into the corner post.
        # They stay inside the knee-rail height across legroom variants.
        gusset_drop=min(7.2,rail_top-rail_bottom-.45)
        if gusset_drop>1:
            plate=[(0,0),(9,0),(0,-gusset_drop)]
            for side in ('main','return'):
                vs=[]
                for face_offset in (1.22,1.56):
                    for reach,dz in plate:
                        x=inner+(reach if side=='main' else face_offset)
                        y=elbow+(face_offset if side=='main' else -reach)
                        vs.append(s.q((x,y,rail_top-.24+dz)))
                s.b.mesh('elbow.gusset.'+side,vs,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'graphite')
            for reach in (1,5.8):
                s.cyl('main.gusset.bolt',inner+reach,elbow+1.62,rail_top-1.22,1.05,.30,1.05,'brushed_stainless','Y',12)
                s.cyl('return.gusset.bolt',inner+1.62,elbow-reach,rail_top-1.22,.30,1.05,1.05,'brushed_stainless','X',12)
        # Two rear braces triangulate the long span behind the working area.
        s.rod('rear.brace.left',(left,back,rail_top*.37),((left+right)/2,back,rail_top-1.5),.9,'metal')
        s.rod('rear.brace.right',(right,back,rail_top*.37),((left+right)/2,back,rail_top-1.5),.9,'metal')
        s.box('wire.tray',cx,d*.39,h-8,p['cable_route_cm'],8,4,'graphite')
        s.cable(h-6)
    elif n==337:
        s.box('printer.base',0,d*.03,h*.26,w*.92,d*.77,h*.50,m,.14)
        s.box('upper.back',0,d*.27,h*.69,w,d*.37,h*.59,m,.14)
        for xx in (-w*.445,w*.445):s.box('side.pillar',xx,-d*.02,h*.66,w*.09,d*.48,h*.59,m,.10)
        s.box('printer.lid',0,d*.04,h*.94,w*.97,d*.77,h*.12,m,.09)
        s.box('output.dark_cavity',0,d*.09,h*.59,w*.76,1.3,h*.20,'charcoal')
        s.box('paper.output_tray',0,-d*.25,h*.53,w*.73,d*.49,h*.047,'graphite')
        s.box('input.tray_face',0,-d*.37,h*.23,w*.88,d*.035,h*.29,m)
        s.box('tray.pull',0,-d*.387,h*.28,w*.34,.45,.85,'graphite')
        s.box('status.screen',w*.31,-d*.11,h*.998,w*.17,d*.14,.24,'display')
        s.cable(h*.23)
    elif n==338:
        for a in (-1,1):
            x=a*w*.26
            s.path('doorway.bracket',[(x,-d*.34,h*.28),(x,-d*.10,h*.34),(x,d*.29,h*.79),(x,d*.41,h*.83)],2,'steel')
            s.box('jamb.press_pad',a*w*.38,-d*.30,h*.28,w*.18,4,6,m,.15)
        s.rod('grip.bar',(-w*.48,-d*.33,h*.28),(w*.48,-d*.33,h*.28),1.65,'steel')
        s.rod('top.frame_rest',(-w*.34,d*.40,h*.84),(w*.34,d*.40,h*.84),1.7,'steel')
        s.box('jamb.top_cushion',0,d*.41,h*.90,w*.70,d*.18,h*.20,m,.10)
        for a in (-1,1):
            s.rod('foam.grip',(a*w*.31,-d*.33,h*.28),(a*w*.49,-d*.33,h*.28),2.3,m)
            s.path('neutral.grip',[(a*w*.26,-d*.25,h*.28),(a*w*.26,-d*.48,h*.13),(a*w*.26,-d*.48,h*.07)],1.55,'steel')
    elif n==339:
        yfront=d*.28
        for yy in (-d*.45,yfront):s.cyl('stabilizer',0,yy,2.6,w,5.2,5.2,'steel','X')
        s.yz('slide.rail',-w*.09,w*.09,[(-d*.465,3),(-d*.46,8),(d*.24,h*.22),(d*.26,h*.16)],m)
        yf=d*.29;rr=min(w*.34,h*.21)
        for a in (-1,1):s.rod('fan.fork',(a*w*.14,yfront,3),(a*w*.14,yf,h*.39),2.2,'metal')
        s.cyl('resistance.housing',0,yf,h*.39,w*.43,rr*2,rr*2,'graphite','X',36)
        s.cyl('wheel.hub',w*.22,yf,h*.39,1.5,rr*1.44,rr*1.44,'metal','X')
        for j in range(12):
            ang=j*math.pi/6;s.rod('fan.blade',(w*.24,yf,h*.39),(w*.24,yf+rr*.75*math.cos(ang),h*.39+rr*.75*math.sin(ang)),.48,'graphite')
        for xx in (-w*.13,w*.13):s.rod('hinge.yoke',(xx,yfront,4),(xx,d*.21,h*.16),2.3,'steel')
        s.cyl('fold.hinge',0,d*.21,h*.16,w*.31,5,5,'steel','X')
        s.box('seat.carriage',0,-d*.12,h*.126,w*.31,14,5,'metal')
        s.box('rowing.saddle',0,-d*.12,h*.168,w*.58,23,5,m,.18)
        for a in (-1,1):
            xx=a*w*.30
            s.yz('shoe.plate',xx-5,xx+5,[(d*.09,h*.11),(d*.2,h*.30),(d*.215,h*.30),(d*.105,h*.11)],'graphite')
            s.rod('foot.strap',(xx-5,d*.15,h*.22),(xx+5,d*.15,h*.22),.85,'rubber')
        s.rod('console.stalk',(0,yf,h*.48),(0,d*.36,h*.90),1.65,'metal')
        console_screen(s,0,d*.35,h*.94,w*.33,h*.12,2,'graphite',.14)
        s.rod('handgrip',(-w*.30,d*.18,h*.34),(w*.30,d*.18,h*.34),1.6,'rubber')
        s.rod('pull.tape',(0,d*.18,h*.34),(0,yf,h*.38),.55,'black')
        s.cable(h*.2)
    elif n==340:
        s.box('scan.base',0,0,h*.32,w,d,h*.62,m,.15)
        s.box('platen.glass',0,-d*.02,h*.641,w*.84,d*.78,.32,'clear_glass')
        s.box('scan.head',-w*.29,0,h*.61,3,d*.72,.4,'silver')
        for xx in (-w*.31,w*.31):s.cyl('lid.hinge',xx,d*.40,h*.73,4.1,2.1,2.1,'metal','X')
        # Slightly ajar lid exposes the glass without exceeding the nominal closed-case envelope.
        s.yz('scan.lid',-w*.48,w*.48,[(-d*.48,h*.90),(-d*.48,h),(d*.41,h*.82),(d*.41,h*.71)],m)
        s.box('control.strip',w*.45,-d*.08,h*.65,w*.08,d*.63,.4,'graphite')
        for j in range(3):s.cyl('status.key',w*.45,-d*.25+j*2.4,h*.69,1.35,1.35,.4,'blue' if j==0 else 'silver')
        s.cable(h*.36)

def residential(n,s):
    w,d,h,p,m=s.w,s.d,s.h,s.p,s.m
    if n==341:
        s.box('running.deck',0,-d*.035,h*.09,w*.95,d*.88,9,'graphite',.13)
        s.box('belt.surface',0,-d*.08,h*.09+4.5,w*.69,d*.74,1.1,m,.12)
        for a in (-1,1):
            s.box('side.footrail',a*w*.42,-d*.06,h*.09+4.8,w*.115,d*.82,1.6,'aluminium')
            s.box('ground.foot',a*w*.40,-d*.40,(h*.09-4.5)/2,7,10,h*.09-4.5,'rubber')
            s.rod('front.leg',(a*w*.4,d*.35,2),(a*w*.4,d*.35,h*.11),3,'steel')
            s.cyl('folding.pivot',a*w*.45,d*.31,h*.12,3,7.5,7.5,'stainless','X')
            s.rod('handrail.riser',(a*w*.42,d*.29,h*.12),(a*w*.42,d*.18,h*.83),3,'graphite')
            s.path('handrail',[(a*w*.42,d*.18,h*.82),(a*w*.42,d*.11,h*.81),(a*w*.42,-d*.10,h*.75)],2.1,m)
        s.cyl('motor.shroud',0,d*.31,h*.14,w*.82,d*.17,h*.16,'graphite','X')
        s.rod('console.beam',(-w*.42,d*.18,h*.82),(w*.42,d*.18,h*.82),2.4,'metal')
        console_screen(s,0,d*.16,h*.91,w*.75,h*.18,3.5,'graphite',.35)
        s.box('console.tilt_mount',0,d*.18,h*.83,8,6,h*.10,'metal')
        s.box('safety.stop',0,d*.16-2.9,h*.836,5,3,2,'red')
        s.cable(h*.09)
    elif n==342:
        for sign in (-1,1):
            x=sign*w*.45
            s.box('base.shoe',x,0,3,8,d,6,'graphite')
            s.box('upright',x,d*.22,h/2,6.5,7,h,m)
            s.rod('rear.brace',(x,d*.43,5),(x,d*.24,h*.27),2.2,'metal')
            s.box('J.cup_latch',x,d*.18,h*.61,8.3,5,10,'metal')
            s.box('J.cup_shelf',x,d*.18-5.5,h*.60,8.3,9,2.3,'metal')
            s.box('J.cup_stop',x,d*.18-9.5,h*.60+1.5,8.3,2,4.5,'rubber')
            for j in range(13):
                zz=h*(.22+j*.05)
                s.cyl('adjustment.hole_recess',x,d*.22-3.55,zz,1.65,.28,1.65,'black','Y',12)
        s.box('lower.crossmember',0,d*.34,5,w*.9,5,6,m)
        s.rod('top.pullbar',(-w*.45,d*.22,h-4),(w*.45,d*.22,h-4),2,'steel')
    elif n==343:
        s.box('tray.basin',0,0,.58,w,d,1.16,m,.15)
        for sign in (-1,1):
            s.box('spill.rim_long',0,sign*(d/2-1),h/2,w-1.5,2,h,m,.18)
            s.box('spill.rim_short',sign*(w/2-1),0,h/2,2,d-2.5,h,m,.17)
        for j in range(12):
            x=-w*.432+w*.864*j/11
            s.path('sole.tread',[(x,-d*.36,1.22),(x+1,d*.01,1.22),(x-1,d*.36,1.22)],.59,'charcoal')
    elif n==344:
        s.box('cabinet.toe',0,0,2,w*.93,d*.87,4,'graphite')
        s.shell('display.carcass',0,0,4,w,d-3,h-4,2,m)
        for k in range(p['shelf_count']):
            z=10+(k+1)*p['shelf_spacing_cm']
            if z<h-5:s.box('display.glass_shelf',0,0,z,w-4,d-5,1,'clear_glass')
        mod=p['module_count'];pw=(w-2)/mod
        for j in range(mod):
            x=-w/2+1+(j+.5)*pw;yy=-d*.465;bot=5;top=h-2;mid=(bot+top)/2
            for a in (-1,1):
                s.box('door.stile',x+a*(pw/2-1.7),yy,mid,3,1.7,top-bot,m)
                s.box('door.rail',x,yy,mid+a*((top-bot)/2-1.5),pw-6,1.7,3,m)
                s.cyl('door.hinge',x-pw*.46,yy+.8,mid+a*(top-bot)*.32,1.7,1.7,5,'metal')
            s.box('glazed.door_leaf',x,yy,mid,pw-5.6,1,top-bot-5.5,'clear_glass')
            s.pull('knob',x+pw/2-1.7,yy-.75,mid,2.0)
    elif n==345:
        s.box('toe.plinth',0,0,2,w*.94,d*.91,4,'graphite')
        s.shell('chest.cabinet',0,0,4,w,d-3,h-4,2,m)
        cols=p['module_count'];pw=(w-4)/cols;ph=(h-8)/3
        for j in range(cols):
            for k in range(3):
                xx=-w/2+2+pw*(j+.5);zz=5+ph*(k+.5);yy=-d*.465
                s.box('drawer.front',xx,yy,zz,pw-1.1,1.9,ph-.85,m)
                s.pull('drawer.handle',xx,yy-1,zz+ph*.14,min(16,pw*.28))
                s.box('drawer.bottom',xx,-.4,zz-4,pw-2.7,d*.91,1.4,'ash')
                for a in (-1,1):
                    s.box('drawer.runner',xx+a*(pw/2-2),0,zz-4,1.1,d*.83,2.4,'metal')
    elif n==346:
        s.box('coat.backboard',0,d*.39,h*.52,w,d*.22,h*.96,m,.10)
        for xx in (-w*.44,w*.44):s.cyl('fix.screw',xx,d*.255,h*.55,1.9,.75,1.9,'stainless','Y',14)
        for j in range(p['module_count']):
            xx=(j-(p['module_count']-1)/2)*p['module_spacing_cm']
            s.box('hook.escutcheon',xx,d*.26,h*.50,3.5,1,h*.34,'metal')
            s.path('long.hook',[(xx,d*.25,h*.6),(xx,-d*.28,h*.76),(xx,-d*.40,h*.86),(xx,-d*.40,h*.95)],.85,'brass')
            s.path('short.hook',[(xx,d*.25,h*.45),(xx,-d*.04,h*.31),(xx,-d*.15,h*.36)],.70,'brass')
    elif n==347:
        cols=p['module_count'];pitch=p['module_spacing_cm']
        centers=[(j-(cols-1)/2)*pitch for j in range(cols)]
        # The outside uprights determine the overall width. Adjacent module fixing points
        # retain the contracted pitch even when additional width becomes end overhang.
        posts=[-(w-3)/2]+[(j-cols/2)*pitch for j in range(1,cols)]+[(w-3)/2]
        if any(right-left<5 or not left-0.75<=center<=right+0.75 for left,right,center in zip(posts,posts[1:],centers)):
            raise ValueError('module fixing points exceed available frame width')
        for x in posts:
            for yy in (-d*.44,d*.44):s.box('upright',x,yy,h/2,3,3,h,'graphite')
            s.box('side.tie',x,0,h-3,3,d*.88,3,'graphite')
        for level in range(p['shelf_count']+1):
            z=4+level*min((h-10)/p['shelf_count'],p['shelf_spacing_cm'])
            for left,right,center in zip(posts,posts[1:],centers):
                mid=(left+right)/2;span=right-left
                s.box('bay.shelf',mid,0,z,span-.2,d,2,m)
                for yy in (-d*.44,d*.44):s.box('shelf.rail',mid,yy,z-2.2,span,2,2.6,'metal')
                s.box('module.fixing_plate',center,d*.42,z-2.2,2.5,1,2,'graphite')
        for left,right in zip(posts,posts[1:]):
            s.rod('rack.crossbrace',(left+1.5,d*.44,7),(right-1.5,d*.44,h-5),.7,'metal')
    elif n==348:
        s.box('woven.bottom',0,0,1,w*.94,d*.92,2,m,.1)
        # Horizontals and uprights overlap at the weave crossings; no opaque box behind the lattice.
        for a in (-1,1):
            for k in range(9):
                x=-w*.46+k*w*.92/8
                s.box('wall.warp_front',x,a*d*.47,h*.50,1.3,1.15,h-1,m)
            for k in range(7):
                y=-d*.45+k*d*.90/6
                s.box('wall.warp_side',a*w*.47,y,h*.5,1.1,1.3,h-1,m)
            for k in range(8):
                z=2+k*(h-5)/7
                s.box('wall.weft_front',0,a*d*(.47+.007*(k%2)),z,w*.95,.9,1.55,'woven')
                s.box('wall.weft_side',a*w*(.47+.006*(k%2)),0,z,.9,d*.96,1.55,'woven')
        s.frame('bound.top_rim',0,0,h-1,w,d,2,'woven')
    elif n==349:
        xy=[(-w*.5,-d*.50),(-w*.12,-d*.50),(w*.50,d*.10),(w*.50,d*.50),(-w*.50,d*.50)]
        s.xy('corner.base',xy,0,4,m);s.xy('corner.cornice',xy,h-3,h,m)
        s.box('outer.left',-w*.5+1.1,0,h/2,2.2,d,h-4,m)
        s.box('outer.back',0,d*.5-1.1,h/2,w-2.2,2.2,h-4,m)
        s.box('left.return',-w*.31,-d*.49,h/2,w*.38,2,h-6,m)
        s.box('right.return',w*.49,d*.30,h/2,2,d*.40,h-6,m)
        a=xy[1];e=xy[2];dx=e[0]-a[0];dy=e[1]-a[1];norm=math.hypot(dx,dy);nx=-dy/norm;ny=dx/norm
        half=(a[0]+dx*.50,a[1]+dy*.50)
        for start,end in [(a,half),(half,e)]:
            ax,ay=start;ex,ey=end
            corners=[(ax+dx*.004,ay+dy*.004),(ex-dx*.004,ey-dy*.004),(ex-dx*.004+nx*1.7,ey-dy*.004+ny*1.7),(ax+dx*.004+nx*1.7,ay+dy*.004+ny*1.7)]
            s.xy('angle.door',corners,4,h-3,m)
        for t in (.44,.56):
            x=a[0]+dx*t;y=a[1]+dy*t;z=h*.48
            s.path('door.pull',[(x,y,z),(x-nx*2,y-ny*2,z),(x-nx*2,y-ny*2,z+12),(x,y,z+12)],.8,'metal')
        for j in range(p['shelf_count']):
            z=13+(j+1)*p['shelf_spacing_cm'];s.box('shelf.cleat',-w*.465,0,z-1,8,d*.75,2.6,'oak')
            z=13+(j+1)*p['shelf_spacing_cm'];s.xy('corner.shelf',[(x*.93,y*.93) for x,y in xy],z,z+1.8,'oak')
    elif n==350:
        z=p['seat_height_cm'];sd=p['seat_depth_cm'];frame=p['frame_finish_ref']
        s.cyl('swivel.plinth',0,0,2.2,w*.70,d*.62,4.4,frame,'Z',48)
        s.cyl('bearing.pedestal',0,0,z*.22,w*.30,d*.32,z*.30,frame,'Z',40)
        s.frame('recliner.underframe',0,0,z*.38,w*.76,d*.65,4,frame)
        s.legs('seat.mount',0,0,w*.64,d*.52,5,z*.66,5,frame)
        s.box('seat.pan',0,-d*.05,z*.72,w*.75,sd,7,frame,.1)
        upholstered_seat(s.b, 'seat.cushion', s.q((0, -d*.06, z-5.5)), s.q((w*.74, sd, 11)), m)
        from mathutils import Matrix, Vector
        def tilted_cushion(name,width,start,end,thickness):
            y0,z0=start;y1,z1=end
            cy,cz=(y0+y1)/2,(z0+z1)/2
            pad=upholstered_seat(s.b,name,s.q((0,cy,cz)),s.q((width,math.hypot(y1-y0,z1-z0),thickness)),m)
            pivot=Vector((0,cy/100,cz/100))
            rotate=Matrix.Rotation(math.atan2(z1-z0,y1-y0),3,'X')
            for point in pad.data.vertices:
                point.co=pivot+rotate@(point.co-pivot)
        # The back narrows toward the waist and curves around each shoulder.
        # The lumbar and head panels meet an upholstered supporting shell.
        tilted_cushion('back.shell',w*.70,(d*.21,z-5),(d*.41,h-3),8)
        tilted_cushion('lumbar.pad',w*.65,(d*.095,z-1),(d*.18,z+(h-z)*.42),12.5)
        tilted_cushion('shoulder.pad',w*.72,(d*.17,z+(h-z)*.37),(d*.33,z+(h-z)*.83),13)
        tilted_cushion('head.cushion',w*.59,(d*.32,z+(h-z)*.77),(d*.365,h-2),11.5)
        for a in (-1,1):
            xx=a*w*.43
            s.box('arm.bracket',xx,0,z*.69,w*.095,d*.56,z*.50,frame,.12)
            upholstered_seat(s.b,'arm.upholstery',s.q((xx,-d*.01,z*.86)),s.q((w*.145,d*.65,z*.51)),m)
            upholstered_seat(s.b,'arm.pad',s.q((xx,-d*.015,z*1.16)),s.q((w*.18,d*.72,z*.18)),m)
            s.cyl('recline.pivot',xx,d*.19,z*.84,w*.16,4.5,4.5,'chrome','X')
            s.path('footrest.scissor',[(a*w*.33,-d*.16,z*.55),(a*w*.33,-d*.31,z*.64),(a*w*.33,-d*.37,z*.55)],1.35,'metal')
            s.cyl('footrest.hinge',a*w*.33,-d*.37,z*.55,3.2,3.8,3.8,'chrome','X')
            s.path('footrest.linkage',[(a*w*.30,-d*.20,z*.74),(a*w*.30,-d*.33,z*.35),(a*w*.30,-d*.38,z*.43)],1,'metal')
        tilted_cushion('folded.legrest',w*.68,(-d*.42,z*.34),(-d*.35,z*.86),7)
