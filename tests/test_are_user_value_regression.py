"""Independent user-value proof cases derived from ARE 2026-11-15 failures.

These tests do NOT rate visual aesthetics or claim certified path clearances.
They verify a scene only claims completion when its actual spatial items meet
explicit, bounded requirements. No production writes or new model assets.
"""
from __future__ import annotations
import copy,sys,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import agent_service,engine,layout_planner,design_requirements


def measured(request,w,d,room_type):
    return agent_service.compact_room(
        request,width_cm=w,depth_cm=d,room_function=room_type)[0]


class AREUserValueP0Tests(unittest.TestCase):
    TEA="设计一个 400 cm × 350 cm 的现代宋式茶室。"
    COMPOSITE=("生成一个800 cm × 500 cm的现代公寓复合空间："
               "左侧客厅有沙发、茶几和阅读灯，右侧餐区放置四人用餐的餐桌和四张餐椅。")
    COMPOSITE_WITH_RUG=("生成一个800 cm × 500 cm的现代公寓复合空间："
               "左侧客厅有沙发、茶几、地毯和阅读灯，右侧餐区放置四人用餐的餐桌和四张餐椅。")
    BEDROOM=("为一个12平方米卧室设计可工作的阅读与休息区域。"
             "应有床、可供电脑工作的桌椅和阅读灯。")

    def test_t1_existing_tea_room_stays_ready_without_new_models(self):
        r=agent_service.prepare_design(self.TEA,space=measured(self.TEA,400,350,"multi_use"))
        self.assertEqual(r["status"],"ready",r)
        self.assertEqual(len(r["compiled"]["solution"]["items"]),6)
        self.assertEqual(r["compiled"]["layout"]["floor_area_m2"],14.0)

    def test_t3_two_functional_zones_and_four_seats_real_positions(self):
        space=measured(self.COMPOSITE,800,500,"multi_use")
        self.assertEqual(space["zone_plan"],"living_dining")
        result=agent_service.prepare_design(self.COMPOSITE,space=space)
        self.assertEqual(result["status"],"ready",result)
        c=result["compiled"]
        self.assertEqual([z["function"] for z in c["layout"]["zones"]],["living","dining"])
        objs=c["solution"]["items"]
        groups={o["id"]:o for o in objs}
        self.assertEqual(len([x for x in objs if x["family"]=="chair"]),4)
        self.assertTrue(all(o["zone"]=="zone_02" and o["position_cm"][0]>0
                        for o in objs if o["id"].startswith("dining_chair_")))
        self.assertLess(groups["sofa"]["position_cm"][0],0)
        self.assertLess(groups["coffee_table"]["position_cm"][0],0)
        self.assertGreater(groups["dining_table"]["position_cm"][0],0)
        self.assertEqual(design_requirements.unmet(self.COMPOSITE,None,objs,c["layout"]),[])
        self.assertIn("virtual",str(result["data"]["intent"]["assumptions"]).lower())

    def test_t3_requested_rug_is_a_real_published_rug_item(self):
        # Until 2026-11-16 no rug was published and this request had to fail closed
        # (needs_input, unmet 地毯). rug/rect is now a published asset, so "ready" is only
        # allowed when the scene really contains a published rug with its immutable GLB URL.
        result=agent_service.prepare_design(self.COMPOSITE_WITH_RUG,
                       space=measured(self.COMPOSITE_WITH_RUG,800,500,"multi_use"))
        self.assertEqual(result["status"],"ready",result)
        objs=result["compiled"]["solution"]["items"]
        rugs=[o for o in objs if o["family"]=="rug"]
        self.assertEqual(len(rugs),1)
        self.assertTrue(rugs[0]["glb_url"].startswith("https://vlwyg51hasygvszb.public.blob.vercel-storage.com/interior/rug/"))
        self.assertEqual(design_requirements.unmet(self.COMPOSITE_WITH_RUG,None,objs,result["compiled"]["layout"]),[])

    def test_virtual_zones_not_allowed_on_nonrect_or_nonmultiuse(self):
        space=measured("普通客餐厅",800,500,"multi_use")
        space["zone_plan"]="living_dining"
        space["room_function"]="bedroom"
        with self.assertRaises(engine.CloudError) as failure:
            engine.make_space(space)
        self.assertEqual(failure.exception.code,"INVALID_ZONE_PLAN")
        space["room_function"]="multi_use"
        space["shell"]={"type":"L","width":800,"depth":500,
                        "arm_width":180,"arm_depth":160}
        with self.assertRaises(engine.CloudError) as failure:
            engine.make_space(space)
        self.assertEqual(failure.exception.code,"INVALID_ZONE_PLAN")

    def test_t3_structured_unpartitioned_room_cannot_claim_two_zones(self):
        space=measured("普通矩形办公室",800,500,"multi_use")
        self.assertNotIn("zone_plan",space)
        result=agent_service.prepare_design(self.COMPOSITE,space=space)
        self.assertEqual(result["status"],"needs_input",result)
        self.assertEqual(result["reason"],"required_functional_zones_unavailable")
        self.assertFalse(result["saved"])

    def test_t4_12sqm_work_reading_bedroom_includes_required_furniture(self):
        r=agent_service.prepare_design(self.BEDROOM,
                            space=measured(self.BEDROOM,400,300,"bedroom"))
        self.assertEqual(r["status"],"ready",r)
        c=r["compiled"]
        families={o["family"] for o in c["solution"]["items"]}
        self.assertTrue({"bed","desk","chair","lamp"} <= families)
        self.assertEqual(design_requirements.unmet(self.BEDROOM,None,c["solution"]["items"],c["layout"]),[])
        self.assertEqual(c["layout"]["floor_area_m2"],12.0)
        self.assertTrue(c["validation"]["ok"])

    def test_explicit_add_intent_distinguishes_edit_from_new_object(self):
        cases={
            "在茶桌旁添加一张木椅": True,
            "为茶桌增加一张木椅，原桌不变": True,
            "Add a wooden chair near the tea table": True,
            "Place a floor lamp in the room": True,
            "把茶桌靠窗摆放": False,
            "把木椅改成白色": False,
            "为茶室增加温馨氛围": False,
            "Change the wall color to white": False,
        }
        for sentence,expected in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(agent_service.is_add_furniture_intent(sentence),expected)

    def test_t2_chair_intent_not_mistaken_for_context_table(self):
        phrases=[
            "为茶桌增加第一张与现代宋式风格相符的木椅，优先放茶桌南侧",
            "在茶桌旁边添加一把木椅",
            "add a wooden chair next to the tea table",
            "增加一张木椅，保留原茶桌",
        ]
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertEqual(agent_service._requested_asset_forms(phrase),
                                 (("chair","dining_wood"),))

    def test_t2_actual_two_wood_chairs_preserve_existing_positions(self):
        # This is a real scene compile through the solver, not a string-only
        # classifier assertion. No network/DB/user scene is touched.
        r=agent_service.prepare_design(self.TEA,
                        space=measured(self.TEA,400,350,"multi_use"))
        row={"data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"],"version":1}
        originals={i["id"]:(i["position_cm"],i["rotation_deg"],i["params"])
                   for i in row["solution"]["items"]}
        for step in (1,2):
            item=agent_service.select_added_furniture(
                row,"为茶桌增加一张木椅，保留原有茶桌位置")
            self.assertEqual((item["family"],item["form"]),("chair","dining_wood"))
            data,compiled,affected=agent_service.revision_transform(
                row,row["version"],"按要求新增木椅",
                [{"type":"add","item":item}])
            row={"data":data,"layout":compiled["layout"],"solution":compiled["solution"],
                 "version":row["version"]+1}
            current={i["id"]:(i["position_cm"],i["rotation_deg"],i["params"])
                     for i in row["solution"]["items"]}
            for key,old in originals.items():
                self.assertEqual(current[key],old,key)
            self.assertTrue(compiled["validation"]["ok"])
        self.assertEqual(len(row["solution"]["items"]),8)

    def test_t2_multiple_chairs_does_not_silently_add_one(self):
        r=agent_service.prepare_design(self.TEA,space=measured(self.TEA,400,350,"multi_use"))
        row={"data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"]}
        for instruction in ("增加两张椅子","add two chairs"):
            with self.subTest(instruction=instruction),self.assertRaises(engine.CloudError) as ctx:
                agent_service.select_added_furniture(row,instruction)
            self.assertEqual(ctx.exception.code,"FURNITURE_QUANTITY_REQUIRED")

    def test_t2_window_needs_measured_opening(self):
        room=measured(self.TEA,400,350,"multi_use")
        self.assertTrue(design_requirements.missing_opening_for_instruction("把茶桌靠窗",room))
        self.assertFalse(design_requirements.missing_opening_for_instruction("把茶桌稍微靠墙",room))
        room["openings"]=[{"type":"window","wall":"wall_A","offset_cm":60,
                           "width_cm":100,"height_cm":120,"sill_cm":90}]
        self.assertFalse(design_requirements.missing_opening_for_instruction("把茶桌靠窗",room))

    def test_corrected_projection_reports_partial_after_removing_must_have(self):
        r=agent_service.prepare_design(self.BEDROOM,space=measured(self.BEDROOM,400,300,"bedroom"))
        c=r["compiled"]
        row={"handle":"imd_"+"a"*32,"version":2,"title":"ARE room",
             "expires_at":"2026-12-01T10:00:00+00:00",
             "data":r["data"],"layout":c["layout"],
             "solution":{"items":[o for o in c["solution"]["items"] if o["family"]!="desk"]}}
        result=agent_service.design_projection(row)
        self.assertEqual(result["status"],"partial")
        self.assertIn("工作桌",result["unmet_requirements"])

    def test_explicit_blank_room_not_falsely_partial(self):
        room=measured("儿童卧室空房",400,300,"bedroom")
        r=agent_service.prepare_design("儿童卧室空房",space=room,items=[],allow_empty_room=True)
        row={"handle":"imd_"+"a"*32,"version":1,"title":"Blank",
             "expires_at":"2026-12-01T10:00:00+00:00",
             "data":r["data"],"layout":r["compiled"]["layout"],
             "solution":r["compiled"]["solution"]}
        self.assertEqual(agent_service.design_projection(row)["status"],"ready")


if __name__=="__main__":unittest.main()
