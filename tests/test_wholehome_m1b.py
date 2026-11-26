"""M1b: opt-in wall face alignment (flush_room_faces) and from_corner opening placement."""
from __future__ import annotations

import copy
import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import geometry as geo  # noqa: E402
from wholehome import svg, validator, wallgraph  # noqa: E402

EXAMPLES = ROOT / "cloud" / "wholehome" / "examples"
# Result fingerprints of the M0.5 examples at the approved M0.5 head 5a20d67.
# M1b must not change default (centred) output by a single byte.
M05_FINGERPRINTS = {
    "three_space.v0.json": "5b486fe6737e2e9aa9870849ff4b0a72f6585f18d1a405dfb0d8e0b8d5f522ac",
    "l_shape.v0.json": "dfc2fde63dd003a6f50a0e1a1f63e4f835979e0ca1e57a7f662467aa58e0cb7b",
}


def load(name="three_space.v0.json"):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def opening(plan, oid):
    return next(o for o in plan["openings"] if o["id"] == oid)


def codes(result):
    out = [e["code"] for e in result.get("errors", [])]
    for gate in result.get("gates", []):
        for key in ("problems", "constraint_errors"):
            out += [e["code"] for e in gate["detail"].get(key, [])]
    return out


def gates(result):
    return {x["id"]: x for x in result["gates"]}


def mixed_side_plan():
    """The M0.5 MIXED_THICKNESS_ON_ROOM_SIDE case: three_space without the study,
    so living's north side is interior (bedroom) for 560 cm and exterior for 440 cm."""
    p = load()
    p["spaces"] = [s for s in p["spaces"] if s["id"] != "study"]
    p["openings"] = [o for o in p["openings"] if o["id"] not in ("door_study", "win_study")]
    return p


def geometry_only(plan):
    return validator.evaluate(plan, furnish=False)


class DefaultOutputUnchanged(unittest.TestCase):
    def test_m05_examples_keep_their_fingerprints(self):
        for name, want in M05_FINGERPRINTS.items():
            out = subprocess.run([sys.executable, str(ROOT / "cloud" / "wholehome" / "run_m05.py"),
                                  str(EXAMPLES / name), "--out", "unused", "--print-fingerprint"],
                                 capture_output=True, text=True, check=True)
            self.assertEqual(out.stdout.strip(), want, name)

    def test_explicit_centered_equals_omitted(self):
        a = geometry_only(load())
        p = load(); p["wall_alignment"] = "centered"
        b = geometry_only(p)
        self.assertEqual(validator.canonical(a), validator.canonical(b))
        self.assertNotIn("wall_alignment", a["graph"])
        self.assertTrue(all("face_offsets_cm" not in w for w in a["graph"]["walls"]))

    def test_invalid_alignment_value(self):
        p = load(); p["wall_alignment"] = "flush"
        r = geometry_only(p)
        self.assertEqual(r["status"], "invalid")
        self.assertIn("INVALID_WALL_ALIGNMENT", codes(r))


class FlushRoomFaces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = mixed_side_plan(); p["wall_alignment"] = "flush_room_faces"
        cls.result = validator.evaluate(p)
        cls.g = gates(cls.result)
        cls.walls = {w["id"]: w for w in cls.result["graph"]["walls"]}
        cls.rooms = {r["id"]: r for r in cls.result["graph"]["rooms"]}

    def test_mixed_side_still_fails_without_the_rule(self):
        r = geometry_only(mixed_side_plan())
        self.assertFalse(r["ok"])
        self.assertIn("MIXED_THICKNESS_ON_ROOM_SIDE", codes(r))

    def test_mixed_side_passes_all_gates_with_the_rule(self):
        self.assertTrue(self.result["ok"], (self.result.get("failed_gates"), codes(self.result)))
        self.assertEqual(len(self.g), 7)
        self.assertTrue(all(x["pass"] for x in self.g.values()))

    def test_room_side_is_straight_at_the_largest_half_thickness(self):
        living = self.rooms["living"]
        self.assertEqual(living["net_polygon_cm"], [[12.0, 12.0], [988.0, 12.0], [988.0, 408.0], [12.0, 408.0]])
        north = living["side_walls"][2]
        kinds = sorted({self.walls[w]["kind"] for w in north})
        self.assertEqual(kinds, ["exterior", "interior"])   # really a mixed side
        self.assertEqual(self.result["rooms"][[r["id"] for r in self.result["rooms"]].index("living")]
                         ["v1_space"]["shell"]["type"], "rect")

    def test_thinner_wall_is_thickened_toward_that_room_only(self):
        w = next(w for w in self.walls.values() if w["spaces"] == ["bedroom", "living"])
        self.assertEqual(w["thickness_cm"], 12.0)          # nominal thickness kept
        self.assertEqual(wallgraph.face_offset(w, "living"), 12.0)
        self.assertEqual(wallgraph.face_offset(w, "bedroom"), 6.0)
        self.assertEqual(w["solid_rect_cm"][1], 408.0)     # flush with living's net edge
        self.assertEqual(w["solid_rect_cm"][3], 426.0)     # bedroom face unchanged (420 + 6)
        self.assertEqual(self.rooms["bedroom"]["net_polygon_cm"][0], [12.0, 426.0])

    def test_area_closure_below_half_percent(self):
        d = self.g["G4_area"]["detail"]
        self.assertLess(d["closure_error_ratio"], 0.005)
        self.assertEqual(d["closure_error_ratio"], 0.0)
        self.assertAlmostEqual(d["net_total_m2"] + d["wall_m2"], d["gross_m2"], places=4)
        self.assertEqual(self.g["G2_wall_thickness"]["detail"]["net_wall_overlap_cm2"], 0)
        self.assertEqual(self.g["G3_room_geometry"]["detail"]["uncovered_gap_cm2"], 0)

    def test_shared_door_aligned_on_both_faces(self):
        rows = [r for r in self.g["G2_wall_thickness"]["detail"]["openings_checked"]
                if r["opening"] == "door_bedroom"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["floor_interval"], rows[1]["floor_interval"])
        self.assertTrue(all(r["v1_attached"] for r in rows))
        self.assertEqual({r["room"]: r["face_offset_cm"] for r in rows}, {"bedroom": 6.0, "living": 12.0})
        self.assertEqual(self.g["G5_door_both_sides"]["detail"]["missing"], [])
        zones = {z["room"]: z["clear_zone_floor_cm"] for z in self.g["G6_passage"]["detail"]["door_clear_zones"]
                 if z["door"] == "door_bedroom"}
        self.assertEqual(zones["living"][3], 408.0)       # zone starts at the flush living face
        self.assertEqual(zones["bedroom"][1], 426.0)

    def test_flush_example_passes_and_is_deterministic(self):
        plan = load("flush_faces.v0.json")
        a = validator.evaluate(plan)
        self.assertTrue(a["ok"], (a.get("failed_gates"), codes(a)))
        b = validator.evaluate(copy.deepcopy(plan))
        self.assertEqual(validator.canonical(a), validator.canonical(b))
        text = svg.render(a)
        self.assertIn("M1b flush", text)
        self.assertEqual(text.count('data-wall="'), len(a["graph"]["walls"]))

    def test_flush_without_mixed_sides_keeps_room_nets(self):
        base = geometry_only(load())
        p = load(); p["wall_alignment"] = "flush_room_faces"
        flush = geometry_only(p)
        self.assertTrue(flush["ok"], codes(flush))
        self.assertEqual([r["net_polygon_cm"] for r in base["graph"]["rooms"]],
                         [r["net_polygon_cm"] for r in flush["graph"]["rooms"]])
        self.assertEqual(gates(base)["G4_area"]["detail"]["gross_m2"], gates(flush)["G4_area"]["detail"]["gross_m2"])

    def test_opening_may_not_cut_a_crossing_wall_outside_any_room(self):
        p = load("flush_faces.v0.json")
        o = opening(p, "win_living_north"); o.pop("from_corner"); o["offset_cm"] = 0
        self.assertIn("OPENING_INTO_WALL_JUNCTION", codes(geometry_only(p)))

    def test_unresolvable_eccentric_cross_junction_is_rejected(self):
        # Four rooms meet at (500,400); A's east side and D's south side are both mixed,
        # so the east arm would have to reach into C. Reject instead of guessing.
        plan = {"schema": wallgraph.SCHEMA, "id": "cross", "wall_alignment": "flush_room_faces",
                "wall_thickness_cm": {"exterior": 24, "interior": 12},
                "spaces": [
                    {"id": "a", "boundary_cm": [[0, 0], [500, 0], [500, 400], [0, 400]]},
                    {"id": "b", "boundary_cm": [[500, 200], [800, 200], [800, 400], [500, 400]]},
                    {"id": "c", "boundary_cm": [[0, 400], [500, 400], [500, 800], [0, 800]]},
                    {"id": "d", "boundary_cm": [[500, 400], [1000, 400], [1000, 800], [500, 800]]}],
                "openings": []}
        r = geometry_only(plan)
        self.assertEqual(r["status"], "invalid")
        self.assertIn("FLUSH_JUNCTION_UNRESOLVED", codes(r))
        plan.pop("wall_alignment")
        self.assertIn("MIXED_THICKNESS_ON_ROOM_SIDE", codes(geometry_only(plan)))


def corner_plan_for(plan, oid, space, corner, clear):
    p = copy.deepcopy(plan)
    o = opening(p, oid)
    o.pop("offset_cm", None)
    o["from_corner"] = {"space": space, "corner": corner, "clear_cm": clear}
    return p


class FromCorner(unittest.TestCase):
    def assert_round_trip(self, plan):
        base = geometry_only(plan)
        self.assertTrue(base["ok"], codes(base))
        graph = base["graph"]
        walls = {w["id"]: w for w in graph["walls"]}
        rooms = {r["id"]: r for r in graph["rooms"]}
        checked = 0
        for o in graph["openings"]:
            wall = walls[o["wall"]]
            horiz = wall["start_cm"][1] == wall["end_cm"][1]
            k = 0 if horiz else 1
            lo, hi = sorted(pt[k] for pt in o["centerline_cm"])
            for sid in o["spaces"]:
                net = rooms[sid]["net_polygon_cm"]
                idx = next(i for i, ids in enumerate(rooms[sid]["side_walls"]) if o["wall"] in ids)
                ends = sorted((net[idx][k], net[(idx + 1) % len(net)][k]))
                for corner, clear in ((wallgraph.CORNERS[horiz][0], lo - ends[0]),
                                      (wallgraph.CORNERS[horiz][1], ends[1] - hi)):
                    r = geometry_only(corner_plan_for(plan, o["id"], sid, corner, clear))
                    self.assertTrue(r["ok"], (o["id"], sid, corner, codes(r)))
                    got = next(x for x in r["graph"]["openings"] if x["id"] == o["id"])
                    echo = got.pop("from_corner")
                    self.assertEqual(got, o)                     # identical centreline + local projection
                    self.assertEqual((echo["space"], echo["corner"]), (sid, corner))
                    fc_rows = gates(r)["G2_wall_thickness"]["detail"]["from_corner_checked"]
                    self.assertEqual([x["v1_clear_cm"] for x in fc_rows], [geo.r(clear)])
                    checked += 1
        return checked

    def test_round_trip_equals_centreline_offset_centered(self):
        self.assertEqual(self.assert_round_trip(load()), 16)      # 6 openings, 8 room sides, 2 corners each

    def test_round_trip_equals_centreline_offset_flush(self):
        p = mixed_side_plan(); p["wall_alignment"] = "flush_room_faces"
        self.assertGreater(self.assert_round_trip(p), 0)

    def test_corner_is_the_inner_face_not_the_centreline_node(self):
        # door_bedroom sits 400..490 on W02 (centreline from x=0); living's inner west face is x=12.
        r = geometry_only(corner_plan_for(load(), "door_bedroom", "living", "west", 388))
        o = next(x for x in r["graph"]["openings"] if x["id"] == "door_bedroom")
        self.assertEqual(o["offset_cm"], 400.0)
        self.assertEqual(o["from_corner"]["inner_corner_cm"], [12.0, 414.0])

    def test_space_may_be_omitted_only_on_a_one_room_wall(self):
        p = load(); o = opening(p, "win_living"); o.pop("offset_cm")
        o["from_corner"] = {"corner": "west", "clear_cm": 138}
        r = geometry_only(p)
        self.assertTrue(r["ok"], codes(r))
        self.assertEqual(opening(r["graph"], "win_living")["offset_cm"], 150.0)
        p = load(); o = opening(p, "door_bedroom"); o.pop("offset_cm")
        o["from_corner"] = {"corner": "west", "clear_cm": 388}
        self.assertIn("AMBIGUOUS_CORNER_SPACE", codes(geometry_only(p)))

    def test_invalid_corner_for_wall_orientation(self):
        r = geometry_only(corner_plan_for(load(), "door_bedroom", "living", "north", 10))
        self.assertEqual(r["status"], "invalid")
        self.assertIn("INVALID_CORNER", codes(r))
        r = geometry_only(corner_plan_for(load(), "door_bedroom", "living", "middle", 10))
        self.assertIn("INVALID_CORNER", codes(r))

    def test_space_not_beside_the_wall(self):
        self.assertIn("CORNER_SPACE_NOT_ON_WALL",
                      codes(geometry_only(corner_plan_for(load(), "door_bedroom", "study", "west", 10))))

    def test_both_offset_and_from_corner_is_ambiguous(self):
        p = load(); opening(p, "door_bedroom")["from_corner"] = {"space": "living", "corner": "west", "clear_cm": 388}
        self.assertIn("AMBIGUOUS_OPENING_POSITION", codes(geometry_only(p)))

    def test_malformed_from_corner(self):
        for bad in ("west", {"space": "living", "corner": "west", "clear_cm": -1},
                    {"space": "living", "corner": "west", "clear_cm": float("nan")},
                    {"space": "living", "corner": "west", "clear_cm": True},
                    {"space": "living", "corner": "west", "clear_cm": 10, "offset_cm": 3}):
            p = load(); o = opening(p, "door_bedroom"); o.pop("offset_cm"); o["from_corner"] = bad
            self.assertIn("INVALID_FROM_CORNER", codes(geometry_only(p)), bad)

    def test_clear_distance_beyond_the_wall(self):
        r = geometry_only(corner_plan_for(load(), "door_bedroom", "living", "west", 600))
        self.assertIn("OPENING_OUTSIDE_WALL", codes(r))
        # measured from living's east inner corner (x=988) the door would start west of W02's start node
        r = geometry_only(corner_plan_for(load(), "door_study", "living", "east", 1000))
        self.assertIn("OPENING_OUTSIDE_WALL", codes(r))

    def test_clear_distance_into_wall_junction(self):
        # 428 cm from living's inner east corner (x=988) puts door_bedroom at 470..560 on W02:
        # inside W02, but through the bedroom|study wall on the bedroom side (bedroom face x=554).
        r = geometry_only(corner_plan_for(load(), "door_bedroom", "living", "east", 428))
        self.assertIn("OPENING_INTO_WALL_JUNCTION", codes(r))

    def test_overlap_through_from_corner(self):
        # 600 cm from living's inner west corner -> 612..852 on W01, over door_entry (760..860)
        r = geometry_only(corner_plan_for(load(), "win_living", "living", "west", 600))
        self.assertIn("OPENINGS_OVERLAP", codes(r))

if __name__ == "__main__":
    unittest.main()
