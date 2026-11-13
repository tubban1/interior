"""Canonical execution worklist tests: 2973 Family namespace, 500 first targets."""
import copy
import json
from pathlib import Path
import unittest
from tools.production import build_execution_worklist as stage1

ROOT=Path(__file__).resolve().parents[1]

class WorklistContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory=stage1.load(stage1.INVENTORY)
        cls.ranking=stage1.load(stage1.RANKING)
        cls.worklist=stage1.make(cls.inventory,cls.ranking)

    def test_current_family_universe_and_500_task_identity(self):
        w=self.worklist
        self.assertEqual(w["family_universe_count"],2973)
        self.assertEqual(w["target_count"],500)
        self.assertEqual(len({x["task_id"] for x in w["tasks"]}),500)
        self.assertEqual({x["night_target"] for x in w["tasks"]},set(range(1,11)))
        self.assertEqual({x["slot"] for x in w["tasks"]},set(range(1,501)))
        self.assertTrue(all(x["task_id"]=="family:"+x["family_id"] for x in w["tasks"]))
        self.assertTrue(all(x["needs_preflight"] and not x["dispatch_started"] for x in w["tasks"]))
        self.assertFalse(any("legacy_task_id" in x or "IR-" in x["task_id"] for x in w["tasks"]))

    def test_statuses_are_directly_0_to_4_stage_contract(self):
        self.assertEqual(self.worklist["counts_by_state"],{
            "authoring_candidate":209,
            "blocked_form_definition":170,
            "blocked_geometry_foundation":121,
        })
        for task in self.worklist["tasks"]:
            if task["state"]=="blocked_form_definition":
                self.assertIsNone(task["first_form"])
                self.assertIn("form_definition",task["dependencies"])
            elif task["state"]=="blocked_geometry_foundation":
                self.assertTrue(task["dependencies"])
            else:
                self.assertTrue(task["first_form"])
                self.assertIn("form_identity_and_authoring_acceptance",
                              task["dependencies"])

    def test_inventory_drift_rejected(self):
        inventory=copy.deepcopy(self.inventory)
        inventory["families"][0]["name_en"]="changed"
        with self.assertRaisesRegex(ValueError,"inventory SHA"):
            stage1.make(inventory,self.ranking)
        plan=copy.deepcopy(self.ranking)
        plan["selection"][0]["family_id"]="not_real"
        with self.assertRaises(ValueError):
            stage1.make(self.inventory,plan)

    def test_committed_worklist_exactly_reproducible(self):
        saved=stage1.load(stage1.DEFAULT_OUTPUT)
        self.assertEqual(saved,self.worklist)
        self.assertEqual(stage1.sha(self.inventory),
                         self.worklist["inventory_sha256"])
        self.assertEqual(stage1.sha(self.ranking),
                         self.worklist["ranking_sha256"])

if __name__=="__main__":unittest.main()
