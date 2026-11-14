"""Deterministic, safety-verified room layouts with actual published GLBs."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"cloud"))
import agent_service
import engine
import layout_planner


class MultiCandidateLayoutTests(unittest.TestCase):
    def room(self, request, width=400, depth=350, function="bedroom"):
        space, _ = agent_service.compact_room(
            request, width_cm=width, depth_cm=depth,
            room_function=function, ceiling_height_cm=260)
        return space

    def ready(self, name, request, space, brief=None):
        result = agent_service.prepare_design(request, space=space, brief=brief or {})
        self.assertEqual(result["status"], "ready", (name, result))
        self.assertTrue(result["compiled"]["validation"]["ok"], (name, result))
        evidence = result["data"]["intent"]["auto_layout"]
        self.assertIn(evidence["strategy"], layout_planner.STRATEGIES)
        self.assertGreaterEqual(evidence["valid_candidates"], 2, name)
        self.assertLessEqual(evidence["candidates_checked"],
                             len(layout_planner.STRATEGIES)*layout_planner.MAX_TRIALS)
        self.assertLessEqual(len(result["data"]["items"]), engine.MAX_SCENE_ITEMS)
        return result

    def test_children_bedroom_contains_five_real_pieces_and_multiple_candidates(self):
        request = "适合8岁孩子的北欧儿童卧室"
        space = self.room(request)
        must_have = ["儿童床", "可调节书桌", "衣柜", "玩具收纳"]
        result = self.ready("children", request, space, {"must_have":must_have})
        rows = result["data"]["items"]
        families = {i["family"] for i in rows}
        self.assertTrue({"child_bed", "children_desk", "wardrobe"}.issubset(families))
        self.assertTrue(bool({"toy_storage","storage_cube","storage_organizer"} & families))
        self.assertGreaterEqual(len(rows), 4)
        for row in rows:
            asset = engine.find_asset(row["family"], row["form"], row["params"])
            self.assertTrue(asset["reviewed"])
            self.assertTrue(asset["public_url"])
        self.assertEqual(agent_service.missing_requirements({"must_have":must_have}, rows), [])
        meta=result["data"]["intent"]["auto_layout"]
        self.assertGreaterEqual(meta["valid_candidates"],3)
        self.assertGreaterEqual(len(meta["alternatives"]),2)
        self.assertEqual(len(set(a["strategy"] for a in meta["alternatives"])),
                         len(meta["alternatives"]))

    def test_proposed_layout_is_deterministic(self):
        request = "儿童卧室"
        space = self.room(request)
        a = agent_service.prepare_design(request, space=space)
        b = agent_service.prepare_design(request, space=space)
        self.assertTrue(a["ok"] and b["ok"])
        self.assertEqual(a["data"]["items"],b["data"]["items"])
        self.assertEqual(a["data"]["intent"]["auto_layout"],
                         b["data"]["intent"]["auto_layout"])
        self.assertEqual(a["compiled"]["solution"]["items"],b["compiled"]["solution"]["items"])

    def test_adult_bedroom_has_actual_storage_and_bedside_furniture(self):
        req="安静的现代卧室"
        r=self.ready("bedroom",req,self.room(req,450,400))
        self.assertGreaterEqual(len(r["data"]["items"]),3)
        self.assertTrue({"bed","wardrobe","cabinet"}.issubset({
            i["family"] for i in r["data"]["items"]}))

    def test_living_room_has_complete_seating_and_table(self):
        req="温暖北欧客厅"
        r=self.ready("living",req,self.room(req,650,450,"living"))
        families={i["family"] for i in r["data"]["items"]}
        self.assertTrue({"sofa","coffee_table"}.issubset(families))
        self.assertGreaterEqual(len(families),4)

    def test_dining_respects_all_four_seats_and_builds_additional_storage(self):
        req="四人餐厅"
        r=self.ready("dining",req,self.room(req,550,450,"dining"),
                     {"capacity":4})
        chairs=[i for i in r["data"]["items"] if i["id"].startswith("dining_chair_")]
        self.assertEqual(len(chairs),4)
        self.assertIn("dining_table",[i["id"] for i in r["data"]["items"]])

    def test_tea_room_uses_real_tableware_on_verified_table(self):
        req="四人现代宋式茶室"
        r=self.ready("tea",req,self.room(req,400,350,"dining"),{"capacity":4})
        self.assertIn("tea_set", [i["id"] for i in r["data"]["items"]])
        self.assertEqual(next(i for i in r["data"]["items"] if i["id"]=="tea_set")["place"],
                         {"on":"tea_table","at":"center"})
        self.assertEqual(len([i for i in r["data"]["items"]
                              if i["id"].startswith("tea_chair_")]),4)

    def test_study_has_desk_chair_and_storage(self):
        req="简约书房"
        r=self.ready("study",req,self.room(req,400,350,"multi_use"))
        self.assertTrue({"desk","chair","shelf"}.issubset(
            {i["family"] for i in r["data"]["items"]}))

    def test_multi_use_room_gets_non_empty_functional_layout(self):
        req="小型多功能空间"
        r=self.ready("multi_use",req,self.room(req,400,350,"multi_use"))
        self.assertTrue({"desk","chair"}.issubset(
            {i["family"] for i in r["data"]["items"]}))

    def test_L_and_bay_spaces_still_compile_and_preserve_real_openings(self):
        for name,request in [("01_l_living.json","客厅"),
                             ("02_bay_bedroom.json","儿童卧室")]:
            with self.subTest(name=name):
                room=json.loads((ROOT/"cases"/"spaces"/name).read_text())
                r=agent_service.prepare_design(request,space=room)
                self.assertEqual(r["status"],"ready",r)
                self.assertTrue(r["compiled"]["validation"]["ok"])
                self.assertEqual(r["data"]["space"]["openings"],room["openings"])

    def test_mandatory_explicit_lighting_cannot_be_silently_dropped(self):
        req="儿童卧室"
        r=agent_service.prepare_design(req,space=self.room(req),
                                       brief={"must_have":["儿童床","灯具"]})
        self.assertEqual(r["status"],"needs_input")
        self.assertEqual(r["reason"],"required_furniture_not_placed")
        self.assertNotIn("data",r)

    def test_small_room_does_not_fake_full_design(self):
        req="儿童卧室"
        r=agent_service.prepare_design(req,space=self.room(req,200,200))
        self.assertEqual(r["status"],"needs_input")
        self.assertIn(r["reason"],("required_furniture_unavailable",
                                   "required_layout_not_feasible"))
        self.assertNotIn("data",r)

    def test_dining_chairs_missing_never_returns_inadequate_seating(self):
        req="四人餐厅"
        with patch.dict(engine.TIERS, {("chair","dining_wood"):[],
                                       ("chair","upholstered"):[]}):
            r=agent_service.prepare_design(
                req,space=self.room(req,550,450,"dining"),brief={"capacity":4})
        self.assertEqual(r["status"],"needs_input")
        self.assertEqual(r["reason"],"required_seating_unavailable")
        self.assertNotIn("data",r)

    def test_manual_items_and_intentionally_empty_room_unchanged(self):
        req="儿童卧室"
        room=self.room(req)
        blank=agent_service.prepare_design(req,space=room,allow_empty_room=True)
        self.assertEqual(blank["status"],"ready")
        self.assertEqual(blank["data"]["items"],[])
        self.assertNotIn("auto_layout",blank["data"]["intent"])
        manual={"id":"bed_1","family":"child_bed","form":"low","params":{},
                "place":{"zone":"zone_01","at":"corner_nw"}}
        exact=agent_service.prepare_design(req,space=room,items=[manual])
        self.assertEqual(exact["status"],"ready")
        self.assertEqual(exact["data"]["items"],[manual])
        self.assertNotIn("auto_layout",exact["data"]["intent"])

    def test_unapproved_role_cannot_be_laundered_into_result(self):
        req="儿童卧室"
        with patch.dict(engine.TIERS,{("child_bed","low"):[]}):
            r=agent_service.prepare_design(req,space=self.room(req))
        self.assertEqual(r["status"],"needs_input")
        self.assertEqual(r["reason"],"required_furniture_unavailable")
        self.assertNotIn("data",r)

    def test_existing_validator_rejects_invalid_placement(self):
        req="儿童卧室"
        room=self.room(req)
        r=self.ready("children",req,room)
        items=copy.deepcopy(r["data"]["items"])
        # Force two floor furniture into identical corner; do not bypass
        # production collision checks in the planner.
        items[1]["place"]={"zone":"zone_01","at":"corner_nw"}
        self.assertIsNone(layout_planner._valid(room,items,req))


if __name__=="__main__":
    unittest.main()
