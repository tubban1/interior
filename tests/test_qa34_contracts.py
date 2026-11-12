"""Regression gates for 34 Windows/Mac GLB-to-S0 contract overlays.

These tests deliberately never approve a model; they must fail if a release flag
or a stale SHA is smuggled into the evidence snapshot.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "tools" / "production" / "qa34_contracts.py"
spec = importlib.util.spec_from_file_location("qa34_contracts", MODULE)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class QA34Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = tool.generate()
        cls.forms = {x["id"]: x for x in cls.report["forms"]}

    def test_exact_34_identity_and_sha(self):
        tool.evidence()
        self.assertEqual(len(self.forms), 34)
        self.assertEqual(self.report["counts"]["models"], 34)
        self.assertEqual(self.report["counts"]["source_params_pass"], 34)
        for x in self.forms.values():
            self.assertEqual(x["source"]["glb_sha256"], x["source"]["verified_browser_sha"])
            self.assertEqual(len(x["source"]["glb_sha256"]), 64)

    def test_expected_component_coverage_not_falsely_signed(self):
        x = self.report["counts"]
        self.assertEqual(x["source_component_rules_present"], 15)
        self.assertEqual(x["missing_source_component_rules"], 19)
        self.assertEqual((x["part_refs_declared"], x["part_refs_found"], x["missing_part_refs"]),
                         (217, 216, 1))
        missing = self.forms["bench/entry"]["geometry"]["unresolved_declared_parts"]
        self.assertEqual([(a["operation"], a["part_id"]) for a in missing],
                         [("stretch_zone", "seat_cushion")])

    def test_native_param_constraints_not_synthetic(self):
        self.assertEqual(self.forms["ottoman/round"]["native_params"]["validation"],
                         "pass_exact_source_type_range_enum")
        self.assertGreater(self.report["counts"]["proposed_semantic_aliases"], 0)
        for x in self.forms.values():
            self.assertTrue(all(v["approval"] == "needs_semantic_owner_review"
                                for v in x["semantic_aliases"]))
        with self.assertRaises(tool.AuditError):
            tool.source_value_check({"type": "number", "minimum": 0, "maximum": 100},
                                    101, "out_of_range")
        with self.assertRaises(tool.AuditError):
            tool.source_value_check({"type": "string", "enum": ["oak", "walnut"]},
                                    "brass", "wrong_enum")
        with self.assertRaises(tool.AuditError):
            tool.source_value_check({"type": "number"}, True, "bool_is_not_number")

    def test_no_release_or_threjs_approval_from_browser_load(self):
        self.assertEqual(self.report["counts"]["fully_live_parametric_models_verified"], 0)
        self.assertEqual(self.report["counts"]["release_eligible"], 0)
        for x in self.forms.values():
            self.assertFalse(x["qa"]["human_approved"])
            self.assertFalse(x["qa"]["visual_approved"])
            self.assertFalse(x["qa"]["release_eligible"])
            self.assertFalse(x["geometry"]["full_threejs_parameterization_verified"])
            self.assertEqual(x["materials"]["slot_to_glb_mesh_approval"], "not_verified")

    def test_original_and_new_model_part_evidence_preserved(self):
        self.assertFalse(self.forms["candle/taper"]["geometry"]["source_component_rules_present"])
        self.assertFalse(self.forms["candle/tealight"]["geometry"]["source_component_rules_present"])
        self.assertTrue(self.forms["ottoman/round"]["geometry"]["source_component_rules_present"])
        self.assertTrue(self.forms["ottoman/round"]["geometry"]["glb_mesh_parts"])
        self.assertEqual(self.forms["candle/taper"]["native_params"]["qa_instance_field_count"], 6)

    def test_form_specific_params_and_glb_material_evidence(self):
        sidecars = tool.build_form_sidecars(self.report)
        self.assertEqual(sidecars["counts"]["forms"], 34)
        self.assertEqual(sidecars["counts"]["native_parameter_fields"], 234)
        self.assertEqual(sidecars["counts"]["glb_mesh_records"], 470)
        by_id = {x["id"]: x for x in sidecars["forms"]}
        ottoman = by_id["ottoman/round"]
        self.assertEqual(ottoman["reference_native_parameters"]["diameter"]["native_spec"]["unit"], "cm")
        self.assertEqual(ottoman["reference_native_parameters"]["diameter"]["source_qa_instance"], 60)
        self.assertTrue(ottoman["actual_material_bake_evidence"])
        self.assertTrue(any("tile_m" in material for material in ottoman["actual_material_bake_evidence"]))
        self.assertTrue(ottoman["component_mesh_catalog"])
        self.assertTrue(all(not x["surface_role_mapping_verified"]
                            for item in sidecars["forms"]
                            for x in item["component_mesh_catalog"]))
        self.assertTrue(all(item["release_eligible"] is False for item in sidecars["forms"]))

    def test_saved_sidecar_deterministic(self):
        self.assertEqual(tool.read(tool.DEFAULT_OUTPUT), self.report)
        self.assertEqual(tool.read(tool.DEFAULT_FORMS),
                         tool.build_form_sidecars(self.report))


if __name__ == "__main__":
    unittest.main()
