"""AI-independent multi-candidate layouts from a private, approved GLB catalog."""
from __future__ import annotations

from contextlib import ExitStack
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import engine
import agent_service


class AutoFurnishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.room=json.loads((ROOT/"cases/spaces/04_narrow_dining.json").read_text())
        cls.room["openings"]=[]
        cls.room["features"]=[]

    def approved(self):
        stack=ExitStack()
        for family, form in (("table","drop_leaf"),("chair","dining_wood")):
            asset=engine.TIERS[(family,form)][0]
            stack.enter_context(patch.dict(asset,{
                "reviewed":True,
                "public_url":"https://approved.example.test/"+asset["id"]+".glb",
            }))
        return stack

    def test_one_prompt_selects_real_approved_table_and_four_chairs(self):
        with self.approved():
            result=agent_service.prepare_design(
                "Arrange a dining room for four people",space=copy.deepcopy(self.room))
            self.assertTrue(result["ok"],result)
            self.assertEqual(result["status"],"ready")
            self.assertTrue(result["compiled"]["validation"]["ok"])
            ids=[x["id"] for x in result["data"]["items"]]
            self.assertGreaterEqual(len(ids),5)
            self.assertEqual(ids[0],"dining_table")
            self.assertGreaterEqual(set(ids[1:]),{
                "dining_chair_1","dining_chair_2",
                "dining_chair_3","dining_chair_4",
            })
            self.assertEqual(len(result["compiled"]["solution"]["items"]),len(ids))

    def test_never_claims_four_seats_with_unapproved_chairs(self):
        with self.approved():
            with ExitStack() as stack:
                for family,form in (("chair","dining_wood"),("chair","upholstered")):
                    for asset in engine.TIERS.get((family,form),[]):
                        stack.enter_context(patch.dict(asset,{"reviewed":False}))
                result=agent_service.prepare_design(
                    "Dining room for 4 people",space=copy.deepcopy(self.room))
            self.assertEqual(result["status"],"needs_input")
            self.assertEqual(result["reason"],"required_seating_unavailable")
            self.assertNotIn("data",result)

    def test_no_published_items_cannot_claim_furnished_room(self):
        # The real catalog now publishes 105 GLBs. Simulate unavailable
        # dining furniture instead of assuming global published count is zero.
        with ExitStack() as stack:
            for family,form in (("table","drop_leaf"),("table","rect"),
                                ("table","round"),("table","square"),
                                ("chair","dining_wood"),("chair","upholstered")):
                for asset in engine.TIERS.get((family,form),[]):
                    stack.enter_context(patch.dict(asset,{"reviewed":False,"public_url":None}))
            result=agent_service.prepare_design(
                "Create a dining room for four people",space=copy.deepcopy(self.room))
        self.assertEqual(result["status"],"needs_input")
        self.assertIn(result["reason"],{"approved_furniture_unavailable",
                                        "required_furniture_unavailable",
                                        "required_seating_unavailable"})
        self.assertNotIn("data",result)

    def test_room_entrance_safety_produces_no_false_positive(self):
        with self.approved():
            room=copy.deepcopy(self.room)
            room["openings"]=json.loads((ROOT/"cases/spaces/04_narrow_dining.json").read_text())["openings"]
            result=agent_service.prepare_design(
                "Dining room for four people",space=room)
            # Newly published dining assets genuinely fit the measured
            # entrance. Require solver validation, not an obsolete rejection.
            self.assertEqual(result["status"],"ready")
            self.assertTrue(result["compiled"]["validation"]["ok"])
            self.assertGreaterEqual(len(result["compiled"]["solution"]["items"]),5)

if __name__=="__main__":
    unittest.main()
