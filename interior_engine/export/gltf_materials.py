"""Make Interior's procedural Blender materials survive glTF/GLB export (P0, 2026-11-11).

Problem: ``interior_engine.materials.pbr`` drives Base Color and Normal from procedural
Noise/Wave/ColorRamp/Bump/Blackbody nodes. The glTF exporter cannot translate those, so
it silently drops ``baseColorFactor``/textures and every GLB imports white (metals silver).

Fix, run just before export on the item hierarchy only:

1. Freeze each exported object to a plain mesh (modifiers applied, curves converted), so
   UVs are generated on the final, exported topology.
2. Generate a physically scaled box-projection UV map in world metres. On each connected
   island, U follows the island's longest axis, so wood grain runs along every board/leg
   instead of along a global world axis. A deterministic per-island offset avoids
   identical texture alignment on repeated parts.
3. Bake every procedural Base Color into a tileable sRGB texture and every procedural
   bump into a tangent-space normal map (Cycles, flat T x T metre bake plane, deterministic).
   Tiles are made seamless (REPEAT): wave/thread frequencies are snapped to whole periods per
   half tile, then a separable offset-and-crossfade hides the non-periodic noise at the wrap.
   (MIRRORED_REPEAT was tried first: it doubled threads and flipped normals at tile borders.)
4. Rebuild each material as a plain glTF-compatible Principled BSDF: image Base Color,
   Normal Map, scalar roughness/metallic, and keep supported extensions (transmission,
   IOR, sheen, anisotropy, emission). Blackbody colours become constant RGB.

Everything is generated in-process from the existing procedural definition; no external
texture, download or randomness is involved. Material names stay ``Interior/<name>``.
"""
from __future__ import annotations

import hashlib
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

WOOD = { "oak", "walnut", "dark_wood"}
WEAVE = { "linen", "linen_oat", "linen_sheer", "sofa_fabric", "fabric_clay", "fabric_ochre", "fabric_ink", "fabric_blush"}

# sRGB 8-bit approximations of the Blackbody colours used in pbr.py (CIE 1931, D65 white).
BLACKBODY_SRGB = {1900: (255, 131, 0), 2200: (255, 147, 44), 2700: (255, 169, 87)}


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _blackbody_linear(kelvin: float) -> tuple[float, float, float, float]:
    near = min(BLACKBODY_SRGB, key=lambda k: abs(k - kelvin))
    return tuple(_srgb_to_linear(v / 255.0) for v in BLACKBODY_SRGB[near]) + (1.0,)


def material_key(mat: bpy.types.Material) -> str:
    return mat.name.split("/", 1)[1] if mat.name.startswith("Interior/") else mat.name


def tile_size_m(mat: bpy.types.Material) -> float:
    """Physical edge length (m) covered by one texture tile for this material."""
    if mat.name in {"Interior/oiled_ash", "Interior/smoked_oak"}:
        return 0.50
    if mat.name in {"Interior/sand_weave", "Interior/graphite_weave"}:
        return 0.20
    name = material_key(mat)
    if name in WOOD:
        return 0.50
    if name in WEAVE:
        return 0.20
    if name == "brass":
        return 0.30
    if name.startswith("wool_rug"):
        return 0.40
    if name == "jute_rug":
        return 0.32
    if name == "marble_white":
        return 0.60   # vein spacing needs a large tile; seamless crossfade hides the wrap
    scale = None
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_NOISE":
                scale = float(n.inputs["Scale"].default_value)
                break
    if not scale:
        return 0.25
    # Roughly 3-4 texels per smallest noise feature at 1024 px, bounded to sane tiles.
    return max(0.08, min(0.60, 300.0 / scale))


def _principled(mat):
    if not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def _output(mat):
    for n in mat.node_tree.nodes:
        if n.type == "OUTPUT_MATERIAL" and n.is_active_output:
            return n
    for n in mat.node_tree.nodes:
        if n.type == "OUTPUT_MATERIAL":
            return n
    return None


def _linked_from(sock):
    return sock.links[0].from_socket if sock.is_linked else None


# ----------------------------------------------------------------------- geometry
def freeze_meshes(root) -> list:
    """Apply modifiers / convert curves of the item hierarchy to plain meshes."""
    objs = [o for o in [root] + list(root.children_recursive) if o.type in ("MESH", "CURVE", "SURFACE", "META", "FONT")]
    if not objs:
        return []
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.make_single_user(object=False, obdata=True, material=False)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.select_all(action="DESELECT")
    return [o for o in [root] + list(root.children_recursive) if o.type == "MESH"]


def _islands(bm) -> list[int]:
    parent = list(range(len(bm.verts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in bm.edges:
        a, b = find(e.verts[0].index), find(e.verts[1].index)
        if a != b:
            parent[max(a, b)] = min(a, b)
    return [find(i) for i in range(len(bm.verts))]


def _offset(seed: str) -> tuple[float, float]:
    h = hashlib.sha256(seed.encode("utf-8")).digest()
    return (h[0] / 255.0 * 2.0, h[1] / 255.0 * 2.0)


AUTHORED_UV = "authored_m"
TURNED_GLAZES = {"ceramic", "ceramic_white", "ceramic_sage", "ceramic_charcoal", "ceramic_bisque"}


def _turned_profile(vertices):
    """Recognize complete, coaxial local-Z rings. Reject partial arcs and box sides."""
    rings = {}
    for x, y, z in vertices:
        radius = math.hypot(x, y)
        if radius > 1e-6:
            ring = (round(z, 6), round(radius, 6))
            rings.setdefault(ring, set()).add(round(math.atan2(y, x), 5))
    if len(rings) < 2:
        return None
    for angles in rings.values():
        if len(angles) < 12:
            return None
        ordered = sorted(angles)
        gaps = [b - a for a, b in zip(ordered, ordered[1:])]
        gaps.append(ordered[0] + math.tau - ordered[-1])
        if max(gaps) > 1.15 * math.tau / len(ordered):
            return None
    profile = {}
    for z, radius in rings:
        profile[z] = max(profile.get(z, 0), radius)
    arc = {}
    distance = 0.0
    previous = None
    for z, radius in sorted(profile.items()):
        if previous is not None:
            distance += math.hypot(z - previous[0], radius - previous[1])
        arc[z] = distance
        previous = z, radius
    return max(profile.values()), arc


def _wrap_angles(angles):
    """Unwrap one polygon at the branch cut without changing its angular span."""
    reference = angles[0]
    return [reference + (a - reference + math.pi) % math.tau - math.pi for a in angles]



def box_uv(ob, tiles: dict[int, float]) -> None:
    """World-metre box projection; U follows each island's longest axis (wood grain).

    QA34 (curtain/straight): a pleated sheet flips its dominant axis on every pleat flank, so box
    projection put a texture seam down each fold. A generator may author a UV layer named
    AUTHORED_UV holding flat-fabric coordinates in metres; it is then used (scaled by the material
    tile, same island offset) instead of the projection. Meshes without it are unchanged.
    """
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    # Removing a UV layer invalidates the other layer handles, so re-fetch after every removal.
    # (A mesh with two or more stray UV layers used to raise "layer has become invalid".)
    while True:
        stray = next((layer for layer in bm.loops.layers.uv if layer.name != AUTHORED_UV), None)
        if stray is None:
            break
        bm.loops.layers.uv.remove(stray)
    uv = bm.loops.layers.uv.new("UVMap")
    authored = bm.loops.layers.uv.get(AUTHORED_UV)  # re-fetch: layer handles shift on removal
    mw = ob.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    world = [mw @ v.co for v in bm.verts]
    roots = _islands(bm)
    lo: dict[int, list[float]] = {}
    hi: dict[int, list[float]] = {}
    for i, p in enumerate(world):
        r = roots[i]
        if r not in lo:
            lo[r] = list(p)
            hi[r] = list(p)
        else:
            for k in range(3):
                lo[r][k] = min(lo[r][k], p[k])
                hi[r][k] = max(hi[r][k], p[k])
    turned = {}
    if authored is None:
        glaze_islands = {
            roots[f.verts[0].index] for f in bm.faces
            if f.material_index < len(ob.material_slots)
            and ob.material_slots[f.material_index].material
            and material_key(ob.material_slots[f.material_index].material) in TURNED_GLAZES
        }
        points = {r: [] for r in glaze_islands}
        for v, r in zip(bm.verts, roots):
            if r in points:
                points[r].append(v.co)
        # Local angular geometry survives a turned part being rotated as a whole.
        # Restrict the metric mapping to uniform scale, where one tile has one physical size.
        sx, sy, sz = mw.to_scale()
        if max(sx, sy, sz) - min(sx, sy, sz) < 1e-5:
            turned = {r: profile for r, vs in points.items()
                      if (profile := _turned_profile(vs)) is not None}
    order = {r: n for n, r in enumerate(sorted(lo))}
    long_axis = {r: max(range(3), key=lambda k: hi[r][k] - lo[r][k]) for r in lo}
    for f in bm.faces:
        n = nmat @ f.normal
        d = max(range(3), key=lambda k: abs(n[k]))
        r = roots[f.verts[0].index]
        la = long_axis[r]
        others = [k for k in range(3) if k != d]
        if la in others:
            ua, va = la, [k for k in others if k != la][0]
        else:  # end grain / face looking along the long axis
            ua, va = sorted(others, key=lambda k: -(hi[r][k] - lo[r][k]))
        tile = tiles.get(f.material_index, 0.25)
        ou, ov = _offset(f"{ob.name}:{order[r]}")
        if r in turned and len({round(v.co.z, 6) for v in f.verts}) > 1 and all(
            math.hypot(v.co.x, v.co.y) > 1e-6 and round(v.co.z, 6) in turned[r][1]
            for v in f.verts
        ):
            radius, arc = turned[r]
            repeats = max(1, round(math.tau * radius * sx / tile))
            angles = _wrap_angles([math.atan2(loop.vert.co.y, loop.vert.co.x) for loop in f.loops])
            for loop, angle in zip(f.loops, angles):
                loop[uv].uv = (angle / math.tau * repeats + ou,
                               arc[round(loop.vert.co.z, 6)] * sx / tile + ov)
            continue
        for loop in f.loops:
            if authored is not None:
                a = loop[authored].uv
                loop[uv].uv = (a[0] / tile + ou, a[1] / tile + ov)
                continue
            p = world[loop.vert.index]
            loop[uv].uv = ((p[ua] - lo[r][ua]) / tile + ou, (p[va] - lo[r][va]) / tile + ov)
    if authored is not None:
        bm.loops.layers.uv.remove(authored)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True
    me.update()


# ----------------------------------------------------------------------- baking
class _BakeRig:
    def __init__(self, px: int, samples: int):
        self.px = px
        sc = bpy.context.scene
        self.saved = (sc.render.engine, getattr(sc.cycles, "samples", None), getattr(sc.cycles, "device", None))
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_denoising = False
        sc.cycles.seed = 0
        sc.render.bake.margin = 0
        sc.render.bake.use_clear = True
        self.mesh = bpy.data.meshes.new("INTERIOR_BAKE_PLANE")
        self.obj = bpy.data.objects.new("INTERIOR_BAKE_PLANE", self.mesh)
        sc.collection.objects.link(self.obj)

    def plane(self, tile: float, mat) -> None:
        h = tile / 2.0
        bm = bmesh.new()
        vs = [bm.verts.new(c) for c in ((-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))]
        f = bm.faces.new(vs)
        uv = bm.loops.layers.uv.new("UVMap")
        for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uv].uv = c
        bm.to_mesh(self.mesh)
        bm.free()
        self.mesh.materials.clear()
        self.mesh.materials.append(mat)
        bpy.ops.object.select_all(action="DESELECT")
        self.obj.select_set(True)
        bpy.context.view_layer.objects.active = self.obj

    def close(self) -> None:
        bpy.data.objects.remove(self.obj)
        bpy.data.meshes.remove(self.mesh)
        sc = bpy.context.scene
        sc.render.engine = self.saved[0]


def _new_image(name: str, px: int, data: bool) -> bpy.types.Image:
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, px, px, alpha=False, float_buffer=False, is_data=data)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return img


def periodize_waves(mat, tile: float) -> None:
    """Snap Wave texture frequencies so half a tile holds a whole number of periods.

    Blender BANDS: n = 20 * scale * coord, period = 2*pi / (20*scale). Changes are <~2 %."""
    for n in mat.node_tree.nodes:
        if n.type == "TEX_WAVE":
            sc = n.inputs["Scale"].default_value
            k = max(1, round(20.0 * sc * (tile / 2) / (2 * math.pi)))
            n.inputs["Scale"].default_value = k * 2 * math.pi / (20.0 * (tile / 2))


def make_seamless(img, normal: bool = False) -> None:
    """Separable offset-and-crossfade: the result wraps (REPEAT) without a visible border.

    Pass 1 blends the image with itself rolled by half a tile in X using a weight that is 0 at
    the X borders and 1 in the middle (where the rolled copy has its own seam); pass 2 does
    the same in Y. Each pass keeps the periodicity created by the previous one."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)

    def weight(n):
        d = np.minimum(np.arange(n) + .5, n - np.arange(n) - .5) / n   # 0 at border .. .5 centre
        t = np.clip(d / .25, 0, 1)
        return (t * t * (3 - 2 * t)).astype(np.float32)               # smoothstep

    wx = weight(w)[None, :, None]
    a = wx * a + (1 - wx) * np.roll(a, w // 2, axis=1)
    wy = weight(h)[:, None, None]
    a = wy * a + (1 - wy) * np.roll(a, h // 2, axis=0)
    if normal:
        v = a[..., :3] * 2 - 1
        v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
        a[..., :3] = v * .5 + .5
    a[..., 3] = 1.0
    img.pixels.foreach_set(a.ravel())
    img.update()


def _bake_into(mat, img, bake_type: str, out_socket=None) -> None:
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    for n in nt.nodes:
        n.select = False
    tex.select = True
    nt.nodes.active = tex
    out = _output(mat)
    restore = _linked_from(out.inputs["Surface"])
    emit = None
    if bake_type == "EMIT":
        emit = nt.nodes.new("ShaderNodeEmission")
        emit.inputs["Strength"].default_value = 1.0
        nt.links.new(out_socket, emit.inputs["Color"])
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
        bpy.ops.object.bake(type="EMIT", use_clear=True, margin=0)
    else:
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_clear=True, margin=0)
    if emit:
        nt.nodes.remove(emit)
    if restore is not None:
        nt.links.new(restore, out.inputs["Surface"])
    nt.nodes.remove(tex)
    # A generator that supplies an already periodic map opts out: the crossfade would repeat its motif
    # every half tile.
    if not mat.get("interior_seamless_tile"):
        make_seamless(img, normal=(bake_type == "NORMAL"))
    # JPEG keeps GLBs small; AUTO export format then embeds image/jpeg.
    img.file_format = "JPEG"
    img.pack()


def _rebuild(mat, base_img, normal_img, constants: dict) -> None:
    """Replace the procedural graph with a glTF-exportable Principled graph."""
    nt = mat.node_tree
    p = _principled(mat)
    out = _output(mat)
    keep = {p, out}
    for n in list(nt.nodes):
        if n not in keep:
            nt.nodes.remove(n)
    for k, v in constants.items():
        p.inputs[k].default_value = v
    nt.links.new(p.outputs["BSDF"], out.inputs["Surface"])
    if base_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = base_img
        t.extension = "REPEAT"
        t.interpolation = "Linear"
        t.location = (p.location.x - 420, p.location.y + 120)
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    if normal_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = normal_img
        t.extension = "REPEAT"
        t.interpolation = "Linear"
        t.location = (p.location.x - 640, p.location.y - 320)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.space = "TANGENT"
        nm.uv_map = "UVMap"
        nm.location = (p.location.x - 260, p.location.y - 320)
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])


def _constant_colour(sock):
    """Constant RGBA for a socket fed by a Blackbody node, else None."""
    src = _linked_from(sock)
    if src is not None and src.node.type == "BLACKBODY":
        return _blackbody_linear(src.node.inputs["Temperature"].default_value)
    return None


def convert_material(mat, rig: _BakeRig, *, has_box_uv: bool = False) -> dict:
    p = _principled(mat)
    if p is None:
        return {"material": mat.name, "status": "no_principled"}
    key = material_key(mat)
    tile = tile_size_m(mat)
    constants = {}
    info = {"material": mat.name, "tile_m": round(tile, 4), "base_color": "factor", "normal": None}
    base_img = normal_img = None
    for sock_name in ("Base Color", "Emission Color"):
        c = _constant_colour(p.inputs[sock_name])
        if c is not None:
            constants[sock_name] = c
    base_src = _linked_from(p.inputs["Base Color"])
    if base_src is not None and "Base Color" not in constants:
        periodize_waves(mat, tile)
        rig.plane(tile, mat)
        base_img = _new_image(f"{key}_basecolor", rig.px, data=False)
        _bake_into(mat, base_img, "EMIT", base_src)
        info["base_color"] = f"texture {rig.px}px"
        info["mean_srgb"] = _mean_srgb(base_img)
    elif "Base Color" not in constants:
        info["mean_srgb"] = [round(_linear_to_srgb(c), 4) for c in p.inputs["Base Color"].default_value[:3]]
    if p.inputs["Normal"].is_linked:
        rig.plane(tile, mat)
        normal_img = _new_image(f"{key}_normal", rig.px, data=True)
        _bake_into(mat, normal_img, "NORMAL")
        info["normal"] = f"tangent {rig.px}px"
    if has_box_uv and p.inputs["Anisotropic"].default_value > 0:
        # Box projection has a discontinuous tangent field even on smooth geometry.
        # Keep the brushed colour/normal tile but export an isotropic specular lobe.
        info["anisotropy_source"] = float(p.inputs["Anisotropic"].default_value)
        info["anisotropy_export"] = 0.0
        constants["Anisotropic"] = 0.0
        constants["Anisotropic Rotation"] = 0.0
    _rebuild(mat, base_img, normal_img, constants)
    _fold_sheen_weight(mat, info)
    # Workbench/solid display colour follows the baked average so previews match the GLB.
    if base_img is not None:
        m = [_srgb_to_linear(v) for v in info["mean_srgb"]]
        mat.diffuse_color = (m[0], m[1], m[2], mat.diffuse_color[3])
    return info


def _fold_sheen_weight(mat, info: dict) -> None:
    """KHR_materials_sheen has no weight: intensity is sheenColorFactor. Blender's exporter writes
    the Sheen Tint (white) and drops Sheen Weight, so every fabric with weight .12-.2 left as
    sheenColor (1,1,1) = full white sheen, which bleached dark fabrics at grazing angles (QA34
    floor_mat/door: fabric_ink pile rendered near-white). Fold the weight into the tint instead.
    """
    p = _principled(mat)
    if p is None:
        return
    w = float(p.inputs["Sheen Weight"].default_value)
    if w <= 0.0 or p.inputs["Sheen Tint"].is_linked:
        return
    tint = list(p.inputs["Sheen Tint"].default_value)
    p.inputs["Sheen Tint"].default_value = (tint[0] * w, tint[1] * w, tint[2] * w, tint[3])
    p.inputs["Sheen Weight"].default_value = 1.0
    info["sheen_color_linear"] = [round(tint[k] * w, 4) for k in range(3)]


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _mean_srgb(img) -> list[float]:
    px = list(img.pixels)
    n = len(px) // 4
    if not n:
        return [0.0, 0.0, 0.0]
    step = max(1, n // 4096)
    acc = [0.0, 0.0, 0.0]
    cnt = 0
    for i in range(0, n, step):
        for k in range(3):
            acc[k] += px[i * 4 + k]
        cnt += 1
    # Byte sRGB images expose sRGB-encoded floats through .pixels.
    return [round(a / cnt, 4) for a in acc]


def prepare_item_for_gltf(root, px: int = 1024, samples: int = 4) -> dict:
    """Freeze meshes, add physical UVs and bake/rebuild every material of one item."""
    meshes = freeze_meshes(root)
    mats = set()
    projected = set()
    for ob in meshes:
        # task23: only slots referenced by at least one face. glTF export drops unused slots (e.g. the
        # cake's drip-accent slot when drip is off), so baking/recording them made the re-import
        # fidelity check expect a material the GLB can never contain.
        used = {p.material_index for p in ob.data.polygons}
        for i, slot in enumerate(ob.material_slots):
            if i in used and slot.material:
                mats.add(slot.material)
                if ob.data.uv_layers.get(AUTHORED_UV) is None:
                    projected.add(slot.material)
    tiles = {m.name: tile_size_m(m) for m in mats}
    for ob in meshes:
        box_uv(ob, {i: tiles.get(s.material.name, 0.25) for i, s in enumerate(ob.material_slots) if s.material})
    rig = _BakeRig(px, samples)
    try:
        report = [convert_material(m, rig, has_box_uv=m in projected)
                  for m in sorted(mats, key=lambda m: m.name)]
    finally:
        rig.close()
    return {"mesh_objects": len(meshes), "materials": report, "texture_px": px, "bake_samples": samples}
