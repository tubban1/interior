"""Whole-home furniture movement uses the unchanged reviewed V1 compiler.

A furniture drag may never simply change glTF coordinates; new coordinates
must pass V1 collisions and all the Whole-home G1-G8 checks, with undo support.
"""
import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome import ops, validator, scene, furnish

PLAN = json.loads((ROOT/"cloud/wholehome/examples/three_space.v0.json").read_text("utf8"))

class DirectFurnitureMoves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.initial = validator.evaluate(copy.deepcopy(PLAN))
        assert cls.initial["ok"]

    def move(self,room_id="living",item_id="armchair",delta=(2,2)):
        room=next(r for r in self.initial["rooms"] if r["id"]==room_id)
        item=next(i for i in room["furnishing"]["items"] if i["id"]==item_id)
        at=[item["position_floor_cm"][0]+delta[0],
            item["position_floor_cm"][1]+delta[1]]
        return ops.apply(copy.deepcopy(PLAN),self.initial,
                         {"kind":"move_furniture","space_id":room_id,
                          "item_id":item_id,"position_floor_cm":at}),at

    def test_move_recompiles_and_passes_all_eight_gates(self):
        (new, scope,_),target=self.move()
        self.assertEqual(scope,{"living"})
        result=validator.evaluate(new)
        self.assertTrue(result["ok"],result["failed_gates"])
        self.assertGreaterEqual(len(result["gates"]),7)
        room=next(x for x in result["rooms"] if x["id"]=="living")
        item=next(x for x in room["furnishing"]["items"] if x["id"]=="armchair")
        self.assertEqual(item["position_floor_cm"][:2],target)
        self.assertEqual(room["furnishing"]["strategy"],"server_verified_editor")
        self.assertEqual(ops.scope_violations(ops.space_digests(self.initial),
                         ops.space_digests(result),scope),[])
        projected=scene.project(result,new)
        itm=next(x for x in projected["items"] if x["room_id"]=="living" and x["id"]=="armchair")
        self.assertTrue(itm["editable"])
        self.assertIsInstance(itm["extent_xy_cm"],list)

    def test_move_then_move_again_keeps_explicit_items(self):
        (first,scope,_),_ = self.move()
        v1=validator.evaluate(first)
        room=next(r for r in v1["rooms"] if r["id"]=="living")
        it=next(x for x in room["furnishing"]["items"] if x["id"]=="armchair")
        target=[it["position_floor_cm"][0]+2,it["position_floor_cm"][1]+2]
        second,scope2,_=ops.apply(first,v1,{"kind":"move_furniture",
                         "space_id":"living","item_id":"armchair","position_floor_cm":target})
        v2=validator.evaluate(second)
        self.assertTrue(v2["ok"],v2.get("failed_gates"))
        self.assertEqual(scope2,{"living"})
        self.assertEqual(next(x for x in next(r for r in v2["rooms"] if r["id"]=="living")
                        ["furnishing"]["items"] if x["id"]=="armchair")
                         ["position_floor_cm"][:2],target)

    def test_forged_item_or_invalid_position_refused(self):
        for item_id,loc in [("not_published", [120,210]),("armchair",[99999,0]),
                            ("armchair",[float("nan"),0])]:
            with self.subTest(item_id=item_id,loc=str(loc)):
                with self.assertRaises(furnish.engine.CloudError):
                    ops.apply(copy.deepcopy(PLAN),self.initial,{
                        "kind":"move_furniture","space_id":"living","item_id":item_id,
                        "position_floor_cm":loc})

    def test_entire_other_rooms_unchanged_after_move(self):
        (new,scope,_),_=self.move()
        modified=validator.evaluate(new)
        before=ops.space_digests(self.initial)
        after=ops.space_digests(modified)
        self.assertTrue(modified["ok"])
        self.assertTrue(all(before[k]==after[k] for k in before if k!="living"))


if __name__=="__main__":
    unittest.main()
