"""Internal design observations regression tests. No Blender/network/DB required."""
import importlib
import json
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
import design_learning


class DesignLearningTests(unittest.TestCase):
    def test_event_classification(self):
        old={"data":{"items":[{"id":"a"}]}}
        self.assertEqual(design_learning.classify_mutation(old,{"data":{"items":[{"id":"a"},{"id":"b"}]}}),"furniture_added")
        self.assertEqual(design_learning.classify_mutation(old,{"data":{"items":[]}}),"furniture_removed")
        self.assertEqual(design_learning.classify_mutation(old,old),"furniture_refined")
        self.assertEqual(design_learning.classify_mutation(old,old,undone=True),"design_undone")

    def test_privacy_minimized_observation(self):
        row={"handle":"imd_personal", "owner_id":"private-sub",
             "data":{"intent":{"request":"My private home is 550 cm"},
                     "space":{"id":"actual_address"},
                     "items":[{"id":"Jane_sofa"}]},
             "validation":{"ok":True,"errors":[],"warnings":[{"message":"Private details"}]}}
        value=design_learning.observation(row)
        self.assertEqual(value["item_count"],1)
        self.assertEqual(value["constraint_warning_count"],1)
        for fragment in ("private-sub", "actual_address", "Jane_sofa",
                         "private home", "Private details", "550"):
            self.assertNotIn(fragment, json.dumps(value))

    def test_disabled_by_default_and_enabled_atomic_sql(self):
        import store
        row={"handle":"imd_000", "version":2, "owner_id":"secret_owner",
             "data":{"items":[]},"validation":{"ok":True,"errors":[],"warnings":[]}}
        class Cursor:
            def __init__(self):self.queries=[]
            def execute(self,query,args):self.queries.append((query,args))
        cur=Cursor()
        with patch.dict(os.environ,{"INTERIOR_DESIGN_EVENTS_ENABLED":"0"}):
            store._record_design_event(cur,row,"furniture_refined")
        self.assertEqual(cur.queries,[])
        with patch.dict(os.environ,{"INTERIOR_DESIGN_EVENTS_ENABLED":"1"}):
            store._record_design_event(cur,row,"furniture_refined")
            with self.assertRaises(ValueError):
                store._record_design_event(cur,row,"secret_export")
        self.assertEqual(len(cur.queries),1)
        query,args=cur.queries[0]
        self.assertIn("INSERT INTO design_events",query)
        self.assertEqual(args[0],"imd_000")
        self.assertNotIn("secret_owner",repr(args))
        self.assertNotIn("secret_export",repr(args))

    def test_gate_rejects_validator_failures_and_no_op(self):
        import copy
        baseline={"cases":[]}
        for i in range(8):
            baseline["cases"].append({"case_id":f"valid/{i}",
                "sha256":"a"*64,"expected_valid":True,"required_code":None,
                "observed_codes":[],"errors":0,"warnings":1})
        for i in range(7):
            baseline["cases"].append({"case_id":f"invalid/{i}",
                "sha256":"b"*64,"expected_valid":False,"required_code":"EXPECTED",
                "observed_codes":["EXPECTED"],"errors":1,"warnings":0})
        same=design_learning.evaluation_gate(baseline,copy.deepcopy(baseline))
        self.assertEqual(same["reason"],"NO_MEASURABLE_IMPROVEMENT")
        improved=copy.deepcopy(baseline)
        improved["cases"][0]["warnings"]=0
        self.assertEqual(design_learning.evaluation_gate(baseline,improved)["reason"],
                         "READY_FOR_HUMAN_REVIEW")
        self.assertFalse(design_learning.evaluation_gate(baseline,improved)["auto_publish"])
        improved["cases"][8]["observed_codes"]=[]
        self.assertEqual(design_learning.evaluation_gate(baseline,improved)["reason"],"REGRESSION")
        improved["cases"][8]["sha256"]="c"*64
        with self.assertRaises(ValueError):
            design_learning.evaluation_gate(baseline,improved)

    def test_database_migration_is_owner_draft_scoped(self):
        sql=(ROOT/"cloud"/"migrations"/"002_design_events.sql").read_text()
        self.assertIn("REFERENCES drafts(handle) ON DELETE CASCADE",sql)
        self.assertNotIn("CREATE TABLE user_preferences",sql)
        self.assertNotIn("CREATE TABLE design_contributions",sql)


if __name__ == "__main__":
    unittest.main()
