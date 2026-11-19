"""Runtime vs Blender authoring parameter truth, generic material colorways."""
from __future__ import annotations
import copy
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import engine,agent_service,parameter_system,item_appearance


class UnifiedParameterTests(unittest.TestCase):
    def test_all_live_blender_native_forms_are_discoverable_not_faked(self):
        caps=parameter_system.capability_summary()
        self.assertEqual(caps["source_registered_forms"],len(parameter_system.SOURCE_DOCUMENT["forms"]))
        self.assertGreaterEqual(caps["source_registered_forms"],224)
        self.assertEqual(caps["native_source_parameters"],sum(len(f["params"]) for f in parameter_system.SOURCE_DOCUMENT["forms"]))
        self.assertEqual(caps["published_glb_tiers"],len([a for a in engine.MANIFEST["assets"] if a.get("reviewed") and a.get("public_url")]))
        self.assertEqual(caps["published_material_assets_audited"],len(parameter_system.MATERIAL_DOCUMENT["assets"]))
        self.assertEqual(caps["material_channels_verified"],sum(len(a["materials"]) for a in parameter_system.MATERIAL_DOCUMENT["assets"]))
        self.assertNotIn("catalog_forms",caps)
        self.assertEqual(caps["discovery"]["max_search_results"],8)
        self.assertIn("Blender",caps["generation_pipeline"])
        self.assertEqual(caps["runtime_geometry_edits"],
                         "existing exact approved GLB parameter tuples ONLY")
        self.assertEqual(caps["nonrenderable_source_valid_params"],
                         "requires_generation_no_mutation")
        self.assertEqual(agent_service.capabilities()["tools"],[
            "get_capabilities","create_design","get_design","refine_design",
            "add_furniture","remove_furniture","undo_design","delete_design","get_scene"])

    def test_all_published_GLb_default_tiers_remain_usable(self):
        for a in engine.MANIFEST["assets"]:
            if not (a.get("reviewed") and a.get("public_url")):continue
            with self.subTest(form=(a["family"],a["form"])):
                result=engine.find_asset(a["family"],a["form"],{})
                self.assertEqual(result["id"],a["id"])

    def test_live_source_range_is_not_collapsed_to_current_GLB(self):
        sofa=parameter_system.parameter_contract("sofa","three_seat")
        width=sofa["source_parameters"]["width"]
        self.assertEqual(width["minimum"],211)
        self.assertEqual(width["maximum"],290)
        self.assertEqual(width["current"],235)
        self.assertEqual(width["renderable_values"],[235])
        self.assertEqual(width["other_valid_values"],"requires_blender_build_and_qa")
        table=parameter_system.parameter_contract("table","round")
        self.assertEqual(table["source_parameters"]["diameter"]["maximum"],155)
        cabinet=parameter_system.parameter_contract("cabinet","nightstand")
        self.assertEqual(cabinet["source_parameters"]["drawers"]["maximum"],3)
        self.assertIn("reeded",cabinet["source_parameters"]["front_style"]["enum"])

    def test_valid_new_source_params_ask_generation_without_fake_glb(self):
        for family,form,newparams in [
            ("sofa","three_seat",{"width":260}),
            ("table","round",{"diameter":132}),
            ("chair","dining_wood",{"seat_height":48}),
            ("cabinet","nightstand",{"drawers":2,"front_style":"reeded"}),
            ("range_hood","integrated",{}),  # native but not yet published (gaming_chair/office was published 2026-11-19)
        ]:
            with self.subTest(family=family,form=form):
                with self.assertRaises(engine.CloudError) as cm:
                    engine.find_asset(family,form,newparams)
                error=cm.exception
                self.assertEqual(error.code,"PARAM_TIER_UNAVAILABLE")
                request=parameter_system.needs_generation(
                    error.details["family"],error.details["form"],error.details["params"])
                self.assertTrue(request["ok"])
                self.assertFalse(request["saved"])
                self.assertEqual(request["status"],"needs_generation")
                self.assertIn("Blender",request["required_workflow"])
                handoff=request["generation_request"]
                self.assertEqual(handoff["family"],family)
                self.assertEqual(handoff["form"],form)
                self.assertEqual(handoff["params"],request["requested_parameters"])
                self.assertEqual(len(handoff["fingerprint_sha256"]),64)
                self.assertFalse(request["queued"])
                self.assertEqual(
                    handoff,parameter_system.needs_generation(
                        family,form,request["requested_parameters"])["generation_request"])
                self.assertEqual(request["family"],family)
                self.assertEqual(request["form"],form)
                self.assertNotIn("glb_url",str(request))

    def test_invalid_blender_source_parameters_are_rejected(self):
        for values,code in [
            ({"width":500},"PARAM_OUT_OF_RANGE"),
            ({"width":True},"INVALID_TYPE"),
            ({"fabric":"unknown_material"},"INVALID_ENUM"),
            ({"no_such_dimension":9},"UNKNOWN_PARAMETER"),
            ({"width":float("nan")},"INVALID_TYPE"),
            ({"width":float("inf")},"INVALID_TYPE"),
        ]:
            with self.subTest(values=values):
                with self.assertRaises(engine.CloudError) as cm:
                    engine.find_asset("sofa","three_seat",values)
                self.assertEqual(cm.exception.code,code)

    def test_all_published_material_profiles_bind_exact_immutable_approved_assets(self):
        for a in engine.MANIFEST["assets"]:
            if not (a.get("reviewed") and a.get("public_url")):continue
            with self.subTest(form=(a["family"],a["form"])):
                p=parameter_system.profile(a)
                self.assertIsNotNone(p)
                self.assertEqual(p["glb_sha256"],a["glb_sha256"])
                self.assertEqual(p["asset_id"],a["id"])
                slots=parameter_system.slot_controls(a)
                self.assertGreaterEqual(len(slots),1)
                self.assertTrue(all(slot["material_family"] for slot in slots))

    def test_general_material_colors_across_furniture_types(self):
        for fam,form,slot in [
            ("sofa","three_seat","sofa_fabric"),
            ("table","round","oak"),
            ("chair","dining_wood","oak"),
            ("cabinet","nightstand","brass"),
            ("chair","upholstered","linen"),
            ("lamp","pendant_dome","metal_dark"),
        ]:
            a=engine.find_asset(fam,form,{})
            allowed=parameter_system.editable_slots(a)
            self.assertIn(slot,allowed,allowed)
            new=item_appearance.validate(
                {"material_colors":{slot:"#eeeeee"}},a)
            self.assertEqual(new["material_colors"][slot],"#EEEEEE")
            self.assertEqual(item_appearance.resolved_material_colors(new,a),
                             {slot:"#EEEEEE"})

    def test_unverified_or_sensitive_materials_fail_closed(self):
        table=engine.find_asset("table","round",{})
        for appearance,code in [
            ({"material_colors":{"glass":"#123456"}},"FURNITURE_FINISH_UNAVAILABLE"),
            ({"material_colors":{"oak":"red"}},"INVALID_UPHOLSTERY_COLOR"),
            ({"material_colors":{"oak":"#ffffff;url(evil)"}},"INVALID_UPHOLSTERY_COLOR"),
            ({"material_colors":{}},"INVALID_APPEARANCE"),
            ({"material_colors":{"oak":"#FFFFFF"},"texture_url":"https://e"},"INVALID_APPEARANCE"),
            ({"material_colors":{**{f"fake{i}":"#FFFFFF" for i in range(17)}}},"INVALID_APPEARANCE"),
        ]:
            with self.subTest(appearance=appearance):
                with self.assertRaises(engine.CloudError) as cm:
                    item_appearance.validate(appearance,table)
                self.assertEqual(cm.exception.code,code)
        counterfeit=copy.deepcopy(table)
        counterfeit["glb_sha256"]="0"*64
        with self.assertRaises(engine.CloudError):
            item_appearance.validate({"material_colors":{"oak":"#FFFFFF"}},counterfeit)

    def test_real_scene_saves_material_colors_and_full_parameter_metadata(self):
        room,_=agent_service.compact_room("餐厅",width_cm=600,depth_cm=500,room_function="dining")
        r=agent_service.prepare_design("餐厅",space=room,items=[{
            "id":"table_main","family":"table","form":"round","params":{},
            "place":{"zone":"zone_01","at":"center"}
        }])
        self.assertEqual(r["status"],"ready")
        row={"handle":"imd_"+"a"*32,"version":1,"title":"QA",
             "expires_at":"2026-12-14T00:00:00Z","data":r["data"],
             "layout":r["compiled"]["layout"],"solution":r["compiled"]["solution"]}
        op=agent_service.plan_general_material_refinement(row,"把餐桌的橡木改成黑色")
        self.assertEqual(op["item_id"],"table_main")
        self.assertEqual(op["changes"]["appearance"]["material_colors"]["oak"],"#26282A")
        updated,compiled,_=agent_service.revision_transform(row,1,"餐桌改成黑色",[op])
        old=row["solution"]["items"][0]
        new=compiled["solution"]["items"][0]
        self.assertEqual(old["asset_id"],new["asset_id"])
        self.assertEqual(old["glb_url"],new["glb_url"])
        self.assertEqual(old["position_cm"],new["position_cm"])
        self.assertEqual(new["appearance"],{"material_colors":{"oak":"#26282A"}})
        self.assertEqual(new["appearance_materials"],{"oak":"Interior/oak"})
        scene=agent_service.scene_projection({
            **row,"version":2,"data":updated,"layout":compiled["layout"],
            "solution":compiled["solution"]})
        # F06: ordinary Agent reads no longer repeat the full Blender
        # parameter schema for every placed object; MCP App still does.
        import json
        design=agent_service.design_projection({
            **row,"version":2,"data":updated,"layout":compiled["layout"],
            "solution":compiled["solution"]})
        self.assertEqual(design["objects"][0]["params"]["diameter"],112)
        self.assertEqual(design["objects"][0]["id"],"table_main")
        self.assertNotIn("parameter_contract",design["objects"][0])
        self.assertIn("position_cm",design["objects"][0])
        self.assertLess(len(json.dumps(design,ensure_ascii=False).encode()),
                        len(json.dumps(scene,ensure_ascii=False).encode()))
        self.assertEqual(scene["objects"][0]["params"]["diameter"],112)
        self.assertEqual(scene["objects"][0]["parameter_contract"]["source_parameters"]["diameter"]["maximum"],155)
        self.assertEqual(scene["objects"][0]["parameter_contract"]["current_material_slots"][0]["color_edit"],"ready")
        self.assertNotIn("design_key",str(scene))
        self.assertNotIn("glb_url",str(scene))

    def test_sofa_wood_edit_does_not_accidentally_recolor_fabric(self):
        room,_=agent_service.compact_room(
            "客厅",width_cm=650,depth_cm=520,room_function="living")
        r=agent_service.prepare_design("客厅",space=room,items=[{
            "id":"sofa_main","family":"sofa","form":"three_seat","params":{},
            "place":{"zone":"zone_01","at":"center"}
        }])
        row={"version":1,"data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"]}
        self.assertIsNone(agent_service.plan_appearance_refinement(
            row,"把沙发木腿改成白色"))
        with self.assertRaises(engine.CloudError) as caught:
            agent_service.plan_general_material_refinement(
                row,"把沙发木腿改成白色")
        self.assertEqual(caught.exception.code,"REFINE_MATERIAL_REQUIRED")

    def test_natural_sofa_color_after_generic_material_editor(self):
        room,_=agent_service.compact_room(
            "客厅",width_cm=650,depth_cm=520,room_function="living")
        r=agent_service.prepare_design("客厅",space=room,items=[{
            "id":"sofa_main","family":"sofa","form":"three_seat","params":{},
            "place":{"zone":"zone_01","at":"center"},
            "appearance":{"material_colors":{"sofa_fabric":"#F6F3EC"}}
        }])
        row={"version":1,"data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"]}
        op=agent_service.plan_appearance_refinement(
            row,"把沙发改成深灰色")
        self.assertEqual(op["changes"]["appearance"],
                         {"material_colors":{"sofa_fabric":"#535962"}})
        _,compiled,_=agent_service.revision_transform(
            row,1,"把沙发改成深灰色",[op])
        self.assertEqual(compiled["solution"]["items"][0]["appearance"],
                         {"material_colors":{"sofa_fabric":"#535962"}})

    def test_material_edit_ambiguous_slots_fails(self):
        room,_=agent_service.compact_room("客厅",width_cm=650,depth_cm=520,room_function="living")
        r=agent_service.prepare_design("客厅",space=room,items=[{
            "id":"sofa_main","family":"sofa","form":"three_seat","params":{},
            "place":{"zone":"zone_01","at":"center"}
        }])
        row={"version":1,"data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"]}
        with self.assertRaises(engine.CloudError) as cm:
            agent_service.plan_general_material_refinement(
                row,"把沙发的木质部分改成白色")
        self.assertEqual(cm.exception.code,"REFINE_MATERIAL_REQUIRED")


if __name__=="__main__":
    unittest.main()
