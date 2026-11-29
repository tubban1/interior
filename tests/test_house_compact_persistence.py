"""House source-only revision payloads remain small; re-mesh after private authorization."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from tests.test_house_stair_geometry import stair_site
from tests.test_unified_house_scene import ellipse, rectangle
from wholehome.curved_geometry import CurveError
from wholehome import house_project, project_store
import unified_design

class CompactHouseRevisionTests(unittest.TestCase):
    def test_durable_result_does_not_store_display_tessellation(self):
        site=stair_site()
        plan=house_project.pack(site,None)
        evaluated=project_store._evaluate_ok(plan)
        self.assertEqual(evaluated["schema"],"interior.house.scene.v1")
        self.assertTrue(evaluated["ok"])
        self.assertFalse(evaluated["full_3d_complete"])
        self.assertFalse(evaluated["release_approved"])
        self.assertEqual(evaluated["levels"][0].get("mesh"),None)
        for row in evaluated["vertical_connections"]:
            self.assertNotIn("mesh",row.get("stair") or {})
        self.assertIn("source_digests",evaluated)
        self.assertEqual(len(evaluated["fingerprint"]),64)
        self.assertLess(len(json.dumps(evaluated,sort_keys=True)),
                        120_000,"Never put hundreds of thousands of triangle bytes in each revision")

    def test_stored_ellipse_requirement_cannot_be_downgraded_to_rectangle(self):
        site={"schema":"interior.realworld.site.v1",
              "jurisdiction":{"country":"CH"},"required_features":["curved"],
              "storeys":[{"id":"curved_level","elevation_cm":0,
                          "clear_height_cm":280,"envelope":ellipse()}],
              "vertical_connections":[]}
        plan=house_project.pack(site,"elliptical")
        self.assertTrue(house_project.evaluate(plan)["ok"])
        replacement=json.loads(json.dumps(site))
        replacement["required_features"]=[]
        replacement["storeys"][0]["envelope"]=rectangle()
        with self.assertRaises(CurveError) as cm:
            house_project.apply(plan,{"kind":"replace_house_site","site":replacement,
                                      "confirm_replace_site":True})
        self.assertEqual(cm.exception.code,"HOUSE_MANDATORY_SHAPE_MISMATCH")
        self.assertEqual(plan["site"]["storeys"][0]["envelope"],site["storeys"][0]["envelope"])

    def test_authorized_get_scene_remeshes_exact_stair_and_hides_secret(self):
        source=stair_site()
        plan=house_project.pack(source,None)
        saved={"project_id":"imp_"+"1"*32,"revision":1,
               "expires_at":"2026-12-29T00:00:00+00:00",
               "plan":plan,"result":project_store._evaluate_ok(plan)}
        with patch("unified_design.project_store.get",return_value=saved) as get:
            view=unified_design.get_scene(saved["project_id"],"private-geometry-capability")
        self.assertTrue(get.called)
        self.assertEqual(view["schema"],"interior.house.scene.v1")
        self.assertTrue(view["saved"])
        self.assertTrue(view["editable"])
        self.assertEqual(view["revision"],1)
        self.assertNotIn("project_key",view)
        self.assertNotIn("private-geometry-capability",json.dumps(view))
        self.assertFalse(view["full_3d_complete"])
        self.assertEqual(len(view["vertical_connections"][0]["stair"]["mesh"]["triangles"]),204)
        self.assertTrue(view["levels"][0]["mesh"]["floor"]["triangles"])

if __name__=="__main__": unittest.main()
