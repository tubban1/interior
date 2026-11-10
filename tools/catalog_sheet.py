"""Each form is a column; small/default/large param variants are rows. Generic for every family
(no per-family constants). Blender built-in Workbench only."""
import argparse,pathlib,sys,json
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
import bpy
from mathutils import Vector
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root,cube
from interior_engine.materials.pbr import create
from interior_engine.render.studio import aim,render

def text_at(body,x,y,z,size=.21):
    font=bpy.data.curves.new("catalog_text","FONT");font.body=body;font.size=size
    font.align_x="CENTER";font.extrude=0
    ob=bpy.data.objects.new("CAPTION_"+body[:22],font);bpy.context.collection.objects.link(ob)
    ob.location=(x,y,z);font.materials.append(create("dark_wood"))

def variants(spec):
    """Row 0 = small, row 1 = defaults, row 2 = large. Generic for every family:
    numeric params go to 14% / default / 88% of their range; each enum param shows the
    first non-default value, the default, then the last non-default value."""
    forms=[]
    for row in range(3):
        p={}
        for key,v in spec["params"].items():
            value=v["default"]
            if "minimum" in v and "maximum" in v and row!=1:
                frac=.14 if row==0 else .88
                value=v["minimum"]+(v["maximum"]-v["minimum"])*frac
                value=int(round(value)) if v["type"]=="integer" else round(value,1)
            if "enum" in v and row!=1:
                others=[e for e in v["enum"] if e!=v["default"]] or [v["default"]]
                value=others[0 if row==0 else -1]
            p[key]=value
        forms.append(p)
    return forms

def label_params(spec):
    """Params shown in each cell: spec['catalog_label_params'] if declared, else first 3 numeric + first enum."""
    if spec.get("catalog_label_params"):return list(spec["catalog_label_params"])
    params=spec["params"]
    nums=[k for k,v in params.items() if v["type"] in ("number","integer") and "enum" not in v][:3]
    enums=[k for k,v in params.items() if "enum" in v][:1]
    return nums+enums

def fmt(value):
    return ("%.0f"%value) if isinstance(value,(int,float)) and not isinstance(value,bool) else str(value)

def cell_lines(spec,p):
    names=label_params(spec);params=spec["params"]
    nums=[k for k in names if "enum" not in params[k]];enums=[k for k in names if "enum" in params[k]]
    first="  ".join("%s %s"%(k,fmt(p[k])) for k in nums)
    second="  ".join("%s: %s"%(k,fmt(p[k])) for k in enums)
    return first,second

def family_pitch(specs):
    """Grid pitch (m) from the largest default footprint in the family, so no per-family constants."""
    foot=max(max(s["metadata"]["bbox_cm"]["size"][0],s["metadata"]["bbox_cm"]["size"][1],s["metadata"]["bbox_cm"]["size"][2]*1.2) for s in specs)/100
    # margin / row floor scale down for small objects (decor); unchanged for foot >= 0.54 m
    pitch_x=foot*1.3+min(.8,foot*1.5)
    # projected screen height of the deepest/tallest default (camera looks ~37 deg down from -Y)
    proj=max(s["metadata"]["bbox_cm"]["size"][1]*.8+s["metadata"]["bbox_cm"]["size"][2]*.6 for s in specs)/100
    return pitch_x,max(pitch_x,min(2.0,pitch_x*1.6),proj*1.7)

def fit(size,text,pitch_x):
    """Shrink a caption so it stays inside its cell (approx. glyph width 0.56 * size)."""
    return min(size,pitch_x*.90/(max(1,len(text))*.56))

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    a=argparse.ArgumentParser();a.add_argument("--family",required=True)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    opts=a.parse_args(args);family=opts.family
    specs=registry.list_items(family)
    if not specs:raise ValueError("No family "+family)
    cols=len(specs)
    pitch_x,pitch_y=family_pitch(specs)
    title_size=pitch_x*.068;label_size=pitch_x*.040;enum_size=pitch_x*.040
    for ci,spec in enumerate(specs):
        cx=(ci-(cols-1)/2)*pitch_x
        text_at(spec["form"],cx,pitch_y*1.57,.03,title_size)
        for row,p in enumerate(variants(spec)):
            cy=(1-row)*pitch_y
            obj,info=registry.generate(family,spec["form"],p)
            obj.name="CATALOG_"+spec["form"]+"_v"+str(row+1)
            # Ortho camera looks down ~37 deg from -Y: tall items project upward, so shift them back by ~.35*height.
            h=spec["metadata"]["bbox_cm"]["size"][2]/100
            # Ceiling-mounted items hang below their origin: lift them so their lowest point is on the stage.
            lift=max(0.0,-info["bbox_cm"]["min"][2]/100)
            obj.location=(cx,cy+pitch_y*.08-.35*h,lift)
            obj.rotation_euler[2]=.20
            first,second=cell_lines(spec,p)
            first="V%d | %s"%(row+1,first)
            text_at(first,cx,cy-pitch_y*.32,.06,fit(label_size,first,pitch_x))
            if second:text_at(second,cx,cy-pitch_y*.42,.06,fit(enum_size,second,pitch_x))
            print("VARIANT",spec["form"],row+1,json.dumps(p,sort_keys=True))
    text_at(family.upper(),0,pitch_y*1.57+title_size*1.9,.03,title_size*1.2)
    stage=root("CATALOG_STAGE")
    cube(stage,"background",(cols*pitch_x*100+20,pitch_y*335,3),(0,0,-2),"wall_paint",0)
    for ci in range(cols):
        cx=(ci-(cols-1)/2)*pitch_x
        for row in range(3):
            cy=(1-row)*pitch_y
            cube(stage,"tile_%d_%d"%(ci,row),(pitch_x*100-13,pitch_y*100-20,1),(cx*100,cy*100,-.3),"linen",0)
    bpy.ops.object.camera_add(location=(0,-pitch_y*3.5,pitch_y*4.6))
    cam=bpy.context.object;cam.data.type="ORTHO"
    resx=max(1000,cols*500);resy=1600
    ortho=pitch_y*3.6
    if resx>resy:ortho=max(ortho*resx/resy,cols*pitch_x*1.06)
    cam.data.ortho_scale=ortho
    aim(cam,(0,0,0));bpy.context.scene.camera=cam
    sc=bpy.context.scene;sc.render.engine="BLENDER_WORKBENCH"
    sc.render.resolution_x=resx;sc.render.resolution_y=resy;sc.render.resolution_percentage=100
    sc.display.shading.light="STUDIO";sc.display.shading.color_type="MATERIAL"
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type="BOTH";sc.display.shading.background_type="WORLD"
    sc.world.color=(.67,.65,.61)
    sc.view_settings.view_transform="Standard"
    out=BASE/"output"/"catalog";out.mkdir(parents=True,exist_ok=True)
    render(out/(family+".png"))
    print("CATALOG_RESULT",out/(family+".png"))
if __name__=="__main__":main()
