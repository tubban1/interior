"""P0 global-coverage contract/geometry tests, deliberately no real DB writes.

These are synthetic capability fixtures, not proof of worldwide coverage.
Full furnishing benchmarks run separately due expensive G8 circulation gates.
"""
from __future__ import annotations
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome import floorplan, topology_search, input_contract


def brief(area=60, rooms=None, outline=None, priority="balanced"):
    result = {
        "schema": "interior.wholehome.brief.v0",
        "target_area_m2": area,
        "rooms": rooms or {"entry":1, "living":1, "kitchen":1,
                           "master_bedroom":1, "bathroom":1},
        "variants": 3,
        "agent_context": {"priority": priority, "evidence":[
            {"kind":"user","claim":"Requested functional rooms","reference":"conversation"}]},
    }
    if outline is not None:
        result["outline_cm"] = outline
    return result


class GlobalCoverageP0(unittest.TestCase):
    def test_matrix_covers_multiple_classes_without_global_coverage_claims(self):
        matrix = json.loads((ROOT / "docs/wholehome/global_coverage_matrix_v1.json").read_text("utf8"))
        self.assertEqual(matrix["schema"], "interior.wholehome.coverage_matrix.v1")
        groups = {case["group"] for case in matrix["cases"]}
        self.assertTrue({"compact", "medium", "large", "measured_L", "measured_U",
                         "measured_nonorthogonal"} <= groups)
        ids = [case["id"] for case in matrix["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 15)

    def test_agent_contract_is_soft_with_bounded_source_evidence(self):
        b = input_contract.WholeHomeBrief.model_validate(brief(priority="privacy"))
        normalized = b.to_planner_dict()
        parsed, err = floorplan.parse_brief(normalized)
        self.assertIsNone(err)
        self.assertEqual(parsed["agent_context"]["priority"], "privacy")
        self.assertEqual(parsed["agent_context"]["evidence"][0]["kind"], "user")
        self.assertNotEqual(floorplan.AGENT_WEIGHTS["privacy"],
                            floorplan.AGENT_WEIGHTS["balanced"])
        self.assertEqual(sum(floorplan.AGENT_WEIGHTS["privacy"].values()), 1.0)
        bad = brief()
        bad["agent_context"]["jurisdiction_law"] = "Agent claims it is legally compliant"
        _, failure = floorplan.parse_brief(bad)
        self.assertEqual(failure[0], "invalid")
        self.assertEqual(failure[1][0]["code"], "INVALID_AGENT_CONTEXT")

    def test_brief_driven_compact_candidate_exists(self):
        for area, rooms in (
            (60, {"entry":1,"living":1,"kitchen":1,"master_bedroom":1,"bathroom":1}),
            (90, {"entry":1,"living":1,"kitchen":1,"master_bedroom":1,
                  "bedroom":1,"bathroom":1}),
        ):
            with self.subTest(area=area):
                normalized, error = floorplan.parse_brief(brief(area, rooms))
                self.assertIsNone(error)
                t = topology_search.compact_templates(normalized["counts"])[0]
                c = floorplan._candidate(normalized, t, 1.0, False, None)
                self.assertTrue(c["ok"], c.get("reasons"))
                self.assertEqual(c["plan_basis"], "concept")
                self.assertEqual(c["template"], t["id"])

    def test_exact_measured_l_recognized_without_changing_footprint(self):
        outline = [[0,0],[900,0],[900,500],[600,500],[600,900],[0,900]]
        spec = topology_search.measured_l_spec(outline)
        self.assertIsNotNone(spec)
        self.assertEqual(spec["void_local_cm"], [600.0,500.0,900.0,900.0])
        normalized, error = floorplan.parse_brief(brief(74, outline=outline))
        self.assertIsNone(error)
        c = floorplan._candidate(normalized, topology_search.measured_l_templates(spec)[0],
                                 1.0, False, spec["bbox"], measured_void=spec["void_local_cm"])
        self.assertTrue(c["ok"], c.get("reasons"))
        self.assertEqual(c["plan_basis"], "measured")
        self.assertEqual(c["voids_cm"], [spec["void_local_cm"]])
        # Reject any attempt to mirror the void into another, unmeasured corner.
        bad = floorplan._candidate(normalized, topology_search.measured_l_templates(spec)[0],
                                   1.0, True, spec["bbox"], measured_void=spec["void_local_cm"])
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["reasons"][0]["code"], "MEASURED_OUTLINE_MISMATCH")

    def test_immutable_column_is_explicitly_unsupported_not_ignored(self):
        b = brief(90)
        b["fixed_structures"] = [{
            "id": "column_01", "kind": "column",
            "polygon_cm": [[400,400],[440,400],[440,440],[400,440]],
            "source": "user_measurement",
        }]
        input_contract.WholeHomeBrief.model_validate(b)
        result = floorplan.generate(b)
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(result["errors"][0]["code"],
                         "FIXED_STRUCTURE_NOT_GENERATIVELY_SUPPORTED")
        self.assertNotIn("variants", result)

    def test_unknown_nonorthogonal_outline_is_never_silently_rectangularized(self):
        outline = [[0,0],[900,0],[1000,900],[0,900]]
        rect, failure = floorplan._outline_rect(outline)
        self.assertIsNone(rect)
        self.assertEqual(failure[1][0]["code"], "NON_RECTILINEAR_UNSUPPORTED")
        self.assertIsNone(topology_search.measured_l_spec(outline))


if __name__ == "__main__":
    unittest.main()
