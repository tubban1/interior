"""Shared room topology: exact straight T-junctions, including rotated plans."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cloud"))
from wholehome.curved_geometry import SCHEMA as CURVE, CurveError
from wholehome.curved_wallgraph import SCHEMA, build


def layout(angle=0, gap=0):
    theta=math.radians(angle)
    def rect(x,y,w,h):
        coords=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
        points=[[math.cos(theta)*a-math.sin(theta)*b,
                 math.sin(theta)*a+math.cos(theta)*b] for a,b in coords]
        return {"schema":CURVE,"coordinate_basis":"concept","segments":[
            {"kind":"line","start_cm":points[i],"end_cm":points[(i+1)%4]}
            for i in range(4)]}
    return {"schema":SCHEMA,"residential_shell":rect(0,0,1000,800),
            "spaces":[{"id":sid,"purpose":sid,"category":"indoor","boundary":boundary}
                      for sid,boundary in (("left",rect(0,0,500,800)),
                          ("upper",rect(500+gap,400,500-gap,400)),
                          ("lower",rect(500+gap,0,500-gap,400)))]}


class SharedTJunctionTests(unittest.TestCase):
    def test_three_rooms_share_exact_atomic_walls(self):
        for angle in (0, 27, 110, 179):
            with self.subTest(angle=angle):
                result=build(layout(angle))
                pairs={frozenset(w["spaces"]): w for w in result["walls"] if len(w["spaces"])==2}
                self.assertEqual(set(pairs),{frozenset(p) for p in
                    (("left","upper"),("left","lower"),("upper","lower"))})
                self.assertAlmostEqual(pairs[frozenset(("left","upper"))]["length_cm"],400)
                self.assertAlmostEqual(pairs[frozenset(("left","lower"))]["length_cm"],400)
                self.assertAlmostEqual(pairs[frozenset(("upper","lower"))]["length_cm"],500)
                self.assertEqual(len(result["shared_wall_adjacencies"]),3)
                self.assertAlmostEqual(sum(r["area_m2"] for r in result["rooms"]),80)
                self.assertEqual(len({w["id"] for w in result["walls"]}),len(result["walls"]))

    def test_gap_not_silently_snapped(self):
        with self.assertRaises(CurveError):
            build(layout(gap=10))

    def test_room_order_does_not_change_shared_wall_ids(self):
        project=layout(27)
        first=build(project)
        project["spaces"].reverse()
        second=build(project)
        self.assertEqual({w["id"] for w in first["walls"]},{w["id"] for w in second["walls"]})


if __name__=="__main__":
    unittest.main()
