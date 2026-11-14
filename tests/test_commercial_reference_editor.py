"""Reference-image evidence, commercial role semantics and safe pointer refinements."""
from __future__ import annotations

import copy
import math
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import agent_service
import engine
import layout_planner


class CommercialAndEditTests(unittest.TestCase):
    def space(self,width=1000,depth=800):
        return agent_service.compact_room(
            "便利店+轻食咖啡（尺寸仅为示例）",width_cm=width,
            depth_cm=depth,room_function="multi_use")[0]

    def image_brief(self):
        return {
            "space_type":"convenience_cafe",
            "reference_kind":"chat_image_observation",
            "measurement_status":"unknown",
            "purpose":"便利店和轻食咖啡融合空间",
            "evidence_summary":"图中可见零售货架、冷饮区、咖啡服务区及座位",
            "functional_zones":["商品货架区","收银区","饮料冷柜区","咖啡吧台区","轻食展示区","顾客动线"],
            "reference_observations":["货架","冷柜外观","绿色卡座","玻璃展示区域"],
            "uncertainties":["实际宽深","出入口","门窗","设备真实规格"],
            "must_have":["零售货架","饮料冷柜","收银台","烘焙展示柜","咖啡吧台"],
            "avoid":["用书桌冒充收银台","用椅子冒充饮料冷柜"],
        }

    def test_cafe_store_classification_precedes_fallback(self):
        for request in ["参考图片设计便利店+轻食咖啡空间，货架冷柜吧台",
                        "Design retail convenience store + cafe coffee bar"]:
            self.assertEqual(layout_planner.classify(request,self.space()),
                             "convenience_cafe")
        self.assertEqual(layout_planner.classify("设计普通多功能工作室",self.space()),
                         "multi_use")
        self.assertEqual(layout_planner.classify(
            "photo reference",self.space(),self.image_brief()),"convenience_cafe")
        self.assertEqual(layout_planner.classify(
            "请按照片做便利店＋轻食咖啡",self.space(),{"space_type":"multi_use"}),
            "convenience_cafe")
        self.assertEqual(layout_planner.classify(
            "Design a bakery cafe",self.space()),"bakery_cafe")
        self.assertEqual(layout_planner.classify(
            "设计一间便利店（带冷柜）",self.space()),"convenience_store")
        self.assertEqual(layout_planner.classify("客厅需要一张咖啡色桌子",self.space()),
                         "living")

    def test_missing_required_commercial_models_do_not_fake_success(self):
        brief=self.image_brief()
        concept=agent_service.prepare_design("按照这张照片设计",brief=brief)
        self.assertEqual(concept["status"],"concept")
        self.assertFalse(concept["saved"])
        self.assertEqual(concept["room_recipe"],"convenience_cafe")
        self.assertEqual(set(concept["missing_roles"]),
                         {"drink_cooler","checkout_register","bakery_display"})
        built=agent_service.prepare_design("按图设计便利店与轻食咖啡",
                                           space=self.space(),brief=brief)
        self.assertEqual(built["status"],"needs_input")
        self.assertFalse(built["saved"])
        self.assertEqual(built["completion"],"awaiting_approved_furniture")
        self.assertEqual(built["reason"],"required_furniture_unavailable")
        self.assertEqual(set(built["missing_roles"]),
                         {"drink_cooler","checkout_register","bakery_display"})
        self.assertTrue({"retail_shelving","service_counter"}.issubset(
            set(built["available_roles"])))
        self.assertNotIn("data",built)
        self.assertNotIn("compiled",built)

    def test_specific_must_have_never_fulfilled_by_office_furniture(self):
        fake=[
            {"family":"desk","form":"simple"},
            {"family":"armchair","form":"wood_frame"},
            {"family":"storage_organizer","form":"compartments"},
            {"family":"chair","form":"upholstered"},
        ]
        self.assertEqual(agent_service.missing_requirements(self.image_brief(),fake),
            ["零售货架","饮料冷柜","收银台","烘焙展示柜","咖啡吧台"])
        # Retail shelves can count for that role, but not as refrigeration.
        fake.append({"family":"utility_shelf","form":"heavy_duty"})
        self.assertNotIn("零售货架",agent_service.missing_requirements(self.image_brief(),fake))
        self.assertIn("饮料冷柜",agent_service.missing_requirements(self.image_brief(),fake))

    def test_brief_validation_blocks_unbounded_or_spoofed_inputs(self):
        b=agent_service.normalized_brief(self.image_brief())
        self.assertEqual(b["reference_kind"],"chat_image_observation")
        for change in (
            {"space_type":"nonexistent"},
            {"reference_kind":"raw_media_url"},
            {"reference_observations":[1]},
            {"functional_zones":["x"]*20},
            {"hidden_api_key":"secret"},
        ):
            brief={**self.image_brief(),**change}
            with self.subTest(change=change):
                with self.assertRaises(engine.CloudError):
                    agent_service.normalized_brief(brief)

    def _single_item(self):
        room=agent_service.compact_room(
            "儿童卧室",width_cm=600,depth_cm=500,room_function="bedroom")[0]
        prepared=agent_service.prepare_design("儿童卧室",space=room,items=[{
            "id":"bed_test","family":"child_bed","form":"low","params":{},
            "place":{"zone":"zone_01","at":"center"}
        }])
        self.assertEqual(prepared["status"],"ready")
        return {"version":1,"data":prepared["data"],"layout":prepared["compiled"]["layout"],
                "solution":prepared["compiled"]["solution"],
                "validation":prepared["compiled"]["validation"]}

    def test_zone_relative_drag_and_rotation_use_existing_refine(self):
        old=self._single_item()
        edited,compiled,_=agent_service.revision_transform(old,1,
            "User dragged and rotated the child bed",[
                {"type":"edit","item_id":"bed_test","changes":{
                    "place":{"zone":"zone_01","at":"editor","offset_cm":[55,-40]},
                    "rotation":{"yaw_quadrant":1}
                }}])
        self.assertTrue(compiled["validation"]["ok"],compiled["validation"]["errors"])
        placed=compiled["solution"]["items"][0]
        self.assertEqual(placed["position_cm"][:2],[55.,-40.])
        self.assertEqual(placed["rotation_deg"],90)
        self.assertEqual(edited["items"][0]["place"],
                         {"zone":"zone_01","at":"editor","offset_cm":[55,-40]})
        self.assertEqual(edited["intent"]["affected_item_ids"],["bed_test"])
        with self.assertRaises(engine.CloudError) as caught:
            agent_service.revision_transform(old,999,"stale",[
                {"type":"edit","item_id":"bed_test","changes":{"rotation":{"yaw_quadrant":2}}}])
        self.assertEqual(caught.exception.code,"VERSION_CONFLICT")

    def test_out_of_bounds_and_invalid_offsets_do_not_persist(self):
        old=self._single_item()
        for offset,reason in [
            ([2500,0],"INVALID_EDITOR_PLACEMENT"),
            ([float("nan"),1],"INVALID_EDITOR_PLACEMENT"),
            ([True,0],"INVALID_EDITOR_PLACEMENT"),
            ([10],"INVALID_EDITOR_PLACEMENT"),
            ([290,0],"INVALID_LAYOUT"),
        ]:
            with self.subTest(offset=offset):
                with self.assertRaises(engine.CloudError) as caught:
                    agent_service.revision_transform(old,1,"Invalid drag",[
                        {"type":"edit","item_id":"bed_test","changes":{
                            "place":{"zone":"zone_01","at":"editor","offset_cm":offset}
                        }}])
                self.assertEqual(caught.exception.code,reason)
        for face in ({"yaw_quadrant":4},{"yaw_quadrant":1.5},
                     {"yaw_quadrant":True},{"yaw_quadrant":0,"raw":12}):
            with self.subTest(face=face):
                with self.assertRaises(engine.CloudError) as caught:
                    agent_service.revision_transform(old,1,"Invalid rotation",[
                        {"type":"edit","item_id":"bed_test","changes":{
                            "place":{"zone":"zone_01","at":"editor","offset_cm":[0,0]},
                            "rotation":face}}])
                self.assertEqual(caught.exception.code,"INVALID_EDITOR_ROTATION")
        self.assertEqual(old["data"]["items"][0]["place"],{"zone":"zone_01","at":"center"})

    def test_raw_positions_still_forbidden_in_editor(self):
        old=self._single_item()
        with self.assertRaises(engine.CloudError) as caught:
            agent_service.revision_transform(old,1,"Try raw xyz",[
                {"type":"edit","item_id":"bed_test","changes":{
                    "place":{"zone":"zone_01","at":"editor","position_cm":[0,0,0]}
                }}])
        self.assertEqual(caught.exception.code,"RAW_COORDINATES_FORBIDDEN")

    def test_public_scene_exposes_safe_zones_but_no_edit_credentials(self):
        old=self._single_item()
        row={"handle":"imd_"+"1"*32,"version":1,"data":old["data"],
             "layout":old["layout"],"solution":old["solution"],
             "expires_at":"2026-12-14","title":"Demo"}
        scene=agent_service.scene_projection(row)
        self.assertEqual(scene["room"]["zones"][0]["id"],"zone_01")
        self.assertEqual(len(scene["room"]["zones"][0]["polygon_cm"]),4)
        self.assertEqual(scene["objects"][0]["zone"],"zone_01")
        self.assertNotIn("design_key",str(scene))


if __name__=="__main__":
    unittest.main()
