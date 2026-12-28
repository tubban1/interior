"""Parametric hotel and office furnishings INT-B-101 through INT-B-150.
Recipe coordinates in centimetres around the footprint centre, front towards -Y.
"""
from math import sin, cos, tan, pi, ceil, radians
from .geometry import tune, clear_glazing, sheet

class Parts:
    def __init__(self,b):
        self.b=b
        self.w,self.d,self.h=b.dims
    def units(self,xyz):return tuple(v/s for v,s in zip(xyz,self.b.dims))
    def box(self,name,x,y,z,w,d,h,mat,edge=.045):
        return self.b.box(name,self.units((x,y,z)),self.units((w,d,h)),mat,edge)
    # Cylinder profile with extra rings just inside the eased rims: the long side faces then get
    # radial vertex normals (no shading ramp along the whole barrel from the rim bevel).
    CYL=[(0,0),(.965,0),(1,.018),(1,.03),(1,.97),(1,.982),(.965,1),(0,1)]
    def cyl(self,name,x,y,z,w,d,h,mat,axis='Z',seg=48):
        return self.b.surface(name,self.units((x,y,z)),self.units((w,d,h)),self.CYL,mat,seg,axis,True)
    def lathe_axis(self,name,x,y,z,w,d,h,profile,mat,axis='Z',seg=64):
        """Turned part centred at (x,y,z) with full sizes w,d,h (cm) about any axis; profile (radius frac, height frac)."""
        return self.b.surface(name,self.units((x,y,z)),self.units((w,d,h)),profile,mat,seg,axis,True)
    @staticmethod
    def smooth(ob,flat=()):
        """Smooth-shade a mesh part except the listed face indices (caps stay flat: crisp rims)."""
        if ob is None:return ob
        polys=list(ob.data.polygons);n=len(polys)
        flat={i%n for i in flat} if n else set()
        for i,poly in enumerate(polys):poly.use_smooth=i not in flat
        return ob
    @staticmethod
    def rounding(ob,segments):
        """More segments on a box's edge softening (smooth rounded corners instead of facets)."""
        if ob is None:return ob
        mod=ob.modifiers.get('edge_softening')
        if mod:mod.segments=segments
        return ob
    def ball(self,name,x,y,z,r,mat):
        """Sphere of radius r cm: knuckle/end cap for tube joints."""
        return self.b.ell(name,self.units((x,y,z)),self.units((2*r,2*r,2*r)),mat)
    def lathe(self,name,x,y,lo,dia,height,profile,mat,seg=40):
        """Turned part from z=lo to lo+height; profile in (diameter fraction, height fraction)."""
        return self.b.lathe(name,self.units((x,y,lo+height/2)),self.units((dia,dia,height)),profile,mat,seg)
    def soften(self,ob,cm,segments=3):
        """Rounded edges on a mesh part (sharp creases only), e.g. upholstery wedges."""
        if ob is None:return ob
        mod=ob.modifiers.new('edge_softening','BEVEL');mod.width=cm/100;mod.segments=segments
        mod.limit_method='ANGLE'
        return ob
    def rod(self,name,a,e,rad,mat,seg=32):
        # Straight tube with smooth sides and flat caps (the shared rod smooths its caps too, which
        # ramps the shading along the whole length: diagonal bands on legs and rails).
        return self.sweep(name,[a,e],rad,mat,seg)
    def mesh(self,name,verts,faces,mat):
        return self.b.mesh(name,[self.units(p) for p in verts],faces,mat)
    def path(self,name,pts,r,mat,seg=32):
        return self.sweep(name+'tube',pts,r,mat,seg)
    def sweep(self,name,pts,r,mat,seg=32):
        """One continuous swept tube (radius r cm) along a polyline: mitred rings, capped ends.

        The first ring is perpendicular to the first segment; every later ring is the previous ring
        projected along the incoming direction onto the mitre plane through the point (normal = sum of
        incoming and outgoing directions), so bends are seamless instead of capped rods meeting."""
        def sub(a,b):return tuple(x-y for x,y in zip(a,b))
        def dot(a,b):return sum(x*y for x,y in zip(a,b))
        def unit(a):
            l=dot(a,a)**.5;return tuple(x/l for x in a)
        def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        pts=[tuple(map(float,q)) for q in pts]
        pts=[q for k,q in enumerate(pts) if k==0 or dot(sub(q,pts[k-1]),sub(q,pts[k-1]))>1e-12]
        if len(pts)<2:return None
        dirs=[unit(sub(b2,a2)) for a2,b2 in zip(pts,pts[1:])]
        d0=dirs[0];ref=(1,0,0) if abs(d0[0])<.9 else (0,1,0)
        u=unit(cross(d0,ref));v=cross(d0,u)
        ring=[tuple(pts[0][i]+r*(cos(2*pi*k/seg)*u[i]+sin(2*pi*k/seg)*v[i]) for i in range(3)) for k in range(seg)]
        rings=[ring]
        for k in range(1,len(pts)):
            din=dirs[k-1];dout=dirs[k] if k<len(dirs) else din
            nrm=unit(tuple(a2+b2 for a2,b2 in zip(din,dout)));den=dot(din,nrm)
            ring=[tuple(q[i]+dot(sub(pts[k],q),nrm)/den*din[i] for i in range(3)) for q in ring]
            rings.append(ring)
        verts=[q for ring in rings for q in ring];faces=[tuple(reversed(range(seg)))]
        for k in range(len(rings)-1):
            for j in range(seg):
                a2=k*seg+j;b2=k*seg+(j+1)%seg;faces.append((a2,b2,b2+seg,a2+seg))
        faces.append(tuple((len(rings)-1)*seg+j for j in range(seg)))
        return self.smooth(self.mesh(name,verts,faces,mat),(0,-1))
    def blocks(self,name,centres,size,mat):
        """Many equal boxes (e.g. a punched slot pattern) as one mesh object."""
        verts=[];faces=[];sx,sy,sz=(v/2 for v in size)
        for cx,cy,cz in centres:
            b=len(verts)
            verts+=[(cx+a*sx,cy+e*sy,cz+k*sz) for k in (-1,1) for e in (-1,1) for a in (-1,1)]
            faces+=[(b,b+2,b+3,b+1),(b+4,b+5,b+7,b+6),(b,b+1,b+5,b+4),(b+2,b+6,b+7,b+3),(b,b+4,b+6,b+2),(b+1,b+3,b+7,b+5)]
        return self.mesh(name,verts,faces,mat) if verts else None
    def frame(self,name,x,y,z,w,d,t,mat):
        for side in (-1,1):
            self.box(name+'.cross',x,y+side*(d-t)/2,z,w,t,t,mat)
            # Sides butt between the cross members: no coplanar overlap (z-fighting) at the corners.
            self.box(name+'.side',x+side*(w-t)/2,y,z,t,d-2*t,t,mat)
    def cabinet(self,name,x,y,lo,w,d,h,mat,back=True,t=1.6,edge=.045):
        for side in (-1,1):
            self.box(name+'.side',x+side*(w-t)/2,y,lo+h/2,t,d,h,mat,edge)
        for a in (t/2,h-t/2):
            self.box(name+'.deck',x,y,lo+a,w-2*t,d,t,mat,edge)
        if back:self.box(name+'.back',x,y+(d-t)/2,lo+h/2,w-2*t,t,h-2*t,mat,edge)
    def panel_grid(self,name,x,y,lo,w,d,h,cols,rows,mat,t=1.4):
        self.cabinet(name,x,y,lo,w,d,h,mat,t=t)
        xs=[x-w/2+w*j/cols for j in range(1,cols)]
        for xm in xs:self.box(name+'.mullion',xm,y,lo+h/2,t,d-1,h-2*t,mat)
        # Shelves are housed between the mullions, one board per bay: butt joints instead of boards
        # crossing through each other with coplanar front faces (dark squares at every crossing).
        edges=[x-w/2+t]+[e for xm in xs for e in (xm-t/2,xm+t/2)]+[x+w/2-t]
        for j in range(1,rows):
            for a,e in zip(edges[::2],edges[1::2]):self.box(name+'.shelf',(a+e)/2,y,lo+h*j/rows,e-a,d-1,t,mat)
    def legs(self,name,x,y,lo,hi,w,d,size,mat):
        for i in (-1,1):
            for j in (-1,1):
                self.box(name,x+i*(w-size)/2,y+j*(d-size)/2,(hi+lo)/2,size,size,hi-lo,mat)
    def casters(self,points,r,deck):
        """The tyre rests at z=0 and deck is the actual supporting panel underside (cm)."""
        fork_top=deck-.60
        for j,(x,y) in enumerate(points):
            # Crowned tyre: rounded shoulders, 72 segments round (no polygonal silhouette).
            self.lathe_axis('caster.tyre',x,y,r,2*r,.66*r,2*r,TYRE,'rubber','Y',72)
            self.cyl('caster.axle',x,y,r,.32*r,1.15*r,.32*r,'steel','Y',16)
            for sign in (-1,1):
                self.cyl('caster.hub',x,y+sign*.36*r,r,.72*r,.09*r,.72*r,'stainless','Y',24)
                self.box('caster.fork',x,y+sign*.45*r,(r+fork_top)/2,.56*r,.15*r,fork_top-r,'steel')
            self.box('caster.crown',x,y,deck-.66,r*1.15,r*1.12,.60,'steel')
            self.box('caster.mount_plate',x,y,deck-.165,r*1.65,r*1.42,.65,'steel')
            if j%2==0:self.box('caster.brake',x+r*.36,y+r*.5,r*1.45,r*.71,.42*r,.16*r,'graphite')
    def door(self,name,x,y,z,w,h,mat,pull=True,pull_side=1):
        self.box(name+'.leaf',x,y,z,w,1.5,h,mat)
        if pull:
            xx=x+pull_side*w*.33;l=min(12,h*.3)
            for side in (-1,1): self.rod(name+'.standoff',(xx,y-.7,z+side*l/2),(xx,y-2.7,z+side*l/2),.46,'metal')
            self.rod(name+'.pull',(xx,y-2.7,z-l/2),(xx,y-2.7,z+l/2),.65,'brushed_steel')
    def shelf(self,name,x,y,z,w,d,mat,t=1.7):self.box(name,x,y,z-t/2,w,d,t,mat)
    def turn_shell(self,name,xy,w,d,profile,mat,segments=48):
        verts=[]
        for radial,z in profile:
            for k in range(segments):
                a=2*pi*k/segments;verts.append((xy[0]+w*radial*cos(a)/2,xy[1]+d*radial*sin(a)/2,z))
        faces=[]
        for row in range(len(profile)-1):
            for k in range(segments):
                a=row*segments+k;q=row*segments+(k+1)%segments
                faces.append([a,q,q+segments,a+segments])
        faces.append(tuple(reversed(range(segments))))
        faces.append(tuple((len(profile)-1)*segments+k for k in range(segments)))
        return self.smooth(self.mesh(name,verts,faces,mat),(-2,-1))
TYRE=[(0,0),(.78,0),(.9,.04),(.97,.14),(1,.32),(1,.68),(.97,.86),(.9,.96),(.78,1),(0,1)]
def wheel_xy(w,d,r,count=4):
    xs=[-w/2+r+3,w/2-r-3]
    if count==6:xs.insert(1,0)
    return [(x,y) for x in xs for y in (-d/2+r+3,d/2-r-3)]

def furniture(n,s,p,m,res):
    w,d,h=s.w,s.d,s.h
    if n==101:
        r=res['wheel_radius_cm'];deck=res['deck_top_cm'];s.casters([(x,y) for x,y,z in res['wheel_centres_cm']],r,deck-5.5)
        s.box('bumper_rail',0,0,deck-3,w,d,5,'rubber',.19);s.box('platform.trim',0,0,deck-1.4,w-2,d-2,2.8,m);s.box('carpet.deck',0,0,deck-.05,w-7,d-7,.5,'charcoal_carpet')
        r0=1.6; rise=min(w*.22,h*.15);xx=w/2-5;top=h-r0
        for y in [-d/2+6,d/2-6]:
            pts=[(-xx,y,deck),(-xx,y,top-rise)]
            pts += [(xx*cos(pi-j*pi/40),y,top-rise+rise*sin(pi-j*pi/40)) for j in range(1,41)]
            pts.append((xx,y,deck));s.path('arched.hanger.',pts,r0,'satin_steel')
            # Tapered deck sockets: the tube seats into a turned collar instead of a flat drum.
            for x in (-xx,xx):s.lathe('upright.socket',x,y,deck-.2,5.4,4.2,[(0,0),(1,0),(1,.3),(.9,.42),(.66,1),(0,1)],'brass')
        for x in (-xx*.7,xx*.7):
            z=top-rise+rise*(1-.7**2)**.5
            s.rod('cross_tie',(x,-d/2+6,z),(x,d/2-6,z),1.1,'satin_steel')
            # Turned tee collars where the tie meets each arch: a clean, finished joint.
            for y in (-d/2+6,d/2-6):
                k=1 if y<0 else -1
                s.lathe_axis('cross_tie.collar',x,y+k*(r0+.55),z,2.9,1.3,2.9,[(0,0),(1,0),(1,.6),(.8,1),(0,1)] if k>0 else [(0,0),(.8,0),(1,.4),(1,1),(0,1)],'satin_steel','Y',32)
        s.rod('garment.bar',(0,-d/2+6,top),(0,d/2-6,top),1.3,'brass')
        for y in (-d/2+6,d/2-6):
            k=1 if y<0 else -1
            s.lathe_axis('garment.bar.collar',0,y+k*(r0+.6),top,3.2,1.4,3.2,[(0,0),(1,0),(1,.6),(.85,1),(0,1)] if k>0 else [(0,0),(.85,0),(1,.4),(1,1),(0,1)],'brass','Y',32)
    elif n==102:
        opening=res['supports']['luggage_decks'];cw=opening['clear_width_cm'];dep=opening['usable_depth_cm']
        for x in res['parts']['bay_centres_cm']:
            s.legs('upright',x,0,1.2,h,cw+6,d,3,m)
            # Levelling glides under each post and a closing top frame so the uprights finish in a
            # structure (the top tie doubles as a hanging/tie rail) instead of open tube ends.
            for i in (-1,1):
                for j in (-1,1):
                    s.cyl('upright.glide',x+i*(cw+3)/2,j*(d-3)/2,.6,2.9,2.9,1.2,'rubber')
            s.frame('top.tie',x,0,h-1.5,cw+6,d,3,m)
            for z in opening['top_z_cm']:
                s.shelf('luggage.deck',x,0,z,cw+3,dep,'oak',2.2)
                s.frame('shelf.hooks',x,0,z-2.5,cw+4,d-2,2.8,m)
                # Seated joint: a bracket plate under each shelf corner, welded to the inner face of the post.
                for i in (-1,1):
                    for j in (-1,1):
                        s.box('shelf.corner.bracket',x+i*(cw/2-.5),j*(d/2-3),z-5.4,4,3,3,m)
                s.rod('rear.stop',(x-cw/2-2,d/2-1.5,z+10),(x+cw/2+2,d/2-1.5,z+10),1.1,m)
            s.rod('rear.diagonal',(x-cw/2-1.5,d/2-1.5,5),(x+cw/2+1.5,d/2-1.5,h-3),.9,'steel')
            for xe,ze in ((x-cw/2-1.5,5),(x+cw/2+1.5,h-3)):
                s.cyl('brace.gusset',xe,d/2-.6,ze,3,1.2,3,'steel','Y')
        if p['module_count']>1:
            s.box('rear.bay.splice',0,d/2-1.5,h*.55,w-5,3.3,3,'steel')
    elif n==103:
        for x,y in res['supports']['feet']['foot_centres_xy_cm']:s.cyl('desk.foot',x,y,.17,.95,.95,.34,'rubber',seg=12)
        s.box('encoder.chassis',0,0,h*.47,w,d,h*.85,'graphite',.10)
        s.box('reader.face',0,0,h*.92,w-.6,d-.6,h*.16,m,.07)
        cw,cd,dep=res['parts']['card_alignment_recess_cm']
        for j in [-1,1]:
            # Printed sensing outline: a hairline film flush with the reader face (0.05 mm proud).
            s.box('reader.recess.rim',j*(cw+.07)/2,0,h-.02,.07,cd+.14,.05,'pale_grey_coating',0)
            s.box('reader.recess.rim',0,j*(cd+.07)/2,h-.02,cw,.07,.05,'pale_grey_coating',0)
        # Card slot: a moulded lip frames a dark mouth set back behind the lip face.
        sl=w*.57
        s.box('card.slot',0,-d*.5+.01,h*.58,sl,.04,.2,'black',0)
        for j in (-1,1):
            s.box('card.slot.lip',0,-d*.5,h*.58+j*.16,sl+.5,.06,.12,'graphite_abs',.3)
            s.box('card.slot.lip',j*(sl/2+.17),-d*.5,h*.58,.16,.06,.2,'graphite_abs',.3)
        s.box('status.light',w*.32,d*.30,h,.65,.25,.055,'green')
        s.box('rear.usb.mouth',0,d*.5,1.1,1.25,.06,.50,'black')
    elif n==104:
        cols,rows=res['parts']['cubby_grid'];s.panel_grid('key.cubby',0,0,0,w,d-1,h,cols,rows,m,1.2)
        for j in range(rows):
            for i in range(cols):
                x=w*((i+.5)/cols-.5)
                # Slim open label frame (4 thin bars) with the card recessed behind its front lip.
                sw=min(5,w/cols*.65);z=j*h/rows+.9;yf=-d/2+.36;bar=.2
                for side in (-1,1):
                    s.box('number.slot.rail',x,yf,z+side*(1.3-bar)/2,sw,.4,bar,'brass',.2)
                    s.box('number.slot.stile',x+side*(sw-bar)/2,yf,z,bar,.4,1.3-2*bar,'brass',.2)
                s.box('number.insert',x,-d/2+.48,z,min(4,w/cols*.53),.12,.72,'paper')
        for z in [h*.18,h*.84]:s.box('wall.cleat',0,d/2-.3,z,w*.78,.65,3.8,'metal')
    elif n==105:
        parts=res['supports']['seat_modules'];cnt=parts['count'];cw=parts['clear_width_cm'];sh=parts['unloaded_top_cm'];sd=parts['usable_depth_cm']
        inner=w/2-7  # inside face of the arm bolsters
        for j in range(cnt):
            x=(j-(cnt-1)/2)*(cw+1.2)
            # Frames abut (joined by a hidden coupler inside the plinth); upholstery keeps a tight seam.
            s.box('seat.module.frame',x,0,(8+sh-12)/2,cw+1.2,d-3,sh-20,'walnut')
            # Upholstery spans the module pitch with a 2 mm seam and stops at the bolster faces
            # (no cushion buried in the arm, no frame showing between neighbouring pads).
            a=max(x-(cw+1.2)/2+.1,-inner);e=min(x+(cw+1.2)/2-.1,inner)
            s.rounding(s.box('rear.pad',(a+e)/2,d*.38,(h+sh-12)/2,e-a-.3,d*.24,h-sh+12,m,.17),6)
            cd=max(sd,d*.76);s.rounding(s.box('seat.cushion',(a+e)/2,-d*.5+cd/2,sh-6,e-a,cd,12,m,.32),6)
            if j+1<cnt:
                xj=x+(cw+1.2)/2;s.box('module.coupler',xj,0,12,5,15,2,'steel')
                # One shared foot pair under each module joint instead of two feet side by side.
                for y in (-(d-10)/2,(d-10)/2):s.box('isolating.foot',xj,y,4,5,4,8,'black',.12)
        # Upholstered back rail behind the pads: the V between neighbouring pads shows fabric, not frame.
        s.box('rear.pad.spine',0,d*.37,sh-6,2*inner,d*.18,11.4,m,.2)
        for k in (-1,1):
            # Arm bolsters stand on the plinth line with their own feet instead of hanging off the seat.
            top=sh+4+sh*.42;s.rounding(s.box('side.bolster',k*(w/2-3.5),0,(8+top)/2,7,d,top-8,m,.25),6)
            for y in (-(d-10)/2,(d-10)/2):s.box('isolating.foot',k*(w/2-3.5),y,4,4,4,8,'black',.12)
    elif n==106:
        t=3.6;s.shelf('top.table',0,0,h,w,d,m,t)
        for x in res['parts']['trestle_centres_cm']:
            s.box('trestle.foot',x,0,1.5,7,d*.83,3,'charcoal')
            s.box('trestle.web',x,0,(h-t+3)/2,5,d*.62,h-t-3,'walnut')
            s.box('top.subframe',x,0,h-t-1,8,d*.85,2,'steel')
        if p['shelf_count']:
            # The shelf is housed between the trestle webs and carried on steel ledger cleats.
            xs=res['parts']['trestle_centres_cm'];inner=min(abs(x) for x in xs)-2.5
            s.shelf('lower.shelf',0,0,13,min(w*.70,2*inner),d*.73,'walnut',2.4)
            for x in xs:
                k=1 if x>0 else -1;s.box('shelf.ledger',x-k*3.1,0,9.8,1.2,d*.62,1.6,'steel')
    elif n==107:
        s.box('plinth.recessed.toe',0,0,2.5,w-6,d-6,5,'charcoal')
        # Front slab laps the full face (sides, top and base sit behind it): one clean edge joint instead
        # of a front panel inset between the side and deck edges.
        # Eased arrises (about 4 mm) on every slab: soft stone edge highlights, same silhouette.
        s.cabinet('mitered.stone.cladding',0,.8,5,w,d-1.6,h-5,m,t=1.6,edge=.25)
        s.box('front.cladding',0,-d/2+.8,(h+5)/2,w,1.6,h-5,m,.25)
    elif n==108:
        sh,sd=p['seat_height_cm'],p['seat_depth_cm'];xs=res['parts']['trestle_centres_x_cm']
        for x in xs:
            s.box('bench.runner',x,0,1.5,5,d,3,'graphite')
            for y in [-d*.35,d*.36]:s.box('bench.leg',x,y,(3+sh-3)/2,4,4,sh-6,'steel')
            # Saddle slightly wider than the legs: no coplanar leg/saddle faces at the joint.
            s.box('bench.saddle',x,0,sh-4.5,4.6,d-2,3.8,'steel')
            s.rod('back.upright',(x,d*.36,sh-4),(x,d*.44,h-1),1.75,'steel')
            s.ball('back.upright.cap',x,d*.44,h-1.75,1.75,'steel')
        for j in range(5):s.box('seat.slat',0,-d/2+sd*(j+.5)/5,sh-1.4,w,sd/5-.55,2.8,m)
        for j in range(3):
            # Back slats are screwed to the front face of the uprights (seated, not pierced through).
            z=sh+(h-sh)*(j+1)/3-3;yu=d*.36+(d*.44-d*.36)*(z-(sh-4))/((h-1)-(sh-4))
            s.box('back.slat',0,yu-1.75-1.7,z,w,3.4,6,m)
            for x in xs:s.box('back.slat.clip',x,yu-1.2,z,4.2,1.6,4,'steel')
    elif n in (109,110):
        r=res['parts']['wheel_radius_cm'];deck=2*r+6;s.casters([(x,y) for x,y,z in res['parts']['wheel_centres_cm']],r,deck-4)
        s.box('cart.floor',0,0,deck-2,w,d,4,'stainless');s.legs('cart.tube',0,0,deck,h-.6,w-4,d-4,2.4,'stainless')
        s.frame('top.rim',0,0,h-1.5,w-3,d-3,3,'stainless')
        if n==109:
            bw=res['parts']['bag_end_bay_width_cm'];cw=w-bw-5;cx=-bw/2+1
            s.cabinet('supply.case',cx,0,deck,cw,d-6,h-deck-3,'sage',t=1.7)
            # Partitions run from the case bottom to the underside of its top (no gap, no poke-through).
            for j in range(1,p['module_count']):s.box('bay.partition',cx+cw*(j/p['module_count']-.5),0,(deck+h-3)/2,1.5,d-7,h-deck-3-3.4,'sage')
            for z in res['supports']['supply_shelves']['z_cm']:
                s.shelf('supply.shelf',cx,0,z,cw-2,d-8,'ash')
                s.box('service.lip',cx,-(d-8)/2,z+.8,cw-2,1.4,2.5,m)
            bx=w/2-bw/2-2;zl=deck+7;zt=h-3
            # Soft canvas bag hung from the top rim: pillowed base, walls with eased (stitched) edges and
            # a fold-over cuff at the top, clipped to the front and rear rim rails.
            s.rounding(s.box('liner.bottom',bx,0,zl,bw-3,d-9,1.4,'sand_canvas',.45),4)
            for side in (-1,1):s.rounding(s.box('liner.end',bx+side*(bw-4)/2,0,(zl+zt)/2,1,d-10.8,zt-zl,'sand_canvas',.4),3)
            for sign in (-1,1):
                yw=sign*((d-9)/2-.45)
                s.rounding(s.box('liner.wall',bx,yw,(zl+zt)/2,bw-3,.9,zt-zl,'sand_canvas',.4),3)
                s.rounding(s.box('liner.cuff',bx,yw+sign*.15,zt-1.3,bw-2.6,1.5,2.6,'sand_canvas',.45),4)
                for xc in (bx-(bw-3)*.3,bx+(bw-3)*.3):
                    # Spring clip from the cuff into the rim rail (rail inner face at d/2-4.5).
                    s.box('liner.rim.clip',xc,sign*(d/2-4.4),h-2.4,2.2,1.4,1.6,'stainless',.25)
            for side in (-1,1):s.rounding(s.box('liner.cuff',bx+side*(bw-4)/2,0,zt-1.3,1.5,d-10.8,2.6,'sand_canvas',.45),4)
        else:
            # The bag hangs inside the corner tubes and rests on the cart floor (closed bottom).
            zb=deck-.8;zt=h-1.5;bw=w-8.6;bd=d-8.6  # panels are let into the floor tray and touch the corner tubes: no gap
            s.box('linen.bottom',0,0,deck+.4,bw-2.4,bd-2.4,.8,m)
            for sign in (-1,1):
                s.box('linen.front.or.back',0,sign*(bd/2-.6),(zb+zt)/2,bw,1.2,zt-zb,m)
                s.box('linen.end',sign*(bw/2-.6),0,(zb+zt)/2,1.2,bd-2.4,zt-zb,m)
            if p['module_count']==2:s.box('linen.divider',0,0,(zb+zt)/2,1.1,bd-2.4,zt-zb-1,m)
            # Rolled hem on all four walls (closed corners), mitred at the corners.
            for j in [-1,1]:
                s.rounding(s.box('rolled.hem',0,j*(bd/2-.6),h-5,bw,1.8,2.6,m,.3),4)
                s.rounding(s.box('rolled.hem',j*(bw/2-.6),0,h-5,1.8,bd-3.6,2.6,m,.3),4)

def hotel(n,s,p,m,res):
    w,d,h=s.w,s.d,s.h
    cols=p.get('module_count',1);levels=p.get('shelf_count',1)
    a=res['parts']
    if n==111:
        for x in a['墙轨挂耳X_cm']:
            s.box('wall.vertical.rail',x,d/2-.7,h/2,2.8,1.4,h,'steel')
        for z in (h*.18,h*.76):s.box('continuous.wall.cleat',0,d/2-.70,z,w-2,1.5,3.3,'steel')
        bay=a['模块毛宽_cm']
        for x in a['模块中心X_cm']:
            for z in a['层面局部标高_cm']:
                # Usable shelf depth follows the envelope depth: the rear rail zone and front sorting
                # edge keep their 5 cm allowance (40 cm shelf at the 45 cm design depth).
                dep=d-5;y=d/2-dep/2-2
                s.shelf('folded.linen.shelf',x,y,z,bay-1,dep,'steel')
                s.box('sorting.edge',x,y-dep/2,z+1,bay-1,1.3,3.4,m)
                # Rear hook-on upstand closes the shelf to the wall rails (no daylight gap at the back).
                s.box('rear.hook.upstand',x,d/2-2,z+1.3,bay-1,1.2,2.6,'steel')
                for sign in (-1,1):
                    xx=x+sign*a['独立布草格净宽_cm']*.36
                    s.rod('shelf.bracket',(xx,d/2-1,z-7),(xx,y-dep*.35,z-1.5),.8,'steel')
    elif n==112:
        bw=a['冷藏模块预留宽'];left=-w/2+bw/2+2
        s.cabinet('built.in.envelope',0,0,0,w,d,h,'walnut',t=2)
        rem=w-bw-6;zs=[max(4,z) for z in a['层面局部标高_cm']]
        # module_count: 1 = appliance and amenities share one opening (shelves carried by a low support
        # gable instead of a full-height partition); 2 = refrigeration bay + one amenities bay;
        # 3 = the amenities side is split into two bays by a further full-height divider.
        side=max(1,cols-1);bayw=(rem-(side-1)*1.7)/side;x0=(bw+2)/2-rem/2
        if cols>1:s.box('minibar.compartment',left+bw/2+1,0,h/2,1.7,d-3,h-4,'walnut')
        else:s.box('shelf.support.gable',left+bw/2+1,0,(2+max(zs))/2,1.7,d-3,max(zs)-2,'walnut')
        for j in range(1,side):s.box('amenities.bay.divider',x0+j*(bayw+1.7)-.85,0,h/2,1.7,d-3,h-4,'walnut')
        # Door runs from just above the vent grille to just under the top: even 0.5 cm reveals.
        vt=h*.064+h*.087/2+.4;dt=h-2.5
        s.door('fridge.panel',left,-d/2+1,(vt+dt)/2,bw-1,dt-vt,m)
        for z in (h*.32,h*.75):
            s.cyl('refrigerator.hinge',-w/2+2,-d/2+1,z,2.7,2.7,4,'steel')
        # Grille: black plenum behind, louvre blades standing proud of it, so the slots read as openings.
        # A steel frame stands round the opening; the plenum wall lies 3 cm behind the blades.
        vlo,vhi=h*.0225,h*.1075
        s.box('vent.plenum',left,-d/2+3.4,(vlo+vhi)/2,bw+1,.8,vhi-vlo,'black')
        for z in (vlo+.45,vhi-.45):s.box('vent.frame.rail',left,-d/2+.5,z,bw-1,1.2,.9,'brushed_steel',.15)
        for k in (-1,1):s.box('vent.frame.stile',left+k*(bw/2-.95),-d/2+.5,(vlo+vhi)/2,.9,1.2,vhi-vlo-1.8,'brushed_steel',.15)
        nb=5;vp=(vhi-vlo-1.8)/nb
        for j in range(nb):s.box('vent.louvre',left,-d/2+.75,vlo+.9+vp*(j+.5),bw-2.8,1.3,.42,'brushed_steel',.3)
        for j in range(side):
            for z in zs:s.shelf('amenities.shelf',x0+bayw/2+j*(bayw+1.7),0,z,bayw,d-4,m)
            if min(zs)-1.7>2.4:  # close the slot under a raised bottom shelf with a recessed kick
                s.box('amenities.kick',x0+bayw/2+j*(bayw+1.7),-d/2+4,(2+min(zs)-1.7)/2,bayw,1.6,min(zs)-1.7-2,'walnut')
    elif n==113:
        # The rear plate laps the full back of the shell, so there is no joint gap at the rear corners.
        s.cabinet('safe.body',0,-.65,0,w,d-1.3,h,'graphite',back=False,t=1.4,edge=.12)
        s.rounding(s.box('safe.body.rear',0,d/2-.7,h/2,w,1.4,h,'graphite',.12),3)
        # Door set 3 mm back in the body opening with an even 2 mm reveal all round, eased edges.
        s.box('safe.armoured.leaf',0,-d/2+1.05,h/2,w-3.2,1.5,h-3.2,m,.3)
        # Compact keypad: a slim bezel just larger than the 3 x 4 keys plus a small status display.
        kx=w*.16;kz=h*.52
        s.box('lock.bezel',kx,-d/2-.2,kz+.7,5.6,.8,7.9,'black',.2)
        s.box('keypad.display',kx,-d/2-.62,kz+3.25,3.9,.06,1.0,'smoked_glass',0)
        for col in range(3):
            for row in range(4):
                kxx=kx+(col-1)*1.35;kzz=kz+(row-1.5)*1.2
                s.box('keypad.key',kxx,-d/2-.66,kzz,1.05,.24,.85,'silver',.25)
                # Printed legend: segment digits 1-9, C (clear), 0 and E (enter), flush films on the key face.
                key=('C0E','789','456','123')[row][col]
                seg={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abfgcd','C':'afed','E':'afged'}[key]
                hw,hh,st=.15,.25,.075
                at={'a':(0,hh,1),'g':(0,0,1),'d':(0,-hh,1),'f':(-hw,hh/2,0),'b':(hw,hh/2,0),'e':(-hw,-hh/2,0),'c':(hw,-hh/2,0)}
                for flat in (1,0):
                    marks=[(kxx+at[q][0],-d/2-.7825-.001*flat,kzz+at[q][1]) for q in seg if at[q][2]==flat]
                    if marks:s.blocks('keypad.key.legend',marks,(2*hw+st,.008,st) if flat else (st,.008,hh+st),'black')
        s.cyl('turn.knob',-w*.23,-d/2-.55,h*.49,5,1.2,5,'metal','Y',64)
        s.cyl('turn.knob.rose',-w*.23,-d/2-.1,h*.49,6.2,.3,6.2,'brushed_steel','Y',64)
        for z in (h*.23,h*.77):s.cyl('safe.hinge',-w/2+1,-d/2,z,1.6,1.6,3.4,'black',seg=32)
    elif n==114:
        # Slim plate (about 3 mm) on a recessed backbox that sits behind the wall line.
        s.box('recessed.backbox',0,d*.05,h/2,w-1.7,d*.9,h-1.5,'graphite')
        s.rounding(s.box('switch.faceplate',0,-d*.45,h/2,w,d*.1,h,m,.45),4)
        for j in range(4):
            x=w*((j+.5)/4-.5)
            # Rocker in a dark perimeter seam, with a fine pivot line splitting the two press halves.
            s.box('scene.rocker.seam',x,-d*.50+.01,h*.51,w/4-.26,.04,h*.66+.16,'black',0)
            s.rounding(s.box('scene.rocker',x,-d*.50,h*.51,w/4-.42,.20,h*.66,'ivory',.12),4)
            s.box('scene.rocker.pivot',x,-d*.50-.105,h*.51,w/4-.9,.012,.035,'graphite',0)
            s.box('key.status',x,-d*.53,h*.31,w*.11,.07,.14,'teal')
            # Scene number as 1-4 engraved dots in the upper half of the rocker.
            for k in range(j+1):s.box('scene.symbol',x+(k-j/2)*.42,-d*.50-.105,h*.69,.22,.012,.22,'graphite',0)
    elif n==115:
        bay=w/cols;slat=a['单条正面宽'];k=a['每扇木条数']
        for j in range(cols):
            cx=-w/2+(j+.5)*bay;s.box('screen.base',cx,0,1.5,bay-1,d,3,'black');s.box('base.shoe',cx,0,3.7,bay*.55,5,2,'steel')
            for z in [6,h-2]:s.box('timber.rail',cx,0,z,bay-1,4,4,m)
            for i in range(k):
                # Laths are slimmer than the rails and tenon 0.5 cm into them: no coplanar faces.
                x=cx-bay/2+2+slat/2+i*(slat+a['木条间隙_cm'])
                s.box('timber.screen.lath',x,0,(7.5+h-3.5)/2,slat,3,h-11,m)
        for j in range(1,cols):
            # Hinge barrels centred on the rails, bridging the 1 cm section gap within the rail depth.
            x=w*(j/cols-.5)
            for z in (6,h-2):s.cyl('screen.joint',x,0,z,2.4,2.4,3.6,'brass')
    elif n==116:
        sh=a['织带承托面高度'];zf=2;xx=w/2-3
        # Scissor legs: the leg rising to the rear rail is outboard, the one rising to the front rail is
        # inboard, so the two tubes pass each other on the pivot pin instead of intersecting.
        lx={1:xx,-1:xx-3.2};zp=a['交叉轴Z_cm']
        for x in (-xx,xx):
            k=1 if x>0 else -1
            for sign in (-1,1):
                xl=k*lx[sign];s.rod('folding.leg',(xl,-sign*(d/2-2),zf),(xl,sign*(d/2-2),sh-1),1.55,m)
                s.lathe('rubber.foot',xl,-sign*(d/2-2),0,5,3,[(0,0),(.9,0),(.97,.04),(1,.15),(1,.5),(.95,.68),(.85,.82),(.72,.92),(.6,.97),(.45,1),(0,1)],'rubber',64)
            s.cyl('pivot.pin',k*(xx-1.6),0,zp,6.9,1.6,1.6,'brass','X')
            for xw in (xx+1.73,xx-4.93):s.cyl('pivot.washer',k*xw,0,zp,.35,3.6,3.6,'brushed_steel','X')
            for xw in (xx+2.05,xx-5.25):s.cyl('pivot.head',k*xw,0,zp,.3,2.6,2.6,'brass','X')
        for sign in (-1,1):
            y=sign*(d/2-2);xr=lx[sign];s.rod('top.rail',(-xr,y,sh-1),(xr,y,sh-1),1.7,m)
            for k in (-1,1):s.ball('rail.corner',k*xr,y,sh-1,1.75,m)
        for i in range(5):
            # Thin webbing that wraps round both rails.
            x=(i-2)*w*.17;s.box('webbing.strap',x,0,sh+.55,w*.10,d-4,.3,'charcoal_weave',.2)
            for y in (-d/2+2,d/2-2):s.box('webbing.wrap',x,y,sh-1,w*.10,3.8,3.8,'charcoal_weave',.35)
        for x in (-(xx-3.2),xx-3.2):s.rod('end.stop',(x,-d/2+2,sh),(x,-d/2+2,h-2.3),1.3,m);s.ball('end.stop.cap',x,-d/2+2,h-2.3,1.3,m)
    elif n==117:
        s.cabinet('wardrobe.insert',0,0,0,w,d,h,'oak',t=1.8)
        widths=a['主格与侧格净宽_cm'];x=-w/2+1.8
        for i,span in enumerate(widths):
            s.shelf('wear.deck',x+span/2,0,4,span,d-3,m,2.2)
            # The separator stands on the carcass bottom (1.8) between the decks: no notch below it.
            if i<len(widths)-1:s.box('bag.separator',x+span+.6,0,(1.8+h-1.8)/2,1.2,d-2,h-3.6,'oak')
            # Inlaid wear strips: evenly spaced, about one per 12 cm of deck, set back 5 cm from the
            # deck ends and 3 cm from the side walls, 1 mm proud of the deck.
            k=max(1,int(span/12));pitch=(span-6)/k
            for j in range(k):s.rounding(s.box('wear.strip',x+3+pitch*(j+.5),0,4.0,1.5,d-13,.7,'brushed_steel',.4),4)
            x+=span+1.2
        if levels>1:s.shelf('adjustable.divider',0,0,h*.48,w-4,d-4,'oak')
    elif n==118:
        # Two annular quad-based counter cutouts connect exactly to the glazed basin rims.
        rx=a['单盆开口宽']/2;ry=17;top=h-1.2
        for k,xc in enumerate(a['双盆开口中心X_cm']):
            verts=[];faces=[];seg=48
            for j in range(seg):
                ang=2*pi*j/seg;ca,sa=cos(ang),sin(ang)
                # Outer edge on the slab rectangle by square parametrisation, so the slab corners (and the
                # centre seam corners) are actual vertices: straight edges, no V notches.
                q=max(abs(ca),abs(sa));ox,oy=w/4*ca/q,d/2*sa/q
                verts.extend([(xc+ox,oy,top),(xc+rx*ca,ry*sa,top),(xc+ox,oy,top-3),(xc+rx*ca,ry*sa,top-3)])
            for j in range(seg):
                u=j*4;v=(j+1)%seg*4
                faces.extend([(u,v,v+1,u+1),(u+2,u+3,v+3,v+2),(u+1,v+1,v+3,u+3),(u,u+2,v+2,v)])
            s.mesh('stone.counter.cutout',verts,faces,m)
            # Bowl: outer wall a continuous elliptical curve (finely sampled), smooth shaded.
            outer=[(.12+.88*sin(pi/2*t/10)**.85,top-16+16*(1-cos(pi/2*t/10))**1.25) for t in range(11)]
            outer[0]=(.12,top-16);outer[-1]=(1.0,top-.6)
            inner=[(.12+.76*sin(pi/2*t/10)**.85,top-15+12*(1-cos(pi/2*t/10))**1.25) for t in range(10,-1,-1)]
            prof=outer+[(1.015,top),(.96,top+.4),(.88,top-3)]+inner[1:]
            s.turn_shell('ceramic.basin',(xc,0),2*rx,2*ry,prof,'ceramic',96)
            s.cyl('drain',xc,0,top-14.8,4,4,.6,'chrome',seg=48)
            # Deck-mounted spout on a rosette, with a down-turned aerator outlet over the bowl.
            s.cyl('faucet.rosette',xc,d*.40,top+.12,3.0,3.0,.24,'chrome',seg=48)
            s.path('faucet.',[(xc,d*.40,top),(xc,d*.40,top+1),(xc,d*.27,top+1),(xc,d*.245,top+.8)],.8,'chrome')
            s.cyl('faucet.aerator',xc,d*.245,top+.35,1.3,1.3,.6,'graphite',seg=32)
            for pos in (-1,1):
                xx=xc+pos*w*.17;s.rod('wall.console.brace',(xx,d*.47-1.25,3.2),(xx,-d*.36,top-3.7),1.3,'steel')
                s.box('brace.top.plate',xx,-d*.36+1.5,top-3.35,4,7,.7,'brushed_steel',.2)
                s.box('wall.anchor',xx,d*.47,(top-2)/2,4,2.5,top-2,'steel')
                # Welded clevis blocks: the brace lands squarely on the upright and under the top plate.
                s.box('brace.foot.clevis',xx,d*.47-2.05,3.2,3.4,1.6,4.2,'steel',.2)
                s.box('brace.head.clevis',xx,-d*.36,top-4.35,3.4,3.4,1.3,'steel',.2)
    elif n==119:
        half=(w-5)/2
        for x in (-half,half):
            s.cyl('vertical.header',x,-d*.27,h/2,4.2,4.2,h-2.4,m,seg=64)
            for lo in (0,h-1.4):  # domed end caps instead of flat tube ends
                prof=[(0,0),(.82,0),(.93,.12),(.99,.3),(1,.45),(1,1),(0,1)] if lo==0 else [(0,0),(1,0),(1,.55),(.99,.7),(.93,.88),(.82,1),(0,1)]
                s.lathe('header.end.cap',x,-d*.27,lo,4.2,1.4,prof,m,64)
            for z in (h*.14,h*.85):
                # Rosette with a domed face (not a flat disc).
                s.lathe_axis('wall.shoe',x,d*.44,z,5.5,d*.12,5.5,[(0,0),(.88,0),(.97,.12),(1,.3),(1,1),(0,1)],'chrome','Y',64)
                s.rod('wall.stud',(x,-d*.27,z),(x,d*.45,z),1.15,'metal')
        for rod in a['加热横杆']:s.rod('heated.rail',(-half,-d*.27,rod['z_cm']),(half,-d*.27,rod['z_cm']),1.15,m)
        s.box('cable.exit',half,d*.07,2.5,3,d*.7,3,'ivory',.3)
    elif n==120:
        s.box('toe.kick',0,0,4,w-5,d-5,8,'graphite')
        s.panel_grid('robe.cubby',0,0,8,w,d,h-8,cols,levels,m,1.8)
    elif n in (121,122):
        lo=9;hi=p['work_surface_height_cm']
        if n==122:
            lo=13;s.casters(wheel_xy(w,d,4),4,10);s.box('mobile.chassis',0,0,11.5,w-3,d-3,3,'steel')
        else:s.box('buffet.plinth',0,0,lo/2,w-6,d-6,lo,'charcoal')
        # Mobile version: the carcass stops 8 cm short of the counter end, which leaves finger room behind the
        # push rail hung under the counter overhang.
        cw,cx=(w-10,-3) if n==122 else (w-4,0)
        s.cabinet('service.carcass',cx,0,lo,cw,d-3,hi-lo-3,'walnut')
        bay=cw/cols;t=1.6;x0=cx-cw/2
        for j in range(cols):
            # Doors and bays share the carcass pitch: consistent 0.5 cm door reveals.
            x=x0+(j+.5)*bay
            if n==121 or j==0:s.door('service.cabinet',x,-d/2+2,(hi+lo-3)/2,bay-.5,(hi-lo-3)-1,'walnut',pull_side=1 if x<0 else -1)
            else:
                # Open bays are closed by a full-height partition; shelves span the bay and are seated
                # on the partition/side faces.
                xl=x0+j*bay;s.box('bay.partition',xl,0,(lo+hi-3)/2,t,d-4.5,hi-lo-3-2*1.6,'walnut')
                a=xl+t/2;e=x0+(j+1)*bay-(t/2 if j<cols-1 else t)
                for i in range(levels):s.shelf('service.shelf',(a+e)/2,0,lo+(hi-lo)*(i+1)/(levels+1),e-a,d-6,'oak')
        s.rounding(s.box('service.counter',0,0,hi-1.5,w,d,3,m,.14),4)
        if n==122:
            zr=hi-10;xr=w/2-2.2;xw=cx+cw/2
            s.rod('push.rail',(xr,-d*.38,zr),(xr,d*.38,zr),1.3,'brushed_steel')
            for y in (-d*.38,d*.38):s.ball('push.rail.end',xr,y,zr,1.3,'brushed_steel')
            for y in (-d*.30,d*.30):
                s.rod('push.bracket',(xw,y,zr),(xr,y,zr),.8,'brushed_steel')
                s.cyl('push.bracket.rose',xw+.25,y,zr,.5,3.6,3.6,'brushed_steel','X')
    elif n==123:
        s.box('reception.plinth',0,0,3,w-3,d-3,6,'graphite')
        t=p.get('panel_thickness_cm',2.4)
        # Guest face laps the side edges; sides and counter sit behind / between: plain butt joints
        # without coplanar overlapping faces (the dark bands at the front corners).
        for x in [-(w-t)/2,(w-t)/2]:
            # Straight-grained sheets, a different part of the veneer per panel: no knot shared with the guest face.
            sheet(s.box('concierge.side',x,t/2,(h+6)/2,t,d-t,h-6,'walnut',.13),2.4,d/48,.55 if x>0 else .15,.17,x<0)
        sheet(s.box('guest.face',0,-(d-t)/2,h/2,w,t,h,m,.13),2.56,w/76,.05,.885)
        cy0=-d/2+t;cy1=-d*.18
        s.shelf('visitor.counter',0,(cy0+cy1)/2,h,w-2*t,cy1-cy0,m,3)
        s.shelf('staff.writing.surface',0,d*.08,a['书写台离地'],w-2*t,d*.77,'oak',2.7)
        # Open staff-side supply shelves: the lowest keeps its design level, further ones are spaced
        # evenly between it and the underside of the writing surface.
        z0=h*.32;ztop=a['书写台离地']-2.7
        for j in range(levels):s.shelf('supply.shelf',0,d*.08,z0+j*(ztop-z0)/levels,w-2*t,d*.77,'oak')
    elif n==124:
        r=p['wheel_diameter_cm']/2;lo=2*r+4;wing=a['单侧翼板宽'];core=w-2*wing
        s.casters(wheel_xy(core,d,r,p.get('wheel_count',4)),r,lo-2.4)
        s.legs('service.frame',0,0,lo,h-2,core-2,d-4,3,'stainless')
        for i in (-1,1):
            for j in (-1,1):  # welded flange plates where the posts land on the tray / meet the top
                for zf in (lo+.25,h-2.2-.25):s.box('post.flange',i*(core-5)/2,j*(d-7)/2,zf,4.4,4.4,.5,'stainless',.2)
        s.shelf('lower.tray',0,0,lo,core,d-3,m,2.4);s.shelf('service.top',0,0,h,core,d,m,2.2)
        for sign in (-1,1):
            x=sign*(core+wing)/2;s.shelf('hinged.leaf',x,0,h,wing-.4,d,m,2.2)
            # Stays pivot on a side rail between the posts and land on a pad under the leaf.
            s.box('leaf.stay.rail',sign*(core-5)/2,0,h-17,3,d-7-3,3,'stainless')
            for y in [-d*.31,d*.31]:
                s.rod('leaf.stay',(sign*(core/2-2),y,h-17),(x,y,h-2),.9,'steel')
                s.cyl('leaf.stay.pivot',sign*(core/2-1.2),y,h-17,1.6,2.6,2.6,'brass','X')
                s.box('leaf.stay.pad',x,y,h-2.2-.3,3,3,.6,'steel',.2)
                s.cyl('leaf.hinge',sign*core/2,y,h-2.4,1.3,5,1.3,'brass','Y')

def build(n,b):
    s=Parts(b);p=b.params
    m=next(v for k,v in p.items() if k.endswith('_ref'))
    if n<=110:furniture(n,s,p,m,b.resolved)
    elif n<=124:hotel(n,s,p,m,b.resolved)
    else:office(n,s,p,m,b.resolved)

def cable_guide(s,p,x,y,z,length):
    if 'cable_management' not in p:return
    key=p['cable_management']
    if 'clip' in key:
        for j in (-1,0,1):
            cx=x+j*length*.36
            s.box('cable.clip.base',cx,y,z,3,2,1,'graphite')
            for side in (-1,1):s.box('cable.clip.ear',cx+side*1.2,y,z-1,.6,2,2,'graphite')
        # The cable itself, held in the clips, so the clips read as deliberate hardware.
        s.rod('cable.run',(x-length*.36-1.5,y,z-1.2),(x+length*.36+1.5,y,z-1.2),.42,'rubber')
    else:
        s.box('conduit.base',x,y,z,length,3,.8,'graphite')
        for yy in [y-1.35,y+1.35]:s.box('conduit.wall',x,yy,z+1.5,length,.4,3,'graphite')
def desk(s,x,y,z,w,d,m,leg='graphite',th=3,floor=0):
    s.shelf('work.surface',x,y,z,w,d,m,th)
    s.frame('desk.apron',x,y,z-th-1.6,w-6,d-6,3.2,leg)
    s.legs('desk.leg',x,y,floor+1,z-th,w-7,d-7,3.5,leg)
    for i in (-1,1):
        for j in (-1,1):s.cyl('desk.glide',x+i*(w-10.5)/2,y+j*(d-10.5)/2,floor+.5,3.3,3.3,1,'rubber')
def seat_in_pod(s,x,y,direction,width,z=45,floor=0):
    """Chair standing on `floor` (cm): legs with glides, seat, and a back carried on two rear posts."""
    dd=36;sz=5
    s.legs('chair.leg',x,y,floor+.8,z-sz,width-5,dd-4,2.6,'black')
    for i in (-1,1):
        for j in (-1,1):s.cyl('chair.glide',x+i*(width-7.6)/2,y+j*(dd-6.6)/2,floor+.4,2.4,2.4,.8,'rubber',seg=20)
        s.box('chair.back.post',x+i*(width-9)/2,y+direction*(dd/2-1),(z-sz+z+6)/2,2.2,2.2,sz+6,'black')
    s.box('chair.seat',x,y,z-sz/2,width,dd,sz,'sage_weave',.3)
    s.box('chair.back',x,y+direction*(dd/2-1),z+14.5,width,3.5,21,'sage_weave',.3)
def nook_arc(w,d,sd):
    """Plan arc of the curved booth 147: (outer radius, half sweep in rad, arc centre y).

    Width sets the chord. The seat and back band is fixed by the seat depth, so the footprint depth can
    only be taken up by curvature: a deeper footprint sweeps further round a tighter radius, a shallower
    one flattens towards a straight bench. 90 cm is the design depth at the reference half sweep of 0.5.
    """
    half=.5;chord=w*.80*sin(half);band=sd+6
    want=(w*.80*(1-cos(half))+band*cos(half))*d/90
    lo,hi=.10,.80
    for _ in range(60):
        mid=(lo+hi)/2
        if chord*tan(mid/2)+band*cos(mid)<want:lo=mid
        else:hi=mid
    th=(lo+hi)/2;ro=chord/sin(th)
    return ro,th,ro-d*.42
def office(n,s,p,m,res):
    w,d,h=s.w,s.d,s.h;a=res['parts']
    wz=p.get('work_surface_height_cm',h)
    if n==125:
        for side in (-1,1):
            for j in (-1,1):
                s.shelf('individual.desk',j*w*.25,side*(d*.25-.15),h,w/2-.7,d/2-1.0,m,2.8)  # 0.7 cm seams both ways
            s.box('desk.long.apron',0,side*(d*.5-5),h-5,w-9,3.4,4.5,'steel')
        for x in (-w/2+5,0,w/2-5):
            s.box('cross.rail',x,0,h-5,3.6,d-8,4.6,'steel')  # ends inside the legs
            for y in (-(d/2-5),d/2-5):
                s.box('desk.leg',x,y,(h-3+1.2)/2,4,4,h-3-1.2,'steel')
                s.cyl('leg.glide',x,y,.6,3.6,3.6,1.2,'rubber')
                s.box('leg.top.plate',x,y,h-2.8-.3,8,8,.6,'steel',.2)
        s.box('wire.tray.backing',0,0,h-5.5,w*.88,4.2,6.4,'graphite')
        # Continuous seam battens under both desktop joints: the 7 mm seams show one even dark
        # backing end to end instead of tray, rails and daylight in turn.
        s.box('desk.seam.batten',0,0,h-2.8-.25,w-.8,2.6,.5,'graphite',0)
        s.box('desk.seam.batten',0,0,h-2.8-.25,2.6,d-2.4,.5,'graphite',0)
        cable_guide(s,p,0,0,h-9,w*.88)
    elif n in (126,127,129):
        wall=p.get('panel_thickness_cm',2.4);rail=4
        s.box('pod.floor',0,0,2,w,d,4,'graphite')
        s.box('pod.ceiling',0,0,h-2.5,w,d,5,'ivory')
        # Walls and corner posts stand between floor (0-4) and ceiling (h-5..h): the floor and roof
        # edges stay continuous instead of being cut by posts and panels with coplanar faces.
        zc=(4+h-5)/2;hc=h-9
        # Panels butt into the corner posts (tucked 1 mm in), so each corner reads as one continuous
        # graphite trim instead of panel and post faces sharing a plane (broken dark channels).
        for side in (-1,1):
            s.box('acoustic.shell',side*(w-wall)/2,0,zc,wall,d-2*rail+.2,hc,'sage_weave')
            for y in [-(d-rail)/2,(d-rail)/2]:s.box('pod.corner',side*(w-rail)/2,y,zc,rail,rail,hc,'graphite')
        s.box('rear.acoustic.panel',0,d/2-wall/2,zc,w-2*rail+.2,wall,hc,'sage_weave' if n==129 else 'felt')
        front=-d/2+1.5;lw=(w-6)*(.64 if n!=129 else .34)
        xx=-w/2+rail+lw/2
        # Door: stiles in front of the corner post line, rails between the stiles set 2 mm back, and
        # the glass let 1 mm into the stiles and rails all round (no open slots at the corners).
        s.box('entrance.glass',xx,front,zc,lw-2.8,1.4,hc-6,'clear_glass')
        for xx1 in (xx-lw/2+(1.5 if n==129 else 0),xx+lw/2):s.box('door.stile',xx1,front,zc,3,3,hc,'graphite')
        for z in (6,h-7):s.box('door.rail',xx+(.75 if n==129 else 0),front+.1,z,lw-(4.4 if n==129 else 2.9),2.8,4,'graphite')
        sa=xx+lw/2+1.4;se=w/2-rail+.2
        if n!=129:s.box('glazed.side.light',(sa+se)/2,front,zc,se-sa,1.6,hc,'clear_glass')
        else:
            # Two framed panes with a mullion, glazing channels and the frosted safety bands required on full-height glass.
            mx=(sa+se)/2;s.box('side.light.mullion',mx,front,zc,3,3,hc,'graphite')
            panes=[(xx-lw/2+3,xx+lw/2-1.5)]
            for x0,x1 in ((sa,mx-1.5),(mx+1.5,se)):
                panes.append((x0,x1));s.box('glazed.side.light',(x0+x1)/2,front,zc,x1-x0+.2,1.6,hc-6,'clear_glass')
                for z in (6,h-7):s.box('side.light.channel',(x0+x1)/2,front+.1,z,x1-x0+.1,2.8,4,'graphite')
            for x0,x1 in panes:
                for zb in (92,150):s.box('safety.band',(x0+x1)/2,front-.85,zb*h/225,x1-x0-3,.12,6,'frosted_glass',0)
        s.cyl('door.handle.boss',xx+lw/2-2,front-.9,h*.46,3.6,2.8,3.6,'steel','Y')
        s.rod('door.lever',(xx+lw/2-2,front-2,h*.46),(xx+lw/2-11,front-2,h*.46),1.0,'steel')
        for y in (d*.22,-d*.22):s.box('ceiling.led',0,y,h-5.2,w*.53,3,1.3,'diffuser')
        if n==129:
            # Pale wool lining and carpet: the sage chairs and dark legs stand out, and the room reads as lit.
            for side in (-1,1):s.box('wall.lining',side*(w/2-rail-.35),.1,zc,.8,d-2*rail-.2,hc,'linen_weave',0)
            s.box('wall.lining',0,d/2-rail-.35,zc,w-2*rail-1.4,.8,hc,'linen_weave',0)
            s.box('room.carpet',0,.1,4,w-2*rail-1.4,d-2*rail-1,.2,'grey_carpet',0)
            desk(s,0,0,wz,w*.6,a['桌面短边'],m,floor=4)
            for pos in (-1,0,1):
                for side in (-1,1):seat_in_pod(s,pos*w*.20,side*d*.29,side,42,floor=4)
        else:
            dep=a['单人桌深'] if n==126 else a['通话台深'];cy=d/2-dep/2-wall
            s.shelf('pod.desk',0,cy,wz,w-2*wall-1,dep,m,2.8)
            for side in (-1,1):
                x=side*w*.28;s.rod('cantilever.brace',(x,d/2-wall,wz-24),(x,cy-dep*.28,wz-2.5),1.6,'steel')
            if n==126:seat_in_pod(s,0,cy-dep*.5-21,-1,43,floor=4)
        cable_guide(s,p,0,24 if n==129 else d*.30,wz-3.05,w*.42)
        # Near-clear laminated office glazing permits inspection of the actual enclosed furniture.
        for ob in s.b.objects:
            if not ob.name.startswith(('entrance.glass','glazed.side.light')):continue
            mat=ob.data.materials[0];shader=mat.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Alpha'].default_value=.18
            shader.inputs['Roughness'].default_value=.045
            shader.inputs['IOR'].default_value=1.48
            mat.diffuse_color=(*mat.diffuse_color[:3],.18)
        if n==129:
            # Dark, very thin body: no veil over the interior; the higher IOR keeps a faint sky reflection.
            clear_glazing(s.b.objects,'entrance.glass',.05,(.30,.33,.33,1));tune(s.b.objects,'entrance.glass',IOR=1.8)
            tune(s.b.objects,'ceiling.led',**{'Emission Strength':32.})
    elif n==128:
        panel=p.get('panel_thickness_cm',3)
        for side in (-1,1):
            x=side*w*.365;sd=w*.22
            # Plinth runs from the seat front to the inside of the outer shell: no open slot behind it.
            pa=abs(x)-sd/2;pe=w/2-panel+.1;s.box('booth.plinth',side*(pa+pe)/2,0,18.1,pe-pa,d-5,36.2,'walnut')  # top just inside the cushion underside, below its rounded edge
            # Lofted seat cushions and a deeper padded back (rounded edges), tucked inside the shell.
            # Seat cushions stop 3 mm into the padded back (no pinched corners buried in the back).
            xi=x-side*(sd/2+.5);xb=side*(w/2-10.5)+side*.3
            for j in (-1,1):s.rounding(s.box('individual.seat',(xi+xb)/2,j*d*.245,41,abs(xb-xi),d*.485,11,'sage_weave',.32),6)
            s.rounding(s.box('padded.back',side*(w/2-5.5),0,(h+35)/2,10,d-1.6,h-35,'sage_weave',.3),6)
            sheet(s.box('booth.outer.shell',side*(w/2-panel/2),0,h/2,panel,d,h,'walnut'),h/50,h/99,.05 if side>0 else .5,.30,side<0)  # one sheet per face: no repeat up the panel
        s.lathe_axis('table.foot',0,0,2,w*.27,d*.55,4,[(0,0),(.97,0),(1,.12),(1,.4),(.95,.75),(.86,1),(0,1)],'graphite','Z',128)
        s.cyl('table.stem',0,0,(wz-2)/2,8,8,wz-2,'steel',seg=64)
        s.cyl('table.spider.plate',0,0,wz-2.8-.6,30,30,1.2,'steel',seg=96)
        # Table reaches to within knee clearance of the seat fronts.
        s.shelf('booth.table',0,0,wz,w*.42,d*.8,m,2.8);sheet(next(o for o in s.b.objects if o.name.startswith('booth.table')),2.5,w*.42/75,.1,.885)  # straight grain, continuous over the top
        cable_guide(s,p,0,d*.30,wz-3.2,w*.22)
    elif n==130:
        wing=a['回转翼有效深'];md=min(80,d*.55)
        desk(s,0,d/2-md/2,h,w,md,m)
        s.shelf('right.return',w/2-wing/2,-md/2,h,wing,d-md,m,3)
        # Return: two front legs plus one inner rear leg; its outer rear corner shares the desk's leg,
        # and a ledger rail under the seam ties the return into the desk apron.
        rx=w/2-wing/2;ry=-md/2;lw=wing-6;ld=d-md-4
        for i,j in ((-1,-1),(1,-1),(-1,1)):
            s.box('return.legs',rx+i*(lw-3.5)/2,ry+j*(ld-3.5)/2,(1+h-3)/2,3.5,3.5,h-4,'graphite')
            s.cyl('desk.glide',rx+i*(lw-3.5)/2,ry+j*(ld-3.5)/2,.5,3.3,3.3,1,'rubber')
        # Return underframe: outer rail in line with the desk's side apron and running on to it, inner
        # rail to the seam ledger, front rail between the front legs - one continuous frame.
        za=h-3-1.6;yf=ry-(ld-3.5)/2;xo=(w-9.2)/2;xi=rx-(lw-3.5)/2
        la=w/2-wing+3;le=xo-1.6;s.box('return.ledger',(la+le)/2,d/2-md,za,le-la,3.2,3.2,'graphite')
        ye=d/2-md+3.0;s.box('return.apron',xo,(yf+1.75+ye)/2,za,3.2,ye-yf-1.75,3.2,'graphite')
        ys=d/2-md-1.6;s.box('return.apron',xi,(yf+1.75+ys)/2,za,3.2,ys-yf-1.75,3.2,'graphite')
        s.box('return.apron',(xi+1.75+xo-1.6)/2,yf,za,xo-1.6-xi-1.75,3.2,3.2,'graphite')
        cable_guide(s,p,0,d/2-10,h-3.15,w*.7)
    elif n==131:
        t=p.get('panel_thickness_cm',2.4);s.box('acoustic.panel',0,0,(h+7)/2,w,t,h-7,m,.21)
        for x in (-w*.32,w*.32):
            # C-clamp: spine seated against the panel, jaws with softened edges, a felt pad under the top
            # jaw and a threaded press with pressure disc and thumb knob under the bottom jaw.
            s.box('clamp.spine',x,(t/2+d/2*.8)/2,7,4,d/2*.8-t/2,14,'steel',.12)
            for z in (1.4,7):s.box('clamp.jaw',x,-.1,z,4,d*.93,1.15,'steel',.15)
            s.cyl('clamp.adjuster',x,-d*.16,1.9,.9,.9,2.6,'brushed_steel',seg=20)
            s.cyl('clamp.pressure.disc',x,-d*.16,3.35,2.2,2.2,.4,'rubber')
            s.cyl('clamp.knob',x,-d*.16,.42,2.2,2.2,.82,'black')
            s.box('felt.pad',x,-d*.13,6.42-.325,3,d*.58,.65,'rubber')
    elif n==132:
        count=max(5,int((h-7)/a['单节节距']));pitch=(h-7)/count;typ=p.get('cable_management','')
        s.box('floor.pad',0,0,1,w,d,2,'graphite',.20)
        s.lathe_axis('floor.link.socket',0,0,2.6,w*.62,d*.62,1.6,[(0,0),(1,0),(1,.6),(.84,1),(0,1)],'graphite','Z',48)
        sway=[sin(j*pi*2/count)*w*.04 for j in range(count)]
        pillow=[(0,0),(.7,0),(.9,.1),(.98,.28),(1,.5),(.98,.72),(.9,.9),(.7,1),(0,1)]
        for j in range(count):
            # Vertebra links: rounded moulded bodies joined by narrow necks, with overlapping hinge plates
            # and pivot pins at each joint - an articulated cable spine, not stacked blocks.
            z=2+(j+.5)*pitch;x=sway[j]
            s.lathe_axis('link.body',x,0,z,w*.66,d*.66,pitch*.78,pillow,m,'Z',48)
            s.box('link.cable.gate',x,-d*.33+.12,z,w*.16,.3,pitch*.56,'graphite',.3)
            if 'split' in typ:
                s.box('channel.divider',x,-d*.33+.02,z,w*.05,.3,pitch*.6,m,.3)
                for k in (-1,1):s.box('link.cable.gate',x+k*w*.11,-d*.33+.12,z,w*.06,.3,pitch*.56,'graphite',.3)
        for j in range(count+1):
            zj=2+j*pitch;xa=(sway[max(j-1,0)]+sway[min(j,count-1)])/2
            s.cyl('link.neck',xa,0,zj,w*.42,d*.42,pitch*.40,m,seg=40)
            if 0<j<count:
                s.cyl('link.pivot',xa,0,zj,w*.66+.9,.9,.9,'graphite','X',20)
                for k in (-1,1):s.box('link.hinge.plate',xa+k*(w*.33+.18),0,zj,.36,d*.34,pitch*.9,'graphite',.3)
        # Lower-profile top fixing with a tapered transition into the links.
        s.box('desk.mount',0,0,h-1.5,w,d,3,'graphite',.2)
        s.box('desk.mount.neck',0,0,h-4,w*.80,d*.78,2,'graphite',.2)
    elif n==133:
        # Shallow perforated U-tray (1.5 mm sheet, rolled top edges) hung under the desk on two
        # U-hangers whose top flanges are screwed to the desk underside.
        t=.15;wall=h*.55;yi=d/2-.1
        s.box('tray.floor',0,0,t/2,w,d-.2,t,m,0)
        for side in (-1,1):
            s.box('tray.side.wall',0,side*yi,wall/2,w,t,wall,m,0)
            s.rod('tray.rolled.lip',(-w/2+.3,side*(d/2-.3),wall),(w/2-.3,side*(d/2-.3),wall),.3,m)
            s.ball('tray.lip.end',-w/2+.3,side*(d/2-.3),wall,.3,m);s.ball('tray.lip.end',w/2-.3,side*(d/2-.3),wall,.3,m)
        # Punched slot pattern through floor and walls (dark slots pass through the sheet).
        nx=int((w-6)/3.2);xs=[(i-(nx-1)/2)*3.2 for i in range(nx)]
        s.blocks('tray.floor.slots',[(x,yy,t/2+.005) for x in xs for yy in (-d*.22,0,d*.22)],(2.0,.7,t+.01),'black')
        s.blocks('tray.wall.slots',[(x,side*yi,z) for x in xs for side in (-1,1) for z in (wall*.35,wall*.68)],(2.0,t+.02,.6),'black')
        for x in (-w/2+.3,w/2-.3):s.rod('tray.end.lip',(x,-d/2+.6,.35),(x,d/2-.6,.35),.3,m)
        for x in (-w*.35,w*.35):
            # U-hanger: top flange on the desk underside, straps down the inside of both walls.
            s.box('hanger.flange',x,0,h-.15,4.2,d-.8,.3,'steel',.2)
            for side in (-1,1):
                s.box('hanger.strap',x,side*(d/2-.33),(.15+h-.3)/2,2.6,.3,h-.45,'steel',.2)
                s.cyl('hanger.bolt',x,side*(d/2-.53),wall*.5,1.0,.15,1.0,'brushed_steel','Y',24)
                # Countersunk wood screws through the flange into the desk (heads seen from below).
                s.cyl('mount.screw.head',x,side*d*.2,h-.36,1.0,1.0,.12,'brushed_steel',seg=24)
                s.box('mount.screw.slot',x,side*d*.2,h-.43,.7,.12,.02,'black',0)
            s.box('hanger.strap.saddle',x,0,.3,2.6,d-.9,.3,'steel',.2)  # cradles the tray floor
        if 'divider' in p.get('cable_management',''):s.box('channel.divider',0,0,t+wall*.4/2,w-.8,.3,wall*.4,'metal')
    elif n==134:
        s.cabinet('underfloor.box',0,0,0,w-2,d-2,h-.7,'steel',t=.55)
        s.box('underfloor.front.wall',0,-(d-2)/2+.275,(h-.7)/2,w-3.1,.55,h-1.8,'steel')
        s.frame('flush.bezel',0,0,h-.38,w,d,.76,'stainless')
        s.box('hinged.lid',0,0,h-.38,w-1.8,d-1.8,.65,m,.3)
        for x in (-w*.21,w*.21):s.box('hinge.leaf',x,d*.433,h-.47,2.5,d*.14,.55,'metal')
        s.cyl('lid.piano.hinge',0,d*.41,h-.40,w*.68,.68,.68,'steel','X',14)
        # Rear hinge line: alternating knuckles of a piano hinge bridging the lid-to-bezel gap.
        yk=d/2-.83;kn=7;kl=w*.68/kn
        for k in range(kn):s.cyl('lid.hinge.knuckle',-w*.34+kl*(k+.5),yk,h-.25,kl-.08,.42,.42,'stainless' if k%2 else 'steel','X',24)
        # Finger recess: a dark pocket let into the lid with a flush lift tab hinged at its rear edge.
        s.box('lifting.recess',0,-d*.36,h-.06,w*.25,d*.09,.02,'black',0)
        s.box('lifting.recess.wall',0,-d*.36-d*.045,h-.09,w*.25,.06,.08,'graphite',0)
        s.box('lift.tab',0,-d*.36+d*.012,h-.005,w*.16,d*.045,.05,'stainless',.3)
        s.cyl('lift.tab.pin',0,-d*.36+d*.035,h-.035,w*.17,.1,.1,'steel','X',12)
        ports=2 if 'divided' in p.get('cable_management','') else 1
        for j in range(ports):s.cyl('bottom.cable.inlet',w*((j+.5)/ports-.5),0,.6,2.2,2.2,1.2,'rubber')
    elif n==135:
        # Depth stack measured from the wall plane: connector (= mount_offset) | frame | marker-tray lip,
        # together exactly the envelope depth, so the board body is depth minus offset. The calibrated fit
        # of this item compresses depth by 1/1.4; depth-wise sizes are authored 1.4x and come out true.
        border=4;k=1.4;off=p['mount_offset_cm'];ft=(d-off)*.42;face=off+ft  # tray projects more than half the depth
        def span(name,x,z,sx,sz,near,far,mat,edge=.045):  # box from `near` to `far` cm in front of the wall
            s.box(name,x,d/2-k*(near+far)/2,z,sx,k*(far-near),sz,mat,edge)
        def stud(name,x,z,dia,near,far,mat,seg=16):
            s.cyl(name,x,d/2-k*(near+far)/2,z,dia,k*(far-near),dia,mat,'Y',seg)
        span('panel.core',0,h/2,w-2*border,h-2*border,off,off+ft*.30,'ply')
        span('writing.face',0,h/2,w-2*border,h-2*border,off+ft*.30,off+ft*.82,m,.05)
        for side in (-1,1):
            span('extruded.stile',side*(w-border)/2,h/2,border,h,off,face,'aluminium',.16)
            span('extruded.rail',0,h/2+side*(h-border)/2,w-2*border,border,off,face,'aluminium',.16)
        if 'standoff' in p.get('mount_type',''):
            # Four round stand-offs behind the frame corners, wall plane to frame back, each with the cap
            # of its through-fixing on the frame face.
            for x in (-(w-border)/2,(w-border)/2):
                for z in (border/2,h-border/2):
                    stud('standoff.barrel',x,z,2.8,0,off,'stainless')
                    stud('standoff.cap',x,z,2.2,face,face+.25,'stainless')
        else:
            # Two hanging brackets from the wall plane to the back of the board panel.
            for x in (-w*.32,w*.32):span('wall.bracket',x,h*.73,4,7,0,off,'graphite')
        # Marker tray as a channel: floor plus a raised front retaining lip.
        span('marker.tray',0,.5,w*.56,.5,off+ft*.75,d,'aluminium')
        span('marker.tray.lip',0,1.25,w*.56,2.0,d-.16,d,'aluminium',.3)
        for side in (-1,1):span('marker.tray.end',side*(w*.28-.15),1.4,.3,2.3,off+ft,d-.25,'aluminium')
        for j,color in enumerate(['blue','green']):stud('board.magnet',w*(.23+j*.05),h*.77,2,off+ft*.82-.1,off+ft*.82+.25,color)
    elif n==136:
        border=3  # Fixed edge widths from the corrected contract.
        zlo=border;zh=h-border;t=min(d*.5,1.8);front=-d/2+t/2
        s.box('panel.core',0,front+.55,h/2,w-2,1.4,h-2,'ply')
        s.box('pinboard.face',0,front,h/2,w-2*border,t,zh-zlo,m,.05)
        for side in (-1,1):
            s.box('extruded.stile',side*(w-border)/2,front,h/2,border,t+1,h,'oak')
            s.box('extruded.rail',0,front,h/2+side*(h-border)/2,w-2*border,t+1,border,'oak')
        off=p.get('mount_offset_cm',d*.35)
        for x in (-w*.32,w*.32):
            s.box('wall.bracket',x,d/2-off/2,h*.73,4,off,7,'graphite')
            s.box('bracket.core.socket',x,0,h*.73,3.5,d*.76,5,'metal')
        for xx,zz in [(-.21,.64),(.18,.42)]:s.cyl('push.pin',w*xx,front-t*.52,h*zz,1.2,.5,1.2,'brass','Y')
    elif n in (137,138):
        cs,rs=(3,3) if n==137 else (4,6);s.box('leveling.base',0,0,3,w-4,d-4,6,'graphite')
        s.panel_grid('locker' if n==137 else 'mail.pigeonhole',0,0,6,w,d,h-6,cs,rs,m if n==138 else 'steel',1.35)
        for col in range(cs):
            for row in range(rs):
                cw=w/cs;ch=(h-6)/rs;x=-w/2+(col+.5)*cw;z=6+(row+.5)*ch
                if n==137:
                    s.door('locker',x,-d/2-.6,z,cw-.5,ch-.5,m,False)  # tight 0.5 cm reveals hide the carcass
                    for t in (-.32,.32):
                        s.cyl('locker.hinge',x-cw*.5+.8,-d/2+.2,z+ch*t,2.6,2.6,3.2,'metal')
                    # Cam lock: chrome barrel with a dark vertical keyway in its face.
                    s.cyl('cam.lock',x+cw*.29,-d/2-1.55,z,2.3,.7,2.3,'chrome','Y',48)
                    s.cyl('cam.lock.plug',x+cw*.29,-d/2-1.88,z,1.5,.04,1.5,'brushed_steel','Y',48)
                    s.box('cam.lock.keyway',x+cw*.29,-d/2-1.92,z-.05,.22,.06,.9,'black',0)
                    # Ventilation slots: dark slots under small pressed hoods (depth and edge shading).
                    for j in range(2):
                        zl=z+ch*.32+j*1.3
                        s.box('louvre',x,-d/2-1.33,zl,cw*.46,.08,.5,'black',0)
                        s.box('louvre.hood',x,-d/2-1.5,zl+.33,cw*.46+.3,.34,.18,'steel',.3)
                else:
                    # Label holder: four slim brass bars round a recessed paper insert.
                    lw=cw*.56;zl=z-ch/2+.8;yf=-d/2-.25
                    for k in (-1,1):
                        s.box('mail.label.rail',x,yf,zl+k*.95,lw,.55,.3,'brass',.25)
                        s.box('mail.label.stile',x+k*(lw/2-.15),yf,zl,.3,.55,1.6,'brass',.25)
                    s.box('mail.label.insert',x,-d/2-.06,zl,lw-.5,.12,1.7,'paper',0)
    elif n==139:
        s.box('toner.cabinet.plinth',0,0,3,w-5,d-5,6,'black')
        s.cabinet('printer.island',0,0,6,w-1,d-2,h-8,'oak')
        # Doors close up under the counter and meet at a narrow centre seam; pulls flank the seam.
        dz0=6.3;dz1=h-3.4
        for i in (-1,1):s.door('toner.storage',i*(w*.25-.1),-d/2+.5,(dz0+dz1)/2,w*.5-.6,dz1-dz0,'oak',pull_side=-i)
        s.shelf('printer.counter',0,0,h,w,d,m,3)
        s.lathe_axis('cable.grommet.rim',w*.34,d*.32,h+.05,6.4,6.4,.5,[(0,.2),(.74,.2),(.78,.85),(.84,1),(.93,1),(1,.7),(1,0),(0,0)],'graphite','Z',64)
        s.cyl('cable.grommet.cap',w*.34,d*.32,h+.1,4.5,4.5,.34,'graphite_abs',seg=64)
        s.box('cable.grommet.slot',w*.34,d*.32+1.35,h+.29,1.5,1.7,.04,'black',0)
        cable_guide(s,p,0,d*.44,h-3.05,w*.52)
    elif n==140:
        s.rounding(s.box('camera.bar',0,-d*.13,h*.55,w,d*.72,h*.75,m,.22),8)
        lens=a['镜头窗口直径'];s.cyl('lens.barrel',0,-d*.44,h*.55,lens+1.4,d*.13,lens+1.4,'black','Y',96)
        # Optics: polished bezel ring, cover glass set back 4 mm, a domed lens element and a dark iris.
        yb=-d*.50+.05
        s.b.torus('lens.bezel',s.units((0,yb,h*.55)),s.units((lens+1.2,.5,lens+1.2)),'chrome','Y',.12)
        s.cyl('camera.optical.window',0,yb+.42,h*.55,lens,.1,lens,'smoked_glass','Y',96)
        s.lathe_axis('camera.lens.element',0,yb+.69,h*.55,lens*.62,.42,lens*.62,[(0,0),(.6,.25),(.8,.45),(.95,.7),(1,1),(0,1)],'dark_glass','Y',64)
        s.cyl('camera.iris',0,yb+.95,h*.55,lens*.95,.1,lens*.95,'black','Y',96)
        for side in (-1,1):
            # Microphone slots: dark, nearly flush recess inserts instead of raised bars.
            for j in range(10):s.box('mic.grille',side*w*(.16+.027*j),-d*.49+.02,h*.53,.42,.06,h*.30,'graphite',.3)
            # L-bracket: wall plate plus a shelf tab under the bar, joined by a gusset.
            xb=side*w*.28
            # Shelf tab butts into the front face of the wall plate (no coincident end faces), and a
            # triangular gusset ties tab and plate.
            yp=d*.49-.6
            s.box('mount.bracket',xb,(-d*.01+yp+.1)/2,h*.0875,5,yp+.1+d*.01,h*.175,'steel',.15)
            s.box('mount.wall.plate',xb,d*.49-.3,h*.25,5,.6,h*.50,'steel',.15)
            zb=h*.175;zt=h*.46;y0=d*.24
            s.mesh('mount.gusset',[(xb+e*.5,yy,zz) for e in (-1,1) for yy,zz in ((yp+.05,zb),(yp+.05,zt),(y0,zb))],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'steel')
        cable_guide(s,p,0,d*.28,h*.22,w*.21)
    elif n==141:
        prof=[(.72,.6),(.86,.75),(.95,1.0),(.98,1.4),(1,h*.36),(1,h*.51),(.985,h*.68),(.94,h*.81),(.84,h*.90),(.72,h*.95),(.4,h*.958),(.08,h*.96)]
        # Densified (Catmull-Rom, 4 steps per span) so shoulder and lower rim read as smooth curves.
        dense=[]
        for i in range(len(prof)-1):
            p0=prof[max(i-1,0)];p1=prof[i];p2=prof[i+1];p3=prof[min(i+2,len(prof)-1)]
            for k in range(4):
                t=k/4;dense.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3) for a,b,c,e in zip(p0,p1,p2,p3)))
        dense.append(prof[-1]);dense=[(min(r,1.0),z) for r,z in dense]
        s.turn_shell('speakerphone.body',(0,0),w,d,dense,m,128)
        # Support pad: thin rubber ring with a rounded lip, set under the body (not a thick slab).
        s.lathe_axis('rubber.foot',0,0,.45,w*.68,d*.68,.9,[(0,0),(.95,0),(.99,.15),(1,.4),(.97,.75),(.9,1),(0,1)],'rubber','Z',96)
        s.cyl('control.disc',0,0,h*.964,w*.33,d*.33,h*.07,'graphite',seg=64)
        for i in range(30):
            # Microphone holes: dark discs sitting flush in the top (holes, not raised studs).
            theta=2*pi*i/30
            s.cyl('microphone.perforation',w*.32*cos(theta),d*.32*sin(theta),h*.95,.42,.42,.06,'black',seg=12)
        for j in range(3):s.box('control.mark',(j-1)*1.40,0,h,.7,.22,.11,'white')
        # Cord management under the body (above the table plane): moulded clips or a shallow channel,
        # plus the cord exit boot at the rear.
        key=p.get('cable_management','');cy=d*.40
        if 'clip' in key:
            for j in (-1,0,1):s.box('cable.clip',j*2.4,cy,.32,1.4,.9,.56,'graphite',.25)
        elif key:s.box('cable.channel',0,cy,.36,w*.21,1.1,.5,'graphite',.2)
        # Cord exit: a dark recessed socket in the rear wall with a round strain-relief boot.
        s.lathe_axis('cord.exit.socket',0,d*.45-.2,1.0,1.9,1.0,1.9,[(0,0),(1,0),(1,1),(0,1)],'black','Y',48)
        s.lathe_axis('cord.exit.boot',0,d*.45,1.0,1.2,1.4,1.2,[(0,0),(1,0),(1,.4),(.8,.8),(.7,1),(0,1)],'rubber','Y',40)
    elif n==142:
        s.box('floor.base',0,0,1.7,w*.64,d,3.4,'graphite',.18);s.box('height.column',0,d*.17,h*.47,7,9,h*.9,'aluminium')
        s.box('crossarm',0,d*.05,h*.82,w,6,5,m);spacing=a['双挂板中心距']
        for x in (-spacing/2,spacing/2):
            s.cyl('tilt.pivot',x,-1,h*.82,10,6,10,'graphite','Y')
            for xx in [-7,7]:
                s.box('mount.slotted.rail',x+xx,-5,h*.82,3.5,3,h*.36,'steel')
                for j in range(4):s.cyl('mount.hole',x+xx,-6.6,h*.82+(j-1.5)*8,1.2,.35,1.2,'black','Y',10)
            s.box('mount.strap',x,-4,h*.82,18,3,4,'steel')
        s.box('column.clip.mount',0,d*.14,h*.38+1.0,w*.16,3.5,2,'steel')
        cable_guide(s,p,0,d*.13,h*.38,w*.14)
    elif n==143:
        s.box('door.jamb.backbox',0,d*.20,h/2,w*.85,d*.60,h*.8,'graphite')
        s.box('display.frame',0,-d*.11,h/2,w,d*.62,h,m,.12)
        gw=20 if w>=22 else w*.80;gh=h*.75;yf=-d*.465
        s.box('touch.glass',0,yf+.1,h/2,gw,.18,gh,'display')  # 0.1 mm behind the printed UI films
        # Bezel lip brought forward round the glass, flush with it, leaving a 1.5 mm dark seam.
        s.box('display.seam',0,yf+.2,h/2,gw+.3,.2,gh+.3,'black',0)
        ya=yf+.012;ye=-d*.42+.02;yl=(ya+ye)/2;dl=ye-ya
        sw=(w-gw)/2-.25;th=(h-gh)/2-.25
        for k in (-1,1):
            s.box('display.bezel.lip',k*(gw/2+.15+sw/2),yl,h/2,sw,dl,h-.2,m,.25)
            s.box('display.bezel.lip',0,yl,h/2+k*(gh/2+.15+th/2),gw+.3,dl,th,m,.25)
        # Booking interface printed on the glass: status band, room name, clock, availability,
        # schedule rows with times, and two touch buttons.
        def ui(name,x,z,sx,sz,mat):s.box(name,x,yf+.02,z,sx,.04,sz,mat,0)
        ui('ui.status.band',0,h/2+gh*.40,gw*.94,gh*.12,'green')
        ui('ui.room.name',-gw*.22,h/2+gh*.40,gw*.38,gh*.04,'white')
        ui('ui.clock',gw*.32,h/2+gh*.40,gw*.16,gh*.05,'white')
        ui('ui.availability',-gw*.22,h/2+gh*.22,gw*.42,gh*.07,'white')
        for j in range(3):
            ui('calendar.row',-gw*.04,h/2+gh*(.06-.11*j),gw*(.70-.10*j),gh*.05,'slate')
            ui('calendar.time',-gw*.43,h/2+gh*(.06-.11*j),gw*.06,gh*.05,'lightblue')
        for k in (-1,1):ui('ui.touch.button',k*gw*.22,h/2-gh*.36,gw*.36,gh*.12,'teal' if k<0 else 'slate')
        # Mounting clips joining the frame back to the backbox, top and bottom.
        for x in (-w*.3,w*.3):
            for z in (h*.1-.35,h*.9+.35):s.box('mount.clip',x,d*.20-.2,z,3,d*.25,.7,'steel',.2)
        # Cable accessory on the exposed underside of the backbox, behind the display frame and in
        # front of the wall plane (the shared full-size guide would sit inside the solid backbox and
        # the channel would pass through the wall plane on this 4 cm deep unit).
        key=p.get('cable_management','');zb=h*.10;gy=d*.35;gl=w*.5
        if 'clip' in key:
            for j in (-1,0,1):
                s.box('cable.clip.base',j*gl*.36,gy,zb-.17,1.0,.7,.34,'graphite')
                for side in (-1,1):s.box('cable.clip.ear',j*gl*.36+side*.4,gy,zb-.67,.2,.7,.66,'graphite')
        elif key:
            s.box('conduit.base',0,gy,zb-.87,gl,1.0,.26,'graphite')
            for yy in (gy-.43,gy+.43):s.box('conduit.wall',0,yy,zb-.5,gl,.14,1.0,'graphite')
    elif n==144:
        s.box('desk.clamp.upper',0,d*.25,8,12,d*.40,2,'black');s.box('desk.clamp.stem',0,d*.44,4.4,10,2,8.8,'graphite')
        s.box('desk.clamp.lower',0,d*.30,.9,10,d*.28,1.8,'graphite')
        # Clamp screw: threaded spindle through the lower jaw, a T-bar handle, and a distinct swivel
        # pressure pad, leaving a clear gap up to the desktop line under the upper pad.
        yc=d*.25
        s.cyl('clamp.screw',0,yc,3.0,1.5,1.5,4.0,'chrome',seg=32)
        for k in range(5):s.cyl('clamp.screw.thread',0,yc,1.4+k*.7,1.75,1.75,.22,'chrome',seg=32)
        s.rod('clamp.handle',(-3.6,yc,2.6),(3.6,yc,2.6),.45,'chrome')
        for k in (-1,1):s.ball('clamp.handle.knob',k*3.6,yc,2.6,.75,'black')
        s.lathe_axis('clamp.press',0,yc,4.85,4.0,4.0,.9,[(0,0),(1,0),(1,.5),(.8,1),(0,1)],'rubber','Z',48)
        s.cyl('support.post',0,yc,h*.50,5,5,h-9,'graphite',seg=64)
        s.cyl('clamp.pad',0,yc,6.65,5.6,5.6,.7,'rubber',seg=64)
        # Pivot hub on the post where both arms start: two full housings with a dark joint seam,
        # and a top cap.
        hz=h*.67
        for k in (-1,1):s.lathe_axis('arm.hub',0,yc,hz+k*1.65,8,8,3.0,[(0,0),(.94,0),(1,.12),(1,.88),(.94,1),(0,1)],'graphite','Z',64)
        s.cyl('arm.hub.seam',0,yc,hz,7.4,7.4,.3,'black',seg=64)
        s.cyl('post.cap',0,yc,h-9/2-.4,5.6,5.6,.8,'graphite',seg=64)
        for side in (-1,1):
            j=(side*w*.22,d*.05,h*.85);end=(side*(w/2-6),-d*.37,h*.73)
            s.rod('arm.proximal',(0,yc,hz),j,2.8,m);s.rod('arm.distal',j,end,2.45,m)
            # Collars where each arm enters a housing (clean joint line instead of a raw intersection).
            for a0,a1,r in (((0,yc,hz),j,2.8),(j,(0,yc,hz),2.8),(j,end,2.45),(end,j,2.45)):
                v=[q-p0 for p0,q in zip(a0,a1)];L=sum(c*c for c in v)**.5;u=[c/L for c in v]
                off=(4.3 if a0==(0,yc,hz) else 3.5 if a0==j else 1.9)
                c0=[p0+u[i]*off for i,p0 in enumerate(a0)];c1=[p0+u[i]*(off+1.0) for i,p0 in enumerate(a0)]
                s.rod('arm.collar',tuple(c0),tuple(c1),r+.3,'brushed_steel')
            # Elbow: upper and lower housings split by a dark seam ring, fuller than the arm tubes.
            for k in (-1,1):s.lathe_axis('elbow.axis',j[0],j[1],j[2]+k*1.45,6.6,6.6,2.7,[(0,0),(.94,0),(1,.14),(1,.86),(.94,1),(0,1)],'graphite','Z',64)
            s.cyl('elbow.seam',j[0],j[1],j[2],6.0,6.0,.2,'black',seg=64)
            s.cyl('elbow.cap',j[0],j[1],j[2]+3.0,4.6,4.6,.4,'brushed_steel',seg=64)
            # Tilt head between arm end and VESA plate; plate with four mounting holes.
            s.ball('vesa.tilt.head',end[0],end[1],end[2],2.2,'graphite')
            s.box('vesa.plate',end[0],end[1]-1,end[2],12,2.5,12,'steel',.15)
            for hx in (-3.75,3.75):
                for hz in (-3.75,3.75):s.cyl('vesa.hole',end[0]+hx,end[1]-2.2,end[2]+hz,.8,.1,.8,'black','Y',16)
        cable_guide(s,p,0,d*.22,h*.60,w*.10)
    elif n==145:
        s.box('lectern.foot',0,0,2.2,w*.76,d,4.4,'graphite',.14)
        s.box('outer.lift',0,0,h*.28,11,11,h*.50,'steel',.12);s.box('inner.lift',0,0,h*.70,8.5,8.5,h*.50,'aluminium',.12)
        # Guide collar capping the outer tube: one even gap round the inner tube.
        s.box('lift.guide.collar',0,0,h*.53+.6,11.6,11.6,1.8,'graphite',.25)
        s.box('worktop.saddle',0,0,h-4,w*.6,d*.72,5,'steel')
        s.shelf('speaking.surface',0,0,wz,w,d,m,3)
        s.box('paper.stop',0,-d*.41,wz+.30,w*.70,1.5,.8,'graphite')
    elif n==146:
        th=a['桌沿厚度']
        # Oval top with a softly eased edge, 160 segments round (no polygonal silhouette).
        s.lathe_axis('oval.tabletop',0,0,h-th/2,w,d,th,[(0,0),(.9,0),(.975,0),(.985,0),(.997,.12),(1,.3),(1,.7),(.997,.88),(.985,1),(.975,1),(.9,1),(0,1)],m,'Z',160)
        for x in (-w*.25,w*.25):
            s.lathe_axis('disk.base',x,0,2,min(w*.27,d*.64),d*.64,4,[(0,0),(.97,0),(1,.12),(1,.4),(.95,.75),(.86,1),(0,1)],'graphite','Z',128)
            s.cyl('pedestal',x,0,(h-th)/2,8,8,h-th,'metal',seg=64);s.cyl('top.flange',x,0,h-th-1,22,22,2,'steel',seg=96)
        cable_guide(s,p,0,d*.28,h-th-.28,w*.4)
    elif n==147:
        # Curved footprint with separate wedge cushions, curved padded backs and joined underframes.
        seat=p['seat_height_cm'];sd=p['seat_depth_cm'];ro,extent,cy=nook_arc(w,d,sd);ri=ro-sd
        count=3;gap=.1/ro;end=.48/ro  # 2 mm joints between sections; unchanged outer ends
        N=32  # arc steps per wedge: smooth curved faces
        for j in range(count+1):
            if j<count:
                lo=-extent+j*2*extent/count+(end if j==0 else gap);hi=-extent+(j+1)*2*extent/count-(end if j==count-1 else gap)
            else:lo,hi=-extent+end+3/ro,extent-end-3/ro  # continuous plinth, set back 3 cm at every edge
            def wedge(name,inner,outer,bottom,top,mat):
                verts=[]
                for i in range(N+1):
                    th=lo+(hi-lo)*i/N
                    for rad,z in [(inner,bottom),(outer,bottom),(outer,top),(inner,top)]:
                        verts.append((sin(th)*rad,cy-cos(th)*rad,z))
                faces=[(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)]
                for i in range(N):
                    for k in range(4):
                        v=i*4+k;q=i*4+(k+1)%4;faces.append((v,v+4,q+4,q))
                return s.mesh(name,verts,faces,mat)
            # Plinth meets the apron underside exactly (no overlap step), inset 3 cm on both radii.
            if j==count:wedge('segment.foot',ri+4,ro-5,0,8,'graphite');continue
            wedge('segment.apron',ri+1,ro-2,8,seat-8,'walnut')
            s.soften(wedge('fan.cushion',ri,ro,seat-9,seat,m),1.2,5);s.soften(wedge('curved.backrest',ri-6,ri+1,seat-6,h,m),1.2,5)
    elif n==148:
        r=p['wheel_diameter_cm']/2;deck=2*r+3;s.casters(wheel_xy(w,d,r),r,deck-2)
        s.cabinet('drawer.pedestal',0,0,deck-2,w,d,h-deck+2,'graphite')
        # Drawer fronts cover the carcass from its base to its top with even 0.5 cm reveals.
        z0=deck-2+.3;ch=(h-z0-.3)/3
        for j in range(3):
            z=z0+ch*(j+.5);s.box('drawer.front',0,-d/2-.45,z,w-2.4,1.5,ch-.5,m)
            # Bar pull on two standoffs: a real finger gap behind the grip.
            s.box('drawer.pull',0,-d/2-2.2,z+ch*.24,w*.45,.6,1.3,'metal',.3)
            for sx in (-1,1):s.box('drawer.pull.post',sx*(w*.45/2-1),-d/2-1.55,z+ch*.24,1,.9,1.1,'metal')
            for sign in (-1,1):s.box('drawer.slide',sign*(w/2-2),0,z-1,1.1,d-8,2,'steel')
    elif n==149:
        bh=a['条片本体净高'];s.box('acoustic.baffle',0,0,bh/2,w,d,bh,m,.14)
        # mount_offset is the drop of the ceiling fixing (anchor point of the wires below the ceiling);
        # mount_type selects one continuous rail or an individual round canopy per suspension cable.
        off=p.get('mount_offset_cm',2);cable='cable' in p.get('mount_type','')
        if not cable:s.box('ceiling.track',0,0,h-off/2,w*.80,3,off,'aluminium')
        for x in [-w*.36,w*.36]:
            if cable:s.cyl('ceiling.cable.canopy',x,0,h-off/2,4.2,4.2,off,'aluminium')
            s.rod('suspension.wire',(x,0,bh),(x,0,h-off/2),.21,'steel');s.cyl('gripper',x,0,bh-1,1.8,1.8,2.5,'metal')
    elif n==150:
        s.box('information.plinth',0,0,2.5,w,d,5,'graphite',.15)
        for x in (-w*.40,w*.40):s.box('directory.upright',x,0,(h+3)/2,4,6,h-3,m)
        s.box('directory.frame',0,0,h*.56,w,5,h*.84,m)
        s.box('graphic.panel',0,-2.60,h*.56,a['信息面净宽'],.35,h*.76,'ivory')
        for j in range(6):
            z=h*(.80-j*.096)
            # Printed graphics: 0.3 mm films on the panel face.
            s.box('listing.strip',-w*.035,-2.795,z,w*(.49-.025*(j%3)),.03,1.0,'graphite',0)
            s.box('wayfinding.marker',-w*.338,-2.795,z,1.8,.03,2.4,'teal',0)
