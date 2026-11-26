"""M2 phase 2: V2-only fixture layouts for kitchen, bathroom and entry.

V1 has no recipe for these rooms, and V1 ``RECIPES`` stay frozen. This module
places only *published, reviewed* V1 assets (``engine.TIERS``) with plain V1
placement relations (``wall`` with a numeric ``along``, ``zone``/``editor``
with a quarter-turn yaw). Every accepted layout is compiled by the UNCHANGED
V1 ``engine.compile_scene`` and must validate there.

On top of V1 it reserves functional floor that V1 does not model:

* **use zones**: the clear floor in front of a fixture (toilet 80 x 60, vanity
  width x 70, kitchen run length x 100 aisle, shoe storage width x 60, shower
  entry 70 x 60);
* **shower tray**: a 100 x 100 corner kept free of every other object;
* **door clear zones**: the same 75 cm zone as G6, never entered by a fixture;
* **windows**: anything taller than the sill stays out of the window span.

The search is a bounded, ordered enumeration (no randomness). The first layout
that passes the local reservations AND V1 validation wins; otherwise the room
reports ``failed`` with the reason, and G7 fails for that candidate.

Asset gaps are explicit: no published asset has a support surface that can
host ``kitchen_sink`` or ``cooktop`` (``kitchen_base`` and ``countertop`` declare
none), so the sink and cooking stations are reserved on their base cabinets
and reported under ``asset_gaps``. They are never faked with a substitute.
"""
from __future__ import annotations

import copy
import math

from . import circulation as circ
from . import geometry as g
from . import furnish as fu

engine = fu.engine  # V1, read-only use

DOOR_CLEAR_CM = 75.0          # same depth as G6 / V1 door guard
GRID_STEP_CM = 10.0           # along-wall search step (plus both wall ends)
WALL_GAP_CM = 1.0             # back-to-wall gap for floor fixtures
MAX_V1_COMPILES = 24          # bounded number of V1 verifications per room
MAX_LOCAL_CHECKS = 800        # bounded number of local walkability checks per room
SHOWER_TRAY_CM = 100.0
TOILET_SLOT_CM = 80.0         # toilet centre >= 40 cm from a side obstacle
USE_DEPTH_CM = {"toilet": 60.0, "vanity": 70.0, "kitchen_run": 100.0, "shoe_storage": 60.0,
                "shower_entry": 60.0}
MIRROR_CENTER_CM = 160.0
SHOWER_HEAD_CENTER_CM = 120.0

# Room type -> V2 recipe id. Only these types are furnished here.
V2_RECIPES = {"kitchen": "v2_kitchen_run", "bathroom": "v2_bathroom", "entry": "v2_entry"}

KITCHEN_MODULES = (  # role, (family, form), required; order = run order from the fridge end
    ("fridge", ("refrigerator", "freestanding"), True),
    ("sink_base", ("kitchen_base", "door"), True),
    ("dishwasher", ("dishwasher", "freestanding"), False),
    ("prep_base", ("kitchen_base", "door"), True),
    ("cook_base", ("kitchen_base", "door"), True),
)
# Verified kitchen stations are installed only if a reviewed published
# cabinet declares a measured worktop and (for sinks) an actual cutout.
# With today's 335 assets the required surfaces do not exist, so asset_gaps
# remain truthful. When supplier QA publishes correct GLB+metadata, the same
# V2 planner can compile mounts without faking any 3D geometry.
# Functions with no published host surface; reserved on the named base.
KITCHEN_STATIONS = (
    {"station": "sink", "on": "sink_base", "wanted_asset": ["kitchen_sink", "single_bowl"],
     "gap": "NO_PUBLISHED_HOST_SURFACE",
     "reason": "kitchen_base and countertop declare no support_surfaces; kitchen_sink needs one"},
    {"station": "cooking", "on": "cook_base", "wanted_asset": ["cooktop", "electric"],
     "gap": "NO_PUBLISHED_HOST_SURFACE",
     "reason": "kitchen_base and countertop declare no support_surfaces; cooktop needs one"},
)
RESERVED_ONLY = ("toilet_side", "shower_tray")  # kept free, not walk-to targets
ENTRY_STORAGE = (("shoe_cabinet", "bench"), ("shoe_rack", "shelf"))


class _Fail(Exception):
    def __init__(self, code, message, **extra):
        super().__init__(message)
        self.err = {"code": code, "message": message, **extra}


# --------------------------------------------------------------------------- assets
def _asset(fam_form):
    rows = [a for a in engine.TIERS.get(tuple(fam_form), ())
            if a.get("reviewed") is True and str(a.get("public_url", "")).startswith("https://")]
    if not rows:
        raise _Fail("ASSET_NOT_PUBLISHED", f"{fam_form[0]}/{fam_form[1]} has no published asset")
    return sorted(rows, key=lambda a: a["id"])[0]


def _size(fam_form):
    w, d, h = _asset(fam_form)["bbox"]["size"]
    return float(w), float(d), float(h)


def _verified_kitchen_station(host_asset, guest_asset, station):
    """Reject surface metadata that cannot physically fit the published guest."""
    surfaces = host_asset.get("metadata", {}).get("support_surfaces") or []
    hw, hd, _ = (float(v) for v in host_asset["bbox"]["size"])
    gw, gd, _ = (float(v) for v in guest_asset["bbox"]["size"])
    for surface in surfaces:
        if not isinstance(surface, dict) or surface.get("installation_verified") is not True:
            continue
        size=surface.get("size_cm")
        if (not isinstance(size, list) or len(size) != 2 or
                any(type(v) not in (float,int) or v <= 0 for v in size)):
            continue
        if size[0] > hw + 0.01 or size[1] > hd + 0.01:
            continue
        if size[0]+0.01 < gw or size[1]+0.01 < gd:
            continue
        if station == "sink":
            cut=surface.get("cutout_cm")
            if (not isinstance(cut,list) or len(cut)!=2 or
                    any(type(v) not in (int,float) or v<=0 for v in cut) or
                    cut[0] > size[0] or cut[1] > size[1] or
                    cut[0]+0.01 < gw or cut[1]+0.01 < gd):
                continue
        if surface.get("kind") not in ("worktop", "countertop"):
            continue
        return True
    return False


def _install_published_kitchen_stations(rows, compiled, space, plan_id, room_id):
    base_rows=list(rows)
    for station in KITCHEN_STATIONS:
        guest_ff=tuple(station["wanted_asset"])
        host=next((x for x in rows if x["id"]==station["on"]),None)
        if host is None:
            continue
        try:
            host_asset=engine.find_asset(host["family"],host["form"],host.get("params",{}))
            guest_asset=_asset(guest_ff)
        except (engine.CloudError,_Fail):
            continue
        if _verified_kitchen_station(host_asset,guest_asset,station["station"]):
            base_rows.append(_item(station["station"],guest_ff,
                                   {"on":station["on"],"at":"center"}))
    if len(base_rows)==len(rows):
        return rows,compiled
    candidate={"version":"1.0","id":f"{plan_id}_{room_id}","space":space,
               "items":base_rows,"intent":{"notes":"verified kitchen installation"}}
    try:
        result=engine.compile_scene(candidate)
        if result["validation"].get("ok"):
            return base_rows,result
    except (engine.CloudError,TypeError,ValueError,KeyError):
        pass
    # Failed mounting is never treated as success: preserve the valid base
    # layout, report real asset gaps, and await corrected supplier evidence.
    return rows,compiled


# --------------------------------------------------------------------------- local frame
def _rect_room(layout):
    xs = [p[0] for p in layout["outline_cm"]]
    ys = [p[1] for p in layout["outline_cm"]]
    if len(layout["outline_cm"]) != 4:
        raise _Fail("UNSUPPORTED_ROOM_SHAPE", "V2 fixtures plan rectangular rooms only")
    return min(xs), min(ys), max(xs), max(ys)


def _walls(layout):
    out = []
    for w in layout["walls"]:
        a, b = w["start_cm"], w["end_cm"]
        L = float(w["length_cm"])
        t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-t[1], t[0])  # inward for the counter-clockwise V1 outline
        out.append({"id": w["id"], "a": (float(a[0]), float(a[1])), "t": t, "n": n, "L": L})
    return out


def _band(w, u0, u1, d0, d1):
    """Axis-aligned rect of the wall band [u0,u1] along x [d0,d1] inward."""
    pts = [(w["a"][0] + w["t"][0] * u + w["n"][0] * d, w["a"][1] + w["t"][1] * u + w["n"][1] * d)
           for u in (u0, u1) for d in (d0, d1)]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _overlap(a, b, eps=1e-6):
    return min(a[2], b[2]) - max(a[0], b[0]) > eps and min(a[3], b[3]) - max(a[1], b[1]) > eps


def _inside(r, room):
    return r[0] >= room[0] - 1e-6 and r[1] >= room[1] - 1e-6 and r[2] <= room[2] + 1e-6 and r[3] <= room[3] + 1e-6


def _openings(layout, space, walls):
    by_id = {w["id"]: w for w in walls}
    doors, windows = [], []
    for o in space.get("openings", []):
        w = by_id[o["wall"]]
        lo, hi = float(o["offset_cm"]), float(o["offset_cm"]) + float(o["width_cm"])
        if o["type"] in ("door", "arch", "french_window"):
            doors.append({"wall": w["id"], "u": (lo, hi), "zone": _band(w, lo, hi, 0.0, DOOR_CLEAR_CM)})
        else:
            windows.append({"wall": w["id"], "u": (lo, hi), "sill_cm": float(o.get("sill_cm", 0.0))})
    return doors, windows


class _Room:
    """Local reservation book for one rectangular room."""

    def __init__(self, layout, space):
        self.rect = _rect_room(layout)
        self.walls = _walls(layout)
        self.wall = {w["id"]: w for w in self.walls}
        self.doors, self.windows = _openings(layout, space, self.walls)
        self.bodies = []   # (name, rect) solid footprints
        self.keep = []     # (name, rect) floor that must stay free of bodies (use zones, tray)

    def body_ok(self, rect, top_cm, wall_id, u, ignore=()):
        if not _inside(rect, self.rect):
            return False
        if any(_overlap(rect, d["zone"]) for d in self.doors):
            return False
        if any(_overlap(rect, r) for n, r in self.bodies if n not in ignore):
            return False
        if any(_overlap(rect, r) for n, r in self.keep if n not in ignore):
            return False
        for win in self.windows:
            if win["wall"] == wall_id and top_cm > win["sill_cm"] and u[0] < win["u"][1] and u[1] > win["u"][0]:
                return False
        return True

    def zone_ok(self, rect, ignore=()):
        """A use zone: inside the room, free of every body. It may share floor
        with door clear zones and other use zones (shared clear floor)."""
        return _inside(rect, self.rect) and not any(_overlap(rect, r) for n, r in self.bodies if n not in ignore)

    def walls_by_length(self):
        return sorted(self.walls, key=lambda w: (-w["L"], w["id"]))

    def steps(self, w, length):
        n = int(math.floor((w["L"] - length) / GRID_STEP_CM + 1e-9))
        return [k * GRID_STEP_CM for k in range(max(0, n) + 1)] + ([w["L"] - length] if w["L"] - length > 0 else [])


# --------------------------------------------------------------------------- item rows
def _item(role, fam_form, place, rotation=None):
    a = _asset(fam_form)
    row = {"id": role, "family": fam_form[0], "form": fam_form[1], "params": copy.deepcopy(a["params"]),
           "place": place}
    if rotation is not None:
        row["rotation"] = rotation
    return row


def _on_wall(role, fam_form, w, u_center, gap=WALL_GAP_CM, height_cm=None):
    place = {"wall": w["id"], "along": round(u_center, 4), "gap_cm": gap}
    if height_cm is not None:
        place["height_cm"] = height_cm
    return _item(role, fam_form, place)


# --------------------------------------------------------------------------- recipes
def _bathroom(room):
    """Shower corner (tray + screen + head), toilet, vanity, optional mirror."""
    S = SHOWER_TRAY_CM
    screen_ff, head_ff = ("shower_screen", "fixed"), ("shower_head", "handheld")
    tw, td, th = _size(("toilet", "floor_compact"))
    vw, vd, vh = _size(("vanity", "single"))
    mw, md, mh = _size(("mirror_cabinet", "single"))
    sw, sd, sh = _size(screen_ff)
    zone_id = "zone_01"
    x0, y0, x1, y1 = room.rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    walls = room.walls
    # corners in wall order: wall i ends where wall i+1 starts
    for i, w1 in enumerate(walls):
        w2 = walls[(i + 1) % len(walls)]
        for along_first in (True, False):
            # tray occupies the corner where w1 ends and w2 starts
            base = copy.deepcopy(room)
            tray = _band(w1, w1["L"] - S, w1["L"], 0, S)
            if not base.body_ok(tray, 0.0, None, (0, 0)):
                continue
            # screen on the tray edge parallel to w1 (closing the w2-far side) or parallel to w2
            if along_first:
                # edge parallel to w1 at inward distance S: from the corner back along w1
                sr = _band(w1, w1["L"] - sw, w1["L"], S, S + sd)
                entry = _band(w1, w1["L"] - S - USE_DEPTH_CM["shower_entry"], w1["L"] - S, 0, S)
                screen_rot = w1
            else:
                sr = _band(w2, 0, sw, S, S + sd)
                entry = _band(w2, S, S + USE_DEPTH_CM["shower_entry"], 0, S)
                screen_rot = w2
            if not base.body_ok(sr, sh, None, (0, 0)) or not base.zone_ok(entry):
                continue
            base.keep += [("shower_tray", tray), ("shower_entry", entry)]
            base.bodies.append(("shower_screen", sr))
            scx, scy = (sr[0] + sr[2]) / 2, (sr[1] + sr[3]) / 2
            yaw = _yaw_for_wall(screen_rot)
            items = [_item("shower_screen", screen_ff, {"zone": zone_id, "at": "editor",
                                                         "offset_cm": [g.r(scx - cx), g.r(scy - cy)]},
                           {"yaw_quadrant": yaw})]
            # head on w1 inside the tray span (wall mounted, above the tray only)
            items.append(_on_wall("shower_head", head_ff, w1, w1["L"] - S / 2, gap=0.0,
                                  height_cm=SHOWER_HEAD_CENTER_CM))
            for layout in _bath_rest(base, items, (tw, td, th), (vw, vd, vh), (mw, md, mh)):
                yield layout


def _yaw_for_wall(w):
    """Quarter-turn that makes an item parallel to wall w with its front inward
    (V1 front is local -Y; V1 wall placement uses atan2(n.x, -n.y))."""
    deg = math.degrees(math.atan2(w["n"][0], -w["n"][1])) % 360
    return int(round(deg / 90.0)) % 4


def _bath_rest(base, items, tsz, vsz, msz):
    tw, td, th = tsz
    vw, vd, vh = vsz
    mw, md, mh = msz
    for wt in base.walls_by_length():
        for u in base.steps(wt, TOILET_SLOT_CM):
            r1 = copy.deepcopy(base)
            slot = (u, u + TOILET_SLOT_CM)
            body = _band(wt, u + (TOILET_SLOT_CM - tw) / 2, u + (TOILET_SLOT_CM + tw) / 2,
                         WALL_GAP_CM, WALL_GAP_CM + td)
            side = _band(wt, slot[0], slot[1], 0, WALL_GAP_CM + td)
            use = _band(wt, slot[0], slot[1], WALL_GAP_CM + td, WALL_GAP_CM + td + USE_DEPTH_CM["toilet"])
            if not r1.body_ok(side, th, wt["id"], slot) or not r1.zone_ok(use):
                continue
            r1.bodies.append(("toilet", body))
            r1.keep += [("toilet_side", side), ("toilet_use", use)]
            toilet = _on_wall("toilet", ("toilet", "floor_compact"), wt, u + TOILET_SLOT_CM / 2)
            for wv in base.walls_by_length():
                for v in base.steps(wv, vw):
                    r2 = copy.deepcopy(r1)
                    vb = _band(wv, v, v + vw, WALL_GAP_CM, WALL_GAP_CM + vd)
                    vu = _band(wv, v, v + vw, WALL_GAP_CM + vd, WALL_GAP_CM + vd + USE_DEPTH_CM["vanity"])
                    if not r2.body_ok(vb, vh, wv["id"], (v, v + vw)) or not r2.zone_ok(vu):
                        continue
                    r2.bodies.append(("vanity", vb))
                    r2.keep.append(("vanity_use", vu))
                    rows = items + [toilet, _on_wall("vanity", ("vanity", "single"), wv, v + vw / 2)]
                    # optional mirror cabinet above the vanity unless a window is there
                    mu = (v + (vw - mw) / 2, v + (vw + mw) / 2)
                    if not any(win["wall"] == wv["id"] and mu[0] < win["u"][1] and mu[1] > win["u"][0]
                               for win in r2.windows):
                        rows.append(_on_wall("mirror_cabinet", ("mirror_cabinet", "single"), wv, v + vw / 2,
                                             gap=WALL_GAP_CM, height_cm=MIRROR_CENTER_CM))
                    yield rows, r2


def _kitchen(room):
    sizes = {role: _size(ff) for role, ff, _ in KITCHEN_MODULES}
    for with_dw in (True, False):
        mods = [m for m in KITCHEN_MODULES if m[2] or with_dw]
        # single straight run on one wall (longest wall first)
        for w in room.walls_by_length():
            total = sum(sizes[r][0] for r, _, _ in mods)
            for u in room.steps(w, total):
                res = _place_run(room, [(w, u, mods)], sizes)
                if res:
                    yield res
        # L run: modules[:k] on w1 ending at its corner, the rest on w2 after the blind corner
        walls = room.walls
        for i, w1 in enumerate(walls):
            w2 = walls[(i + 1) % len(walls)]
            for k in range(1, len(mods)):
                a, b = mods[:k], mods[k:]
                la = sum(sizes[r][0] for r, _, _ in a)
                depth = max(sizes[r][1] for r, _, _ in mods)
                res = _place_run(room, [(w1, w1["L"] - la, a), (w2, depth + WALL_GAP_CM, b)], sizes)
                if res:
                    yield res


def _place_run(room, segments, sizes):
    r = copy.deepcopy(room)
    rows, aisles = [], []
    for w, u, mods in segments:
        cur = u
        run_depth = max(sizes[role][1] for role, _, _ in mods)
        start = cur
        for role, ff, _ in mods:
            mw, md, mh = sizes[role]
            body = _band(w, cur, cur + mw, WALL_GAP_CM, WALL_GAP_CM + md)
            if not r.body_ok(body, mh, w["id"], (cur, cur + mw)):
                return None
            r.bodies.append((role, body))
            rows.append(_on_wall(role, ff, w, cur + mw / 2))
            cur += mw
        aisle = _band(w, start, cur, WALL_GAP_CM + run_depth, WALL_GAP_CM + run_depth + USE_DEPTH_CM["kitchen_run"])
        aisles.append(aisle)
    for a in aisles:
        if not r.zone_ok(a):
            return None
    for k, a in enumerate(aisles):
        r.keep.append((f"kitchen_aisle_{k + 1}", a))
    return rows, r


def _entry(room):
    for ff in ENTRY_STORAGE:
        w_, d_, h_ = _size(ff)
        for w in room.walls_by_length():
            for u in room.steps(w, w_):
                r = copy.deepcopy(room)
                body = _band(w, u, u + w_, WALL_GAP_CM, WALL_GAP_CM + d_)
                use = _band(w, u, u + w_, WALL_GAP_CM + d_, WALL_GAP_CM + d_ + USE_DEPTH_CM["shoe_storage"])
                if not r.body_ok(body, h_, w["id"], (u, u + w_)) or not r.zone_ok(use):
                    continue
                r.bodies.append(("shoe_storage", body))
                r.keep.append(("shoe_storage_use", use))
                yield [_on_wall("shoe_storage", ff, w, u + w_ / 2)], r


GENERATORS = {"v2_bathroom": _bathroom, "v2_kitchen_run": _kitchen, "v2_entry": _entry}


# --------------------------------------------------------------------------- public
def furnish(plan_id: str, room: dict, space: dict, origin, recipe: str) -> dict:
    """Same output shape as furnish.furnish, plus use_zones / stations / asset_gaps."""
    try:
        layout = engine.make_space(space)
        book = _Room(layout, space)
        tried, local, last = 0, 0, None
        for rows, r in GENERATORS[recipe](book):
            if tried >= MAX_V1_COMPILES or local >= MAX_LOCAL_CHECKS:
                break
            # Walkability inside the room (same 70 cm rule as G8): from every
            # door clear zone to every use zone, before spending a V1 compile.
            local += 1
            targets = [z for n, z in r.keep if n not in RESERVED_ONLY]
            if not all(circ.reach_local(r.rect, [b for _, b in r.bodies], [d["zone"] for d in r.doors], targets)):
                last = "USE_ZONE_UNREACHABLE_LOCAL"
                continue
            tried += 1
            scene = {"version": "1.0", "id": f"{plan_id}_{room['id']}", "space": space, "items": rows,
                     "intent": {"notes": recipe}}
            try:
                compiled = engine.compile_scene(scene)
            except (engine.CloudError, ValueError, KeyError, TypeError) as exc:
                last = getattr(exc, "code", type(exc).__name__)
                continue
            val = compiled["validation"]
            if not val.get("ok"):
                last = sorted({e.get("code") for e in val.get("errors", [])})
                continue
            if recipe=="v2_kitchen_run":
                rows,compiled=_install_published_kitchen_stations(
                    rows, compiled, space, plan_id, room["id"])
            return _result(recipe, rows, compiled, r, origin, tried, local)
        raise _Fail("FIXTURE_LAYOUT_UNSATISFIABLE",
                    f"no {recipe} layout satisfies the reservations, walkability and V1 validation",
                    v1_compiles=tried, local_checks=local, last_reason=last)
    except _Fail as f:
        return {"status": "failed", "recipe": recipe, "reason": f.err["code"], "errors": [f.err], "items": [],
                "use_zones": [], "reserved_zones": [], "stations": [], "asset_gaps": []}


def _to_floor(rect, origin):
    ox, oy = origin
    return [g.r(rect[0] + ox), g.r(rect[1] + oy), g.r(rect[2] + ox), g.r(rect[3] + oy)]


def _result(recipe, rows, compiled, book, origin, tried, local):
    ox, oy = origin
    items = []
    for row in sorted(compiled["solution"]["items"], key=lambda x: x["id"]):
        x, y, z = row["position_cm"]
        w, d = row["extent_xy_cm"]
        bb = row["bbox_cm"]
        items.append({
            "id": row["id"], "family": row["family"], "form": row["form"],
            "asset_id": row["asset_id"], "glb_url": row["glb_url"],
            "mount": row["mount"], "relation": row["relation"],
            "position_local_cm": [x, y, z],
            "position_floor_cm": [g.r(x + ox), g.r(y + oy), z],
            "rotation_deg": row["rotation_deg"],
            "extent_xy_cm": [w, d],
            "z_range_cm": [g.r(z + bb["min"][2]), g.r(z + bb["max"][2])],
            "footprint_floor_cm": [g.r(x + ox - w / 2), g.r(y + oy - d / 2), g.r(x + ox + w / 2), g.r(y + oy + d / 2)],
        })
    by_id = {it["id"]: it for it in items}
    stations, gaps = [], []
    if recipe == "v2_kitchen_run":
        for s in KITCHEN_STATIONS:
            host = by_id[s["on"]]
            installed = s["station"] in by_id
            stations.append({"station": s["station"], "on": s["on"], "footprint_floor_cm": host["footprint_floor_cm"],
                             "status": "installed_verified" if installed else "reserved_asset_gap"})
            if not installed:
                gaps.append({"station": s["station"], "code": s["gap"], "wanted_asset": s["wanted_asset"],
                             "reason": s["reason"]})
    val = compiled["validation"]
    return {
        "status": "ok" if val.get("ok") else "invalid",
        "recipe": recipe, "strategy": "v2_fixture_enumeration", "candidates_checked": tried,
        "local_checks": local,
        "scene_items": rows,
        "validation": {"ok": bool(val.get("ok")),
                       "errors": sorted({e.get("code") for e in val.get("errors", [])}),
                       "warnings": sorted({e.get("code") for e in val.get("warnings", [])})},
        "items": items,
        # use zones are walk-to targets for G8; reserved zones only stay free
        "use_zones": [{"name": n, "floor_cm": _to_floor(r, origin)} for n, r in book.keep if n not in RESERVED_ONLY],
        "reserved_zones": [{"name": n, "floor_cm": _to_floor(r, origin)} for n, r in book.keep if n in RESERVED_ONLY],
        "stations": stations, "asset_gaps": gaps,
    }
