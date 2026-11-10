"""Rugs: rect, round and runner. Real pile thickness, soft rounded pile edge and an edge finish
(flat bound tape, round whipped cord, or bound sides + knotted fringe on the short ends).
Optional carved border: the field is raised 1 mm above a contrasting border band.
Procedural wool / jute materials (Interior/wool_rug*, Interior/jute_rug).

Attachment: a rug is not placed on its own. metadata.attach (per instance) says which main
furniture it follows (targets) and how far it extends past that group's footprint on each side
(extend_cm), plus how deep the main furniture's front legs sit on the rug (under_cm). The layout
engine sizes / positions the rug from the target footprint; width/depth here are the stand-alone size.
Rugs are centred on x=y=0, lying on z=0, long axis along X. Inputs in cm. No random numbers.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import boxes, set_dynamic
from interior_engine.catalog.items._occasional import outline_rrect, slab, sweep_closed
from interior_engine.catalog.items._soft import tuft_wave
from interior_engine.catalog.items._decor import add_sweep, mesh_object

COLORWAYS = {  # field, border / binding
    "oat": ("wool_rug", "wool_rug_clay"),
    "clay": ("wool_rug_clay", "wool_rug"),
    "sage": ("wool_rug_sage", "wool_rug"),
    "charcoal": ("wool_rug_charcoal", "wool_rug"),
    "jute": ("jute_rug", "wool_rug_charcoal"),
}
CORNER = 1.5  # plan corner radius of rect rugs (cm)


def _edge_radius(th, edge):
    return th * .62 if edge == "whipped" else th * .5 + .1


def _build(o, outline_fn, w, d, p, round_shape=False):
    th, edge = p["thickness"], p["edge"]
    field, border = COLORWAYS[p["colorway"]]
    rb = _edge_radius(th, edge)
    binding_mat = border if p["pattern"] == "border" or edge == "whipped" else field
    inset = rb * .85
    base_mat = border if p["pattern"] == "border" else field
    slab(o, "pile", outline_fn(w - 2 * inset, d - 2 * inset), 0, th, base_mat, 4.0)
    if p["pattern"] == "border":
        bw = min(p["border_width"], min(w, d) * .25)
        slab(o, "field", outline_fn(w - 2 * (inset + bw), d - 2 * (inset + bw)), th * .4, th + .1, field, 3.0)
    squash = 1.0 if edge == "whipped" else .62
    sweep_closed(o, "edge_binding", outline_fn(w - 2 * rb, d - 2 * rb), max(th * .5, rb * squash), rb, binding_mat, 10, squash)
    # Add a dense, subtly undulating tuft surface above the original sound backing.
    # Border relief stays visible; height remains below ordinary door-sweep clearance.
    field_inset = min(p["border_width"], min(w, d) * .25) if p["pattern"] == "border" else 0
    tuft_wave(o, "surface_relief", w - 2 * inset, d - 2 * inset,
              th + (.1 if p["pattern"] == "border" else 0), field,
              circular=round_shape, border=field_inset)
    if edge == "fringe" and not round_shape:
        L = 6.0; pitch = 1.1; n = int((d - 2 * rb) / pitch)
        y0 = -(n - 1) * pitch / 2
        items = []
        for s in (-1, 1):
            for i in range(n):
                items.append(((L, .32, .22), (s * (w / 2 + L / 2 - .5), y0 + i * pitch, .14)))
        # Bent fibre bundles with stable staggered lengths instead of straight bars.
        V, F, FM = [], [], []
        for k, (size, center) in enumerate(items):
            s = -1 if center[0] < 0 else 1
            length = size[0] * (.82 + .18 * (1 + math.sin(k * 2.399)) / 2)
            start_x = s * (w / 2 - .7)
            y = center[1]
            wiggle = .19 * math.sin(k * 1.67)
            pts = [(start_x, y, .17),
                   (start_x + s * length * .34, y + wiggle * .25, .14),
                   (start_x + s * length * .7, y + wiggle, .12),
                   (start_x + s * length, y + wiggle * .68 + .09 * math.sin(k), .10)]
            add_sweep(V, F, FM, 0, pts, [.12, .105, .085, .055], sides=5)
        mesh_object(o, "fringe", V, F, ["cotton_white"], FM, smooth=True)


def _attach(targets, ext, under, rule):
    return {"targets": targets, "extend_cm": {k: round(v, 2) for k, v in ext.items()}, "under_cm": round(under, 2), "size_rule": rule}


RECT_RULE = "rug = footprint of the target group + extend_cm per side; the main sofa's / chairs' front legs sit under_cm onto the rug"


def rect_rug(p):
    o = root("rug_rect")
    _build(o, lambda w, d: outline_rrect(w, d, CORNER), p["width"], p["depth"], p)
    set_dynamic(o, attach=_attach(["sofa", "coffee_table", "chair"],
                                  {"left": p["extend_side"], "right": p["extend_side"], "front": p["extend_front"], "back": 0},
                                  p["under_depth"], RECT_RULE))
    return o


def round_rug(p):
    o = root("rug_round")
    D = p["diameter"]
    circle = lambda w, d: [(w / 2 * math.cos(2 * math.pi * k / 96), w / 2 * math.sin(2 * math.pi * k / 96)) for k in range(96)]
    _build(o, circle, D, D, p, True)
    e = p["extend"]
    set_dynamic(o, attach=_attach(["table", "coffee_table"], {"left": e, "right": e, "front": e, "back": e}, 0,
                                  "rug diameter = target table diameter (or diagonal) + 2 * extend; dining: extend >= 60 so pulled-out chairs stay on the rug"))
    return o


def runner(p):
    o = root("rug_runner")
    _build(o, lambda w, d: outline_rrect(w, d, CORNER), p["length"], p["width"], p, False)
    e = p["extend_end"]
    set_dynamic(o, attach=_attach(["bed", "kitchen_counter", "corridor"], {"left": e, "right": e, "front": 0, "back": 0}, 0,
                                  "runner along the long side of the target (bed side / counter / corridor), long axis parallel to it, extend_cm past each end of the target length"))
    return o


def install(register):
    def common(colorway, pattern, edge, edges):
        return {"thickness": number("thickness", 1.4, 0.6, 3.0, "Pile thickness (flatweave ~0.6, wool tufted 1.2-2, shag 3)"),
                "colorway": choice(colorway, list(COLORWAYS), "Field colour (border / binding take a matching contrast)"),
                "pattern": choice(pattern, ["plain", "border"], "Plain field, or a raised (carved) field inside a contrasting border band"),
                "border_width": number("border_width", 12, 4, 30, "Border band width (pattern=border)"),
                "edge": choice(edge, edges, "Edge finish: flat bound tape, round whipped cord, or bound + fringe on the short ends")}

    def meta(w, d, th, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, th], "size": [w, d, th]},
                "mount": "floor", "clearance_cm": {"door_sweep": 1.5}, "support_surfaces": [], "role": "rug", "description": desc}

    def attach_rule(desc, funcs):
        return [{"relation": "attach_to", "description": desc, "room_functions": funcs},
                {"relation": "floor", "description": "Lies flat on the floor; furniture legs may stand on it; keep door sweeps clear (rug thickness + 0.5 cm)"}]

    rp = {"width": number("width", 240, 140, 400, "Stand-alone length (x, long side)"),
          "depth": number("depth", 170, 90, 300, "Stand-alone width (y)"),
          **common("oat", "border", "bound", ["bound", "whipped", "fringe"]),
          "extend_side": number("extend_side", 25, 0, 80, "Attach: extension past the target group on the left and right"),
          "extend_front": number("extend_front", 30, 0, 100, "Attach: extension past the front of the coffee table / seating group"),
          "under_depth": number("under_depth", 20, 0, 60, "Attach: how far the sofa / chair front legs sit on the rug")}
    register("rug", "rect", rect_rug, rp, meta(240, 170, 1.4, "Rectangular wool rug: pile, soft edge, bound / whipped / fringed finish, optional carved border."),
             attach_rule("Follows the living seating group (sofa + coffee table + chairs): centred under the coffee table on the sofa axis, size = group footprint + extend_side / extend_front; sofa front legs on the rug by under_depth", ["living", "multi_use", "bedroom"]),
             catalog_label_params=["width", "depth", "thickness", "edge"])

    op = {"diameter": number("diameter", 200, 90, 300, "Stand-alone diameter"),
          **common("sage", "plain", "whipped", ["bound", "whipped"]),
          "extend": number("extend", 60, 0, 100, "Attach: extension past the target table edge on every side")}
    register("rug", "round", round_rug, op, meta(200, 200, 1.4, "Round wool rug with whipped or bound edge, optional carved border."),
             attach_rule("Follows a round table (dining: extend >= 60 cm for chair pull-back) or a round coffee table / reading chair; concentric with the target", ["dining", "living", "multi_use", "bedroom"]),
             catalog_label_params=["diameter", "thickness", "edge"])

    np_ = {"length": number("length", 240, 150, 450, "Stand-alone length (x)"),
           "width": number("width", 75, 55, 100, "Width (y)"),
           **common("jute", "plain", "fringe", ["bound", "whipped", "fringe"]),
           "extend_end": number("extend_end", 10, 0, 60, "Attach: extension past each end of the target length")}
    register("rug", "runner", runner, np_, meta(240, 75, 1.4, "Runner (flatweave jute or wool) for bed sides, kitchen and corridors."),
             attach_rule("Follows the long side of a bed (one per side, foot end flush with or past the bed foot), a kitchen counter or a corridor; long axis parallel to the target", ["bedroom", "kitchen", "corridor", "multi_use"]),
             catalog_label_params=["length", "width", "colorway", "edge"])
