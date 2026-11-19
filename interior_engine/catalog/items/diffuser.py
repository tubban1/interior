"""Original independent topology: Electric ultrasonic aroma diffuser with stepped vessel, vent, ring and button.

Round 18 repair: the stacked-canister silhouette is replaced by a turned "stone" diffuser
(low control plinth in the trim material, a glowing LED groove, and a fluted concave cone cover
that narrows to a flared mist nozzle with an open, recessed outlet), plus two pressed control
buttons on the plinth front. Default envelope is unchanged (14 x 14 x 26 cm).
"""
import math
from interior_engine.catalog.modeling import cylinder
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form


def _oval(ob, sy):
    """Scale a revolved part in Y so the footprint follows depth/width."""
    if abs(sy - 1.0) < 1e-6:
        return ob
    for v in ob.data.vertices:
        v.co.y *= sy
    ob.data.update()
    return ob


def _flute(ob, z0, z1, n, amp):
    """Vertical fluting on the cone cover: radial modulation, faded in/out at z0/z1 (cm)."""
    for v in ob.data.vertices:
        x, y, z = v.co.x * 100, v.co.y * 100, v.co.z * 100
        r = math.hypot(x, y)
        if r < 1e-4 or z <= z0 or z >= z1:
            continue
        t = (z - z0) / (z1 - z0)
        fade = math.sin(math.pi * t) ** .5
        a = math.atan2(y, x)
        k = (r + amp * fade * math.cos(n * a)) / r
        v.co.x *= k
        v.co.y *= k
    ob.data.update()


def electric(p):
    o = root("diffuser_electric")
    w, d, h = float(p["width"]), float(p["depth"]), float(p["height"])
    b, t = p["body"], p["trim"]
    R = w / 2.0
    sy = d / w

    # Rubber anti-slip foot pad, recessed under the plinth.
    _oval(lathe(o, "rubber_foot_pad", [(0, 0), (R * .86, 0), (R * .88, .35), (0, .35)],
                "rubber_black", 96), sy)

    # Control plinth (trim material) with a soft lower chamfer and rounded top edge.
    zb = h * .135
    _oval(lathe(o, "control_plinth", [
        (0, .25), (R * .90, .25), (R * .975, .55), (R * .997, 1.0), (R, 1.5),
        (R, zb - .45), (R * .992, zb - .15), (R * .97, zb), (0, zb)], t, 128), sy)

    # Warm LED ring: an emissive band sitting in the groove between plinth and cover.
    z0 = zb - .1
    z1 = zb + .75
    _oval(lathe(o, "led_glow_ring", [(0, z0), (R * .955, z0), (R * .955, z1), (0, z1)],
                "bulb_string_lit", 128), sy)

    # Fluted concave cone cover (body material) ending in a flared mist nozzle.
    c0 = z1 - .1
    rb = R * .955
    rt = R * .26
    prof = [(0, c0), (rb, c0), (R * .965, c0 + .35), (R * .955, c0 + 1.4)]
    zs, ze = c0 + 1.4, h - 2.2
    for i in range(1, 21):
        u = i / 20.0
        prof.append((rt + (R * .955 - rt) * (1 - u) ** 1.35, zs + (ze - zs) * u))
    rh = rt * .55
    prof += [(rt * 1.02, h - 1.2), (rt * 1.08, h - .45), (rt * 1.06, h - .12),
             (rt * .96, h), (rh + .15, h), (rh, h - .12), (rh, h - 1.6), (0, h - 1.6)]
    cover = lathe(o, "fluted_cone_cover", prof, b, 192)
    _flute(cover, c0 + 1.6, h - 3.0, 24, .11)
    _oval(cover, sy)

    # Dark mist chamber visible through the open outlet (sits above the recess floor).
    cylinder(o, "mist_outlet_throat", rh * .97, .12, (0, 0, h - 1.4), "rubber_black", 48, 0)

    # Two pressed control buttons (mist / light) on the plinth front, -Y side.
    zbtn = zb * .5
    for name, x in (("mist_button", -R * .16), ("light_button", R * .16)):
        ys = -sy * math.sqrt(max(R * R - x * x, 0.0))
        btn = cylinder(o, name, .6, .5, (x, ys + .05, zbtn), "stainless", 32, .6)
        btn.rotation_euler[0] = math.pi / 2
    # Small status LED between the buttons.
    ys = -sy * R
    led = cylinder(o, "status_led", .14, .3, (0, ys + .1, zbtn + .95), "bulb_string_lit", 16, 0)
    led.rotation_euler[0] = math.pi / 2
    return o


def install(register):
    install_form(register, "diffuser", "electric", electric, [14, 14, 26],
                 'Electric ultrasonic aroma diffuser with stepped vessel, vent, ring and button',
                 role="equipment")
