"""Strict sofa material parameter updates, independent of published GLB tiers."""
from __future__ import annotations
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import agent_service, engine, item_appearance, room_styling


class UpholsteryAppearanceTests(unittest.TestCase):
    def row(self):
        space,_=agent_service.compact_room("测试客厅",width_cm=600,depth_cm=500,room_function="living")
        prepared=agent_service.prepare_design("客厅设计",space=space,items=[
            {"id":"sofa_main","family":"sofa","form":"three_seat","params":{},
             "place":{"zone":"zone_01","at":"center"}}])
        self.assertEqual(prepared["status"],"ready",prepared)
        return {"handle":"imd_"+"f"*32,"version":1,"title":"QA Living",
                "expires_at":"2026-12-14T00:00:00Z",
                "data":prepared["data"],"layout":prepared["compiled"]["layout"],
                "solution":prepared["compiled"]["solution"],
                "validation":prepared["compiled"]["validation"]}

    def test_single_colour_change_keeps_geometry_and_signed_glb(self):
        before=self.row()
        edit=agent_service.plan_appearance_refinement(before,"把三人沙发改成白色")
        self.assertEqual(edit,{"type":"edit","item_id":"sofa_main",
            "changes":{"appearance":{"upholstery_color":"#FFFFFF"}}})
        data, compiled,_=agent_service.revision_transform(before,1,"沙发改成白色",[edit])
        original=before["solution"]["items"][0]
        changed=compiled["solution"]["items"][0]
        for key in ("asset_id","glb_url","position_cm","rotation_deg",
                    "extent_xy_cm","params","bbox_cm"):
            self.assertEqual(changed[key],original[key],key)
        self.assertEqual(changed["appearance"],{"upholstery_color":"#FFFFFF"})
        self.assertEqual(changed["appearance_material"],"Interior/sofa_fabric")
        self.assertEqual(data["items"][0]["params"],before["data"]["items"][0]["params"])
        self.assertEqual(before["data"]["items"][0].get("appearance"),None)
        after={**before,"data":data,"layout":compiled["layout"],
               "solution":compiled["solution"],"version":2}
        self.assertEqual(agent_service.design_projection(after)["item_appearances"],
                         {"sofa_main":{"upholstery_color":"#FFFFFF"}})
        public=agent_service.render_projection(after)
        self.assertEqual(public["solution"]["items"][0]["appearance_material"],
                         "Interior/sofa_fabric")
        self.assertEqual(public["solution"]["items"][0]["appearance"],
                         {"upholstery_color":"#FFFFFF"})
        scene=agent_service.scene_projection(after)
        self.assertEqual(scene["objects"][0]["appearance"],
                         {"upholstery_color":"#FFFFFF"})
        self.assertEqual(scene["affected_item_ids"],["sofa_main"])
        self.assertNotIn("design_key",str(public))

    def test_white_cream_hex_and_combinations(self):
        for text, expected in [
            ("把沙发改成白色","#FFFFFF"),
            ("将沙发换成米白色","#F6F3EC"),
            ("把沙发变成奶油白","#F7EBDD"),
            ("Make the sofa white","#FFFFFF"),
            ("recolor sofa to #fefef9","#FEFEF9"),
            ("把白色沙发改成深灰色","#535962"),
            ("Change the white sofa to navy","#334A65"),
        ]:
            with self.subTest(text=text):
                edit=agent_service.plan_appearance_refinement(self.row(),text)
                self.assertEqual(edit["changes"]["appearance"]["upholstery_color"],expected)
        self.assertIsNone(agent_service.plan_appearance_refinement(
            self.row(),"白色墙旁边放一张绿色沙发"))
        self.assertIsNone(room_styling.plan_natural("把沙发改成白色"))
        self.assertIsNone(room_styling.plan_natural("白色沙发"))
        self.assertEqual([x["type"] for x in room_styling.plan_natural(
            "深色客厅，墙上星空")],["set_finishes","set_wall_theme"])

    def test_all_verified_sofa_forms_have_material_profile(self):
        for (family,form), (sha,slot) in item_appearance.UPHOLSTERY_PROFILES.items():
            with self.subTest(family=family,form=form):
                asset=next(a for a in engine.TIERS[(family,form)]
                           if a.get("reviewed") and a.get("public_url"))
                self.assertEqual(asset["glb_sha256"],sha)
                self.assertEqual(item_appearance.validate(
                    {"upholstery_color":"#ffffff"},asset),
                    {"upholstery_color":"#FFFFFF"})
                self.assertTrue(slot.startswith("Interior/"))

    def test_reject_unapproved_or_malformed_appearance(self):
        before=self.row()
        valid=before["data"]["items"][0]
        bad=[
            ({"upholstery_color":"white"},"INVALID_UPHOLSTERY_COLOR"),
            ({"upholstery_color":"#ffffff;background:red"},"INVALID_UPHOLSTERY_COLOR"),
            ({"upholstery_color":1},"INVALID_UPHOLSTERY_COLOR"),
            ({"upholstery_color":"#FFFFF"},"INVALID_UPHOLSTERY_COLOR"),
            ({"upholstery_color":"#FFFFFF","map_url":"https://evil.example/texture"},"INVALID_APPEARANCE"),
            ({"roughness":0},"INVALID_APPEARANCE"),
            ({}, "INVALID_APPEARANCE"),
        ]
        for appearance,code in bad:
            with self.subTest(appearance=appearance):
                test=copy.deepcopy(before["data"])
                test["items"][0]["appearance"]=appearance
                with self.assertRaises(engine.CloudError) as caught:
                    engine.compile_scene(test)
                self.assertEqual(caught.exception.code,code)
        unknown=copy.deepcopy(before["data"])
        unknown["items"][0]["family"]="table"
        unknown["items"][0]["form"]="square"
        unknown["items"][0]["params"]={}
        unknown["items"][0]["appearance"]={"upholstery_color":"#FFFFFF"}
        with self.assertRaises(engine.CloudError) as caught:
            engine.compile_scene(unknown)
        self.assertEqual(caught.exception.code,"FURNITURE_FINISH_UNAVAILABLE")
        # A new GLB hash for the same form requires explicit audit before
        # the client is allowed to change its exact upholstery material.
        asset=copy.deepcopy(engine.TIERS[("sofa","three_seat")][0])
        asset["glb_sha256"]="0"*64
        with self.assertRaises(engine.CloudError) as caught:
            item_appearance.validate({"upholstery_color":"#FFFFFF"},asset)
        self.assertEqual(caught.exception.code,"FURNITURE_FINISH_UNAVAILABLE")
        self.assertNotIn("appearance",valid)

    def test_duplicate_sofas_need_explicit_target(self):
        row=self.row()
        extra=copy.deepcopy(row["data"]["items"][0])
        extra["id"]="sofa_second"
        row["data"]["items"].append(extra)
        with self.assertRaises(engine.CloudError) as caught:
            agent_service.plan_appearance_refinement(row,"把沙发改成白色")
        self.assertEqual(caught.exception.code,"REFINE_TARGET_REQUIRED")
        explicit=agent_service.plan_appearance_refinement(
            row,"把沙发改成白色","sofa_second")
        self.assertEqual(explicit["item_id"],"sofa_second")

    def test_custom_appearance_allowed_during_create_and_add(self):
        before=self.row()
        scene=copy.deepcopy(before["data"])
        scene["items"][0]["appearance"]={"upholstery_color":"#F2F2F2"}
        compiled=engine.compile_scene(scene)
        self.assertTrue(compiled["validation"]["ok"])
        self.assertEqual(compiled["solution"]["items"][0]["appearance"]["upholstery_color"],
                         "#F2F2F2")

if __name__=="__main__":
    unittest.main()
