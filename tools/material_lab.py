"""Interior task12 deterministic EEVEE material lab. No external textures or shared output writes.
Blender -b -t 1 --python tools/material_lab.py -- --mode closeup|form|probe [--family F --form X]
"""
import argparse
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bpy
from mathutils import Vector
from interior_engine.materials.pbr import create
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.tableware import build_glass, cup_with_handle

OUTPUT = ROOT / "output" / "task12"


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def lab_mat(name, rgb, rough=.72, metallic=0.0):
    m = bpy.data.materials.new("Task12Lab/" + name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    return m


def box(name, loc, dims, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = "TASK12_LAB_" + name
    ob.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    if bevel:
        b = ob.modifiers.new("rounded", "BEVEL")
        b.width = bevel
        b.segments = 3
        ob.modifiers.new("weighted", "WEIGHTED_NORMAL")
    return ob


def cyl(name, loc, r, depth, material, bevel=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=depth, location=loc)
    ob = bpy.context.object
    ob.name = "TASK12_LAB_" + name
    ob.data.materials.append(material)
    if bevel:
        mod = ob.modifiers.new("soft_rim", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        ob.modifiers.new("weighted", "WEIGHTED_NORMAL")
    for poly in ob.data.polygons:
        poly.use_smooth = True
    return ob


def environment(wall_y=1.25, floor_z=0.0, extent=3.4):
    cream = create("wall_paint")
    floor = lab_mat("floor", (.57, .48, .36))
    sage = lab_mat("sage", (.31, .38, .29))
    rust = lab_mat("rust", (.57, .25, .17))
    ivory = lab_mat("ivory", (.91, .85, .73))
    charcoal = lab_mat("charcoal", (.12, .16, .17))
    box("floor", (0, 0, floor_z-.04), (extent*2, extent*2, .08), floor)
    box("backwall", (0, wall_y+.03, floor_z+2.0), (extent*2, .06, 4), cream)
    box("sidewall", (-extent+.03, 0, floor_z+2.0), (.06, extent*2, 4), cream)
    # Off-white, sage, rust, dark repeat targets. Visible through glass and in mirrors.
    bw = max(.18, min(.38, extent*.14))
    for i, mat in enumerate((sage, ivory, rust, charcoal, ivory, sage)):
        x = (i-2.5)*bw
        box("backstripe_%02d" % i, (x, wall_y-.018, floor_z+1.2),
            (bw*.95, .025, .85 if i%2 else 1.08), mat, .006)
    for i in range(5):
        box("checker_%d" % i, (-extent+.65+i*.18, wall_y-.06,
                             floor_z+.40), (.14, .035, .14), (rust if i%2 else ivory))
    return {"sage": sage, "rust": rust, "ivory": ivory, "charcoal": charcoal}


def lights(camera, target, samples=64):
    sc = bpy.context.scene
    engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_percentage = 100
    sc.camera = camera
    aim(camera, target)
    world = sc.world or bpy.data.worlds.new("TASK12_WORLD")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.76, .81, .91, 1)
    bg.inputs["Strength"].default_value = .8
    if hasattr(sc, "eevee"):
        ee = sc.eevee
        if hasattr(ee, "taa_render_samples"):
            ee.taa_render_samples = samples
        if hasattr(ee, "use_raytracing"):
            ee.use_raytracing = True
        if hasattr(ee, "ray_tracing_method"):
            ee.ray_tracing_method = "SCREEN"
        if hasattr(ee,"ray_tracing_options"):
            ee.ray_tracing_options.screen_trace_quality = 1.0
            ee.ray_tracing_options.screen_trace_thickness = .20
        if hasattr(ee, "ray_tracing_options") and hasattr(ee.ray_tracing_options, "resolution_scale"):
            try:
                ee.ray_tracing_options.resolution_scale = "1"
            except Exception:
                pass
    bpy.ops.object.light_add(type="AREA", location=(-1.6, -2.0, 4.0))
    key = bpy.context.object
    key.name = "TASK12_KEY"
    key.data.energy = 750
    key.data.shape = "DISK"
    key.data.size = 3.0
    aim(key, target)
    bpy.ops.object.light_add(type="AREA", location=(2.6, 1.7, 3.1))
    fill = bpy.context.object
    fill.name = "TASK12_FILL"
    fill.data.energy = 270
    fill.data.shape = "DISK"
    fill.data.size = 3.6
    aim(fill, target)


def setup_closeup():
    environment(1.12, 0, 2.7)
    # Large rounded light-oak dining table with visible edges and wood direction.
    box("wood_table", (0, -.1, .72), (1.85, 1.02, .09), create("oak"), .007)
    box("table_plinth", (0, -.12, .38), (.13, .14, .60), create("walnut"), .005)
    # Linen drape: actual geometry folds with sub-centimetre height changes, not bump-only.
    v = []
    f = []
    Nx, Ny = 46, 34
    for iy in range(Ny+1):
        for ix in range(Nx+1):
            u, t = ix/Nx, iy/Ny
            x = -.88 + .72*u
            y = -.58 + .68*t
            z = .778 + .006*math.sin(12*math.pi*u)*(.25+.75*t)
            if iy < 6:
                z -= (1-iy/6)**2 * .027
            v.append((x, y, z))
    for iy in range(Ny):
        for ix in range(Nx):
            a = iy*(Nx+1)+ix
            f.append((a, a+1, a+Nx+2, a+Nx+1))
    me = bpy.data.meshes.new("TASK12_LINEN_MESH")
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new("TASK12_LAB_real_linen", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(create("linen"))
    sol = ob.modifiers.new("cloth_thickness", "SOLIDIFY")
    sol.thickness = .0018
    for face in me.polygons:
        face.use_smooth = True
    parent = root("TASK12_CUP")
    cup_with_handle(parent, "ceramic", 4.6, 9.0, "ceramic", -6, -.12*100, 77.2)
    parent2 = root("TASK12_GLASS")
    build_glass(parent2, "clear_glass", "tumbler", 1.25, 3, .20, 26, -10, 77.2)
    # A physically sized striped object behind the drinking glass proves refraction.
    for k,shade in enumerate(((.24,.31,.20),(.55,.22,.13),(.14,.18,.21),(.83,.79,.67),(.26,.37,.23))):
        box("glass_chart_%d"%k,(.26+(k-2)*.032,.27,.86),(.03,.018,.22),lab_mat("glass_chart_%d"%k,shade))
    cyl("brass_lamp_base", (.69, .18, .803), .115, .06, create("brass"), .005)
    cyl("brass_lamp_stem", (.69, .18, 1.05), .011, .48, create("brass"), .001)
    # Geometry in front of the wall produces recognizable transmitted/reflected colored cues.
    bpy.ops.object.camera_add(location=(1.25, -2.02, 1.42))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1.62  # include the brass fixture and all five ref_08 materials
    lights(camera, (0, -.02, .90))
    bpy.context.scene.view_settings.exposure = -1.20
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1600, 920


def setup_form(family, form):
    ob, record = registry.generate(family, form, {})
    b = record["bbox_cm"]
    minimum = [x / 100 for x in b["min"]]
    maximum = [x / 100 for x in b["max"]]
    center = [(a+c)/2 for a,c in zip(minimum,maximum)]
    size = [(c-a) for a,c in zip(minimum,maximum)]
    is_mirror = (family=="mirror")
    if is_mirror:
        ob.location.z += 1.4-center[2]
        center[2] = 1.4
        minimum[2] += ob.location.z
        maximum[2] += ob.location.z
    span = max(2.5, max(size[0],size[1]) * 2.25)
    wall_y = max(1.15, maximum[1]+.60)
    env = environment(wall_y, min(0,minimum[2]), span)
    if family=="tableware" and form=="glass":
        # Stripe chart a few centimetres beyond the cup, at cup height.
        for k,shade in enumerate(((.28,.36,.25),(.55,.20,.13),(.18,.21,.25),(.86,.80,.63),(.27,.36,.28))):
            box("cup_chart_%d"%k,((k-2)*.034,maximum[1]+.19,.075),(.032,.014,.20),lab_mat("cup_chart_%d"%k,shade))
    if is_mirror:
        # Reflectable cards sit between camera and the mirror, deliberately outside center.
        box("reflection_sage", (-.85, -1.05, 1.43), (.38,.16,.78), env["sage"], .02)
        box("reflection_rust", (.95, -.68, 1.72), (.31,.15,.54), env["rust"], .02)
        box("reflection_cream", (.02, -1.95, 2.35), (.35,.12,.30), env["ivory"], .02)
    bpy.ops.object.camera_add(location=(max(1.4,span*.42), -span*.95, center[2]+max(.8,span*.33)))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(.23, max(size[0],size[1]*.80,size[2]*1.1)*1.65)
    if family=="tableware" and form=="glass":
        camera.location=(.22,-.47,center[2]+.18)
        camera.data.ortho_scale=.245
    lights(camera, center)
    bpy.context.scene.view_settings.exposure = -.5
    sc = bpy.context.scene
    sc.render.resolution_x,sc.render.resolution_y = 820,760
    return record



def setup_detail(material):
    """Fixed 28cm macro stage: material fills >=half image, with real background/lighting."""
    sc=bpy.context.scene
    environment(.50, 0.0, 1.0)
    center=(0,0,.18)
    if material=="glass":
        # High-contrast target 16 cm behind the glass; optical displacement must be visible.
        glassroot=root("TASK12_DETAIL_GLASS")
        build_glass(glassroot,"test_tumbler","tumbler",1.30,3.0,0,0,0,0)
        for i,col in enumerate(("#B86F50","#89947B","#E5E6DC","#292C30","#E5E6DC")):
            bar=lab_mat("glass_target_%d"%i,tuple(rgba01(col)))
            box("refraction_target_%d"%i,((i-2)*.032,.20,.09),(.030,.018,.19),bar,.001)
        center=(0,0,.09)
    elif material=="mirror":
        box("detail_mirror",(0,.12,.16),(.27,.014,.29),create("mirror"),.002)
        box("detail_reflect_a",(-.16,-.91,.24),(.18,.040,.33),lab_mat("reflect_sage",(.20,.58,.25)))
        box("detail_reflect_b",(.18,-1.02,.17),(.19,.040,.27),lab_mat("reflect_clay",(.79,.24,.10)))
        box("detail_reflect_c",(0,-1.10,.37),(.11,.040,.13),lab_mat("reflect_cream",(.92,.87,.69)))
        center=(0,.13,.16)
    else:
        mat=create(material)
        box("detail_%s"%material,(0,0,.16),(.30,.22,.033),mat,.003)
        center=(0,0,.16)
    bpy.ops.object.camera_add(location=((.015,-.61,.17) if material=="mirror" else (.16,-.51,.37)) if material!="glass" else (.035,-.56,.16))
    camera=bpy.context.object;camera.data.type="ORTHO"
    camera.data.ortho_scale=(.42 if material=="mirror" else .34) if material!="glass" else .23
    lights(camera,center,96)
    sc.view_settings.exposure = (-1.15 if material=="glass" else -2.1)
    # Retain highlight definition, but avoid washing out fine woven thread details.
    if material in ("linen","sofa_fabric","oak","walnut","brass"):
        bpy.data.objects["TASK12_KEY"].data.energy=320
        bpy.data.objects["TASK12_FILL"].data.energy=125
    # Small strip softbox highlights define rims and brushed-metal stretched glints.
    bpy.ops.object.light_add(type="AREA",location=(-.20,-.21,.47))
    strip=bpy.context.object;strip.name="TASK12_STRIP"
    strip.data.shape="RECTANGLE";strip.data.size=.055;strip.data.size_y=.38
    strip.data.energy=55;aim(strip,center)
    sc.render.resolution_x=1100;sc.render.resolution_y=960


def rgba01(value):
    s=value.lstrip("#")
    return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["probe","closeup","form","detail"], default="closeup")
    parser.add_argument("--family")
    parser.add_argument("--material")
    parser.add_argument("--form")
    parser.add_argument("--out")
    a = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if a.mode == "probe":
        m = bpy.data.materials.new("TASK12_PROBE")
        print("TASK12_EEVEE_PROBE", json.dumps({
            "engine":list(bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()),
            "eevee_properties":[p.identifier for p in bpy.context.scene.eevee.bl_rna.properties] if hasattr(bpy.context.scene,"eevee") else [],
            "surface_methods":list(m.bl_rna.properties["surface_render_method"].enum_items.keys()),
            "principled":[x.name for x in bpy.data.materials.new("TASK12_NODE_PROBE").node_tree.nodes] if False else [],
        }), flush=True)
        glass=create("glass")
        try:
            print("TASK12_MATERIAL_API",json.dumps({
                "material_props":[x.identifier for x in glass.bl_rna.properties if any(k in x.identifier for k in ("refraction","raytrace","surface","blend","thickness","transparent","backface"))],
                "glass_props":{x:repr(getattr(glass,x)) for x in ("surface_render_method","use_raytrace_refraction","refraction_depth","use_transparency_overlap") if hasattr(glass,x)},
                "ray_props":[x.identifier for x in bpy.context.scene.eevee.ray_tracing_options.bl_rna.properties],
                "ray_method":list(bpy.context.scene.eevee.bl_rna.properties["ray_tracing_method"].enum_items.keys()),
                "principled_inputs":[x.name for x in glass.node_tree.nodes.get("Principled BSDF").inputs]
            }),flush=True)
        except Exception as e:print("TASK12_PROBE_ERROR",repr(e))
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = pathlib.Path(a.out).resolve() if a.out else (OUTPUT / ("material_closeup.png" if a.mode=="closeup" else ("details/"+a.material+".png" if a.mode=="detail" else a.family+"_"+a.form+".png")))
    if OUTPUT.resolve() not in path.parents:
        raise ValueError("task12 output only: "+str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    record = None
    if a.mode == "closeup":
        setup_closeup()
    elif a.mode == "detail":
        if a.material not in ("glass","oak","walnut","linen","sofa_fabric","brass","mirror"):
            raise ValueError("Unknown detail material")
        setup_detail(a.material)
    else:
        if not (a.family and a.form):
            raise ValueError("--family/--form required")
        record = setup_form(a.family, a.form)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = str(path)
    print("TASK12_START_RENDER", str(path), flush=True)
    bpy.ops.render.render(write_still=True)
    print("TASK12_SUCCESS", json.dumps({"file":str(path),"bytes":path.stat().st_size,"family":a.family,"form":a.form}), flush=True)


if __name__ == "__main__":
    main()
