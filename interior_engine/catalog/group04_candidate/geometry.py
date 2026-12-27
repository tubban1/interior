"""Original procedural mesh primitives in Blender, with metres as the exported unit."""
import math
import re
import hashlib
from pathlib import Path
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
PALETTE['glazing_edge']='7fa79c';PALETTE['edge_glass']='9dbfb6'
PALETTE.update({'oat_braid':'c2aa80','slate_weave':'63737a','olive_weave':'879274','indigo_quilt':'445477','sand_quilt':'c6ac89',
 'brushed_steel':'a6acaa','dark_cast':'46433e','satin_steel':'a2a9b0','smoked_glass':'43515b','smoke_glass':'87928e',
 'light_2700k':'ffd29a','light_3000k':'ffdfb3','light_4000k':'fff2df','natural_oak':'be9264','smoked_oak':'806147',
 'brushed_stainless':'acb7b7','satin_stainless':'a4abad','deep_green':'486647','spring_green':'8dab6c',
 'black_anodized':'394046','dark_bamboo':'89704d','clear_glass':'dbe8e4','low_iron_glass':'e3ecea',
 'ivory_abs':'e8e3d1','graphite_abs':'4b5252','opal_polycarbonate':'f0eee2','frosted_polycarbonate':'c9d4d6',
 'white_acrylic':'e5e8e8','ivory_acrylic':'e4ddc5','dark_glass':'566663','natural_weave':'c1aa8f','charcoal_weave':'525456',
 'diffuser':'f6ead0','leaf_dark':'426541','petal':'d8a49a','graphite_coating':'495055','pale_grey_coating':'adb5b6'})
FORM_PBR={}

WOOD_KEYS=('wood','oak','walnut','cedar','bamboo','maple','timber','birch','beech','ply','mahogany','ash','teak','veneer')
WEAVE_KEYS=('carpet','rug','fabric','cloth','linen','woven','quilt','braid','canvas','textile','weave','felt','upholster','cushion','mesh_back')
STONE_KEYS=('granite','stone','concrete','slate','marble','gravel','terrazzo','sandstone','mineral','quartz','brick')
LEATHER_KEYS=('leather','vinyl','pu_','faux')
NORMAL_STRENGTH={'wood':.30,'weave':.28,'stone':.25,'leather':.40,'brushed':.04,'grain':.10}
# Items approved by independent review before the 2026-12-15 surface change keep the earlier grain/brushed maps
# so their reviewed GLBs stay reproducible from this source. runtime sets LEGACY_SURFACE per item.
LEGACY_SURFACE_ITEMS=frozenset({107,111,119,131,142,148,149,164,203});LEGACY_SURFACE=True
KIND_ROUGHNESS={'wood':.58,'weave':.92,'leather':.52,'stone':.66,'grain':.52}  # brushed keeps the metal value
# The factory export (interior_engine/export/gltf_materials.py) bakes each texture into ONE tile whose physical
# size it reads from a procedural noise node (tile = 300/scale m, clamped .08-.6). The generated images are
# designed for these tile sizes, declared below through an unconnected noise node.
TILE_M={'wood':.60,'weave':.20,'leather':.30,'stone':.60,'brushed':.30,'grain':.30}
FACTORY_WOOD=('oak','walnut','dark_wood')  # the exporter fixes these names to a 0.5 m tile
FACTORY_WEAVE=('linen','linen_oat','linen_sheer','sofa_fabric','fabric_clay','fabric_ochre','fabric_ink','fabric_blush')
GRAIN_STRETCH=.35  # wood UV runs 0.35 tile per metre along the grain, so one baked tile covers ~1.7 m of board
def bake_tile(key,kind):
    if kind=='brushed' and BRUSH_LINES:return .6
    return .5 if key in FACTORY_WOOD else .2 if key in FACTORY_WEAVE else TILE_M[kind]
# 2026-12-26: items whose open review finding was the generated grain or weave use photographic CC0 detail maps
# (textures/SOURCES.json). Each map stores the colour ratio to its mean, so the authored swatch is kept.
# PHOTO_COVER is metres covered by one tile along and across the grain. Items outside the set are untouched.
PHOTO_ITEMS=frozenset({101,102,105,106,110,112,117,120,121,122,123,128,129,130,131,135,136,138,139,146,147,152,157,161,162,
 163,179,193,223,226,234,286,287,288,294,298});PHOTO_SURFACE=False
PHOTO_COVER={'wood_light':(2.4,1.2),'wood_dark':(1.9,1.1),'weave':(.45,.45),'felt':(.6,.6),'carpet':(.5,.5),'vinyl':(.4,.4)}
PHOTO_NORMAL={'wood_light':.35,'wood_dark':.10,'weave':.45,'felt':.5,'carpet':.8,'vinyl':.35}
# 2026-12-27: items not yet approved whose dark veneer read as repeated stripes use the calmer fine-grain map.
FINE_VENEER_ITEMS=frozenset({106,122,123,128,147,223,286,298});FINE_VENEER=False
# Crisper wood for close views (review finding: soft grain): denser tile and a light sharpening of the map.
CRISP_WOOD_ITEMS=frozenset({106,122,123,128,138,139,146,147,223,234,286,288,294,298});CRISP_WOOD=False;CRISP_COVER=(1.6,.8)
# Visible long brushing lines on large stainless tops (review finding: uniformly flat grey counter).
BRUSH_LINE_ITEMS=frozenset({122,172});BRUSH_LINES=False
# Large felt panels: the slow cloudy tone of the photo shows as a repeating blotch, so only its fibre detail is kept.
EVEN_FELT_ITEMS=frozenset({179});EVEN_FELT=False
# Pale vinyl couch read as smooth plastic: stronger pebble relief and tone.
RICH_VINYL_ITEMS=frozenset({226});RICH_VINYL=False
# Curved upholstery whose bevelled UVs are recomputed from positions (see Builder.reproject).
STABLE_UV_PARTS={147:('fan.cushion','curved.backrest')}
def photo_map(lower,kind):
    if not PHOTO_SURFACE:return None
    if kind=='wood':return 'wood_dark' if not FINE_VENEER and any(k in lower for k in ('walnut','dark','smoked','mahogany')) else 'wood_light'
    if kind=='leather':return 'vinyl'
    if kind=='weave':return 'felt' if 'felt' in lower else 'carpet' if 'carpet' in lower or 'rug' in lower else 'weave'
    return None
def fibre_detail(plane):
    import numpy as np
    h,w=plane.shape;fy,fx=np.fft.fftfreq(h)[:,None]*h,np.fft.rfftfreq(w)[None]*w
    keep=1-np.exp(-(fy*fy+fx*fx)/(2*40.**2))  # keeps features under ~1.5 cm of a 60 cm tile; stays periodic
    return np.fft.irfft2(np.fft.rfft2(plane)*keep,s=(h,w)).astype(np.float32)
def photo_images(key,name,swatch):
    img=bpy.data.images.get('Texture_'+key);nrm=bpy.data.images.get('Normal_'+key)
    if img and nrm:return img,nrm
    import numpy as np
    folder=Path(__file__).resolve().parent/'textures'
    src=bpy.data.images.load(str(folder/(name+'_ratio.jpg')));w,h=src.size
    a=np.empty(w*h*4,np.float32);src.pixels.foreach_get(a);bpy.data.images.remove(src);a=a.reshape(h,w,4)
    base=np.array([int(swatch[i:i+2],16)/255 for i in (0,2,4)],np.float32)
    ratio=a[:,:,:3]*2
    if CRISP_WOOD and name.startswith('wood'):
        soft=sum(np.roll(ratio,(i,j),(0,1)) for i in (-1,0,1) for j in (-1,0,1))/9;ratio=np.clip(ratio+.8*(ratio-soft),0,2)
    if EVEN_FELT and name=='felt':
        detail=fibre_detail(ratio.mean(2));lim=2*float(detail.std())
        ratio=1+np.clip(detail,-lim,lim)[:,:,None]
    if RICH_VINYL and name=='vinyl':ratio=np.clip(1+2.2*(ratio-1),0,2)
    lift=.30*max(0.,.45-float(base@np.array([.2126,.7152,.0722])))
    a[:,:,:3]=np.clip(base*ratio+lift*(ratio-1),0,1);a[:,:,3]=1
    img=bpy.data.images.new('Texture_'+key,width=w,height=h,alpha=False);img.pixels.foreach_set(a.ravel());img.pack()
    nrm=bpy.data.images.load(str(folder/(name+'_normal.jpg')));nrm.name='Normal_'+key
    if EVEN_FELT and name=='felt':
        w,h=nrm.size;a=np.empty(w*h*4,np.float32);nrm.pixels.foreach_get(a);a=a.reshape(h,w,4)
        for c in (0,1):a[:,:,c]=np.clip(.5+.5*fibre_detail(a[:,:,c]),0,1)
        bpy.data.images.remove(nrm);nrm=bpy.data.images.new('Normal_'+key,width=w,height=h,alpha=False,is_data=True);nrm.pixels.foreach_set(a.ravel())
    nrm.pack()
    return img,nrm
def surface_kind(lower,metal):
    for kind,keys in (('wood',WOOD_KEYS),('weave',WEAVE_KEYS),('leather',LEATHER_KEYS),('stone',STONE_KEYS)):
        if any(k in lower for k in keys):return kind
    if metal or 'chrome' in lower:return 'brushed'
    return 'grain'
def _noise(np,rng,s,gx,gy):
    """Tileable bilinear value noise on an s*s grid with gx*gy lattice cells."""
    g=rng.random((gy,gx));x=np.arange(s)*gx/s;y=np.arange(s)*gy/s
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);x1=(x0+1)%gx;y1=(y0+1)%gy
    a=g[y0][:,x0];b=g[y0][:,x1];c=g[y1][:,x0];d=g[y1][:,x1]
    top=a+(b-a)*fx[None,:];bot=c+(d-c)*fx[None,:]
    return top+(bot-top)*fy[:,None]-.5
def _fbm(np,rng,s,gx,gy,octaves=4):
    out=0;amp=1;tot=0
    for _ in range(octaves):
        out=out+amp*_noise(np,rng,s,gx,gy);tot+=amp;amp*=.5;gx*=2;gy*=2
    return out/tot
def surface_images(key,kind,swatch):
    img=bpy.data.images.get('Texture_'+key);nrm=bpy.data.images.get('Normal_'+key)
    if img and nrm:return img,nrm
    import numpy as np
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256(key.encode()).digest()[:4],'big'))
    s=1024 if kind=='wood' or (kind=='brushed' and BRUSH_LINES) else 256;y,x=np.mgrid[:s,:s];u=x/s;v=y/s
    if kind=='wood':
        # Flat-sawn board: growth rings are contours of the distance to two virtual log piths lying under the
        # board. Where the cut passes close to a pith the rings open into cathedral arches; further away they
        # run as long, slightly wavy lines. Everything is periodic over the tile, which covers T/GRAIN_STRETCH m
        # along the grain (u) and T m across it (v); pores and colour streaks run along the grain.
        T=bake_tile(key,kind);Lx,Ly=T/GRAIN_STRETCH,T;X=u*Lx;Y=v*Ly;sp=float(rng.uniform(.0032,.0048))
        r=None
        for c,d0,ph in ((rng.uniform(.15,.35),rng.uniform(.012,.03),rng.uniform(0,6.3)),(rng.uniform(.62,.85),rng.uniform(.02,.045),rng.uniform(0,6.3))):
            d=d0+.020*(1+np.sin(2*math.pi*u+ph))+.008*(1+np.sin(4*math.pi*u+2*ph))+.006*_fbm(np,rng,s,2,1,2)*2
            yy=(Ly/math.pi)*np.sin(math.pi*(v-c-.03*np.sin(2*math.pi*u+ph*1.7)))
            rk=np.sqrt(yy**2+d**2);r=rk if r is None else -sp*7*np.log(np.exp(-r/(sp*7))+np.exp(-rk/(sp*7)))
        r=r+sp*(1.6*_fbm(np,rng,s,3,4,3)+.35*_fbm(np,rng,s,8,40,2))
        ring=r/sp;ring=ring+.6*np.sin(ring/3.7);phase=ring%1
        vary=.55+.9*(_fbm(np,rng,s,2,6,2)+.5)
        late=vary*(.75*np.exp(-((phase-.80)**2)/.0016)+.35*np.exp(-((phase-.70)**2)/.02))
        streak=_fbm(np,rng,s,2,48,3);tone=_fbm(np,rng,s,1,3,2)
        pore=np.clip(-_noise(np,rng,s,96,640)-.28,0,None)*4
        height=-late+.35*streak-.9*pore
        shade=1-.16*late+.07*streak+.07*tone-.10*pore
    elif kind=='weave':
        # Heathered woven upholstery: random yarn tones per thread (no periodic grid), slubs along the yarn.
        weft=_noise(np,rng,s,5,s//2);warp=_noise(np,rng,s,s//2,5);slub=_fbm(np,rng,s,3,48,3)
        heather=.55*weft+.45*warp;height=heather+.6*slub
        shade=1+.065*heather+.03*slub+.03*_fbm(np,rng,s,2,2,2)
    elif kind=='brushed' and BRUSH_LINES:
        lines=.6*_noise(np,rng,s,3,s//3)+.4*_noise(np,rng,s,5,s//8);cloud=_fbm(np,rng,s,2,3,3)
        height=lines;shade=1+.16*lines+.10*cloud
    elif kind=='brushed' and not LEGACY_SURFACE:
        # Fine isotropic satin finish: no directional lines (they tile into visible bands) and flat colour.
        height=rng.standard_normal((s,s));shade=np.ones((s,s))
    elif kind=='brushed':
        lines=.7*_noise(np,rng,s,4,s)+.3*_noise(np,rng,s,2,s//4)
        height=lines;shade=1+.012*_fbm(np,rng,s,2,2,2)  # colour stays flat: line patterns in albedo make the denoiser streak
    elif kind=='leather':
        cells=np.abs(_fbm(np,rng,s,24,24,3));height=-cells+.3*_fbm(np,rng,s,64,64,2)
        shade=1-.10*cells+.04*_fbm(np,rng,s,3,3,2)
    elif kind=='stone':
        f=_fbm(np,rng,s,6,6,5);vein=np.exp(-40*np.abs(_fbm(np,rng,s,3,3,4)))
        fleck=rng.standard_normal((s,s));height=f+.2*fleck;shade=1+(1.8 if PHOTO_SURFACE else 1)*(.08*f-.06*vein+.035*fleck)
    elif not LEGACY_SURFACE:
        # Moulded plastic / powder coat: only a fine orange-peel micro texture, no low-frequency mottling.
        height=rng.standard_normal((s,s));shade=np.ones((s,s))
    else:
        f=_fbm(np,rng,s,32,32,3);fleck=rng.standard_normal((s,s));height=f+.08*fleck
        shade=1+.02*f+.01*fleck+.03*_fbm(np,rng,s,2,2,2)
    base=np.array([int(swatch[i:i+2],16)/255 for i in (0,2,4)])
    lum=float(base@np.array([.2126,.7152,.0722]));lift=.30*max(0.,.45-lum)  # dark finishes need additive variation to read
    tex=np.ones((s,s,4),np.float32);tex[:,:,:3]=np.clip(base[None,None,:]*shade[:,:,None]+lift*(shade[:,:,None]-1)*4,0,1)
    img=bpy.data.images.new('Texture_'+key,width=s,height=s,alpha=False);img.pixels.foreach_set(tex.ravel());img.pack()
    h=(height-height.mean())/(height.std()+1e-6);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
    k=.35;n=np.stack([-dx*k,-dy*k,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    nt=np.ones((s,s,4),np.float32);nt[:,:,:3]=n*.5+.5
    nrm=bpy.data.images.new('Normal_'+key,width=s,height=s,alpha=False,is_data=True);nrm.pixels.foreach_set(nt.ravel());nrm.pack()
    return img,nrm
def tune(objects,prefix,**inputs):
    """Set Principled inputs on the material of the parts whose name starts with prefix (per-item finish)."""
    for ob in objects:
        if ob.name.startswith(prefix):
            mat=ob.data.materials[0];shader=mat.node_tree.nodes.get('Principled BSDF')
            for key,value in inputs.items():shader.inputs[key].default_value=value
            if 'Alpha' in inputs:mat.diffuse_color=(*mat.diffuse_color[:3],inputs['Alpha'])
def clear_glazing(objects,prefix,alpha=.10,body=(.36,.43,.42,1)):
    """Low-iron display glazing: thin, colourless and nearly free of haze, with a faint surface reflection."""
    # A mid-tone body keeps the lit, alpha-blended pane from veiling what stands behind it.
    tune(objects,prefix,**{'Base Color':body,'Alpha':alpha,'Roughness':0.,'IOR':1.45,'Transmission Weight':0.})
SHEETS={}  # part name -> sheet() arguments; runtime repeats the projection on the bevelled mesh (byte-stable UVs)
def sheet(ob,along,across,u0=0.,v0=0.,mirror=False):
    """Lay one continuous veneer sheet on a wooden part: metres covered by the tile along/across the grain, start as tile fraction."""
    # The knotted band of the light veneer map lies at v .65-.88; v0=.885 with a face up to .76*across wide stays in the
    # straight grain, and a face no wider than `across` shows every figure once.
    SHEETS[ob.name]=(along,across,u0,v0,mirror);tile=bake_tile(ob.data.materials[0].name,'wood');me=ob.data
    lo=[min(v.co[j] for v in me.vertices) for j in range(3)];ext=[max(v.co[j] for v in me.vertices)-lo[j] for j in range(3)]
    data=me.uv_layers['authored_m'].data
    for poly in me.polygons:
        axis=max(range(3),key=lambda j:abs(poly.normal[j]));ax,ay=((1,2),(0,2),(0,1))[axis]
        if ext[ay]>ext[ax]:ax,ay=ay,ax
        for i in poly.loop_indices:
            q=me.vertices[me.loops[i].vertex_index].co;s=q[ay]-lo[ay]
            if mirror:s=ext[ay]-s
            data[i].uv=(((q[ax]-lo[ax])/along+u0)*tile,(s/across+v0)*tile)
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
    metal=any(t in lower for t in ('steel','steel','metal','stainless','alum','chrome','iron','brass','copper','bronze','zinc','silver','mirror','nickel','anodiz'))
    glass=any(t in lower for t in ('glass','crystal')) and not any(t in lower for t in ('opaque','opal'))
    warm=any(t in lower for t in ('emiss','glow','diffuser','lit_led','ember','warm_led','light_'))
    rough=.24 if glass or 'chrome' in lower or 'mirror' in lower else .34 if metal else .75 if any(t in lower for t in ('wood','walnut','oak','linen','fabric','rubber','leaf','stone','soil','cotton')) else .49
    rough=settings.get('roughness',{'dark_cast':.70,'brushed_steel':.38,'satin_steel':.28}.get(lower,rough))
    mat=bpy.data.materials.new(key);mat.diffuse_color=(*tint,.40 if glass else 1);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*tint,1);p.inputs['Metallic'].default_value=.78 if metal else 0
    p.inputs['Roughness'].default_value=rough
    if glass:
        frosted=any(t in lower for t in ('frost','satin','etched','matte'))
        tinted=any(t in lower for t in ('smoke','dark','bronze','tint'))
        p.inputs['Roughness'].default_value=settings.get('roughness',.30 if frosted else .04)
        p.inputs['Alpha'].default_value=.70 if frosted else .62 if tinted else .30
        p.inputs['Transmission Weight'].default_value=.95
        if hasattr(mat,'surface_render_method'):mat.surface_render_method='DITHERED'
    if warm:p.inputs['Emission Color'].default_value=(*tint,1);p.inputs['Emission Strength'].default_value=.22
    # Portable patterned surfaces are generated locally (seeded by the material key) and embedded by the
    # glTF exporter: a base-colour map plus a matching tangent-space normal map, so no material reads as
    # a flat uniform fill. Glass and emitters stay plain.
    screen=any(t in lower for t in ('display','screen','monitor','lcd','whiteboard','acrylic','mirror','chrome'))
    if screen and 'roughness' not in settings and not metal:p.inputs['Roughness'].default_value=.12
    kind=None if glass or warm or screen else surface_kind(lower,metal)
    mat['g04_kind']=kind or ''
    if kind:
        if kind in KIND_ROUGHNESS and 'roughness' not in settings and lower not in ('rubber',):rough=KIND_ROUGHNESS[kind]
        if lower=='rubber' or 'rubber' in tokens:rough=.86
        if kind=='brushed':rough=max(rough,.36)
        if kind=='weave':p.inputs['Sheen Weight'].default_value=.12;p.inputs['Sheen Roughness'].default_value=.85
        p.inputs['Roughness'].default_value=rough
        photo=photo_map(lower,kind)
        if photo:
            mat['g04_photo']=photo;mat['interior_seamless_tile']=True  # exporter must not cross-fade a map that already wraps
            img,nrm=photo_images(key,photo,swatch)
        else:img,nrm=surface_images(key,kind,swatch)
        tile=mat.node_tree.nodes.new('ShaderNodeTexNoise');tile.label='bake tile size';tile.inputs['Scale'].default_value=300/bake_tile(key,kind)
        node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=img;mat.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
        nn=mat.node_tree.nodes.new('ShaderNodeTexImage');nn.image=nrm;nrm.colorspace_settings.name='Non-Color'
        nm=mat.node_tree.nodes.new('ShaderNodeNormalMap');dark=sum(tint)/3<.06
        nm.inputs['Strength'].default_value=(NORMAL_STRENGTH[kind] if LEGACY_SURFACE or kind not in ('grain','brushed') else .03)*(1.6 if dark else 1)  # dark finishes read through their sheen
        if photo:nm.inputs['Strength'].default_value=.85 if RICH_VINYL and photo=='vinyl' else PHOTO_NORMAL[photo]
        mat.node_tree.links.new(nn.outputs['Color'],nm.inputs['Color']);mat.node_tree.links.new(nm.outputs['Normal'],p.inputs['Normal'])
    return mat

UV_PER_M=1.6
class Builder:
    def __init__(self,dims,params):
        self.dims=dims;self.scale=[v/100 for v in dims];self.params=params;self.objects=[];self.lights=[];self.uv_frames={}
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
        material=make_material(mat);m.materials.append(material)
        if smooth:
            for poly in m.polygons:poly.use_smooth=True
        # Metre UVs in the layer the exporter honours ('authored_m'): U follows the part's longer face axis.
        # Wood is compressed along the grain so one baked tile spans ~1.7 m of board. Each part gets its own
        # offset, small scale jitter and grain sign (seeded by name AND build order).
        uv=m.uv_layers.new(name='authored_m')
        ext=[max(c[j] for c in verts)-min(c[j] for c in verts) for j in range(3)] if verts else [1,1,1]
        seed=hashlib.sha256(f'{name}#{len(self.objects)}'.encode()).digest();off=(seed[0]/255*3.7,seed[1]/255*3.7)
        k=.92+.16*seed[2]/255;flip=-1 if seed[3]&1 else 1;su=GRAIN_STRETCH if material.get('g04_kind')=='wood' else 1;sv=1
        photo=material.get('g04_photo')
        if photo:
            tile=bake_tile(str(mat),material['g04_kind']);su,sv=(tile/c for c in (CRISP_COVER if CRISP_WOOD and photo.startswith('wood') else PHOTO_COVER[photo]))
            off=(seed[0]/255*tile,seed[1]/255*tile)
        long_axis=max(range(3),key=lambda j:ext[j]);solid=bool(photo) and photo.startswith('wood')
        for poly in m.polygons:
            normal=poly.normal;axis=max(range(3),key=lambda j:abs(normal[j]))
            ax,ay=((1,2),(0,2),(0,1))[axis]
            if ext[ay]>ext[ax]:ax,ay=ay,ax
            # Sawn end of a board: ring lines across the thickness instead of stretched long grain.
            eu=.04 if solid and axis==long_axis and ext[axis]>2.5*ext[ax] and not (CRISP_WOOD and ext[ay]>.12) else 1  # a broad end is a veneered panel
            for i in poly.loop_indices:
                xyz=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(flip*xyz[ax]*k*su*eu+off[0],xyz[ay]*k*sv+off[1])
        obj=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(obj);self.objects.append(obj)
        self.uv_frames[obj.name]=(ext,flip,k,su,sv,off)
        return obj
    def reproject(self,name,mesh):
        """Metre UVs of a frozen mesh straight from its vertex positions, in the frame create() used.

        The bevel modifier interpolates UVs on curved upholstery with last-bit differences from run to run;
        positions are stable, so projecting after the bevel makes the export byte-reproducible."""
        # The bevel pinches the wedge's end corners into coincident points: weld them so no zero-area triangle is exported.
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=2e-5);bm.to_mesh(mesh);bm.free();mesh.update()
        ext,flip,k,su,sv,off=self.uv_frames[name];data=mesh.uv_layers['authored_m'].data
        for poly in mesh.polygons:
            axis=max(range(3),key=lambda j:abs(poly.normal[j]));ax,ay=((1,2),(0,2),(0,1))[axis]
            if ext[ay]>ext[ax]:ax,ay=ay,ax
            for i in poly.loop_indices:
                q=mesh.vertices[mesh.loops[i].vertex_index].co;data[i].uv=(flip*q[ax]*k*su+off[0],q[ay]*k*sv+off[1])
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
        seg=24
        for end in (p1,p2):
            for j in range(seg):
                a=2*math.pi*j/seg;verts.append(tuple(end+math.cos(a)*basis+math.sin(a)*other))
        faces=[tuple(reversed(range(seg))),tuple(range(seg,seg*2))]+[(j,(j+1)%seg,(j+1)%seg+seg,j+seg) for j in range(seg)]
        return self.create(name,verts,faces,mat,True)
