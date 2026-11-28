"""M0.5 whole-home WallGraph spike: gates, failure cases, determinism, V1 isolation."""
from __future__ import annotations

import copy
import json
import os
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import svg, validator, wallgraph  # noqa: E402

EXAMPLES = ROOT / "cloud" / "wholehome" / "examples"


def load(name="three_space.v0.json"):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def opening(plan, oid):
    return next(o for o in plan["openings"] if o["id"] == oid)


def space(plan, sid):
    return next(s for s in plan["spaces"] if s["id"] == sid)


def codes(result):
    out = [e["code"] for e in result.get("errors", [])]
    for g in result.get("gates", []):
        for key in ("problems", "constraint_errors"):
            out += [e["code"] for e in g["detail"].get(key, [])]
    return out


class ThreeSpaceGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = validator.evaluate(load())
        cls.gates = {g["id"]: g for g in cls.result["gates"]}

    def test_all_gates_pass(self):
        self.assertTrue(self.result["ok"], self.result.get("failed_gates"))
        self.assertEqual(len(self.gates), 7)
        self.assertTrue(all(g["pass"] for g in self.gates.values()))

    def test_each_shared_wall_is_one_entity(self):
        graph = self.result["graph"]
        interior = [w for w in graph["walls"] if w["kind"] == "interior"]
        self.assertEqual(len(interior), 3)
        self.assertEqual(len(graph["walls"]), 10)
        self.assertEqual(self.gates["G1_shared_wall"]["detail"]["naive_per_room_wall_count"], 12)
        for w in interior:
            holders = [r["id"] for r in graph["rooms"] if any(w["id"] in side for side in r["side_walls"])]
            self.assertEqual(sorted(holders), w["spaces"])  # same entity referenced from both rooms
        pairs = {tuple(p["spaces"]): p["wall_ids"] for p in self.gates["G1_shared_wall"]["detail"]["adjacent_pairs"]}
        self.assertEqual(pairs, {("bedroom", "living"): ["W02"], ("living", "study"): ["W03"],
                                 ("bedroom", "study"): ["W08"]})

    def test_door_projects_to_both_faces_of_the_same_wall(self):
        door = next(o for o in self.result["graph"]["openings"] if o["id"] == "door_bedroom")
        self.assertEqual(sorted(door["local"]), ["bedroom", "living"])
        rows = [r for r in self.gates["G2_wall_thickness"]["detail"]["openings_checked"]
                if r["opening"] == "door_bedroom"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["floor_interval"], rows[1]["floor_interval"])
        self.assertTrue(all(r["face_offset_cm"] == 6 and r["v1_attached"] for r in rows))

    def test_area_closure_is_exact(self):
        d = self.gates["G4_area"]["detail"]
        self.assertLess(d["closure_error_ratio"], 0.005)
        self.assertAlmostEqual(d["gross_m2"], 10.24 * 8.24, places=4)
        self.assertAlmostEqual(d["net_total_m2"] + d["wall_m2"], d["gross_m2"], places=4)

    def test_rooms_reachable_and_door_zones_clear_both_sides(self):
        d = self.gates["G6_passage"]["detail"]
        self.assertEqual(d["reached"], ["bedroom", "living", "study"])
        zones = {(z["door"], z["room"]) for z in d["door_clear_zones"]}
        self.assertIn(("door_bedroom", "bedroom"), zones)
        self.assertIn(("door_bedroom", "living"), zones)
        self.assertEqual(len(zones), 5)

    def test_real_published_assets_compiled(self):
        d = self.gates["G7_furniture"]["detail"]
        self.assertGreaterEqual(d["total_items"], 9)
        for row in d["rooms"]:
            self.assertEqual(row["status"], "ok")
            self.assertTrue(row["v1_validation_ok"])
            self.assertGreater(row["item_count"], 0)
        for room in self.result["rooms"]:
            for it in room["furnishing"]["items"]:
                self.assertTrue(it["glb_url"].startswith("https://"))
                self.assertTrue(it["asset_id"])

    def test_svg_is_drawn_from_graph(self):
        text = svg.render(self.result)
        self.assertEqual(len(re.findall(r'data-wall="W\d+"', text)), 10)
        self.assertEqual(text.count("data-asset="), self.gates["G7_furniture"]["detail"]["total_items"])


class Determinism(unittest.TestCase):
    def test_in_process_repeat_is_identical(self):
        a = validator.evaluate(load())
        b = validator.evaluate(load())
        self.assertEqual(validator.canonical(a), validator.canonical(b))

    def test_separate_processes_with_different_hash_seeds(self):
        prints = set()
        for seed in ("0", "1", "4242"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            out = subprocess.run([sys.executable, str(ROOT / "cloud" / "wholehome" / "run_m05.py"),
                                  str(EXAMPLES / "three_space.v0.json"), "--out", "unused",
                                  "--print-fingerprint"], capture_output=True, text=True, env=env, check=True)
            prints.add(out.stdout.strip())
        self.assertEqual(len(prints), 1)
        self.assertRegex(prints.pop(), r"^[0-9a-f]{64}$")


class LShapePolygonProjection(unittest.TestCase):
    def test_l_shaped_room_uses_v1_polygon_shell(self):
        r = validator.evaluate(load("l_shape.v0.json"))
        self.assertTrue(r["ok"], r.get("failed_gates"))
        living = next(x for x in r["rooms"] if x["id"] == "living")
        self.assertEqual(living["v1_space"]["shell"]["type"], "polygon")
        pair = r["gates"][0]["detail"]["adjacent_pairs"]
        self.assertEqual(len(pair[0]["wall_ids"]), 2)  # two straight walls between the same rooms


class FailureCases(unittest.TestCase):
    def geometry_only(self, plan):
        return validator.evaluate(plan, furnish=False)

    def test_door_too_narrow(self):
        p = load(); opening(p, "door_bedroom")["width_cm"] = 60
        r = self.geometry_only(p)
        self.assertEqual((r["ok"], r["status"]), (False, "invalid"))
        self.assertIn("DOOR_TOO_NARROW", codes(r))

    def test_unreachable_room(self):
        p = load(); p["openings"] = [o for o in p["openings"] if o["id"] != "door_study"]
        r = self.geometry_only(p)
        self.assertFalse(r["ok"])
        self.assertIn("G6_passage", r["failed_gates"])
        self.assertIn("UNREACHABLE_SPACE", codes(r))

    def test_detached_room_and_door_without_shared_wall(self):
        p = load(); space(p, "study")["boundary_cm"] = [[1200, 420], [1640, 420], [1640, 800], [1200, 800]]
        r = self.geometry_only(p)
        self.assertIn("DETACHED_SPACE", codes(r))
        # Adjacent but door placed between spaces that do not touch:
        p = load(); opening(p, "door_study")["between"] = ["bedroom", "exterior"]; opening(p, "door_study")["side"] = "east"
        self.assertIn("NO_SHARED_WALL", codes(self.geometry_only(p)))

    def test_missing_entrance(self):
        p = load(); p["entrance_opening"] = "win_living"
        r = self.geometry_only(p)
        self.assertIn("NO_ENTRANCE", codes(r))

    def test_zero_length_wall_segment(self):
        p = load(); space(p, "study")["boundary_cm"].insert(1, [560, 420])
        r = self.geometry_only(p)
        self.assertIn("INVALID_WALL_SEGMENT", codes(r))

    def test_non_rectilinear_is_unsupported_not_approximated(self):
        p = load(); space(p, "study")["boundary_cm"] = [[560, 420], [1000, 420], [1000, 800], [600, 800]]
        r = self.geometry_only(p)
        self.assertEqual(r["status"], "unsupported")
        self.assertIn("NON_RECTILINEAR_UNSUPPORTED", codes(r))
        self.assertNotIn("graph", r)

    def test_self_intersecting_boundary(self):
        p = load(); space(p, "study")["boundary_cm"] = [[560, 420], [800, 420], [800, 700], [700, 700],
                                                         [700, 500], [1000, 500], [1000, 800], [560, 800]]
        r = self.geometry_only(p)
        self.assertIn("SELF_INTERSECTING_BOUNDARY", codes(r))

    def test_overlapping_spaces(self):
        p = load(); space(p, "study")["boundary_cm"] = [[500, 420], [1000, 420], [1000, 800], [500, 800]]
        r = self.geometry_only(p)
        self.assertIn("SPACE_OVERLAP", codes(r))

    def test_near_miss_gap(self):
        p = load(); space(p, "study")["boundary_cm"] = [[580, 420], [1000, 420], [1000, 800], [580, 800]]
        r = self.geometry_only(p)
        self.assertIn("ABNORMAL_GAP", codes(r))

    def test_enclosed_gap(self):
        ring = {"schema": wallgraph.SCHEMA, "id": "ring", "wall_thickness_cm": {"exterior": 24, "interior": 12},
                "spaces": [
                    {"id": "a", "boundary_cm": [[0, 0], [900, 0], [900, 300], [0, 300]]},
                    {"id": "b", "boundary_cm": [[0, 300], [300, 300], [300, 600], [0, 600]]},
                    {"id": "c", "boundary_cm": [[600, 300], [900, 300], [900, 600], [600, 600]]},
                    {"id": "d", "boundary_cm": [[0, 600], [900, 600], [900, 900], [0, 900]]}],
                "openings": []}
        r = self.geometry_only(ring)
        self.assertIn("ENCLOSED_GAP", codes(r))

    def test_mixed_thickness_on_one_room_side(self):
        p = load(); p["spaces"] = [s for s in p["spaces"] if s["id"] != "study"]
        p["openings"] = [o for o in p["openings"] if o["id"] not in ("door_study", "win_study")]
        r = self.geometry_only(p)
        self.assertIn("MIXED_THICKNESS_ON_ROOM_SIDE", codes(r))

    def test_unknown_wall_and_outside_wall(self):
        p = load(); o = opening(p, "win_living"); o.pop("between"); o.pop("side"); o["wall"] = "W99"
        self.assertIn("UNKNOWN_WALL", codes(self.geometry_only(p)))
        p = load(); opening(p, "win_study")["offset_cm"] = 400
        self.assertIn("OPENING_OUTSIDE_WALL", codes(self.geometry_only(p)))

    def test_door_running_into_wall_junction(self):
        p = load(); opening(p, "door_study")["offset_cm"] = 0
        self.assertIn("OPENING_INTO_WALL_JUNCTION", codes(self.geometry_only(p)))

    def test_window_on_interior_wall(self):
        p = load(); opening(p, "door_study")["type"] = "window"; opening(p, "door_study")["sill_cm"] = 90
        self.assertIn("WINDOW_ON_INTERIOR_WALL", codes(self.geometry_only(p)))

    def test_overlapping_openings(self):
        p = load(); opening(p, "win_living")["offset_cm"] = 700
        self.assertIn("OPENINGS_OVERLAP", codes(self.geometry_only(p)))

    def test_area_constraint_unmet_conflict_infeasible(self):
        p = load(); space(p, "bedroom")["min_net_area_m2"] = 25
        r = self.geometry_only(p)
        self.assertEqual(r["status"], "needs_input")
        self.assertIn("AREA_CONSTRAINT_UNMET", codes(r))
        p = load(); space(p, "study")["max_net_area_m2"] = 5
        self.assertIn("AREA_CONSTRAINT_CONFLICT", codes(self.geometry_only(p)))
        p = load(); space(p, "living")["min_net_area_m2"] = 80
        self.assertIn("AREA_CONSTRAINT_INFEASIBLE", codes(self.geometry_only(p)))

    def test_door_clearance_check_is_independent_of_planner(self):
        r = validator.evaluate(load(), furnish=False)
        graph = r["graph"]
        zone = next(z for z in next(g for g in r["gates"] if g["id"] == "G6_passage")["detail"]["door_clear_zones"]
                    if z["door"] == "door_bedroom" and z["room"] == "bedroom")
        a, b, c, d = zone["clear_zone_floor_cm"]
        fake = {"bedroom": {"items": [{"id": "box", "mount": "floor", "relation": "wall",
                                       "footprint_floor_cm": [a + 10, b + 10, a + 50, b + 40]}],
                            "validation": {"errors": []}}}
        gate = validator.gate_passage(graph, {}, fake)
        self.assertFalse(gate["pass"])
        self.assertIn("DOOR_CLEARANCE_BLOCKED", [p["code"] for p in gate["detail"]["problems"]])


class ReviewBlockerRegressions(unittest.TestCase):
    """ChatGPT M0.5 review (PR #162, head e4c931e): two passage-validation holes."""

    # ---- Blocker 1: every traversable opening type obeys the same width/sill rules
    def test_narrow_arch_is_rejected(self):
        p = load(); o = opening(p, "door_bedroom"); o["type"] = "arch"; o["width_cm"] = 50
        r = validator.evaluate(p, furnish=True)
        self.assertFalse(r["ok"])
        self.assertIn("PASSAGE_TOO_NARROW", codes(r))

    def test_narrow_french_window_entrance_is_rejected(self):
        p = load(); o = opening(p, "door_entry"); o["type"] = "french_window"; o["width_cm"] = 60
        self.assertIn("PASSAGE_TOO_NARROW", codes(validator.evaluate(p, furnish=False)))

    def test_raised_arch_is_not_walkable(self):
        p = load(); o = opening(p, "door_bedroom"); o["type"] = "arch"; o["sill_cm"] = 30
        self.assertIn("PASSAGE_SILL", codes(validator.evaluate(p, furnish=False)))

    def test_wide_arch_passes_with_both_sides_and_clear_zones(self):
        p = load(); opening(p, "door_bedroom")["type"] = "arch"
        r = validator.evaluate(p, furnish=True)
        self.assertTrue(r["ok"], r.get("failed_gates"))
        gates = {g["id"]: g for g in r["gates"]}
        both = [x for x in gates["G5_door_both_sides"]["detail"]["interior_doors"] if x["door"] == "door_bedroom"]
        self.assertEqual(both[0]["recognised_by"], {"bedroom": True, "living": True})
        zones = {(z["door"], z["room"], z["type"]) for z in gates["G6_passage"]["detail"]["door_clear_zones"]}
        self.assertIn(("door_bedroom", "bedroom", "arch"), zones)
        self.assertIn(("door_bedroom", "living", "arch"), zones)
        # V1 projection carries door clearance semantics; graph keeps the real type
        arch = next(o for o in r["graph"]["openings"] if o["id"] == "door_bedroom")
        self.assertEqual(arch["type"], "arch")
        self.assertEqual({v["v1_type"] for v in arch["local"].values()}, {"door"})

    def test_independent_check_catches_v1_blind_spot_without_projection_fix(self):
        from unittest import mock
        p = load(); opening(p, "door_bedroom")["type"] = "arch"
        with mock.patch.object(wallgraph, "v1_opening_type", lambda t: t):
            r = validator.evaluate(p, furnish=True)
        self.assertFalse(r["ok"])
        self.assertIn("G6_passage", r["failed_gates"])
        self.assertIn("DOOR_CLEARANCE_BLOCKED", codes(r))

    # ---- Blocker 2: clearance is decided by physical occupancy, not relation name
    def _zone_and_graph(self, door="door_bedroom", room="bedroom", plan=None):
        r = validator.evaluate(plan or load(), furnish=False)
        g6 = next(g for g in r["gates"] if g["id"] == "G6_passage")
        zone = next(z for z in g6["detail"]["door_clear_zones"] if z["door"] == door and z["room"] == room)
        return r["graph"], zone["clear_zone_floor_cm"]

    def _passage(self, item, room="bedroom", **kw):
        graph, (a, b, c, d) = self._zone_and_graph(room=room, **kw)
        base = {"id": "probe", "footprint_floor_cm": [a + 10, b + 10, a + 50, b + 40]}
        base.update(item)
        return validator.gate_passage(graph, {}, {room: {"items": [base], "validation": {"errors": []}}})

    def assertBlocked(self, gate):
        self.assertFalse(gate["pass"])
        self.assertIn("DOOR_CLEARANCE_BLOCKED", [p["code"] for p in gate["detail"]["problems"]])

    def test_floor_item_with_attach_to_relation_still_blocks(self):
        self.assertBlocked(self._passage({"mount": "floor", "relation": "attach_to", "z_range_cm": [0, 80]}))

    def test_floor_item_with_wall_relation_blocks(self):
        self.assertBlocked(self._passage({"mount": "floor", "relation": "wall", "z_range_cm": [0, 80]}))

    def test_low_wall_mounted_item_blocks(self):
        self.assertBlocked(self._passage({"mount": "wall", "relation": "wall", "z_range_cm": [40, 120]}))

    def test_item_without_height_data_is_treated_as_blocking(self):
        self.assertBlocked(self._passage({"mount": "host", "relation": "on"}))

    def test_item_above_head_height_does_not_block(self):
        gate = self._passage({"mount": "wall", "relation": "wall", "z_range_cm": [215, 260]})
        self.assertTrue(gate["pass"], gate["detail"]["problems"])

    def test_arch_clear_zone_is_checked_too(self):
        p = load(); opening(p, "door_bedroom")["type"] = "arch"
        self.assertBlocked(self._passage({"mount": "floor", "relation": "attach_to", "z_range_cm": [0, 80]},
                                         plan=p))

    def test_real_furniture_records_vertical_extent(self):
        r = validator.evaluate(load())
        for room in r["rooms"]:
            for it in room["furnishing"]["items"]:
                lo, hi = it["z_range_cm"]
                self.assertLess(lo, hi)


class V1Isolation(unittest.TestCase):
    """M0.5 must remain compatible with the unified, opt-in V2 bridge."""
    def test_no_unapproved_v1_module_imports_wholehome(self):
        # Two opt-in unified project adapters are deliberately reviewed bridges,
        # not permission for arbitrary V1 modules to import wholehome.
        approved = {"cloud/main.py", "cloud/anonymous_mcp.py",
                    "cloud/unified_design.py", "cloud/unified_mcp.py",
                    "cloud/general_design.py",
                    "cloud/public/wholehome-viewer.js", "cloud/ui/wholehome.html"}
        offenders = []
        for base in ("cloud", "mcp", "web"):
            for path in (ROOT / base).rglob("*"):
                if (not path.is_file() or path.suffix not in (".py", ".js", ".json", ".html")
                        or "wholehome" in path.parts or "__pycache__" in path.parts):
                    continue
                rel = path.relative_to(ROOT).as_posix()
                if "wholehome" in path.read_text(encoding="utf8", errors="ignore") and rel not in approved:
                    offenders.append(rel)
        self.assertEqual(offenders, [])

    def test_public_tool_surface_keeps_v2_feature_flag(self):
        text = (ROOT / "cloud" / "anonymous_mcp.py").read_text(encoding="utf-8")
        self.assertIn('os.getenv("INTERIOR_WHOLEHOME_V2_ENABLED") == "1"', text)
        self.assertIn('from wholehome import mcp_tools', text)
        self.assertNotIn("WallGraph", text)
