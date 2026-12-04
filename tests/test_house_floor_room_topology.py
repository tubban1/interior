"""M4.1: authored multi-storey topology, not partition meshes or egress."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cloud"))
from wholehome.curved_geometry import SCHEMA as CURVE, CurveError
from wholehome.realworld_profile import SCHEMA as SITE, audit
from wholehome.house_scene import build
from tests.test_curved_wallgraph_tjunction import layout


def rectangle(x,y,w,h,basis="concept"):
    pts=[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
    return {"schema":CURVE,"coordinate_basis":basis,"segments":[
        {"kind":"line","start_cm":pts[i],"end_cm":pts[(i+1)%4]} for i in range(4)]}


def building():
    lower={"id":"ground","elevation_cm":0,"clear_height_cm":270,
           "envelope":rectangle(0,0,1000,800),
           "fixed_obstacles":[{"id":"column","kind":"column",
                               "boundary":rectangle(100,600,40,40)}]}
    upper={"id":"upper","elevation_cm":300,"clear_height_cm":270,
           "envelope":rectangle(0,0,1000,800),
           "voids":[{"id":"stairs_void","kind":"stairs_void",
                     "boundary":rectangle(200,200,160,250)}]}
    for level in (lower,upper):
        level["room_layout"]={"spaces":layout()["spaces"],"wall_thickness_cm":20}
    return {"schema":SITE,"jurisdiction":{"country":"CH"},
            "required_features":["multi_storey","vertical_connector"],
            "storeys":[lower,upper],
            "vertical_connections":[{"id":"stairs","kind":"stair","from":"ground",
                "to":"upper","footprint":rectangle(220,220,120,200),
                "from_landing_cm":[280,200],"to_landing_cm":[280,480]}]}


class HouseFloorTopology(unittest.TestCase):
    def test_level_scoped_rooms_and_analytic_exclusions(self):
        result=build(building())
        self.assertFalse(result["full_3d_complete"])
        self.assertFalse(result["release_approved"])
        self.assertEqual(result["status"],"geometry_validated_only")
        lower,upper=(s["room_graph"] for s in result["levels"])
        self.assertEqual([lower["level_id"],upper["level_id"]],["ground","upper"])
        for graph in (lower,upper):
            self.assertEqual(graph["status"],"room_partition_geometry_validated")
            self.assertTrue(graph["partition_mesh_verified"])
            self.assertFalse(graph["egress_verified"])
            self.assertEqual(len(graph["rooms"]),3)
            self.assertEqual(len(graph["shared_wall_adjacencies"]),3)
        self.assertAlmostEqual(lower["usable_indoor_area_m2"],79.84)
        self.assertAlmostEqual(upper["usable_indoor_area_m2"],76)
        self.assertAlmostEqual(sum(r["area_m2"] for r in lower["rooms"]),79.84)
        self.assertAlmostEqual(sum(r["area_m2"] for r in upper["rooms"]),76)
        self.assertAlmostEqual(upper["rooms"][0]["excluded_area_m2"],4)
        self.assertNotIn("mesh",upper)
        self.assertEqual([len(l["mesh"]["partitions"]) for l in result["levels"]],[3,3])
        self.assertAlmostEqual(result["totals"]["unobstructed_floor_area_m2"],155.84)

    def test_partition_crossing_column_rejected_even_in_plain_audit(self):
        site=building()
        site["storeys"][0]["fixed_obstacles"][0]["boundary"]=rectangle(480,600,40,40)
        for verify in (audit,build):
            with self.subTest(verify=verify.__name__):
                with self.assertRaises(CurveError) as err:
                    verify(site)
                self.assertEqual(err.exception.code,"CURVED_ROOM_CROSSES_EXCLUSION")

    def test_room_overlapping_another_room_is_rejected(self):
        site=building()
        rooms=site["storeys"][1]["room_layout"]["spaces"]
        rooms[1]["boundary"]=copy.deepcopy(rooms[0]["boundary"])
        with self.assertRaises(CurveError) as err:
            build(site)
        self.assertEqual(err.exception.code,"CURVED_ROOM_OVERLAP")

    def test_absent_layout_does_not_invent_rooms(self):
        site=building()
        del site["storeys"][0]["room_layout"]
        scene=build(site)
        self.assertNotIn("room_graph",scene["levels"][0])
        self.assertIn("room_graph",scene["levels"][1])

    def test_mandatory_room_topology_requires_every_level(self):
        site=building()
        site["required_features"].append("room_topology")
        self.assertIn("room_topology",build(site)["features"])
        del site["storeys"][0]["room_layout"]
        with self.assertRaises(CurveError) as err:
            build(site)
        self.assertEqual(err.exception.code,"REALWORLD_REQUIRED_FEATURE_MISSING")

    def test_unknown_layout_field_rejected(self):
        site=building()
        site["storeys"][0]["room_layout"]["furniture"]=[]
        with self.assertRaises(CurveError):
            build(site)

    def test_room_source_basis_is_not_silently_measured(self):
        site=building()
        for level in site["storeys"]:
            level["envelope"]["coordinate_basis"]="user_measured"
            for key in ("voids","fixed_obstacles"):
                for item in level.get(key,[]): item["boundary"]["coordinate_basis"]="user_measured"
        for c in site["vertical_connections"]:
            c["footprint"]["coordinate_basis"]="user_measured"
        self.assertEqual(build(site)["plan_basis"],"mixed_declared_sources")


if __name__=="__main__":
    unittest.main()
