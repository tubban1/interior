"""Regression: all ceiling relations use evaluated model top, even for nonzero min.z.

A component with local min.z != 0 (the ladder rack) previously placed its top
above the ceiling because solver subtracted bbox height rather than local max.z.
"""
import unittest
from unittest.mock import patch

from interior_engine.solver import relations


class CeilingAnchoringTest(unittest.TestCase):
    @staticmethod
    def fixture(min_z=3.386, max_z=45.0, relation="wall"):
        bbox={"min":[-67.5,-23.5,min_z],
              "max":[67.5,23.5,max_z],
              "size":[135,47,max_z-min_z]}
        scene={"items":[{"id":"rack","family":"ladder_rack","form":"ceiling",
                         "place":{"wall":"south"} if relation=="wall" else {"zone":"zone_01"}}]}
        space={"outline_cm":[[0,0],[400,0],[400,350],[0,350]],
               "walls":[{"id":"south","start_cm":[0,0],
                         "end_cm":[400,0],"length_cm":400}],
               "zones":[{"id":"zone_01",
                         "polygon_cm":[[0,0],[400,0],[400,350],[0,350]],
                         "bounds_cm":{"min_x":0,"max_x":400,"min_y":0,"max_y":350}}],
               "parameters":{"ceiling":{"height_cm":270}}}
        models={"rack":{"bbox_cm":bbox,"metadata":{"mount":"ceiling",
                                                   "support_surfaces":[]}}}
        return scene,space,models

    def test_wall_relation_nonzero_model_min_top_is_flush(self):
        scene,space,models=self.fixture()
        out=relations.resolve(scene,space,models)
        self.assertTrue(out["ok"],out["errors"])
        self.assertEqual(len(out["items"]),1)
        z=out["items"][0]["position_cm"][2]
        self.assertAlmostEqual(z+models["rack"]["bbox_cm"]["max"][2],270,places=3)

    def test_zone_relation_preserves_explicit_roof_clearance(self):
        scene,space,models=self.fixture(relation="zone")
        with patch("interior_engine.space.layout.roof_height",return_value=270):
            out=relations.resolve(scene,space,models)
        self.assertTrue(out["ok"],out["errors"])
        self.assertEqual(len(out["items"]),1)
        z=out["items"][0]["position_cm"][2]
        self.assertAlmostEqual(z+models["rack"]["bbox_cm"]["max"][2],262,places=3)

    def test_zero_min_existing_models_are_unchanged(self):
        scene,space,models=self.fixture(min_z=0,max_z=45)
        out=relations.resolve(scene,space,models)
        self.assertTrue(out["ok"],out["errors"])
        self.assertAlmostEqual(out["items"][0]["position_cm"][2],225,places=3)


if __name__=="__main__":
    unittest.main()
