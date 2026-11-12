"""Non-destructive first 500 model planning, no Blender, no S2 queue writes."""
from collections import Counter
import json
from pathlib import Path
import unittest

from tools.production import plan_first_500 as planner
ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/"catalog"

class Model500PlanningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.receipt=planner.plan()

    def test_all_2973_ranked_and_500_new_model_slots_exact(self):
        p=self.plan;r=self.receipt
        self.assertEqual(p["families_total_ranked"],2973)
        self.assertEqual(len(p["ranking"]),2973)
        self.assertEqual(len({x["family_id"] for x in p["ranking"]}),2973)
        self.assertEqual(len(p["selection"]),500)
        self.assertEqual(len({x["family_id"] for x in p["selection"]}),500)
        self.assertEqual(r["sum_slots"],500)
        self.assertEqual(len(p["nightly_batches"]),10)
        self.assertEqual([len(b["items"]) for b in p["nightly_batches"]],[50]*10)
        self.assertTrue(p["no_dispatch_no_blender_no_branch_leases"])
        self.assertTrue(r["not_started"])

    def test_existing_88_source_forms_never_rebuilt(self):
        s0=planner.load(CAT/"s0_item_model_inventory.v1.json")["items"]
        registered={x["family"]+"/"+x["form"] for x in s0 if
                    x["source_status"]!="requires_new_model_source"}
        self.assertEqual(len(registered),88)
        self.assertEqual(self.plan["S0_registered_sources"],88)
        self.assertEqual(self.plan["S0_registered_families"],46)
        self.assertTrue(all(not x["already_registered_family"]
                            for x in self.plan["selection"]))
        self.assertTrue(all(x["first_form_ref"] not in registered for b in
                            self.plan["nightly_batches"] for x in b["items"]))
        self.assertEqual(self.plan["estimated_source_total_if_all_builds_succeed"],588)
        self.assertTrue(self.plan["QA_approved_or_cloud_published_count_not_implied"])

    def test_quota_diversity_and_high_priority_first(self):
        p=self.plan
        self.assertEqual(Counter(x["category"] for x in p["selection"]),
                         p["category_quota"])
        self.assertEqual(sum(p["category_quota"].values()),500)
        self.assertEqual(len(p["category_quota"]),30)
        self.assertEqual([x["rank"] for x in p["selection"]],list(range(1,501)))
        self.assertEqual([x["all_family_priority_rank"] for x in p["ranking"]],
                         list(range(1,2974)))

    def test_semantic_dedup_review_candidates_are_excluded(self):
        issues=planner.load(CAT/"home_inventory_name_collisions.v4.json")
        near={x["candidate_family"] for x in
              issues["potential_family_vs_form_relationships"]}
        chosen={x["family_id"] for x in self.plan["selection"]}
        self.assertEqual(len(near),413)
        self.assertTrue(near.isdisjoint(chosen))
        self.assertEqual(self.plan["potential_Family_Form_name_overlap_quarantined_from_selection"],413)

    def test_missing_form_identity_not_invented(self):
        selected=self.plan["selection"]
        counts=Counter(x["readiness"] for x in selected)
        self.assertEqual(self.receipt["readiness"],dict(counts))
        for b in self.plan["nightly_batches"]:
            self.assertEqual(b["target_new_model_count"],50)
            for t in b["items"]:
                self.assertEqual(t["target_status"],"planned_not_claimed")
                self.assertFalse(t["published"])
                if t["readiness"]=="requires_Form_topology_definition":
                    self.assertIsNone(t["first_form_ref"])
                    self.assertTrue(t["form_definition_required_before_build"])
                else:
                    self.assertTrue(t["first_form_ref"])
        self.assertEqual(sum(x["readiness"]=="requires_Form_topology_definition"
                             for x in selected),self.receipt["unresolved_form_count"])

    def test_determinism_and_source_fingerprint(self):
        new,r=planner.plan()
        self.assertEqual(
          [(x["family_id"],x["readiness"],x["first_form_proposal"]) for x in
           self.plan["selection"]],
          [(x["family_id"],x["readiness"],x["first_form_proposal"]) for x in
           new["selection"]])
        self.assertEqual(self.receipt,r)
        self.assertEqual(
          self.plan["S0_inventory_semantic_sha256"],
          planner.sha(planner.load(CAT/"home_inventory_open_world.v4.json")))

if __name__=="__main__":unittest.main()
