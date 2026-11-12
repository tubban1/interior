"""Full S1 roadmap priorities, dependencies, provenance, not a production queue."""
from __future__ import annotations
from collections import Counter
import copy
import unittest
from unittest.mock import patch
from tools.production import s1_prioritize as s1

class S1PriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.reconciled,cls.receipt=s1.plan()

    def test_exact_1208_canonical_coverage_and_priority_sums(self):
        p=self.plan
        t=p["tasks"]
        self.assertEqual(len(t),1208)
        self.assertEqual(len({j["item_id"] for j in t}),1208)
        self.assertEqual(Counter(j["priority"] for j in t),
                         p["counts"]["priority_tiers"])
        self.assertEqual(p["counts"]["missing_new_model_sources"],1120)
        self.assertEqual(p["counts"]["registered_source_needs_QA"],88)
        self.assertEqual(p["counts"]["priority_tiers"],
                         {"P0":88,"P1":112,"P2":221,"P3":312,"P4":475})
        self.assertEqual(p["counts"]["readiness_states"],
                         {"registered_source_needs_technical_and_visual_QA":88,
                          "eligible_for_S3_after_S1_acceptance":339,
                          "await_family_generator":306,
                          "blocked_foundation":475})
        self.assertEqual(p["counts"]["candidate_families"],500)
        self.assertEqual(p["status"],"ranked_not_dispatched")
        self.assertTrue(self.receipt["S2_requires_explicit_queue_migration"])
        self.assertFalse(self.receipt["AI_automatically_launched"])

    def test_all_existing_sources_P0_and_no_stale_name_as_duplicate(self):
        p=self.plan
        rows={x["item_id"]:x for x in p["tasks"]}
        self.assertEqual(rows["bench/dining"]["source_registry_ref"],"bench/dining_straight")
        self.assertEqual(rows["bench/dining"]["priority"],"P0")
        self.assertNotIn("bench/dining_straight",rows)
        self.assertEqual(sum(x["priority"]=="P0" for x in rows.values()),88)

    def test_never_dispatch_blocked_and_family_bootstrap_first(self):
        p=self.plan
        rows={x["item_id"]:x for x in p["tasks"]}
        for x in p["tasks"]:
            if x["status"]=="blocked_foundation":
                self.assertEqual(x["priority"],"P4")
                self.assertTrue(x["advanced_geometry_required"] or x["requires_mac_space_shell"])
            if x["status"]=="await_family_generator":
                self.assertIn("family_generator_bootstrap:"+x["family_bootstrap_item"],
                              x["dependency_gates"])
                self.assertIn(x["family_bootstrap_item"],rows)
                self.assertNotEqual(x["item_id"],x["family_bootstrap_item"])
            self.assertTrue(x["approval_required"])
        counts=p["counts"]
        self.assertEqual(counts["new_source_forms_with_advanced_geometry_requirements"],475)
        self.assertEqual(counts["new_source_forms_with_mac_space_shell_requirements"],296)
        self.assertEqual(counts["new_family_generator_bootstrap_candidates"],454)
        self.assertEqual(counts["new_form_family_generator_dependents"],582)

    def test_37_legacy_roadmap_items_are_references_not_new_task_ids(self):
        r=self.reconciled
        self.assertEqual(r["original_roadmap_count"],37)
        self.assertEqual(r["identity_decisions_count"],29)
        self.assertEqual(len(r["tasks"]),37)
        self.assertEqual(len({j["legacy_task_id"] for j in r["tasks"]}),37)
        for j in r["tasks"]:
            self.assertIn(j["canonical_item"],{x["item_id"] for x in self.plan["tasks"]})
        byold={j["legacy_task_id"]:j for j in r["tasks"]}
        self.assertEqual(byold["IR-020"]["canonical_item"],"bench/dining")
        self.assertTrue(byold["IR-020"]["actual_source_registered"])
        self.assertEqual(byold["IR-029"]["canonical_item"],"lamp/linear_pendant")
        self.assertEqual(byold["IR-030"]["canonical_item"],"partition_screen/open_slat")
        self.assertTrue(byold["IR-050"]["requires_scene_assembly"])
        self.assertTrue(byold["IR-049"]["requires_scene_assembly"])

    def test_score_is_versioned_data_driven_and_pilot_cross_category(self):
        p=self.plan
        self.assertEqual(len(p["category_workload"]),24)
        self.assertEqual(sum(x["total"] for x in p["category_workload"].values()),1208)
        self.assertEqual(sum(x["new"] for x in p["category_workload"].values()),1120)
        pil=p["suggested_first_12_cross_category_pilot"]
        self.assertEqual(len(set(pil)),12)
        self.assertEqual(len(pil),12)
        byid={x["item_id"]:x for x in p["tasks"]}
        c=Counter(byid[k]["category"] for k in pil)
        self.assertLessEqual(max(c.values()),2)
        for item in pil:
            self.assertEqual(byid[item]["priority"],"P1")
            self.assertEqual(byid[item]["status"],"eligible_for_S3_after_S1_acceptance")
        self.assertEqual(p["priority_policy_version"],"whole_home_priorities_20261112_v1")
        self.assertEqual([x["priority_order"] for x in p["tasks"]],list(range(1,1209)))

    def test_signed_S0_source_mutation_is_rejected(self):
        receipt=s1.read(s1.CATALOG/"s0_acceptance_receipt.v1.json")
        inventory=s1.read(s1.CATALOG/"s0_item_model_inventory.v1.json")
        runtime=s1.read(s1.CATALOG/"s0_runtime_source_parameter_snapshot.v1.json")
        clone=copy.deepcopy(receipt)
        clone["source_input_sha256"]["home_parameter_profiles.v1.json"]="0"*64
        with self.assertRaisesRegex(ValueError,"S0 input changed"):
            s1.validate_s0(clone,inventory,runtime)

    def test_priorities_are_reproducible(self):
        p2,r2,_=s1.plan()
        rows=lambda doc:[(x["item_id"],x["priority"],x["priority_score"],
                           x["status"],tuple(x["dependency_gates"])) for x in doc["tasks"]]
        self.assertEqual(rows(self.plan),rows(p2))
        self.assertEqual([x["canonical_item"] for x in self.reconciled["tasks"]],
                         [x["canonical_item"] for x in r2["tasks"]])

if __name__=="__main__":
    unittest.main()
