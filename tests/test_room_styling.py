"""Security, geometric consistency and public projection tests for room styling."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import agent_service
import engine
import room_styling

class RoomStylingTests(unittest.TestCase):
    def row(self):
        room,_=agent_service.compact_room(
            "儿童卧室",width_cm=400,depth_cm=350,room_function="bedroom",
            ceiling_height_cm=260)
        result=agent_service.prepare_design("儿童卧室",space=room)
        self.assertEqual(result["status"],"ready")
        return {"handle":"imd_"+"c"*32,"version":1,"title":"Child Room",
                "expires_at":"2026-12-14T18:00:00Z",
                "data":result["data"],
                "layout":result["compiled"]["layout"],
                "solution":result["compiled"]["solution"],
                "validation":result["compiled"]["validation"]}

    def test_natural_dark_child_theme_preserves_every_furniture_placement(self):
        row=self.row()
        ops=room_styling.plan_natural("把儿童房改成深色组合，墙面增加儿童感，用山丘星空背景墙")
        self.assertEqual([x["type"] for x in ops],
                         ["set_finishes","set_wall_theme"])
        data, compiled,_=agent_service.revision_transform(row,1,
            "深色组合 + 儿童感墙面",ops)
        self.assertTrue(compiled["validation"]["ok"])
        self.assertEqual(compiled["solution"]["items"],row["solution"]["items"])
        self.assertEqual(data["items"],row["data"]["items"])
        self.assertEqual(data["space"]["shell"],row["data"]["space"]["shell"])
        self.assertEqual(data["space"]["surfaces"]["floor"]["material"],"walnut")
        self.assertEqual(data["space"]["surfaces"]["wall"]["color"],"#647184")
        self.assertEqual(data["space"]["surfaces"]["ceiling"]["color"],"#F1E9DD")
        mural=data["intent"]["accent_wall"]
        self.assertEqual(mural["theme"],"hills_stars")
        self.assertEqual(mural["base_color"],"#273E58")
        self.assertTrue(any(x["id"]==mural["wall_id"] for x in compiled["layout"]["walls"]))
        updated={**row,"version":2,"data":data,"layout":compiled["layout"],
                 "solution":compiled["solution"]}
        public=agent_service.render_projection(updated)
        self.assertEqual(public["layout"]["parameters"]["accent_wall"],mural)
        self.assertEqual(public["layout"]["parameters"]["surfaces"]["wall"]["color"],
                         "#647184")
        self.assertNotIn("design_key",str(public))
        scene=agent_service.scene_projection(updated)
        self.assertEqual(scene["room"]["accent_wall"],mural)
        self.assertEqual(scene["room"]["floor_color"],"#795640")
        self.assertEqual(scene["room"]["ceiling_color"],"#F1E9DD")
        self.assertEqual(scene["affected_item_ids"],[])

    def test_partial_room_finish_update_does_not_change_other_surfaces(self):
        row=self.row()
        data,compiled,_=agent_service.revision_transform(row,1,"Change wall colour",[
            {"type":"set_finishes","changes":{"wall":{"color":"#182D49"}}}])
        self.assertTrue(compiled["validation"]["ok"])
        self.assertEqual(data["space"]["surfaces"]["floor"],
                         row["data"]["space"]["surfaces"]["floor"])
        self.assertEqual(data["space"]["surfaces"]["wall"]["color"],"#182D49")
        self.assertEqual(data["items"],row["data"]["items"])

    def test_four_supported_wall_themes_render_from_same_schema(self):
        row=self.row()
        for theme in sorted(room_styling.THEMES):
            with self.subTest(theme=theme):
                d,c,_=agent_service.revision_transform(row,1,"Apply wall theme",[
                    {"type":"set_wall_theme","changes":{
                        "theme":theme,"wall_id":"wall_B",
                        "base_color":"#283B50",
                        "accent_color":"#B4C6A7",
                        "highlight_color":"#ECC87C"
                    }}])
                self.assertEqual(d["intent"]["accent_wall"]["theme"],theme)
                self.assertEqual(d["intent"]["accent_wall"]["wall_id"],"wall_B")
                self.assertTrue(c["validation"]["ok"])

    def test_removal_of_mural_keeps_previous_finishes(self):
        row=self.row()
        data,c,_=agent_service.revision_transform(row,1,"Add accent",[
            {"type":"set_wall_theme","changes":{"theme":"clouds"}}])
        interim={**row,"data":data,"solution":c["solution"],
                 "layout":c["layout"],"version":2}
        changed,compiled,_=agent_service.revision_transform(interim,2,"Remove mural",[
            {"type":"set_wall_theme","changes":{"theme":"none"}}])
        self.assertNotIn("accent_wall",changed["intent"])
        self.assertEqual(changed["space"]["surfaces"],row["data"]["space"]["surfaces"])
        self.assertTrue(compiled["validation"]["ok"])

    def test_reject_wrong_wall_and_wall_with_opening(self):
        row=self.row()
        for wall_id,reason in [("unknown_wall","UNKNOWN_ACCENT_WALL"),
                               ("wall_C","ACCENT_WALL_HAS_OPENINGS")]:
            room=copy.deepcopy(row)
            if wall_id=="wall_C":
                room["data"]["space"]["openings"]=[{
                    "type":"door", "wall":"wall_C", "offset_cm":120,
                    "width_cm":80,"height_cm":200,"sill_cm":0}]
            with self.subTest(wall_id=wall_id):
                with self.assertRaises(engine.CloudError) as caught:
                    agent_service.revision_transform(room,1,"Mural",[
                        {"type":"set_wall_theme","changes":{
                            "theme":"night_sky","wall_id":wall_id}}])
                self.assertEqual(caught.exception.code,reason)

    def test_fail_closed_for_malformed_colours_and_payloads(self):
        row=self.row()
        bad=[
            ({"type":"set_finishes","changes":{"wall":{"color":"url(x)"}}},"INVALID_FINISH_COLOR"),
            ({"type":"set_finishes","changes":{"wall":{"color":"red"}}},"INVALID_FINISH_COLOR"),
            ({"type":"set_finishes","changes":{"wall":{"color":0}}},"INVALID_FINISH_COLOR"),
            ({"type":"set_finishes","changes":{"wall":{"material":"GLB"}}},"INVALID_FINISH_MATERIAL"),
            ({"type":"set_finishes","changes":{"floor":{"material":[]}}},"INVALID_FINISH_MATERIAL"),
            ({"type":"set_finishes","changes":{"wall":{"texture_url":"https://evil.example"}}},"INVALID_FINISHES"),
            ({"type":"set_finishes","changes":{"shell":{"width":800}}},"INVALID_FINISHES"),
            ({"type":"set_wall_theme","changes":{"theme":"<script>"}},"INVALID_WALL_THEME"),
            ({"type":"set_wall_theme","changes":{"theme":[]}},"INVALID_WALL_THEME"),
            ({"type":"set_wall_theme","changes":{"theme":"forest","base_color":"#FFFFFF; background:url(a)"}},"INVALID_FINISH_COLOR"),
            ({"type":"set_wall_theme","changes":{"theme":"none","base_color":"#000000"}},"INVALID_WALL_THEME"),
            ({"type":"set_wall_theme","changes":{"theme":"forest","position_cm":[0,0,0]}},"INVALID_WALL_THEME"),
        ]
        for op,code in bad:
            with self.subTest(op=op):
                with self.assertRaises(engine.CloudError) as caught:
                    agent_service.revision_transform(row,1,"Bad", [op])
                self.assertEqual(caught.exception.code,code)

    def test_immutable_furniture_recolour_does_not_fake_success(self):
        with self.assertRaises(engine.CloudError) as caught:
            room_styling.plan_natural("把床改成深蓝色")
        self.assertEqual(caught.exception.code,"FURNITURE_FINISH_UNAVAILABLE")

    def test_natural_language_detection_is_conservative(self):
        self.assertIsNone(room_styling.plan_natural("把书桌移到另一侧"))
        self.assertIsNone(room_styling.plan_natural("不要深色"))
        self.assertEqual(room_styling.plan_natural("清除主题墙"),
                         [{"type":"set_wall_theme","changes":{"theme":"none"}}])
        self.assertEqual(room_styling.plan_natural("将墙面改为 #335577"),
                         [{"type":"set_finishes","changes":{"wall":{"color":"#335577"}}}])
        self.assertEqual([x["type"] for x in room_styling.plan_natural(
            "深色配色，增加森林主题墙")],["set_finishes","set_wall_theme"])

if __name__=="__main__":unittest.main()
