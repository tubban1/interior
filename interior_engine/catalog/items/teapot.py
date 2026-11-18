"""Round glazed ceramic teapot: thrown belly body, seated lid with an integral ball knob, a smooth
tapering S-spout and a rounded C loop handle, both rooted inside the body wall.

2026-11-18 repair r11 (review: spout was a short faceted stub, handle an angular hexagonal tube,
body a stepped canister with a stacked shoulder, knob a black disc and the glaze flat): rebuilt
on the pattern of the published tableware/teapot_set: one turned hollow body with a real belly
(vessel_profile, bisque foot ring), a turned lid with flange and ball knob in the same glaze,
spout and handle swept along Catmull-Rom curves (smooth, no facets), and a glossy Form-local
glaze variant of the chosen finish. Spout on +X, handle on -X, standing on z=0.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe, _spline
from interior_engine.catalog.items._decor import mesh_object, add_sweep, vessel_profile
from interior_engine.catalog.items.tableware import glazed, material_variant
from interior_engine.catalog.items.carafe import _catmull

GLAZE = {"lacquer_sage": "ceramic_sage", "lacquer_cream": "ceramic"}


def _glaze(body):
    base = GLAZE.get(body, body)
    if base in ("ceramic_sage", "ceramic"):
        return base, material_variant(base, "teapot_gloss_" + base, rough=.16)
    return base, None


def ceramic(p):
    o = root("teapot_ceramic")
    w, d, h = p["width"], p["depth"], p["height"]
    base, gloss = _glaze(p["body"])
    Rb = min(d * .39, w * .29)              # belly radius (14 cm belly at 24 x 18 x 18)
    Hb = h * .66                            # body rim height
    s = Rb / 7.5
    ox = -w * .04                           # body axis, so spout tip and handle balance the width
    body = _spline([(Rb * .62, 0), (Rb * .9, Hb * .16), (Rb, Hb * .44), (Rb * .84, Hb * .8), (Rb * .6, Hb)], 28)
    bob = glazed(o, "pot_body", vessel_profile(body, .45, .6, .25, .7), base, 96)
    bob.location = (ox / 100, 0, 0)
    # lid: skirt inside the opening, flange resting on the rolled rim, dome, integral ball knob
    kr = 1.05 * s; kz = Hb + 2.05 * s
    lid = [(0, Hb + .6 * s), (Rb * .44, Hb + .1), (Rb * .44, Hb - .35), (Rb * .5, Hb - .35), (Rb * .5, Hb + .25),
           (Rb * .66, Hb + .25), (Rb * .66, Hb + .45), (Rb * .42, Hb + 1.0 * s), (.55 * s, Hb + 1.3 * s)]
    lid += [(kr * math.cos(a), kz + kr * math.sin(a)) for a in [-math.pi / 2.6 + (math.pi / 2 + math.pi / 2.6) * k / 8 for k in range(1, 9)]]
    lid[-1] = (0, kz + kr)
    lob = lathe(o, "removable_lid", lid, base, 64)
    lob.location = (ox / 100, 0, 0)
    V, F, M = [], [], []
    # spout: rooted inside the lower belly, smooth S-curve up to just below the rim height
    sp = [(ox + Rb * .78, 0, Hb * .3), (ox + Rb + 1.6 * s, 0, Hb * .38), (ox + Rb + 3.1 * s, 0, Hb * .58),
          (ox + Rb + 4.1 * s, 0, Hb * .82), (ox + Rb + 4.9 * s, 0, Hb * .98)]
    sp = _catmull(sp, 8)
    n = len(sp)
    radii = [1.35 * s + (.5 * s - 1.35 * s) * (k / (n - 1)) ** .7 for k in range(n)]
    radii[-1] = .58 * s                     # slight lip flare at the pouring tip
    add_sweep(V, F, M, 0, [Vector(q) for q in sp], radii, 20)
    # handle: rounded C loop, both ends sunk into the body wall
    hp = [(ox - Rb * .7, 0, Hb * .8), (ox - Rb - .9 * s, 0, Hb * .88), (ox - Rb - 3.0 * s, 0, Hb * .72),
          (ox - Rb - 3.3 * s, 0, Hb * .45), (ox - Rb - 1.9 * s, 0, Hb * .24), (ox - Rb * .82, 0, Hb * .2)]
    hp = _catmull(hp, 8)
    add_sweep(V, F, M, 0, [Vector(q) for q in hp], [.62 * s] * len(hp), 18)
    sh = mesh_object(o, "spout_and_handle", V, F, [base])
    if gloss is not None:
        for ob in (bob, lob, sh):
            ob.data.materials[0] = gloss
    return o


def install(register):
    install_form(register, "teapot", "ceramic", ceramic, [24, 18, 18], 'Round ceramic teapot with spout, loop handle and lid', role='equipment')
