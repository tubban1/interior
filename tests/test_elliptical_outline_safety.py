"""Mandatory ellipse outline regression for V1/V2 unified and live V2 tools.

The planner may not silently turn a request for 椭圆形180㎡带露台 into
a completed rectangular apartment. No DB writes or real projects.
"""
from __future__ import annotations

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))

import unified_design
from wholehome import floorplan, integration, project_store
from wholehome.input_contract import WholeHomeBrief, as_dict


def ellipse_180():
    return {
        "schema": "interior.wholehome.brief.v0",
        "target_area_m2": 180,
        "rooms": {
            "entry": 1, "living": 1, "dining": 1, "kitchen": 1,
            "master_bedroom": 1, "bedroom": 2, "bathroom": 2,
            "balcony": 1,
        },
        "required_outline_kind": "elliptical",
        "variants": 3,
    }


class EllipticalOutlineSafety(unittest.TestCase):
    def test_typed_v2_brief_preserves_original_mandatory_ellipse(self):
        typed = WholeHomeBrief.model_validate(ellipse_180())
        self.assertEqual(typed.required_outline_kind, "elliptical")
        self.assertEqual(as_dict(typed)["required_outline_kind"], "elliptical")
        self.assertEqual(typed.rooms.balcony, 1)

    def test_v2_planner_refuses_rectangle_substitution(self):
        res = floorplan.generate(as_dict(WholeHomeBrief.model_validate(ellipse_180())))
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "unsupported")
        self.assertEqual(res["errors"][0]["code"], "CURVED_OUTLINE_UNSUPPORTED")
        self.assertEqual(res["errors"][0]["required_outline_kind"], "elliptical")
        self.assertTrue(res["errors"][0]["substitution_requires_explicit_user_consent"])
        self.assertFalse(res.get("variants"))

    def test_v2_create_never_persists_unsupported_ellipse(self):
        with patch.object(project_store, "create_anonymous") as anon, patch.object(
                project_store, "create") as create:
            # The creation path is separate from the planning path.
            try:
                result = integration.create(
                    ellipse_180(), "180 sqm ellipse terrace", 1,
                    "https://interior.world2.co", None, "trusted-test", "trusted-network")
            except Exception as exc:
                # The guarded create API may signal a structured CloudError.
                self.assertIn("CURVED_OUTLINE_UNSUPPORTED", str(exc))
            else:
                self.assertFalse(result.get("ok", False), result)
            anon.assert_not_called()
            create.assert_not_called()

    def test_unified_planning_and_create_reject_ellipse_and_preserve_shape(self):
        b = {"schema": "interior.design.brief.v1", "scope": "home",
             "home": ellipse_180()}
        res = unified_design.plan_design(b)
        self.assertFalse(res["ok"])
        self.assertEqual(res["error"]["code"], "CURVED_OUTLINE_UNSUPPORTED")
        self.assertEqual(res["error"]["required_outline_kind"], "elliptical")
        with patch.object(project_store, "create_anonymous") as anon:
            created = unified_design.create_design(b)
        self.assertFalse(created["ok"])
        anon.assert_not_called()

    def test_unified_top_level_ellipse_prevents_rectangular_home(self):
        b = {"schema": "interior.design.brief.v1", "scope": "home",
             "required_outline_kind": "ellipse",
             "home": {**ellipse_180(), "required_outline_kind": None}}
        res = unified_design.plan_design(b)
        self.assertFalse(res["ok"])
        self.assertEqual(res["error"]["required_outline_kind"], "ellipse")

    def test_conflicting_required_shapes_are_invalid_not_downgraded(self):
        b = {"schema": "interior.design.brief.v1", "scope": "home",
             "required_outline_kind": "rectilinear", "home": ellipse_180()}
        with self.assertRaises(ValidationError):
            unified_design.UnifiedDesignBrief.model_validate(b)

    def test_other_curved_shapes_do_not_generate_rectangular_fallback(self):
        for kind in ("ellipse", "elliptical", "circle", "circular",
                     "semicircular", "curved"):
            with self.subTest(kind=kind):
                b = {**ellipse_180(), "required_outline_kind": kind}
                res = floorplan.generate(b)
                self.assertFalse(res["ok"])
                self.assertEqual(res["status"], "unsupported")
                self.assertEqual(res["errors"][0]["required_outline_kind"], kind)

    def test_unknown_shape_is_rejected_by_untyped_internal_caller(self):
        b = {**ellipse_180(), "required_outline_kind": "hidden_user_intent"}
        res = floorplan.generate(b)
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "invalid")
        self.assertEqual(res["errors"][0]["code"], "INVALID_REQUIRED_OUTLINE_KIND")

    def test_rectilinear_brief_has_no_mandatory_ellipse_block(self):
        b = {**ellipse_180(), "required_outline_kind": "rectilinear"}
        normalized, failed = floorplan.parse_brief(b)
        self.assertIsNone(failed)
        self.assertEqual(normalized["target_area_m2"], 180)

if __name__ == "__main__":
    unittest.main()
