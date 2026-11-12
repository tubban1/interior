"""S0 optional subcategory hierarchy, typed parameter and source role ledger tests."""
import copy
from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from tools.production import s0_canonical as core

class S0CanonicalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=core.build()

    def test_exact_counts_and_no_redundant_required_group(self):
        d=self.doc
        self.assertEqual((len(d["category_profiles"]),len(d["subcategories"]),len(d["families"])),
                         (24,20,500))
        self.assertEqual(sum(len(x["forms"]) for x in d["families"]),1208)
        self.assertEqual(len(d["parameters"]),173)
        self.assertEqual(d["totals"]["redundant_required_groups_eliminated"],24)
        self.assertNotIn("groups",d)
        self.assertEqual(sum(len(c["subcategory_ids"]) for c in d["category_profiles"]),20)

    def test_base_family_has_no_specialty_and_special_families_have_one(self):
        fam={f["family"]:f for f in self.doc["families"]}
        self.assertEqual(fam["sofa"]["category"],"seating")
        self.assertIsNone(fam["sofa"]["subcategory"])
        self.assertEqual(fam["sofa"]["parameter_scope"],"category")
        self.assertEqual(fam["exercise_bike"]["category"],"workstations")
        self.assertEqual(fam["exercise_bike"]["subcategory"],"home_fitness")
        self.assertNotIn("work_surface_height_cm",fam["exercise_bike"]["required_parameter_names"])
        self.assertEqual(fam["parasol"]["category"],"outdoor_garden")
        self.assertEqual(fam["parasol"]["subcategory"],"outdoor_shade")
        self.assertIn("span_cm",fam["parasol"]["required_parameter_names"])
        self.assertIn("two_seat",{x["id"] for x in fam["sofa"]["forms"]})

    def test_500_family_1208_form_uniqueness(self):
        rows=[(f["family"],form["id"]) for f in self.doc["families"] for form in f["forms"]]
        self.assertEqual(len(rows),len(set(rows)))
        cats={x["id"] for x in self.doc["category_profiles"]}
        specs={x["id"] for x in self.doc["subcategories"]}
        for f in self.doc["families"]:
            self.assertIn(f["category"],cats)
            if f["subcategory"]:self.assertIn(f["subcategory"],specs)
            self.assertTrue(f["required_parameter_names"])
            self.assertTrue(f["geometry_operations"])
            self.assertTrue(f["material_slots"])
            self.assertTrue(f["material_families"])
            for param in f["required_parameter_names"]:
                self.assertIn(param,self.doc["parameters"])

    def test_complete_504_source_roles_and_no_fake_runtime(self):
        t=self.doc["totals"]
        self.assertEqual(t["historic_native_parameter_count"],504)
        self.assertEqual(t["direct_semantic_bindings"],79)
        self.assertEqual(t["material_slot_bindings"],117)
        self.assertEqual(t["candidate_global_semantic_matches"],59)
        self.assertEqual(t["native_role_only_unmapped"],249)
        self.assertEqual(t["native_binding_review_needed"],308)
        self.assertEqual(t["planned_forms_without_native_specs"],1136)
        self.assertEqual(len(self.doc["source_parameter_bindings"]),504)
        self.assertFalse(self.doc["coverage"]["form_specific_numeric_constraints_complete"])
        self.assertTrue(self.doc["coverage"]["S0_design_system_frozen"])

    def test_machine_readable_open_gap_ledger(self):
        from tools.production.s0_canonical import gap_ledger
        result=gap_ledger(self.doc)
        self.assertTrue(result["S0_signoff_approved"])
        self.assertEqual(result["resolved_in_S0"]["roadmap_identity_reviewed"],29)
        self.assertEqual(result["deferred_not_S0_failures"]["S3_semantic_promotions_for_user_review"],308)
        self.assertEqual(result["resolved_in_S0"]["current_registry_form_specs_retrieved"],0)  # no runtime supplied
        self.assertEqual(result["resolved_in_S0"]["category_ownership_decisions"],2)
        self.assertEqual(len(result["items_pending_S0_review"]),0)

    def test_roadmap_identifies_29_not_in_baseline(self):
        self.assertEqual(len(self.doc["roadmap_identity_decisions"]),29)
        self.assertEqual(len({x["task_id"] for x in self.doc["roadmap_identity_decisions"]}),29)
        self.assertTrue(any(x["task_id"]=="IR-046" and x["canonical_ref"]=="door/swing"
                            for x in self.doc["roadmap_identity_decisions"]))

    def test_mutating_category_assignments_fails_closed(self):
        original=core.load
        def corrupted(name):
            raw=original(name)
            if name=="home_object_inventory.v1.json":
                raw=copy.deepcopy(raw)
                raw["clusters"][0]["primary_category"]="not_a_category"
            return raw
        with patch.object(core,"load",corrupted):
            with self.assertRaisesRegex(ValueError,"base category profile missing|orphan group"):
                core.build()

    def test_public_resolver_omits_redundant_subcategory(self):
        from tools import household_param_system as public
        sofa=public.resolve_form("sofa","two_seat")
        self.assertEqual(sofa["category"],"seating")
        self.assertNotIn("subcategory",sofa)
        shade=public.resolve_form("parasol","center_pole")
        self.assertEqual(shade["subcategory"],"outdoor_shade")
        self.assertEqual(shade["category"],"outdoor_garden")

    def test_ontology_names_and_units_are_typed(self):
        for name,spec in self.doc["parameters"].items():
            self.assertEqual(spec["runtime_availability"],
                             "contract_only_until_form_source_and_browser_qa")
            self.assertTrue(spec["unit"])
            self.assertTrue(spec["value_kind"])

if __name__=="__main__":unittest.main()
