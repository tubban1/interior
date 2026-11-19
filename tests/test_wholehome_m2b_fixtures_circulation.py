"""M2 phase 2: V2 wet-room / entry fixtures and the G8 furnished-circulation gate."""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

import layout_planner  # noqa: E402  (V1, read-only)
from wholehome import circulation, fixtures, floorplan, validator, wallgraph  # noqa: E402

BRIEF = ROOT / "cloud" / "wholehome" / "examples" / "brief_200_4b2l2b.v0.json"
M05 = ROOT / "cloud" / "wholehome" / "examples" / "three_space.v0.json"


def space(width, depth, openings, sid="bath"):
    return {"id": sid, "shell": {"type": "rect", "width": width, "depth": depth},
            "ceiling": {"height_cm": 280.0, "type": "flat"}, "context": {"orientation": "north", "time": "day"},
            "features": [], "openings": openings, "room_function": "multi_use",
            "surfaces": {"ceiling": {"color": "#F5F0E7", "material": "plaster"},
                         "floor": {"color": "#C99B68", "material": "oak"},
                         "wall": {"color": "#F3EDE2", "material": "paint"}}}


def door(wall, offset, width=80.0):
    return {"type": "door", "wall": wall, "offset_cm": offset, "width_cm": width, "height_cm": 210.0, "sill_cm": 0.0}


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-6


class Scenario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = floorplan.generate(json.loads(BRIEF.read_text(encoding="utf-8")))

    def rooms(self, v):
        return {r["id"]: r for r in v["evaluation"]["rooms"]}

    def test_wet_rooms_and_entry_use_published_fixtures(self):
        self.assertTrue(self.res["ok"], self.res.get("errors"))
        for v in self.res["variants"]:
            for rid, room in self.rooms(v).items():
                fz = room["furnishing"]
                roles = {i["id"] for i in fz["items"]}
                if rid.startswith("bathroom"):
                    self.assertEqual(fz["recipe"], "v2_bathroom")
                    self.assertTrue({"toilet", "vanity", "shower_screen", "shower_head"} <= roles, roles)
                elif rid == "kitchen":
                    self.assertEqual(fz["recipe"], "v2_kitchen_run")
                    self.assertTrue({"fridge", "sink_base", "prep_base", "cook_base"} <= roles, roles)
                elif rid == "entry":
                    self.assertEqual(roles, {"shoe_storage"})
                else:
                    continue
                self.assertEqual(fz["status"], "ok")
                self.assertTrue(fz["validation"]["ok"], fz["validation"])
                for it in fz["items"]:
                    self.assertTrue(it["asset_id"] and it["glb_url"].startswith("https://"), it)

    def test_kitchen_asset_gaps_are_explicit_never_faked(self):
        # The gap is real today: no published host can carry a sink or cooktop.
        for fam in ("kitchen_base", "countertop"):
            for a in fixtures.engine.TIERS.get((fam, "door" if fam == "kitchen_base" else "straight"), ()):
                self.assertEqual(a.get("support_surfaces") or a["metadata"].get("support_surfaces") or [], [],
                                 "a host surface now exists: place kitchen_sink/cooktop instead of reporting a gap")
        for v in self.res["variants"]:
            k = self.rooms(v)["kitchen"]["furnishing"]
            self.assertFalse({"kitchen_sink", "cooktop"} & {i["family"] for i in k["items"]})
            self.assertEqual(sorted(g["station"] for g in k["asset_gaps"]), ["cooking", "sink"])
            self.assertTrue(all(s["status"] == "reserved_asset_gap" for s in k["stations"]))
            row = next(r for r in v["furnish_policy"] if r["room"] == "kitchen")
            self.assertEqual(len(row["asset_gaps"]), 2)

    def test_use_zones_are_free_and_bodies_avoid_door_zones(self):
        for v in self.res["variants"]:
            g6 = next(x for x in v["evaluation"]["gates"] if x["id"] == "G6_passage")["detail"]
            for rid, room in self.rooms(v).items():
                fz = room["furnishing"]
                if not str(fz.get("recipe", "")).startswith("v2_"):
                    continue
                net = next(r["net_polygon_cm"] for r in v["evaluation"]["graph"]["rooms"] if r["id"] == rid)
                bx = (min(p[0] for p in net), min(p[1] for p in net), max(p[0] for p in net), max(p[1] for p in net))
                bodies = [i["footprint_floor_cm"] for i in fz["items"] if i["mount"] != "wall"]
                for z in fz["use_zones"] + fz["reserved_zones"]:
                    r = z["floor_cm"]
                    self.assertTrue(bx[0] - 1e-6 <= r[0] and r[2] <= bx[2] + 1e-6 and
                                    bx[1] - 1e-6 <= r[1] and r[3] <= bx[3] + 1e-6, (rid, z))
                    hits = [b for b in bodies if overlap(b, r)]
                    if z["name"] == "toilet_side":  # the slot contains the toilet itself
                        self.assertEqual(len(hits), 1, (rid, z))
                    else:
                        self.assertEqual(hits, [], (rid, z))
                for dz in (d["clear_zone_floor_cm"] for d in g6["door_clear_zones"] if d["room"] == rid):
                    self.assertEqual([b for b in bodies if overlap(b, dz)], [], (rid, dz))

    def test_g8_reached_every_door_side_and_use_zone(self):
        for v in self.res["variants"]:
            g8 = next(x for x in v["evaluation"]["gates"] if x["id"] == "G8_circulation")
            self.assertTrue(g8["pass"], g8["detail"]["problems"])
            d = g8["detail"]
            self.assertEqual(d["clear_width_cm"], 70.0)
            self.assertTrue(d["door_sides"] and all(x["reached"] for x in d["door_sides"]))
            self.assertGreaterEqual(len(d["use_zones"]), 8)  # 2 baths x 3 + kitchen aisle(s) + entry
            self.assertTrue(all(x["reached"] for x in d["use_zones"]))
            self.assertEqual(v["plan"]["extra_gates"], ["G8_circulation"])

    def test_g8_fails_when_furniture_cuts_the_corridor(self):
        v = self.res["variants"][0]
        ev = v["evaluation"]
        graph = ev["graph"]
        furnishing = {r["id"]: copy.deepcopy(r["furnishing"]) for r in ev["rooms"]}
        base = circulation.gate_circulation(graph, furnishing, validator._clearance_rect, validator._occupies_passage)
        self.assertTrue(base["pass"])
        corr = next(r for r in graph["rooms"] if r["id"].startswith("corridor"))
        xs = [p[0] for p in corr["net_polygon_cm"]]
        ys = [p[1] for p in corr["net_polygon_cm"]]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        box = ([min(xs), cy - 20, max(xs), cy + 20] if w < h else [cx - 20, min(ys), cx + 20, max(ys)])
        furnishing[corr["id"]] = {"status": "ok", "items": [{"id": "blocker", "footprint_floor_cm": box,
                                                               "z_range_cm": [0.0, 90.0]}]}
        cut = circulation.gate_circulation(graph, furnishing, validator._clearance_rect, validator._occupies_passage)
        self.assertFalse(cut["pass"])
        self.assertIn("DOOR_UNREACHABLE_FURNISHED", {p["code"] for p in cut["detail"]["problems"]})
        # a wall-height shelf above 2 m does not block walking
        furnishing[corr["id"]]["items"][0]["z_range_cm"] = [205.0, 240.0]
        self.assertTrue(circulation.gate_circulation(graph, furnishing, validator._clearance_rect,
                                                     validator._occupies_passage)["pass"])

    def test_stored_plan_revalidates_identically(self):
        v = self.res["variants"][0]
        again = validator.evaluate(v["plan"])
        self.assertEqual(validator.fingerprint(again), v["evaluation_fingerprint"])
        self.assertIn("G8_circulation", again["failed_gates"] + [g["id"] for g in again["gates"]])


class RepairAndRegression(unittest.TestCase):
    def test_t4_master_bedroom_pinch_is_caught_then_repaired(self):
        """V1 put a nightstand in the walking line of the t4 master bedroom
        (gaps 36 / 22 cm). G6's 75 cm door zone is clear, so only G8 sees that
        the ensuite cannot be reached. Moving the arrival door repairs it."""
        brief = json.loads(BRIEF.read_text(encoding="utf-8"))
        nb, _ = floorplan.parse_brief(brief)
        tpl = next(t for t in floorplan.ty.load_templates() if t["id"] == "t4_l_quiet_wing")
        c = floorplan._candidate(nb, tpl, 1.8, False, None)
        fplan, _ = floorplan._furnish_plan(c["plan"], c["types"])
        res = validator.evaluate(fplan)
        self.assertEqual(res["failed_gates"], ["G8_circulation"])
        g6 = next(x for x in res["gates"] if x["id"] == "G6_passage")
        self.assertTrue(g6["pass"])
        g8 = next(x for x in res["gates"] if x["id"] == "G8_circulation")["detail"]
        self.assertIn(("door_bathroom_2", "master_bedroom"),
                      {(p.get("door"), p.get("room")) for p in g8["problems"]})
        self.assertEqual(floorplan._blocked_doors(res), ["door_master_bedroom"])
        c2, _, _, res2, repairs = floorplan._furnish_with_repair(nb, c, None)
        self.assertTrue(res2["ok"], res2.get("failed_gates"))
        self.assertEqual(repairs[0]["blocked_doors"], ["door_master_bedroom"])

    def test_plans_without_extra_gates_are_unchanged(self):
        plan = json.loads(M05.read_text(encoding="utf-8"))
        res = validator.evaluate(plan)
        self.assertNotIn("G8_circulation", [g["id"] for g in res.get("gates", [])])
        bad = dict(plan, extra_gates=["G9_nope"])
        self.assertEqual(validator.evaluate(bad)["errors"][0]["code"], "INVALID_EXTRA_GATES")
        self.assertEqual(validator.evaluate(dict(plan, extra_gates="G8_circulation"))["status"], "invalid")

    def test_v1_recipes_not_extended(self):
        self.assertFalse({"kitchen", "bathroom", "entry", "v2_bathroom", "v2_kitchen_run", "v2_entry"}
                         & set(layout_planner.RECIPES))
        self.assertEqual(set(fixtures.V2_RECIPES), {"kitchen", "bathroom", "entry"})


class FixturePlanner(unittest.TestCase):
    def test_deterministic(self):
        sp = space(268, 232, [door("wall_D", 137.0)])
        a = fixtures.furnish("p", {"id": "bath"}, sp, (0.0, 0.0), "v2_bathroom")
        b = fixtures.furnish("p", {"id": "bath"}, copy.deepcopy(sp), (0.0, 0.0), "v2_bathroom")
        self.assertEqual(a["status"], "ok")
        self.assertEqual(validator.fingerprint(a), validator.fingerprint(b))

    def test_too_small_bathroom_fails_explicitly(self):
        res = fixtures.furnish("p", {"id": "bath"}, space(150, 150, [door("wall_A", 35.0)]), (0, 0), "v2_bathroom")
        self.assertEqual(res["status"], "failed")
        self.assertEqual(res["reason"], "FIXTURE_LAYOUT_UNSATISFIABLE")
        self.assertEqual(res["items"], [])

    def test_tall_items_stay_out_of_window_spans(self):
        win = {"type": "window", "wall": "wall_B", "offset_cm": 40.0, "width_cm": 300.0, "height_cm": 120.0,
               "sill_cm": 100.0}
        sp = space(260, 380, [door("wall_D", 20.0), win], sid="kitchen")
        res = fixtures.furnish("p", {"id": "kitchen"}, sp, (0, 0), "v2_kitchen_run")
        self.assertEqual(res["status"], "ok", res.get("errors"))
        for row in res["scene_items"]:
            p = row["place"]
            if p.get("wall") != "wall_B":
                continue
            w, _, h = fixtures._size((row["family"], row["form"]))
            lo, hi = p["along"] - w / 2, p["along"] + w / 2
            if h > win["sill_cm"]:
                self.assertFalse(lo < 340.0 and hi > 40.0, row["id"])

    def test_bodies_never_enter_door_clear_zones(self):
        sp = space(300, 250, [door("wall_A", 110.0), door("wall_C", 20.0)])
        res = fixtures.furnish("p", {"id": "bath"}, sp, (0, 0), "v2_bathroom")
        self.assertEqual(res["status"], "ok", res.get("errors"))
        layout = fixtures.engine.make_space(sp)
        room = fixtures._Room(layout, sp)
        # the reservation itself, independent of V1's own DOOR_BLOCKED check
        for d in room.doors:
            z = d["zone"]
            probe = (z[0] + 5, z[1] + 5, z[0] + 25, z[1] + 25)
            self.assertFalse(room.body_ok(probe, 50.0, None, (0, 0)), d)
            self.assertTrue(room.zone_ok(probe), "use zones may share door clear floor")
        for it in res["items"]:
            if it["mount"] == "wall":
                continue
            for d in room.doors:
                self.assertFalse(overlap(it["footprint_floor_cm"], d["zone"]), (it["id"], d))


class LocalReach(unittest.TestCase):
    def test_clear_width_threshold(self):
        # a 400 x 300 room split by a wall of furniture with one gap
        def gap(width):
            left = [0, 140, 150, 160]
            right = [150 + width, 140, 400, 160]
            return circulation.reach_local((0, 0, 400, 300), [left, right], [[0, 0, 400, 75]], [[0, 225, 400, 300]])[0]
        for w in (60, 65, 69, 70):
            self.assertFalse(gap(w), w)
        for w in (80, 85, 90):
            self.assertTrue(gap(w), w)
        for off in range(0, 10):  # never accepts <= 70 cm at any grid alignment
            self.assertFalse(circulation.reach_local((0, 0, 400, 300), [[0, 140, 150 + off * 0.5, 160],
                                                                         [220 + off * 0.5, 140, 400, 160]],
                                                     [[0, 0, 400, 75]], [[0, 225, 400, 300]])[0], off)


if __name__ == "__main__":
    unittest.main()
