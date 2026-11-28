"""Original procedural mesh primitives in Blender, with metres as the exported unit."""
import math
import re
import hashlib
import bpy
import bmesh
from mathutils import Vector

PALETTE = {
 'wood':'bd9064','oak':'c69964','walnut':'785039','cedar':'ba8055','bamboo':'d5b27b','steel':'65717a',
 'stainless':'a9b4b8','metal':'7b8587','black':'282d31','white':'eeede6','brass':'c09a53','glass':'abcdd5',
 'mirror':'a9bec4','fabric':'87969a','leather':'9d6347','ceramic':'e4e4d9','stone':'ada99e','marble':'dfdcd2',
 'plastic':'d7d9d7','rubber':'323638','water':'65acc2','leaf':'5d8653','flower':'dc9b8f','chrome':'c3cbd0',
 'soil':'70513a','bark':'80583b','moss':'79955c','sand':'d6be98','concrete':'b3b0a6','slate':'676d72',
 'amber':'edb25d','blue':'4978a5','copper':'ac7055','light_leaf':'8ba969','sage':'94aa93','terracotta':'c88261',
 'brick':'ab634c','mortar':'bcb7a7','linen':'d5c9ac','navy':'485973','ochre':'c8a15b','teal':'528f91',
 'ember':'ee7742','diffuser':'fff0c9','silver':'abafb2','aluminium':'abb1b3','aluminum':'abb1b3',
 'green':'648459','red':'aa4a41','yellow':'d7b94c','gold':'c89d58','pink':'db99a8','purple':'927eaa',
 'light':'ffedc6','graphite':'464c50','grey':'a5a8a8','gray':'a5a8a8','coal':'3d4143','cream':'e5deca',
 'paper':'e9e6cd','quilt':'b7a88e','panel':'a8c1ae','tan':'c6a17d','maple':'d6b285','ash':'cabba6',
 'bronze':'9d7756','iron':'656b67','mahogany':'915f46','pot':'b97d62','ivory':'eae6d6','sandstone':'c2ad8b',
 'chalk':'e3e5df','olive':'7f8b5c','peat':'6a5847','rose':'c9878d','melon':'d19b85','reed':'c2a981',
 'woven':'c9b8a0','cloth':'b4a18a','polymer':'b6c0bb','enamel':'dddccf','opal':'ebeadf','felt':'838a80',
 'granite':'9d9c94','mineral':'d6d5c9','ply':'bea17a','gravel':'9c998c','charcoal':'494e4e','petal':'dfaaa7',
 'perforated':'717979','steelblue':'748fa6','forest':'496d52','led':'ffe4a4','display':'293a41','lightblue':'bfd7d9'}
PALETTE.update({'oat_braid':'c2aa80','slate_weave':'63737a','olive_weave':'879274','indigo_quilt':'445477','sand_quilt':'c6ac89',
 'brushed_steel':'a6acaa','dark_cast':'46433e','satin_steel':'a2a9b0','smoked_glass':'43515b','smoke_glass':'87928e',
 'light_2700k':'ffd29a','light_3000k':'ffdfb3','light_4000k':'fff2df','natural_oak':'be9264','smoked_oak':'806147',
 'brushed_stainless':'acb7b7','satin_stainless':'a4abad','deep_green':'486647','spring_green':'8dab6c',
 'black_anodized':'394046','dark_bamboo':'89704d','clear_glass':'dbe8e4','low_iron_glass':'e3ecea',
 'ivory_abs':'e8e3d1','graphite_abs':'4b5252','opal_polycarbonate':'f0eee2','frosted_polycarbonate':'c9d4d6',
 'white_acrylic':'e5e8e8','ivory_acrylic':'e4ddc5','dark_glass':'566663','natural_weave':'c1aa8f','charcoal_weave':'525456',
 'diffuser':'f6ead0','leaf_dark':'426541','petal':'d8a49a','graphite_coating':'495055','pale_grey_coating':'adb5b6'})
PALETTE.update({
 'warm_gray_solid_surface':'a69e91','chalk_solid_surface':'e5e0d0','warm_gray_molded_polymer':'a9a59d',
 'dark_molded_polymer':'42484a','lightly_tinted_glass':'9ac1b4','light_gray_foam':'c5c7bc','muted_green_foam':'92aa91',
 'gray_stone':'95938a','warm_stone':'bba988','ivory_glaze':'e9e2d1','gray_glaze':'9caaa5',
 'ivory_icing':'eee0c7','peach_icing':'f2ae93','fresh_green':'799956','natural_paper':'d6bb91','warm_white_paper':'e5ddcf',
 'clear_anodized_aluminum':'bac0bc','dark_anodized_aluminum':'505759','satin_alloy':'acb3b1',
 'light_cast_concrete':'c3c1b5','gray_cast_concrete':'8e928d','galvanised':'a0ada7',
 'dark_reader_face':'27333c','blue_reader_face':'2b567c','oat_stretch':'dbd0b8','slate_stretch':'6f7f89',
 'oiled_ash':'d3bc95','smoked_oak':'816749','brown_woven_strip':'8d6347','natural_woven_strip':'c1a074',
 'sand_weave':'c6b08a','graphite_weave':'4e5350','graphite_powder_coat':'4e5354','warm_gray_powder_coat':'a09b8f',
 'dark_antislip':'454744','ivory_wax':'efdfbd','amber_wax':'bd8e48'})
FORM_PBR={}
def rgb(hexcode):
    def linear(i):
        s=int(hexcode[i:i+2],16)/255
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    return tuple(linear(i) for i in (0,2,4))
def make_material(key):
    key=str(key)
    mat=bpy.data.materials.get(key)
    if mat:return mat
    lower=key.lower();tokens=re.split('[^a-z0-9]+',lower)
    settings=FORM_PBR.get(key,{})
    swatch=settings.get('sRGB','').lstrip('#') or PALETTE.get(lower)
    if swatch is None:
        swatch=next((PALETTE[t] for t in tokens if t in PALETTE),None)
    if swatch is None:
        swatch=next((v for t,v in PALETTE.items() if len(t)>3 and t in lower),None)
    if swatch is None:swatch='a89d89'
    tint=rgb(swatch)
    metal=any(t in lower for t in ('steel','steel','metal','stainless','alum','chrome','iron','brass','copper','bronze','zinc','silver','mirror','nickel','anodiz','alloy','galvanis'))
    glass=any(t in lower for t in ('glass','crystal','water')) and not any(t in lower for t in ('opaque','opal'))
    warm=any(t in lower for t in ('emiss','glow','diffuser','lit_led','ember','warm_led','light_'))
    rough=.24 if glass or 'chrome' in lower or 'mirror' in lower else .34 if metal else .75 if any(t in lower for t in ('wood','walnut','oak','linen','fabric','rubber','leaf','stone','soil','cotton')) else .49
    rough=settings.get('roughness',{'dark_cast':.70,'brushed_steel':.38,'satin_steel':.28}.get(lower,rough))
    mat=bpy.data.materials.new(key);mat.diffuse_color=(*tint,.40 if glass else 1);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*tint,1);p.inputs['Metallic'].default_value=.78 if metal else 0
    p.inputs['Roughness'].default_value=rough
    if glass:
        p.inputs['Alpha'].default_value=.79
        p.inputs['Transmission Weight'].default_value=.92
        if hasattr(mat,'surface_render_method'):mat.surface_render_method='DITHERED'
    if warm:p.inputs['Emission Color'].default_value=(*tint,1);p.inputs['Emission Strength'].default_value=.22
    # Portable patterned surfaces are generated locally and embedded by the glTF exporter.
    kind=next((kind for kind,keys in [('wood',('wood','oak','walnut','cedar','bamboo','maple','timber','birch','beech','oiled_ash','veneer')),('weave',('fabric','cloth','linen','woven','quilt','braid','canvas','textile','weave')),('stone',('granite','stone','concrete','slate','marble','gravel'))] if any(k in lower for k in keys)),None)
    if kind:
        img=bpy.data.images.get('Texture_'+key)
        if not img:
            import numpy as np
            # Wood needs enough texels for fine, nearly straight grain; coarse warped bands read as carved ripples.
            s=256 if kind=='wood' else 96;y,x=np.mgrid[:s,:s];u=x/s;v=y/s;rng=np.random.default_rng(int.from_bytes(hashlib.sha256(key.encode()).digest()[:4],'big'))
            if kind=='wood':
                # Growth rings of uneven spacing that wander slowly along the board, plus fine pore streaks.
                ring=13*v+1.15*np.sin(2*math.pi*v+.8)+.42*np.sin(4*math.pi*v+2.1)+.11*np.sin(2*math.pi*u+3*np.sin(2*math.pi*v))
                pores=np.repeat(rng.standard_normal((s,s//8)),8,axis=1)
                shade=.995+.030*np.sin(2*math.pi*ring)+.011*np.sin(2*math.pi*4*ring+1.3)+.009*pores
            elif kind=='weave':shade=.98+.09*np.cos(2*math.pi*x/4)*np.sin(2*math.pi*y/8)+.08*np.cos(2*math.pi*y/4)*np.cos(2*math.pi*x/8)
            else:shade=.97+.08*np.cos(2*math.pi*(2*u+v+.45*np.sin(6*math.pi*v)))+.05*rng.standard_normal((s,s))
            tex=np.ones((s,s,4),np.float32);tex[:,:,:3]=np.clip(np.array([int(swatch[i:i+2],16)/255 for i in (0,2,4)])[None,None,:]*shade[:,:,None],0,1)
            img=bpy.data.images.new('Texture_'+key,width=s,height=s,alpha=False)
            img.pixels.foreach_set(tex.ravel());img.pack()
        node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=img;mat.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
    return mat

class Builder:
    material = staticmethod(make_material)
    def __init__(self,dims,params):
        self.dims=dims;self.scale=[v/100 for v in dims];self.params=params;self.objects=[];self.lights=[]
    def add_source(self,name,point,direction,kelvin,spread):
        data=bpy.data.lights.new(name,type='SPOT')
        data.energy=.65;data.color={'2700':(1,.70,.43),'3000':(1,.79,.60),'4000':(1,.89,.76)}[kelvin]
        data.spot_size=math.radians(spread);data.spot_blend=.35
        light=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(light)
        light.location=self.pos(point);light.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
        self.lights.append(light)
    def pos(self,q):return tuple(a*b for a,b in zip(q,self.scale))
    def create(self,name,verts,faces,mat,smooth=False,recalc=False):
        name=str(name)
        m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
        if recalc:
            bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
        material=self.material(mat);m.materials.append(material)
        if smooth:
            for poly in m.polygons:poly.use_smooth=True
        uv=m.uv_layers.new(name='UVMap')
        for poly in m.polygons:
            normal=poly.normal;axis=max(range(3),key=lambda j:abs(normal[j]))
            ax,ay=((1,2),(0,2),(0,1))[axis]
            for i in poly.loop_indices:
                xyz=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(xyz[ax]*4,xyz[ay]*4)
        obj=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(obj);self.objects.append(obj)
        return obj
    def mesh(self,name,vertices,faces,mat):return self.create(name,[self.pos(v) for v in vertices],faces,mat,recalc=True)
    def box(self,name,center,size,mat,bevel=.02):
        c=Vector(self.pos(center));q=Vector(self.pos(size))*.5
        vs=[tuple(c+Vector((a*q.x,b*q.y,k*q.z))) for k in (-1,1) for b in (-1,1) for a in (-1,1)]
        fs=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
        obj=self.create(name,vs,fs,mat)
        if bevel and min(q)>0:
            mod=obj.modifiers.new('edge_softening','BEVEL');mod.width=min(q)*min(abs(bevel)*2,.92);mod.segments=3 if bevel>.08 else 2
            mod.harden_normals=True
        return obj
    def surface(self,name,center,size,profile,mat,segments,axis,smooth):
        # Profile is in (radius, height) space. Weld the pole into one vertex.
        axis=axis.upper();verts=[];rings=[];fs=[]
        def place(x,y,z):
            q=(x,y,z) if axis=='Z' else (z,x,y) if axis=='X' else (-x,z,y)
            return self.pos([center[j]+q[j]*size[j] for j in range(3)])
        profile=list(profile)
        closed=len(profile)>2 and profile[0]==profile[-1]
        if closed:profile=profile[:-1]
        for r,h in profile:
            if abs(r)<1e-8:
                rings.append([len(verts)]);verts.append(place(0,0,h-.5));continue
            ring=[]
            for j in range(segments):
                a=2*math.pi*j/segments;ring.append(len(verts));verts.append(place(.5*r*math.cos(a),.5*r*math.sin(a),h-.5))
            rings.append(ring)
        for a,b in zip(rings,rings[1:]+([rings[0]] if closed else [])):
            for j in range(segments):
                k=(j+1)%segments
                face=[a[j%len(a)],a[k%len(a)],b[k%len(b)],b[j%len(b)]]
                face=list(dict.fromkeys(face))
                if len(face)>=3:fs.append(face)
        return self.create(name,verts,fs,mat,smooth,recalc=True)
    def lathe(self,name,center,size,profile,mat,segments=48):return self.surface(name,center,size,profile,mat,segments,'Z',True)
    def cyl(self,name,center,size,mat,axis='Z',segments=32):return self.surface(name,center,size,[(0,0),(.965,0),(1,.018),(1,.982),(.965,1),(0,1)],mat,segments,axis,True)
    def ell(self,name,center,size,mat):
        profile=[(math.sin(math.pi*j/12),(1-math.cos(math.pi*j/12))*.5) for j in range(13)]
        return self.surface(name,center,size,profile,mat,24,'Z',True)
    def torus(self,name,center,size,mat,axis='Z',tube=.09):
        frac=min(.85,max(.008,tube));p=[]
        for j in range(13):
            a=2*math.pi*j/12;p.append(((1+frac*math.cos(a))/(1+frac),.5+.5*math.sin(a)))
        p[-1]=p[0]
        return self.surface(name,center,size,p,mat,36,axis,True)
    def rod(self,name,p1,p2,r,mat):
        p1,p2=Vector(self.pos(p1)),Vector(self.pos(p2));normal=(p2-p1).normalized()
        if normal.length<.5:return None
        radius=abs(r)*min(self.scale);basis=normal.orthogonal().normalized()*radius;other=normal.cross(basis);verts=[]
        seg=12
        for end in (p1,p2):
            for j in range(seg):
                a=2*math.pi*j/seg;verts.append(tuple(end+math.cos(a)*basis+math.sin(a)*other))
        faces=[tuple(reversed(range(seg))),tuple(range(seg,seg*2))]+[(j,(j+1)%seg,(j+1)%seg+seg,j+seg) for j in range(seg)]
        return self.create(name,verts,faces,mat,True)
