"""Books: stack (3-7 books lying flat) and row (books standing on edge, optional bookends).

Every book is a cloth cover (front board, back board and a rounded spine, one U-section mesh with
1 mm edge radius) wrapped around a cream text block that is inset 2-3 mm, so the page edges read
as a separate paper layer. Sizes, thickness, colour and the small rotations of a stack come from
the integer `seed` through random.Random(seed): same seed + params -> identical geometry.

Conventions: centred on x=y=0, standing on z=0 (mount: surface). Spines face -Y (the viewer side).
stack: the top cover is written to metadata.support_surfaces (can carry a candle / small vase).
"""
import math
from mathutils import Matrix, Vector
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._occasional import surface
from interior_engine.catalog.items._decor import rng, mesh_object, decor_meta

BOARD = 0.22   # cover board thickness (cm)
PALETTES = {
    "mixed": ["book_cloth_sage", "book_cloth_clay", "book_cloth_oat", "book_cloth_charcoal", "book_cloth_ink", "book_cloth_ochre", "book_cloth_cream"],
    "neutral": ["book_cloth_oat", "book_cloth_cream", "book_cloth_charcoal", "book_paper", "book_cloth_sage"],
    "warm": ["book_cloth_clay", "book_cloth_ochre", "book_cloth_oat", "book_cloth_cream", "fabric_clay"],
    "cool": ["book_cloth_sage", "book_cloth_ink", "book_cloth_charcoal", "book_cloth_cream", "ceramic_sage"],
}


def _colours(r, n, palette):
    """n colours, no two neighbours alike, deterministic."""
    pal = PALETTES[palette]; out = []
    for i in range(n):
        opts = [c for c in pal if not out or c != out[-1]]
        out.append(opts[r.randrange(len(opts))])
    return out


def _book(o, idx, w, h, t, M, cloth):
    """Book in its own frame: x = spine (0) -> fore-edge (w), y = thickness (-t/2..t/2),
    z = height (0..h). M (4x4, cm) places it. Cover = U-section with a rounded spine."""
    b = BOARD
    sb = min(.45, t * .18)                 # spine bulge
    # outer contour (counter-clockwise in x/y): +y board -> spine arc bulging to -x -> -y board
    outer = [(w, t / 2)]
    for k in range(9):
        ph = math.pi * k / 8
        outer.append((b - sb * math.sin(ph), t / 2 * math.cos(ph)))
    outer.append((w, -t / 2))
    ti = t / 2 - b
    inner = [(w, -ti)]
    for k in range(8, -1, -1):
        ph = math.pi * k / 8
        inner.append((2 * b - sb * math.sin(ph), ti * math.cos(ph)))
    inner.append((w, ti))
    poly = outer + inner
    n = len(poly)
    V = []
    for z in (0.0, h):
        for x, y in poly:
            p = M @ Vector((x, y, z)); V.append((p.x, p.y, p.z))
    F = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    F += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mesh_object(o, "book_%d_cover" % idx, V, F, [cloth], smooth=False, bevel_mm=1.0)
    # text block, inset from head / tail / fore-edge
    pv = []
    x0, x1, y0, y1, z0, z1 = 2 * b + .02, w - .3, -ti + .01, ti - .01, .25, h - .25
    for z in (z0, z1):
        for y in (y0, y1):
            for x in (x0, x1):
                p = M @ Vector((x, y, z)); pv.append((p.x, p.y, p.z))
    pf = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    mesh_object(o, "book_%d_pages" % idx, pv, pf, ["book_paper"], smooth=False, bevel_mm=.6)


def _flat_matrix(cx, cy, z0, w, h, t, yaw):
    """Lying book: spine on -Y, fore-edge +Y, height along X, thickness along Z."""
    R = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # x->Y, y->Z, z->X
    C = Matrix.Translation((-w / 2, 0, -h / 2))                           # centre the book
    return Matrix.Translation((cx, cy, z0 + t / 2)) @ Matrix.Rotation(yaw, 4, "Z") @ R @ C


def _stand_matrix(xl, w, t):
    """Standing book: spine on -Y, height up, thickness along X; left face at xl."""
    R = Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))   # x->Y, y->-X, z->Z
    C = Matrix.Translation((-w / 2, 0, 0))
    return Matrix.Translation((xl + t / 2, 0, 0)) @ R @ C


def _spine_bands(o, idx, h, t, M, cloth):
    """Stack only (form QA r2: spine rounding barely readable): two raised cloth bands across the
    rounded spine near head and tail, following the spine arc, like a bound cloth spine's
    ribs. Same cloth as the cover (geometry relief only, no colour change)."""
    b = BOARD
    sb = min(.45, t * .18)
    e = .09
    V, F = [], []
    for zb in (h * .07, h * .93 - .4):
        outer = [(b - (sb + e * (.3 + .7 * math.sin(math.pi * k / 8))) * math.sin(math.pi * k / 8) - e * .3 * (1 - math.sin(math.pi * k / 8)),
                  t / 2 * math.cos(math.pi * k / 8)) for k in range(9)]
        inner = [(b - sb * math.sin(math.pi * k / 8) + .03, (t / 2 - .03) * math.cos(math.pi * k / 8)) for k in range(8, -1, -1)]
        poly = outer + inner
        n = len(poly); s0 = len(V)
        for z in (zb, zb + .4):
            for x, y in poly:
                q = M @ Vector((x, y, z)); V.append((q.x, q.y, q.z))
        # 2026-11-14 machine QA: the concave 18-gon caps triangulated into degenerate and
        # flipped triangles; cap each end with quads between matching outer/inner points.
        for k in range(8):
            q = (s0 + k, s0 + k + 1, s0 + 9 + (7 - k), s0 + 9 + (8 - k))
            F.append(tuple(reversed(q)))                      # bottom cap (z = zb)
            F.append(tuple(c + n for c in q))                 # top cap (z = zb + .4)
        F += [(s0 + k, s0 + (k + 1) % n, s0 + n + (k + 1) % n, s0 + n + k) for k in range(n)]
    mesh_object(o, "book_%d_spine_bands" % idx, V, F, [cloth], smooth=False, bevel_mm=0)


def stack(p):
    o = root("books_stack")
    r = rng(p["seed"], 11)
    n = int(p["count"])
    big = p["size"]
    dims = []
    for i in range(n):
        h = big * r.uniform(.70, 1.0)
        w = h * r.uniform(.68, .82)
        t = r.uniform(1.4, 3.8) * p["thickness_scale"]
        dims.append((w, h, t))
    dims.sort(key=lambda d: -(d[0] * d[1]))     # largest at the bottom, like a real coffee-table stack
    cols = _colours(r, n, p["palette"])
    z = 0.0
    for i, (w, h, t) in enumerate(dims):
        yaw = math.radians(r.uniform(-p["jitter"], p["jitter"])) if i else 0.0
        cx = r.uniform(-1.2, 1.2) if i else 0.0
        cy = r.uniform(-.8, .8) if i else 0.0
        M = _flat_matrix(cx, cy, z, w, h, t, yaw)
        _book(o, i, w, h, t, M, cols[i])
        _spine_bands(o, i, h, t, M, cols[i])
        z += t
    wt, ht, tt = dims[-1]
    sup = surface("stack_top", "top", z, (ht * .8, wt * .8), (0, 0, z), 3)
    set_dynamic(o, support_surfaces=[sup], decor=decor_meta(o, "books", "rect", "surface"))
    return o


def row(p):
    o = root("books_row")
    r = rng(p["seed"], 23)
    light = {"book_cloth_oat", "book_cloth_cream", "book_paper", "book_cloth_sage", "book_cloth_ochre"}

    def spine_detail(idx, w, h, t, M, cloth):
        """2026-11-14 form QA (row only): raised foil bands near head/tail and a title label on the
        spine, built in the book frame (x=spine) so standing and leaning books both carry them.
        Each block is 0.12 cm proud of the spine crown and sinks 0.18 cm into the cover board."""
        b = BOARD
        sb = min(.45, t * .18)
        xs = b - sb
        yh = max(.25, t * .30)
        label = "book_cloth_charcoal" if cloth in light else "book_paper"
        parts = (("band_tail", h * .09, h * .09 + .35, "brass"),
                 ("band_head", h * .91 - .35, h * .91, "brass"),
                 ("title", h * .58, h * .58 + max(2.2, h * .16), label))
        pf = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        for name, z0, z1, mat in parts:
            pv = []
            for z in (z0, z1):
                for y in (-yh, yh):
                    for x in (xs - .12, xs + .18):
                        q = M @ Vector((x, y, z)); pv.append((q.x, q.y, q.z))
            mesh_object(o, "book_%d_spine_%s" % (idx, name), pv, pf, [mat], smooth=False, bevel_mm=.3)

    n = int(p["count"])
    tall = p["height"]
    books = []
    for i in range(n):
        h = tall * r.uniform(.78, 1.0)
        w = h * r.uniform(.66, .78)
        t = r.uniform(1.6, 4.2) * p["thickness_scale"]
        books.append([w, h, t])
    cols = _colours(r, n, p["palette"])
    ends = p["bookends"]
    lean = p["lean"] == "last" and n >= 3
    zb = 0.0   # bookend base plates are 1.5 mm sheet: books stand on the shelf, plate tucked under
    total = sum(b[2] for b in books[: n - 1 if lean else n]) + .15 * (n - 1)
    x = -total / 2
    for i, (w, h, t) in enumerate(books):
        if lean and i == n - 1:
            break
        M = Matrix.Translation((0, 0, zb)) @ _stand_matrix(x, w, t)
        _book(o, i, w, h, t, M, cols[i])
        spine_detail(i, w, h, t, M, cols[i])
        x += t + .15
    x_right = x - .15
    if lean:
        w, h, t = books[-1]
        a = math.radians(14)
        prev_h = books[-2][1]
        h = min(h, (prev_h - .5) / math.cos(a)); w = min(w, h * .78)
        # top-left corner touches the neighbour's right face: bottom-left at x_right + h*sin(a)
        xl = x_right + h * math.sin(a)
        M = Matrix.Translation((0, 0, zb)) @ _lean_matrix(xl, w, h, t, a)
        _book(o, n - 1, w, h, t, M, cols[-1])
        spine_detail(n - 1, w, h, t, M, cols[-1])
        x_right = xl + t * math.cos(a)
    if ends != "none":
        dep = min(13.0, max(b[0] for b in books) * .7)
        eh = tall * .55
        for s, side, xe in ((-1, "left", -total / 2 - .2), (1, "right", x_right + .2)):
            plate_x = xe - s * 5.0          # base plate reaches under the books
            cube(o, "bookend_%s_base" % side, (10.0, dep, .15), (plate_x, 0, .075), ends if ends != "oak" else "metal_dark", .5)
            cube(o, "bookend_%s_upright" % side, (.4, dep, eh), (xe + s * .2, 0, eh / 2), ends, .8)
    set_dynamic(o, decor=decor_meta(o, "books", "rect", "surface"))
    return o


def _lean_matrix(xl, w, h, t, a):
    """Book whose bottom-left edge sits at x=xl and whose top leans by `a` towards -X."""
    R = Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    C = Matrix.Translation((-w / 2, 0, 0))
    local = Matrix.Translation((t / 2, 0, 0)) @ R @ C          # left face at x=0, bottom on z=0
    return Matrix.Translation((xl, 0, 0)) @ Matrix.Rotation(-a, 4, "Y") @ local


def install(register):
    seed = {"type": "integer", "default": 7, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed: book sizes, thickness, cover colours, stack offsets (deterministic)"}
    pal = choice("mixed", list(PALETTES), "Cover colour family; neighbours never share a colour")
    rules_stack = [{"relation": "on_top", "description": "On a coffee table, side table, sideboard or shelf support_surface; keep >= 3 cm from the edge; one stack = one decor group; its top can carry a candle or bud vase", "room_functions": ["living", "bedroom", "multi_use", "study"]}]
    rules_row = [{"relation": "on_top", "description": "Standing on a shelf / sideboard support_surface; needs clear_height_cm >= book height + 2; spines face the room (-Y)", "room_functions": ["living", "bedroom", "study", "multi_use"]}]

    def meta(w, d, h, desc, surfs):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "surface", "clearance_cm": {"top": 2}, "support_surfaces": surfs, "role": "decor",
                "description": desc,
                "decor": {"category": "books", "footprint_cm": [w, d], "footprint_area_cm2": round(w * d, 1),
                          "footprint_shape": "rect", "groups": 1, "host_surface": "surface", "canopy_cm": [w, d]}}

    sp = {"count": {"type": "integer", "default": 4, "minimum": 3, "maximum": 7, "unit": "unitless",
                    "description": "Number of books in the stack"},
          "size": number("size", 28, 18, 36, "Height of the largest book (cm); others are 70-100 % of it"),
          "thickness_scale": number("thickness_scale", 1.0, .6, 1.6, "Multiplier on book thickness (1.4-3.8 cm base)"),
          "jitter": number("jitter", 6, 0, 15, "Max plan rotation of each book above the bottom one (degrees)"),
          "palette": pal, "seed": seed}
    sp["thickness_scale"]["unit"] = "unitless"; sp["jitter"]["unit"] = "degrees"
    register("books", "stack", stack, sp,
             meta(28, 22, 11, "Stack of 3-7 cloth-bound books lying flat, largest at the bottom, seeded colours and offsets.",
                  [surface("stack_top", "top", 11, (18, 14), (0, 0, 11), 3)]),
             rules_stack, catalog_label_params=["count", "size", "palette"])

    rp = {"count": {"type": "integer", "default": 8, "minimum": 3, "maximum": 16, "unit": "unitless",
                    "description": "Number of books in the row"},
          "height": number("height", 24, 16, 34, "Height of the tallest book (cm)"),
          "thickness_scale": number("thickness_scale", 1.0, .6, 1.6, "Multiplier on book thickness (1.6-4.2 cm base)"),
          "bookends": choice("metal_dark", ["none", "metal_dark", "brass", "oak"], "L-shaped bookends at both ends (base plate under the books)"),
          "lean": choice("none", ["none", "last"], "last = the last book leans against the row (14 deg)"),
          "palette": pal, "seed": dict(seed)}
    rp["thickness_scale"]["unit"] = "unitless"
    register("books", "row", row, rp,
             meta(26, 19, 24, "Row of standing books, spines to -Y, optional L bookends and a leaning last book.", []),
             rules_row, catalog_label_params=["count", "height", "bookends"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_open(params):
    return _group05_create(478, params)
