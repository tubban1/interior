"""Task14 deterministic padded upholstery and rug texture geometry (centimetre inputs)."""
import math
import bpy
from mathutils import Vector
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._decor import add_sweep

def _power(v, e):
    return math.copysign(abs(v)**e, v)

def puffed(parent, part, size, center, material, compression=.08, phase=0, welts=(), welt_r=.42):
    """Closed superellipsoid upholstery: softened corners, puff and broad seat compression.
    Same parameters always yield the same mesh topology, vertices and ordering."""
    w,d,h=(float(q) for q in size); cx,cy,cz=center
    lat_n=28; lon_n=48; rings=[]; verts=[]; faces=[]
    for j in range(1,lat_n):
        lat=-math.pi/2+math.pi*j/lat_n
        cl=math.cos(lat); sl=math.sin(lat)
        ring=[]
        for i in range(lon_n):
            az=2*math.pi*i/lon_n
            x=w*.5*_power(cl*math.cos(az),.47)
            y=d*.5*_power(cl*math.sin(az),.47)
            z=h*.5*_power(sl,.43)
            # Bound the undulations; low-amplitude deterministic weave-like tailoring.
            rim=(1-abs(sl)**3)**2
            x+=rim*.18*math.sin(0.29*y+phase*.73)*math.sin(az*3)
            y+=rim*.15*math.cos(0.18*x+phase*.91)
            if z>0:
                gaussian=math.exp(-((x/(w*.34))**2+(y/(d*.36))**2))
                z-=h*.5*compression*gaussian
                z+=.14*math.sin(x*.14+phase*.63)*math.cos(y*.17)
            ring.append(len(verts)); verts.append(((cx+x)/100,(cy+y)/100,(cz+z)/100))
        rings.append(ring)
    bot=len(verts);verts.append((cx/100,cy/100,(cz-h*.5)/100))
    top=len(verts);verts.append((cx/100,cy/100,(cz+h*.5*(1-compression))/100))
    for a,b in zip(rings,rings[1:]):
        for i in range(lon_n):
            k=(i+1)%lon_n;faces.append((a[i],a[k],b[k],b[i]))
    for i in range(lon_n):
        k=(i+1)%lon_n
        faces.append((bot,rings[0][k],rings[0][i]))
        faces.append((rings[-1][i],rings[-1][k],top))
    mesh=bpy.data.meshes.new(part);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(part,mesh);bpy.context.collection.objects.link(obj);attach(obj,parent,part)
    for f in mesh.polygons:f.use_smooth=True
    mesh.materials.append(create(material))
    if welts:
        # Self-fabric piping (welt) sewn into the seam rings of the box cushion: a closed tube that
        # rides on the real cushion surface (half embedded), so it can never float or read as rods.
        WV,WF,WM=[],[],[]
        for j in welts:
            ring=rings[max(0,min(len(rings)-1,j-1))]
            pts=[]
            for k in ring:
                x,y,z=(c*100 for c in verts[k])
                dx,dy=x-cx,y-cy;L=math.hypot(dx,dy) or 1.0
                pts.append((x+dx/L*welt_r*.45,y+dy/L*welt_r*.45,z))
            # Closed ring tube: sweep open, then stitch the last section to the first with the
            # rotation offset that best matches the parallel-transported frame (no stacked caps).
            b0=len(WV);sides=8;n=len(pts)
            add_sweep(WV,WF,WM,0,pts,[welt_r]*n,sides,cap=False)
            last=[b0+(n-1)*sides+k for k in range(sides)];first=[b0+k for k in range(sides)]
            def gap(o):
                return sum((Vector(WV[last[k]])-Vector(WV[first[(k+o)%sides]])).length for k in range(sides))
            o=min(range(sides),key=gap)
            for k in range(sides):
                WF.append((last[k],last[(k+1)%sides],first[(k+1+o)%sides],first[(k+o)%sides]));WM.append(0)
        wm=bpy.data.meshes.new(part+"_welt");wm.from_pydata([tuple(c/100 for c in v) for v in WV],[],WF);wm.update()
        wo=bpy.data.objects.new(part+"_welt",wm);bpy.context.collection.objects.link(wo);attach(wo,obj,"welt")  # follows the cushion transform
        for f in wm.polygons:f.use_smooth=True
        wm.materials.append(create(material))
    return obj

def tuft_wave(parent, part, w, d, height, material, circular=False, border=0):
    """Thin and slightly uneven tufted surface, laid directly on the base rug pile.
    Never deforms the rug bottom (z=0) or reduces the floor contact."""
    nx=48;ny=28; V=[];F=[]
    a=max(4,w/2-border-2); b=max(4,d/2-border-2)
    for j in range(ny+1):
        v=-1+2*j/ny
        for i in range(nx+1):
            u=-1+2*i/nx
            if circular:
                th=2*math.pi*i/nx
                r=j/ny
                x=a*r*math.cos(th); y=b*r*math.sin(th)
            else:
                x=u*a;y=v*b
            rim=(1-(j/ny)**4) if circular else max(0,1-u*u)*max(0,1-v*v)
            rise=.08+rim*(.18*math.sin(x*.077+y*.041)**2+.14*math.sin(y*.083-x*.031)**2)
            V.append((x/100,y/100,(height+rise)/100))
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i
            if circular and j==0:
                # r=0 row is a single point: fan from vertex 0 (quads here were zero-area).
                F.append((0,k+nx+2,k+nx+1));continue
            F.append((k,k+1,k+nx+2,k+nx+1))
    # Rect grid has upward normals; circular rings are oriented CCW in theta x radius.
    if circular:F=[tuple(reversed(f)) for f in F]
    mesh=bpy.data.meshes.new(part);mesh.from_pydata(V,[],F);mesh.update()
    ob=bpy.data.objects.new(part,mesh);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    for f in mesh.polygons:f.use_smooth=True
    mesh.materials.append(create(material))
    return ob
