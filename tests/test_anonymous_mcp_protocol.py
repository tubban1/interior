"""In-process public no-OAuth MCP transport and private key isolation tests.

Uses a fake database; no Neon or production URLs are accessed.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tests"))

import anonymous_access
import engine
import parameter_system
import main
from fake_store import MemoryStore

HEADERS={"Accept":"application/json,text/event-stream",
         "Mcp-Protocol-Version":"2025-11-25"}


class AnonymousMemoryStore(MemoryStore):
    def __init__(self):
        super().__init__()
        self.keys={}

    def create_anonymous(self,data,compiled,title=""):
        key=anonymous_access.issue_key()
        row=super().create("anonymous-test-owner",data,compiled,title)
        self.keys[row["handle"]]=anonymous_access.digest(key)
        return row,key

    def check(self,handle,key):
        try:
            self.get(handle)
        except engine.CloudError as exc:
            if exc.code == "DRAFT_NOT_FOUND":
                raise engine.CloudError("DESIGN_ACCESS_DENIED",
                                        "Design not found or access denied") from None
            raise
        anonymous_access.authorize(key,self.keys.get(handle))

    def get_for_anonymous(self,handle,key):
        self.check(handle,key)
        return self.get(handle)

    def mutate_anonymous(self,handle,key,transform,allow_undo=False,expected_revision=None):
        self.check(handle,key)
        return super().mutate(handle,"anonymous-test-owner",transform,
                              allow_undo,expected_revision)

    def delete_anonymous(self,handle,key):
        self.check(handle,key)
        self.keys.pop(handle,None)
        return super().delete(handle,"anonymous-test-owner")


class AnonymousMCPProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # MCP SDK session managers are single-use. Create a fresh isolated
        # anonymous server instead of re-entering main.app after the original
        # OAuth protocol tests have already used its global session manager.
        from contextlib import asynccontextmanager
        from fastapi import FastAPI
        import anonymous_mcp

        cls.server=anonymous_mcp.create_server(
            main.BASE_URL, main.mcp.settings.transport_security)
        import tool_auth
        tool_auth.annotate_tool_list(cls.server, tool_auth.NOAUTH_ONLY)

        @asynccontextmanager
        async def lifespan(_app):
            async with cls.server.session_manager.run():
                yield

        isolated=FastAPI(lifespan=lifespan)
        isolated.mount("/",cls.server.streamable_http_app())
        cls.client=TestClient(isolated,base_url="http://localhost:8000")
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    def setUp(self):
        self.memory=AnonymousMemoryStore()
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        patches=[
            patch.object(main.store,"create_anonymous",self.memory.create_anonymous),
            patch.object(main.store,"get_for_anonymous",self.memory.get_for_anonymous),
            patch.object(main.store,"mutate_anonymous",self.memory.mutate_anonymous),
            patch.object(main.store,"delete_anonymous",self.memory.delete_anonymous),
            patch.object(main.request_limit,"allow",return_value=True),
            patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":
                "anonymous-test-signing-key-long-enough-not-for-production"}),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def invoke(self,name,params):
        resp=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":3,"method":"tools/call",
            "params":{"name":name,"arguments":params}})
        self.assertEqual(resp.status_code,200,resp.text)
        result=resp.json()["result"]
        value=json.loads(result["content"][0]["text"])
        self.assertEqual(bool(result.get("isError")),value.get("ok") is False,result)
        return value

    def test_safe_retry_token_is_stable_across_generated_room_ids(self):
        # No database mutation: demonstrate same semantic request yields
        # identical fingerprint despite freshly generated UUID room IDs.
        calls=[]
        from unittest.mock import patch
        import anonymous_access
        key=anonymous_access.derive_retry_key("R"*43)
        row=None
        original=self.memory.create_anonymous
        def fake_create(data,compiled,title="",**kwargs):
            nonlocal row
            calls.append((kwargs,data))
            if row is None:
                row,ignored=original(data,compiled,title)
            return row,key
        with patch.object(main.store,"create_anonymous",side_effect=fake_create):
            options={"request":"Create a measured 600 by 500 living room",
                     "goal":"new_design","room_width_cm":600,
                     "room_depth_cm":500,"room_function":"living",
                     "allow_empty_room":True,
                     "brief":{"retry_token":"R"*43}}
            a=self.invoke("create_design",options)
            b=self.invoke("create_design",options)
        self.assertTrue(a["ok"])
        self.assertEqual(a["design_id"],b["design_id"])
        self.assertEqual(a["design_key"],b["design_key"])
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[0][0]["request_fingerprint"],
                         calls[1][0]["request_fingerprint"])
        self.assertEqual(calls[0][0]["retry_token"],"R"*43)
        for _,data in calls:
            self.assertNotIn("retry_token",str(data))
        self.assertNotIn("retry_token",str(a.get("brief",{})))

    def test_anonymous_tools_list_with_no_bearer_token(self):
        # Native installed ChatGPT still registers /anonymous/mcp. Keep it
        # mounted until a real native app migration is verified.
        routes=[getattr(route, "path", None) for route in main.app.routes]
        self.assertIn("/anonymous", routes)
        self.assertLess(routes.index("/anonymous"),len(routes)-1)
        self.assertEqual(routes[-1], "")  # MCP root mount
        self.assertIn("/", routes)
        response=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":1,"method":"initialize",
            "params":{"protocolVersion":"2025-11-25","capabilities":{},
                      "clientInfo":{"name":"anonymous-test","version":"1"}}})
        self.assertEqual(response.status_code,200,response.text)
        r=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(len(r.json()["result"]["tools"]),9)
        for desc in r.json()["result"]["tools"]:
            self.assertIn("outputSchema",desc,desc["name"])

        for tool in r.json()["result"]["tools"]:
            expected=[{"type":"noauth"}]
            self.assertEqual(tool["securitySchemes"],expected)
            self.assertEqual(tool["_meta"]["securitySchemes"],expected)
        self.assertEqual(
            self.invoke("get_capabilities",{})["mcp_endpoint"],
            "/mcp")
        resources=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":5,"method":"resources/list","params":{}})
        self.assertEqual(resources.status_code,200,resources.text)
        uris=[r["uri"] for r in resources.json()["result"]["resources"]]
        self.assertIn("ui://interior/scene-card-v1.html",uris)
        content=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":6,"method":"resources/read",
            "params":{"uri":"ui://interior/scene-card-v1.html"}})
        self.assertEqual(content.status_code,200,content.text)
        self.assertIn("text/html",content.json()["result"]["contents"][0]["mimeType"])

    def test_progressive_catalog_mcp_resource_templates_end_to_end(self):
        listed=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':61,'method':'resources/templates/list','params':{}})
        self.assertEqual(listed.status_code,200,listed.text)
        uris=[item.get("uriTemplate") for item in listed.json()["result"].get("resourceTemplates",[])]
        for pattern in ("interior://catalog/search/{query}",
                        "interior://catalog/family/{family}/{offset}",
                        "interior://catalog/form/{family}/{form}"):
            self.assertIn(pattern,uris)
        def read(uri):
            got=self.client.post('/mcp',headers=HEADERS,json={
                'jsonrpc':'2.0','id':62,'method':'resources/read',
                'params':{'uri':uri}})
            self.assertEqual(got.status_code,200,got.text)
            return json.loads(got.json()["result"]["contents"][0]["text"])
        found=read("interior://catalog/search/sofa")
        self.assertEqual(found["results"][0]["family"],"sofa")
        self.assertLessEqual(len(found["results"]),8)
        family=read("interior://catalog/family/sofa/0")
        self.assertIn("three_seat",{x["form"] for x in family["forms"]})
        full=read("interior://catalog/form/sofa/three_seat")
        self.assertEqual(full["source_parameters"]["width"]["maximum"],290)
        self.assertNotIn("design_key",str(found)+str(family)+str(full))

    def test_mcp_design_prompts_are_discoverable_and_actionable(self):
        listed=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':10,'method':'prompts/list','params':{}})
        self.assertEqual(listed.status_code,200,listed.text)
        names=[p['name'] for p in listed.json()['result']['prompts']]
        self.assertEqual(names,['design_room_concepts','extract_reference_design_brief','edit_model_parameters','review_design_quality'])
        result=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':11,'method':'prompts/get',
            'params':{'name':'design_room_concepts','arguments':{
                'room_type':'children_bedroom', 'requirements':'适合8岁儿童的学习与睡眠',
                'dimensions_cm':'400 x 350'}}})
        self.assertEqual(result.status_code,200,result.text)
        messages=result.json()['result']['messages']
        text=' '.join(m['content'].get('text','') for m in messages)
        for key in ('儿童床','可调节儿童书桌','两套','get_capabilities','get_scene','estimated'):
            self.assertIn(key,text)
        self.assertNotIn('design_key=',text)
        image_guide=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':13,'method':'prompts/get',
            'params':{'name':'extract_reference_design_brief','arguments':{
                'requirements':'参考图设计便利店+轻食咖啡'}}})
        self.assertEqual(image_guide.status_code,200,image_guide.text)
        guide=str(image_guide.json())
        for term in ('reference_observations','must_have','convenience_cafe',
                     'get_capabilities','missing_roles'):
            self.assertIn(term,guide)
        review=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':12,'method':'prompts/get',
            'params':{'name':'review_design_quality', 'arguments':{
                'room_type':'bedroom', 'requirements':'收纳和动线'}}})
        self.assertEqual(review.status_code,200,review.text)
        self.assertIn('功能完整度',str(review.json()))

    def test_auto_furnished_children_room_via_real_noauth_mcp(self):
        capabilities=self.invoke("get_capabilities",{})
        self.assertEqual(capabilities["automatic_layout"]["mode"],
                         "verified_multi_candidate")
        created=self.invoke("create_design",{
            "request":"为8岁儿童设计北欧风格儿童卧室",
            "room_width_cm":400,"room_depth_cm":350,
            "room_function":"bedroom",
            "brief":{"measurement_status":"estimated", "must_have":[
                "儿童床","可调节书桌","衣柜","玩具收纳"]},
        })
        self.assertEqual(created["status"],"ready",created)
        self.assertEqual(created["completion"],"furnished_scene",created)
        self.assertGreaterEqual(created["item_count"],4)
        self.assertNotIn(created["design_key"],created["viewer_url"])
        scene=self.invoke("get_scene",{
            "design_id":created["design_id"],
            "design_key":created["design_key"]})
        self.assertTrue(scene["ok"])
        self.assertEqual(len(scene["objects"]),created["item_count"])
        self.assertEqual(scene["unmet_requirements"],[])
        self.assertNotIn("design_key",scene)
        deleted=self.invoke("delete_design",{
            "design_id":created["design_id"],
            "design_key":created["design_key"]})
        self.assertTrue(deleted["deleted"])

    def test_unified_param_contract_and_material_edits_in_real_mcp(self):
        caps=self.invoke("get_capabilities",{})
        ps=caps["parameter_system"]
        self.assertEqual(ps["source_registered_forms"],parameter_system.capability_summary()["source_registered_forms"])
        self.assertGreaterEqual(ps["source_registered_forms"],224)
        self.assertEqual(ps["native_source_parameters"],parameter_system.capability_summary()["native_source_parameters"])
        self.assertGreaterEqual(ps["native_source_parameters"],1242)
        self.assertEqual(ps["published_material_assets_audited"],len(parameter_system.MATERIAL_DOCUMENT["assets"]))
        self.assertEqual(ps["material_channels_verified"],sum(len(a["materials"]) for a in parameter_system.MATERIAL_DOCUMENT["assets"]))
        self.assertNotIn("catalog_forms",ps)
        self.assertLess(len(json.dumps(caps,ensure_ascii=False).encode()),1800)
        discovery=self.client.post('/mcp',headers=HEADERS,json={
            'jsonrpc':'2.0','id':41,'method':'resources/read',
            'params':{'uri':'interior://catalog/form/table/round'}})
        self.assertEqual(discovery.status_code,200,discovery.text)
        form=json.loads(discovery.json()["result"]["contents"][0]["text"])
        self.assertEqual(form["source_parameters"]["diameter"]["maximum"],155)
        created=self.invoke("create_design",{
            "request":"QA 统一参数化圆桌", "room_width_cm":600,"room_depth_cm":500,
            "room_function":"dining","allow_empty_room":True})
        self.assertEqual(created["status"],"ready")
        iid,key=created["design_id"],created["design_key"]
        add=self.invoke("add_furniture",{
            "design_id":iid,"design_key":key,"expected_revision":1,
            "item":{"id":"dining_table","family":"table","form":"round",
                    "params":{},"place":{"zone":"zone_01","at":"center"}}})
        self.assertEqual(add["revision"],2)
        before=self.invoke("get_scene",{"design_id":iid,"design_key":key})
        obj=before["objects"][0]
        self.assertEqual(obj["parameter_contract"]["source_parameters"]["diameter"]["maximum"],155)
        self.assertEqual(obj["parameter_contract"]["source_parameters"]["diameter"]["renderable_values"],[112])
        self.assertEqual(obj["params"]["diameter"],112)
        self.assertIn("oak",{m["slot"] for m in obj["parameter_contract"]["current_material_slots"]})
        tinted=self.invoke("refine_design",{
            "design_id":iid,"design_key":key,"expected_revision":2,
            "instruction":"把餐桌的橡木改成黑色"})
        self.assertEqual(tinted["status"],"ready",tinted)
        self.assertEqual(tinted["item_appearances"],
                         {"dining_table":{"material_colors":{"oak":"#26282A"}}})
        colored=self.invoke("get_scene",{"design_id":iid,"design_key":key})
        self.assertEqual(colored["objects"][0]["appearance_materials"],{"oak":"Interior/oak"})
        self.assertEqual(colored["objects"][0]["asset_id"],obj["asset_id"])
        self.assertEqual(colored["objects"][0]["position_cm"],obj["position_cm"])
        # Legal authored diameter 132cm has no approved GLB, so edits must
        # explicitly request generation and MUST NOT save or claim geometry.
        pending=self.invoke("refine_design",{
            "design_id":iid,"design_key":key,"expected_revision":3,
            "instruction":"把餐桌直径调整到132cm", "item_id":"dining_table",
            "changes":{"params":{"diameter":132}}})
        self.assertEqual(pending["status"],"needs_generation",pending)
        self.assertFalse(pending["saved"])
        self.assertEqual(pending["requested_parameters"]["diameter"],132)
        self.assertIn("Blender",pending["required_workflow"])
        self.assertNotIn("glb_url",str(pending))
        self.assertEqual(self.invoke("get_scene",{
            "design_id":iid,"design_key":key})["revision"],3)
        invalid=self.invoke("refine_design",{
            "design_id":iid,"design_key":key,"expected_revision":3,
            "instruction":"不合法的直径", "item_id":"dining_table",
            "changes":{"params":{"diameter":999}}})
        self.assertEqual(invalid["error"]["code"],"PARAM_OUT_OF_RANGE",invalid)
        self.assertEqual(self.invoke("get_scene",{
            "design_id":iid,"design_key":key})["revision"],3)
        undo=self.invoke("undo_design",{
            "design_id":iid,"design_key":key,"expected_revision":3})
        self.assertEqual(undo["revision"],4)
        restored=self.invoke("get_scene",{"design_id":iid,"design_key":key})
        self.assertNotIn("appearance",restored["objects"][0])
        self.assertTrue(self.invoke("delete_design",{
            "design_id":iid,"design_key":key})["deleted"])

    def test_source_only_form_can_request_generation_but_not_fake_scene(self):
        created=self.invoke("create_design",{
            "request":"QA 临时源注册模型", "room_width_cm":600,"room_depth_cm":500,
            "room_function":"multi_use","allow_empty_room":True})
        self.assertEqual(created["status"],"ready")
        handle,key=created["design_id"],created["design_key"]
        request=self.invoke("add_furniture",{
            "design_id":handle,"design_key":key,"expected_revision":1,
            "item":{"id":"appliance","family":"range_hood","form":"integrated",
                    "params":{},"place":{"zone":"zone_01","at":"center"}}})
        self.assertEqual(request["status"],"needs_generation")
        self.assertFalse(request["saved"])
        self.assertEqual(request["published_tiers"],0)
        scene=self.invoke("get_scene",{"design_id":handle,"design_key":key})
        self.assertEqual(scene["revision"],1)
        self.assertEqual(scene["objects"],[])
        self.assertTrue(self.invoke("delete_design",{
            "design_id":handle,"design_key":key})["deleted"])

    def test_white_sofa_natural_refinement_via_real_mcp_and_undo(self):
        created=self.invoke("create_design",{
            "request":"临时QA客厅：真白色沙发参数修改",
            "room_width_cm":600,"room_depth_cm":500,
            "room_function":"living","allow_empty_room":True})
        self.assertEqual(created["status"],"ready")
        design_id,key=created["design_id"],created["design_key"]
        inserted=self.invoke("add_furniture",{
            "design_id":design_id,"design_key":key,"expected_revision":1,
            "item":{"id":"sofa_main","family":"sofa","form":"three_seat",
                    "params":{},"place":{"zone":"zone_01","at":"center"}}})
        self.assertEqual(inserted["revision"],2,inserted)
        earlier=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        changed=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":2,
            "instruction":"把客厅三人沙发改成白色"})
        self.assertEqual(changed["status"],"ready",changed)
        self.assertEqual(changed["item_appearances"],
                         {"sofa_main":{"upholstery_color":"#FFFFFF"}})
        scene=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(scene["objects"][0]["appearance"],
                         {"upholstery_color":"#FFFFFF"})
        self.assertEqual(scene["objects"][0]["appearance_material"],
                         "Interior/sofa_fabric")
        self.assertEqual(scene["objects"][0]["asset_id"],earlier["objects"][0]["asset_id"])
        self.assertEqual(scene["objects"][0]["position_cm"],earlier["objects"][0]["position_cm"])
        self.assertNotIn(key,str(scene))
        stale=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":2,
            "instruction":"换成米白色"})
        self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
        undone=self.invoke("undo_design",{
            "design_id":design_id,"design_key":key,"expected_revision":3})
        self.assertEqual(undone["revision"],4)
        restored=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertNotIn("appearance",restored["objects"][0])
        deleted=self.invoke("delete_design",{"design_id":design_id,"design_key":key})
        self.assertTrue(deleted["deleted"])

    def test_user_drags_furniture_refine_via_owner_key_and_can_undo(self):
        created=self.invoke("create_design",{
            "request":"儿童卧室空房，测试3D家具直接编辑",
            "room_width_cm":600,"room_depth_cm":500,"room_function":"bedroom",
            "allow_empty_room":True})
        self.assertEqual(created["status"],"ready",created)
        design_id,key=created["design_id"],created["design_key"]
        added=self.invoke("add_furniture",{
            "design_id":design_id,"design_key":key,
            "expected_revision":1,"item":{
                "id":"bed_test","family":"child_bed","form":"low",
                "params":{},"place":{"zone":"zone_01","at":"center"}}})
        self.assertEqual(added["revision"],2,added)
        prior=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(prior["objects"][0]["zone"],"zone_01")
        self.assertEqual(prior["room"]["zones"][0]["id"],"zone_01")
        self.assertNotIn(key,repr(prior))
        changed=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":2,
            "instruction":"在MCP App中拖动儿童床并旋转90度",
            "operations":[{"type":"edit","item_id":"bed_test","changes":{
                "place":{"zone":"zone_01","at":"editor","offset_cm":[55,-40]},
                "rotation":{"yaw_quadrant":1}
            }}]})
        self.assertEqual(changed["status"],"ready",changed)
        self.assertEqual(changed["revision"],3)
        saved=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(saved["objects"][0]["position_cm"][:2],[55,-40])
        self.assertEqual(saved["objects"][0]["rotation_deg"],90)
        self.assertEqual(saved["affected_item_ids"],["bed_test"])
        stale=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":2,
            "instruction":"stale move",
            "operations":[{"type":"edit","item_id":"bed_test","changes":{
                "place":{"zone":"zone_01","at":"editor","offset_cm":[60,-40]}
            }}]})
        self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
        bad=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":3,
            "instruction":"Move into wall",
            "operations":[{"type":"edit","item_id":"bed_test","changes":{
                "place":{"zone":"zone_01","at":"editor","offset_cm":[295,0]}
            }}]})
        self.assertEqual(bad["error"]["code"],"INVALID_LAYOUT")
        self.assertEqual(self.invoke("get_scene",{
            "design_id":design_id,"design_key":key})["revision"],3)
        denied=self.invoke("refine_design",{
            "design_id":design_id,"design_key":"wrong-design-key",
            "expected_revision":3,"instruction":"hijack",
            "operations":[{"type":"edit","item_id":"bed_test","changes":{
                "place":{"zone":"zone_01","at":"editor","offset_cm":[0,0]}
            }}]})
        self.assertEqual(denied["error"]["code"],"DESIGN_ACCESS_DENIED")
        undone=self.invoke("undo_design",{
            "design_id":design_id,"design_key":key,"expected_revision":3})
        self.assertEqual(undone["revision"],4)
        restored=self.invoke("get_scene",{
            "design_id":design_id,"design_key":key})
        self.assertEqual(restored["objects"],prior["objects"])
        self.assertTrue(self.invoke("delete_design",{
            "design_id":design_id,"design_key":key})["deleted"])

    def test_room_style_natural_refinement_undo_roundtrip(self):
        created=self.invoke("create_design",{
            "request":"儿童卧室，学习睡眠收纳",
            "room_width_cm":400,"room_depth_cm":350,
            "room_function":"bedroom","ceiling_height_cm":260})
        self.assertTrue(created["ok"],created)
        design_id,key=created["design_id"],created["design_key"]
        before=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertIsNone(before["room"]["accent_wall"])
        self.assertEqual(len(before["objects"]),5)
        updated=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":1,
            "instruction":"把儿童房改成深色组合，墙面增加儿童感，用山丘和星空做主题墙"})
        self.assertTrue(updated["ok"],updated)
        self.assertEqual(updated["revision"],2)
        self.assertEqual(updated["room_finishes"]["floor"]["material"],"walnut")
        self.assertEqual(updated["accent_wall"]["theme"],"hills_stars")
        scene=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(scene["room"]["wall_color"],"#647184")
        self.assertEqual(scene["room"]["accent_wall"]["theme"],"hills_stars")
        self.assertEqual(scene["objects"],before["objects"],
                         "No furniture should move when only room style is edited")
        self.assertNotIn("design_key",scene)
        self.assertNotIn(key,repr(scene))
        stale=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":1,
            "instruction":"取消主题墙"})
        self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
        undone=self.invoke("undo_design",{"design_id":design_id,
            "design_key":key,"expected_revision":2})
        self.assertTrue(undone["ok"],undone)
        self.assertEqual(undone["revision"],3)
        restored=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(restored["room"]["wall_color"],before["room"]["wall_color"])
        self.assertEqual(restored["room"]["floor_color"],before["room"]["floor_color"])
        self.assertIsNone(restored["room"]["accent_wall"])
        self.assertEqual(restored["objects"],before["objects"])
        deleted=self.invoke("delete_design",{"design_id":design_id,"design_key":key})
        self.assertTrue(deleted["deleted"])

    def test_room_style_explicit_ops_reject_invalid_color_without_mutation(self):
        created=self.invoke("create_design",{
            "request":"测试房间","room_width_cm":400,
            "room_depth_cm":350,"room_function":"bedroom","allow_empty_room":True})
        self.assertTrue(created["ok"],created)
        design_id,key=created["design_id"],created["design_key"]
        bad=self.invoke("refine_design",{"design_id":design_id,"design_key":key,
            "expected_revision":1,"instruction":"Bad wall finish",
            "operations":[{"type":"set_finishes","changes":{
                "wall":{"color":"background:url(https://x.example/x)"}}}]})
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["error"]["code"],"INVALID_FINISH_COLOR")
        self.assertEqual(self.invoke("get_design",{
            "design_id":design_id,"design_key":key})["revision"],1)
        styled=self.invoke("refine_design",{
            "design_id":design_id,"design_key":key,"expected_revision":1,
            "instruction":"Blue wall with clouds",
            "changes":{"finishes":{"wall":{"color":"#263C54"}},
                "accent_wall":{"wall_id":"wall_A","theme":"clouds",
                    "base_color":"#263C54","highlight_color":"#F4CE8D"}}})
        self.assertTrue(styled["ok"],styled)
        self.assertEqual(styled["revision"],2)
        scene=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
        self.assertEqual(scene["room"]["wall_color"],"#263C54")
        self.assertEqual(scene["room"]["accent_wall"]["theme"],"clouds")
        self.assertEqual(scene["room"]["accent_wall"]["wall_id"],"wall_A")
        removed=self.invoke("refine_design",{"design_id":design_id,
            "design_key":key,"expected_revision":2,
            "instruction":"清除主题墙"})
        self.assertTrue(removed["ok"],removed)
        self.assertIsNone(self.invoke("get_scene",{
            "design_id":design_id,"design_key":key})["room"]["accent_wall"])
        deleted=self.invoke("delete_design",{"design_id":design_id,"design_key":key})
        self.assertTrue(deleted["deleted"])

    def test_full_nine_tool_design_revision_and_undo(self):
        """No OAuth; real MCP JSON-RPC lifecycle with fake-approved catalog."""
        from contextlib import ExitStack
        import copy, engine
        original=engine.TIERS[("table","drop_leaf")][0]
        synthetic_narrow=copy.deepcopy(original)
        synthetic_narrow["id"]=original["id"]+"_synthetic_test_narrow"
        synthetic_narrow["params"]["width"]=original["params"]["width"]-10
        tiers=[original,synthetic_narrow]
        # This test's *isolated* in-memory fake catalog exercises revision
        # mechanics; production only exposes one exact approved GLB tier.
        with ExitStack() as stack:
            stack.enter_context(patch.dict(engine.TIERS,{("table","drop_leaf"):tiers}))
            width_rule=engine.ENTRIES[("table","drop_leaf")]["params"]["width"]
            stack.enter_context(patch.dict(width_rule,{"minimum":tiers[1]["params"]["width"],
                                                       "maximum":tiers[0]["params"]["width"]}))
            for i,a in enumerate(tiers[:2]):
                stack.enter_context(patch.dict(a,{"reviewed":True,
                    "public_url":"https://approved.example.invalid/table/"+str(i)+".glb"}))
            first=self.invoke("create_design",{
                "request":"Create an intentionally empty measured dining room",
                "space":self.space,"allow_empty_room":True})
            self.assertTrue(first["ok"],first)
            design_id,key=first["design_id"],first["design_key"]
            self.assertEqual(first["revision"],1)
            scene=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
            self.assertEqual(scene["completion"],"room_shell_only")
            item={"id":"dining_table","family":"table","form":"drop_leaf",
                  "params":tiers[0]["params"],
                  "place":{"zone":"zone_01","at":"center"}}
            added=self.invoke("add_furniture",{
                "design_id":design_id,"design_key":key,"expected_revision":1,
                "item":item,"instruction":"Add this reviewed table"})
            self.assertTrue(added["ok"],added)
            self.assertEqual(added["revision"],2)
            updated=self.invoke("refine_design",{
                "design_id":design_id,"design_key":key,"expected_revision":2,
                "instruction":"Make the dining table narrower",
                "item_id":"dining_table",
                "changes":{"params":{"width":tiers[1]["params"]["width"]}}})
            self.assertTrue(updated["ok"],updated)
            self.assertEqual(updated["revision"],3)
            stale=self.invoke("refine_design",{
                "design_id":design_id,"design_key":key,"expected_revision":2,
                "instruction":"Try an old version","item_id":"dining_table",
                "changes":{"params":{"width":tiers[0]["params"]["width"]}}})
            self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
            removed=self.invoke("remove_furniture",{
                "design_id":design_id,"design_key":key,
                "expected_revision":3,"item_id":"dining_table"})
            self.assertTrue(removed["ok"],removed)
            self.assertEqual(removed["revision"],4)
            restored=self.invoke("undo_design",{
                "design_id":design_id,"design_key":key,"expected_revision":4})
            self.assertTrue(restored["ok"],restored)
            self.assertEqual(restored["revision"],5)
            scene=self.invoke("get_scene",{"design_id":design_id,"design_key":key})
            self.assertEqual([r["id"] for r in scene["objects"]],["dining_table"])
            deleted=self.invoke("delete_design",{"design_id":design_id,"design_key":key})
            self.assertTrue(deleted["deleted"])

    def test_add_intent_wrong_tool_returns_actionable_safe_redirect(self):
        draft=self.invoke("create_design",{
            "request":"Create a measured empty tea-room shell for later furnishing",
            "space":self.space,"allow_empty_room":True})
        self.assertTrue(draft["ok"],draft)
        design_id,key=draft["design_id"],draft["design_key"]
        before=self.invoke("get_design",{"design_id":design_id,"design_key":key})
        self.assertEqual(before["revision"],1)
        for instruction in (
            "为茶桌增加一张木椅，保留原茶桌",
            "Add a wooden chair next to the tea table",
            "Place a new lamp in this room",
        ):
            with self.subTest(instruction=instruction):
                result=self.invoke("refine_design",{
                    "design_id":design_id,"design_key":key,
                    "expected_revision":1,"instruction":instruction})
                self.assertEqual(result["status"],"needs_input",result)
                self.assertEqual(result["reason"],"use_add_furniture")
                self.assertEqual(result["suggested_tool"],"add_furniture")
                self.assertNotIn("design_key",str(result))
        after=self.invoke("get_design",{"design_id":design_id,"design_key":key})
        self.assertEqual(after["revision"],before["revision"])
        self.assertEqual(after["objects"],before["objects"])
        capabilities=self.invoke("get_capabilities",{})
        self.assertIn("add_furniture=add",capabilities["workflow"])
        self.assertIn("refine_design=edit",capabilities["workflow"])
        self.assertTrue(self.invoke("delete_design",{
            "design_id":design_id,"design_key":key})["deleted"])

    def test_invalid_add_placement_guides_same_draft_retry_with_exact_wood_chair(self):
        draft = self.invoke("create_design", {
            "request": "Create an empty measured multi-use room",
            "room_width_cm": 400, "room_depth_cm": 350,
            "room_function": "multi_use", "allow_empty_room": True,
        })
        credentials = {"design_id": draft["design_id"], "design_key": draft["design_key"]}
        self.addCleanup(self.invoke, "delete_design", credentials)
        self.assertEqual(draft["revision"], 1)

        args = {**credentials, "expected_revision": 1,
                "instruction": "Add one wooden dining chair"}
        result = self.invoke("add_furniture", {
            **args,
            "item": {"id": "chair_1", "family": "chair", "form": "dining_wood",
                     "place": {"floor": "center"}},
        })
        self.assertEqual(result["error"]["code"], "AMBIGUOUS_ANCHOR")
        self.assertIn("omit item", result["error"]["message"])
        before_retry = self.invoke("get_design", credentials)
        self.assertEqual(before_retry["revision"], 1)
        self.assertEqual(before_retry["objects"], [])

        added = self.invoke("add_furniture", args)
        self.assertEqual(added["status"], "ready", added)
        self.assertEqual(added["revision"], 2)
        self.assertEqual([(obj["family"], obj["form"]) for obj in added["objects"]],
                         [("chair", "dining_wood")])

    def test_design_key_is_required_and_designs_are_isolated(self):
        def create():
            return self.invoke("create_design",{
                "request":"An empty dining room","space":self.space,
                "allow_empty_room":True})
        a,b=create(),create()
        self.assertTrue(a["ok"],a)
        self.assertNotEqual(a["design_key"],b["design_key"])
        self.assertRegex(a["design_key"],r"^idk1_[A-Za-z0-9_-]{43}$")
        self.assertNotIn("design_key",a["viewer_url"])
        self.assertNotIn("design_key",str(self.memory.documents))

        for key in ("",b["design_key"],"idk1_bad"):
            r=self.invoke("get_scene",{"design_id":a["design_id"],"design_key":key})
            self.assertEqual(r["error"]["code"],"DESIGN_ACCESS_DENIED")
        ok=self.invoke("get_scene",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertTrue(ok["ok"])
        forbidden=self.invoke("delete_design",{
            "design_id":a["design_id"],"design_key":b["design_key"]})
        self.assertEqual(forbidden["error"]["code"],"DESIGN_ACCESS_DENIED")
        deleted=self.invoke("delete_design",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertTrue(deleted["deleted"])
        after=self.invoke("get_design",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertEqual(after["error"]["code"],"DESIGN_ACCESS_DENIED")

if __name__=="__main__":
    unittest.main()
