"""B2 deterministic EEVEE lighting and architectural cameras.

Public ctx is in centimetres.  All Blender coordinates are in metres.
This module deliberately does not change studio.py or other existing render paths.
"""
import math
import bpy
from mathutils import Vector

PREFIX = "B2_"
PRESETS = {
    "morning": {"window_w": 420.0, "sun_w": 1.4, "sun_k": 4400,
                "window_k": 4900, "world": .37, "room": .09, "exposure": .15},
    "daylight": {"window_w": 550.0, "sun_w": 2.1, "sun_k": 5700,
                 "window_k": 5900, "world": .57, "room": .06, "exposure": .20},
    "evening": {"window_w": 115.0, "sun_w": .25, "sun_k": 4600,
                "window_k": 5800, "world": .18, "room": 1.0, "exposure": -.15},
    "night": {"window_w": 12.0, "sun_w": 0.0, "sun_k": 6500,
              "window_k": 6500, "world": .045, "room": 1.6, "exposure": -.27},
}
LAMP = {
    "floor": {"w": 180.0, "k": 2850, "size": .8, "type": "AREA"},
    "table": {"w": 95.0, "k": 2750, "size": .45, "type": "AREA"},
    "pendant": {"w": 230.0, "k": 2950, "size": .62, "type": "AREA"},
}
VIEWS = ("plan", "corner_wide", "eye_level")


def _bounds(ctx):
    a, b = ctx.get("bounds_cm", [[-200, -160, 0], [200, 160, 260]])
    lo = Vector(tuple(float(v) * .01 for v in a))
    hi = Vector(tuple(float(v) * .01 for v in b))
    if any(hi[i] <= lo[i] for i in (0, 1, 2)):
        raise ValueError("bounds_cm must have strictly increasing corners")
    return lo, hi


def _kelvin(k):
    # Deterministic blackbody -> linear RGB, plausible colour temperature.
    k = max(1000., min(10000., float(k))) / 100.
    if k <= 66:
        r = 255.
        g = 99.4708025861 * math.log(k) - 161.1195681661
        b = 0. if k <= 19 else 138.5177312231 * math.log(k - 10.) - 305.0447927307
    else:
        r = 329.698727446 * (k - 60.) ** (-.1332047592)
        g = 288.1221695283 * (k - 60.) ** (-.0755148492)
        b = 255.
    rgb = [min(255., max(0., v)) / 255. for v in (r, g, b)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in rgb)


def _aim(ob, target):
    v = Vector(target) - ob.location
    if v.length > 1e-6:
        ob.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()


def _light(name, kind, pos, target=None, energy=0., kelvin=5500., size=1., shadow=True):
    data = bpy.data.lights.new(PREFIX + name, kind)
    ob = bpy.data.objects.new(PREFIX + name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = tuple(pos)
    if target is not None:
        _aim(ob, target)
    data.energy = float(energy)
    data.color = _kelvin(kelvin)
    if kind == "AREA":
        data.shape = "DISK"
        data.size = float(size)
    if kind == "SUN":
        data.angle = .095
    if hasattr(data, "use_shadow"):
        data.use_shadow = bool(shadow)
    if hasattr(data, "shadow_resolution_scale"):
        data.shadow_resolution_scale = 0.5 if not shadow else 1.0
    return ob


def _world(preset):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("B2_World")
    # Per-scene world so existing studio World node trees cannot be mutated.
    world = bpy.data.worlds.new("B2_World_" + preset)
    sc.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    nodes.clear()
    links = world.node_tree.links
    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    tex = nodes.new("ShaderNodeTexCoord")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    grad = nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.interpolation = "EASE"
    # Cool sky / warmer horizon provides a procedurally reflected exterior.
    pal = {
        "morning": ((.17, .23, .35, 1), (.60, .42, .29, 1)),
        "daylight": ((.40, .53, .70, 1), (.77, .78, .73, 1)),
        "evening": ((.055, .085, .19, 1), (.28, .18, .14, 1)),
        "night": ((.015, .025, .075, 1), (.045, .055, .095, 1)),
    }
    grad.color_ramp.elements[0].position = .12
    grad.color_ramp.elements[0].color = pal[preset][1]
    grad.color_ramp.elements[1].position = .85
    grad.color_ramp.elements[1].color = pal[preset][0]
    remap = nodes.new("ShaderNodeMapRange")
    remap.inputs["From Min"].default_value = -1
    remap.inputs["From Max"].default_value = 1
    links.new(tex.outputs["Normal"], xyz.inputs["Vector"])
    links.new(xyz.outputs["Z"], remap.inputs["Value"])
    links.new(remap.outputs["Result"], grad.inputs["Fac"])
    links.new(grad.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = PRESETS[preset]["world"]
    links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def _configure_eevee(exposure):
    sc = bpy.context.scene
    available = sc.render.bl_rna.properties["engine"].enum_items.keys()
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = float(exposure)
    sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    eevee = getattr(sc, "eevee", None)
    options = {"engine": sc.render.engine, "color": "AgX / Medium High Contrast",
               "exposure": float(exposure), "raytracing": "unavailable"}
    if eevee is not None:
        if hasattr(eevee, "use_raytracing"):
            eevee.use_raytracing = True
            options["raytracing"] = bool(eevee.use_raytracing)
        if hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = 24
            options["samples"] = eevee.taa_render_samples
        if hasattr(eevee, "ray_tracing_method"):
            try:
                eevee.ray_tracing_method = "SCREEN"
                options["ray_tracing_method"] = eevee.ray_tracing_method
            except (TypeError, ValueError):
                pass
    return options


def _window_backdrops(ctx, preset):
    """Photo-only window reveal: trim + subtle exterior gradient, never exported.

    Room geometry/glass is generated by the Space engine; these B2_ objects
    exist strictly after GLB export and only when the caller opts into EEVEE.
    """
    from interior_engine.materials import pbr
    for ob in list(bpy.data.objects):
        if ob.name.startswith("B2_photo_"):
            bpy.data.objects.remove(ob, do_unlink=True)
    sky = bpy.data.materials.get("B2_photo_sky_" + preset)
    if sky is None:
        sky = bpy.data.materials.new("B2_photo_sky_" + preset)
        sky.use_nodes = True
        ns = sky.node_tree.nodes
        ns.clear()
        links = sky.node_tree.links
        pos=ns.new("ShaderNodeNewGeometry")
        sep=ns.new("ShaderNodeSeparateXYZ")
        ramp=ns.new("ShaderNodeValToRGB")
        mapping=ns.new("ShaderNodeMapRange")
        emission=ns.new("ShaderNodeEmission")
        out=ns.new("ShaderNodeOutputMaterial")
        colors={
            "morning": ((.19,.30,.46,1),(.47,.41,.33,1)),
            "daylight": ((.22,.41,.65,1),(.64,.71,.72,1)),
            "evening": ((.045,.085,.19,1),(.20,.20,.24,1)),
            "night": ((.010,.018,.04,1),(.03,.04,.065,1))}
        ramp.color_ramp.elements[0].position=0.03
        ramp.color_ramp.elements[0].color=colors[preset][1]
        ramp.color_ramp.elements[1].position=.96
        ramp.color_ramp.elements[1].color=colors[preset][0]
        mapping.inputs["From Min"].default_value=.2
        mapping.inputs["From Max"].default_value=3.5
        emission.inputs["Strength"].default_value=.65 if preset in ("morning","daylight") else .32
        links.new(pos.outputs["Position"],sep.inputs["Vector"])
        links.new(sep.outputs["Z"],mapping.inputs["Value"])
        links.new(mapping.outputs["Result"],ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"],emission.inputs["Color"])
        links.new(emission.outputs[0],out.inputs["Surface"])
    def quad(name, corners, mat):
        mesh=bpy.data.meshes.new(name+"_mesh")
        mesh.from_pydata(corners,[],[(0,1,2,3)])
        mesh.materials.append(mat)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(ob)
        if hasattr(ob,"visible_shadow"):
            ob.visible_shadow=False
        return ob
    wood=pbr.create("oak")
    # The Space generator uses a zero-thickness glass quad; in EEVEE this
    # picks up a clipped AREA-light specular oval instead of a sky reflection.
    # Suppress ONLY those architectural panes in photo renders, leaving glass
    # drinking vessels, mirrors, exported GLB, and Workbench unchanged.
    for ob in bpy.data.objects:
        if ob.name.startswith("opening_") and "_glass" in ob.name:
            ob.hide_render=True
    for i, win in enumerate(ctx.get("windows") or []):
        n=Vector((float(win["normal"][0]),float(win["normal"][1]),0))
        if n.length<.001:continue
        n.normalize()
        tangent=Vector((-n.y,n.x,0))
        p=Vector(tuple(float(v)*.01 for v in win["center_cm"]))
        width=float(win.get("width_cm",120))*.01
        height=float(win.get("height_cm",130))*.01
        # The exterior plane is deliberately farther away than the source glass.
        # It has non-white sky content and a finite, subtle exposure.
        origin=p+n*.60
        def point(u,v,orig):
            return tuple(orig+tangent*u+Vector((0,0,v)))
        # By default look through the opening to B2's procedural WORLD sky.
        # A flat exterior card looks like a poster when a cutaway camera moves.
        if ctx.get("photo_backdrop_plane", False):
            quad("B2_photo_sky_%02d"%i,[
                point(-width*.52,-height*.54,origin),
                point(width*.52,-height*.54,origin),
                point(width*.52,height*.54,origin),
                point(-width*.52,height*.54,origin)],sky)
        inside=p-n*.04
        def strip(suffix, coords):
            quad("B2_photo_frame_%02d_"%i+suffix,[point(x,y,inside) for x,y in coords],wood)
        trim=.035
        strip("left",[(-width/2-trim,-height/2-trim),(-width/2+trim,-height/2-trim),
                      (-width/2+trim,height/2+trim),(-width/2-trim,height/2+trim)])
        strip("right",[(width/2-trim,-height/2-trim),(width/2+trim,-height/2-trim),
                       (width/2+trim,height/2+trim),(width/2-trim,height/2+trim)])
        strip("top",[(-width/2,height/2-trim),(width/2,height/2-trim),
                     (width/2,height/2+trim),(-width/2,height/2+trim)])
        strip("bottom",[(-width/2,-height/2-trim),(width/2,-height/2-trim),
                        (width/2,-height/2+trim),(-width/2,-height/2+trim)])
    return len(ctx.get("windows") or [])


def apply_preset(preset: str, ctx: dict) -> dict:
    """Apply four deterministic lighting conditions. Return names and settings."""
    if preset not in PRESETS:
        raise ValueError("unknown lighting preset: " + str(preset))
    if not isinstance(ctx, dict):
        raise TypeError("ctx must be a dict")
    lo, hi = _bounds(ctx)
    for ob in list(bpy.data.objects):
        if ob.name.startswith(PREFIX) and ob.type == "LIGHT":
            bpy.data.objects.remove(ob, do_unlink=True)
    cfg = PRESETS[preset]
    render = _configure_eevee(cfg["exposure"])
    world = _world(preset)
    center = (lo + hi) / 2
    orient = math.radians(float(ctx.get("orientation_deg", 0.0)))
    # Solar azimuth in local world frame, rotated by room orientation.
    phase = {"morning": -65, "daylight": 30, "evening": 92, "night": 145}[preset]
    ang = orient + math.radians(phase)
    solar = Vector((math.sin(ang), math.cos(ang), 0))
    lights = []
    photo_windows = _window_backdrops(ctx, preset) if ctx.get("photo_windows", False) else 0
    windows = sorted(ctx.get("windows") or [], key=lambda x:
                     (tuple(x.get("center_cm", [])), tuple(x.get("normal", []))))
    for i, win in enumerate(windows):
        p = Vector(tuple(float(a) * .01 for a in win["center_cm"]))
        n = Vector((float(win["normal"][0]), float(win["normal"][1]), 0))
        if n.length < 1e-6:
            continue
        n.normalize()  # convention: window normal points out of the space
        width = max(.3, float(win.get("width_cm", 120)) * .01)
        height = max(.3, float(win.get("height_cm", 130)) * .01)
        facing = max(0.15, .5 + .5 * n.dot(solar))
        inside = p - n * 1.45
        inside.z = max(.18, lo.z + .3)
        o = _light("window_%02d" % i, "AREA", p + n * .22,
                   inside, cfg["window_w"] * facing * width / 1.4,
                   cfg["window_k"], max(width, height) * .62, True)
        if hasattr(o, "visible_camera"): o.visible_camera = False
        if hasattr(o, "visible_glossy"): o.visible_glossy = False
        lights.append(o.name)
    # A daytime solar disc creates sun-through-window floor patches.
    if cfg["sun_w"] and windows:
        valid = [w for w in windows if len(w.get("normal", [])) >= 2]
        if valid:
            n = Vector((float(valid[0]["normal"][0]), float(valid[0]["normal"][1]), 0))
            if n.length > 1e-6:
                n.normalize()
                o = _light("sun", "SUN", center + n * 3 + Vector((0, 0, 4)),
                           center - n * 1.5, cfg["sun_w"], cfg["sun_k"], shadow=True)
                lights.append(o.name)
    if not windows and preset in ("morning", "daylight"):
        o = _light("no_window_softbox", "AREA",
                   (center.x - 1.2, center.y - 1, hi.z + 1.0), center,
                   250, 5200, 3.0, False)
        lights.append(o.name)
    # Light source is placed at existing lamps, never randomly in the room.
    for i, lamp in enumerate(sorted(ctx.get("lamps") or [], key=lambda x: str(x.get("id", "")))):
        kind = str(lamp.get("kind", "table"))
        if kind not in LAMP:
            continue
        lc = LAMP[kind]
        p = Vector(tuple(float(v) * .01 for v in lamp["position_cm"]))
        # Point primarily downward; subtle warm pooling on adjacent walls.
        o = _light("lamp_%02d_%s" % (i, kind), lc["type"], p,
                   p + Vector((0, 0, -1.1)), lc["w"] * cfg["room"],
                   lc["k"], lc["size"], False)
        lights.append(o.name)
    # Photography-only bounce compensates for zero-GI previews of dark rooms.
    # This light is not a fixture and never enters exported scene geometry.
    if ctx.get("photo_windows",False) and preset in ("evening","night"):
        fill=_light("photo_bounce","AREA",
                    (center.x,center.y,hi.z-.18),
                    (center.x,center.y,lo.z+.55),
                    125 if preset=="evening" else 40,3700,
                    max(2.3,min(5.,(hi-lo).length*.72)),False)
        lights.append(fill.name)
    # Existing emissive bulb geometry follows the time preset.
    for name, scale in (("Interior/bulb_opal", 1.), ("Interior/bulb_string", .7)):
        mat = bpy.data.materials.get(name)
        if mat and mat.use_nodes:
            p = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if p and "Emission Strength" in p.inputs:
                p.inputs["Emission Strength"].default_value = scale * (
                    0.01 if preset in ("morning", "daylight") else
                    2.8 if preset == "evening" else 4.0)
    return {"preset": preset, "lights": lights, "world": world.name,
            "settings": render, "window_count": len(windows),
            "lamp_count": len(ctx.get("lamps") or []),
            "temperatures_k": {"windows": cfg["window_k"], "lamps": {
                k: v["k"] for k,v in LAMP.items()}},
            "window_energy": cfg["window_w"], "lamp_multiplier": cfg["room"],
            "world_strength": cfg["world"]}


def apply_camera(view: str, ctx: dict) -> str:
    """Create one plan/corner_wide/eye_level camera; return object name."""
    if view not in VIEWS:
        raise ValueError("unknown camera view: " + str(view))
    if not isinstance(ctx, dict):
        raise TypeError("ctx must be a dict")
    lo, hi = _bounds(ctx)
    for ob in list(bpy.data.objects):
        if ob.name.startswith(PREFIX + "camera_"):
            bpy.data.objects.remove(ob, do_unlink=True)
    center = (lo + hi) / 2
    dims = hi - lo
    camera = bpy.data.cameras.new(PREFIX + "camera_" + view)
    ob = bpy.data.objects.new(PREFIX + "camera_" + view, camera)
    bpy.context.scene.collection.objects.link(ob)
    if view == "plan":
        ob.location = (center.x, center.y, hi.z + max(6., dims.length * 1.4))
        ob.rotation_euler = (0, 0, 0)
        camera.type = "ORTHO"
        aspect = bpy.context.scene.render.resolution_x / max(1, bpy.context.scene.render.resolution_y)
        camera.ortho_scale = max(dims.x * 1.18, dims.y * aspect * 1.18)
    else:
        # Use actual footprint (not bounding box alone) for L/bay shapes.
        outline = ctx.get("outline_cm")
        def inside(pt):
            if not outline:
                return True
            x,y = pt[0]*100,pt[1]*100
            flag = False
            for i in range(len(outline)):
                x1,y1 = outline[i];x2,y2 = outline[(i+1)%len(outline)]
                if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1:
                    flag = not flag
            return flag
        raw = [(lo.x+.32,lo.y+.32),(hi.x-.32,lo.y+.32),
               (lo.x+.32,hi.y-.32),(hi.x-.32,hi.y-.32)]
        corners = [p for p in raw if inside(p)]
        if not corners:
            corners = [(center.x,center.y)]
        if view == "corner_wide":
            xy = corners[0]
            ob.location = (xy[0],xy[1],min(1.55,max(1.25,dims.z*.58)))
            camera.lens = 26 if min(dims.x,dims.y)<2.65 else 28
            target = Vector((center.x,center.y,1.10))
        else:
            xy = corners[1] if len(corners)>1 else corners[0]
            ob.location = (xy[0],xy[1],min(1.58,max(1.5,dims.z*.60)))
            camera.lens = 32 if min(dims.x,dims.y)>2.65 else 27
            focal = ctx.get("focal_cm")
            target = Vector((float(focal[0])*.01,float(focal[1])*.01,1.15)) if focal else Vector((center.x,center.y,1.15))
        # Optional lab-only architectural cutaway: the lab hides exterior near
        # walls. Production ctx without this flag remains inside the room.
        if ctx.get("cutaway_preview",False):
            offset = max(1.1,max(dims.x,dims.y)*.35)
            if view=="corner_wide":
                if ctx.get("room_function")=="bedroom":
                    # The bay-bedroom bed is wall-backed on the west side.
                    # A southwest camera looks THROUGH its near headboard;
                    # approach from southeast and look toward bed + bay window.
                    ob.location.x=hi.x+offset*.80
                    ob.location.y=lo.y-offset*1.1
                    ob.location.z=min(1.82,max(1.63,dims.z*.67))
                    camera.lens=28
                    focal=ctx.get("focal_cm")
                    target=Vector((float(focal[0])*.01 if focal else center.x-.28,
                                   float(focal[1])*.01+.55 if focal else center.y+.55,1.1))
                else:
                    ob.location.x=lo.x-offset
                    ob.location.y=lo.y-offset
            else:
                ob.location.x = hi.x+offset
                ob.location.y = lo.y-offset
        # Keep camera horizontal: vertical walls stay vertical (architectural shift).
        _aim(ob, (target.x, target.y, ob.location.z))
        camera.type = "PERSP"
        camera.shift_y = -.08
        camera.clip_end = 500
    bpy.context.scene.camera = ob
    return ob.name
