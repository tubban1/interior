"""P0 fixed-token discovery; P1 exact compiler; P2 safe onboarding and admission."""
from __future__ import annotations
from contextlib import contextmanager, closing
import copy,json,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"cloud"),str(ROOT/"tools")]
import agent_service,catalog_discovery,engine,parameter_compiler,parameter_system
import onboard_model
import main


class P0CompactDiscoveryTests(unittest.TestCase):
    def test_capabilities_is_tiny_without_schema(self):
        payload=agent_service.compact_capabilities()
        encoded=json.dumps(payload,ensure_ascii=False,separators=(",",":")).encode()
        self.assertLess(len(encoded),1400)
        self.assertEqual(payload["catalog"]["family_candidates"],3182)  # 2973 residential + 209 commercial extension (incl. V3 group-04)
        self.assertNotIn("catalog_forms",encoded.decode())
        self.assertNotIn("published_forms",encoded.decode())
        self.assertIn("search",payload["discovery"])
        self.assertEqual(len(payload["tools"]),9)

    def test_startup_response_constant_size_with_100k_forms(self):
        # No Form Schema iteration during startup. This is 100000 synthetic
        # metadata identifiers, not an invented new Blender/GLB registry.
        fake={(f"family_{i//40}",f"form_{i}"):None for i in range(100000)}
        with patch.object(parameter_system,"SOURCE_INDEX",fake):
            payload=agent_service.compact_capabilities()
            encoded=json.dumps(payload,ensure_ascii=False,separators=(",",":")).encode()
            self.assertEqual(payload["parameter_system"]["source_registered_forms"],100000)
            self.assertLess(len(encoded),1500)

    def test_bounded_search_and_family_pagination(self):
        for q,expect in [("sofa","sofa"),("沙发","sofa"),
                         ("nightstand","cabinet"),("冰箱","refrigerator")]:
            with self.subTest(q=q):
                result=catalog_discovery.search(q)
                self.assertEqual(result["results"][0]["family"],expect)
                self.assertLessEqual(len(result["results"]),8)
                self.assertTrue(all("parameter_contract" not in x for x in result["results"]))
        family=catalog_discovery.family("sofa")
        self.assertGreaterEqual(family["total"],3)
        self.assertIn("L_corner", {x["form"] for x in family["forms"]})
        self.assertEqual(catalog_discovery.form("sofa","L_corner")["source_param_count"],5)
        self.assertEqual(catalog_discovery.form("sofa","three_seat")["source_parameters"]["width"]["maximum"],290)
        result=catalog_discovery.search("artificial_fruit")
        self.assertEqual(result["results"][0]["state"],"design_only")

    def test_validation_and_public_readonly_http(self):
        # These are public read-only GET endpoints, not MCP protocol tests.
        # The shared FastMCP streamable-HTTP manager is single-use: entering
        # main.app's lifespan again after another test causes RuntimeError.
        # An unentered TestClient exercises the exact public ASGI routes
        # without restarting the shared global MCP session manager.
        with closing(TestClient(main.app)) as client:
            for url in ["/api/catalog/search?q=sofa",
                        "/api/catalog/family/sofa?offset=0",
                        "/api/catalog/form/sofa/three_seat"]:
                response=client.get(url)
                self.assertEqual(response.status_code,200,response.text)
                self.assertIn("public",response.headers["cache-control"])
                self.assertNotIn("design_key",response.text)
            self.assertEqual(client.get("/api/catalog/search?q="+"x"*130).status_code,400)
            self.assertEqual(client.get("/api/catalog/form/%2E%2E/sofa").status_code,404)
            self.assertEqual(client.get("/api/catalog/form/unknown/form").status_code,404)
            self.assertEqual(client.get("/api/catalog/family/sofa?offset=-1").status_code,404)
        for invalid in ("", "x"*121,"\nattack"):
            with self.assertRaises(ValueError):
                catalog_discovery.search(invalid)

    def test_mcp_resource_templates_are_instead_of_tools(self):
        # FastMCP registers search/family/form as resources, not callable
        # tools, so the frozen OpenAI 9-tool contract is unaffected.
        s=main.mcp
        tools=s._tool_manager.list_tools()
        self.assertEqual(len(tools),9)
        templates=s._resource_manager.list_templates()
        uris=[str(getattr(x,"uri_template","")) for x in templates]
        self.assertTrue(any("catalog/search" in x for x in uris),uris)
        self.assertTrue(any("catalog/family" in x for x in uris),uris)
        self.assertTrue(any("catalog/form" in x for x in uris),uris)


class P0NewSearchTests(unittest.TestCase):
    def test_all_candidate_forms_appeared_with_native_on_mixed_families(self):
        import catalog_discovery as catalog
        for family_id in ("armchair","air_fryer","sofa","balcony_table"):
            native={form for family,form in parameter_system.SOURCE_INDEX if family==family_id}
            candidate=next(row["candidate_forms"] for row in catalog.inventory()["families"]
                           if row["family"]==family_id)
            expected=native|set(candidate)
            actual=[]
            offset=0
            while True:
                page=catalog.family(family_id,offset)
                actual.extend(x["form"] for x in page["forms"])
                if page["next_offset"] is None:break
                offset=page["next_offset"]
            self.assertEqual(set(actual),expected)
            self.assertEqual(len(actual),len(set(actual)))

    def test_chinese_furniture_benchmark_and_paginated_results(self):
        import catalog_discovery as c
        targets={
            "沙发":"sofa","圆桌":"table","餐桌":"table","床":"bed","床头柜":"bedside_table",
            "衣柜":"wardrobe","冰箱":"refrigerator","洗衣机":"washing_machine",
            "淋浴":"shower","马桶":"toilet","电视":"tv","厨房水槽":"kitchen_sink",
            "书架":"shelf","窗帘":"curtain","台灯":"desk_lamp","壁灯":"sconce",
            "地毯":"rug","书桌":"desk","茶室":"tea_table","茶几":"coffee_table",
            "床垫":"mattress","烤箱":"oven","水龙头":"tap","儿童床":"child_bed",
            "餐椅":"chair","沙发床":"sofa_bed","洗碗机":"dishwasher",
            "空气净化器":"air_purifier","小户型收纳":"cabinet","嵌入式冰箱":"refrigerator"}
        for query,family in targets.items():
            result=c.search(query)
            self.assertIn(family,[r["family"] for r in result["results"]],query)
        first=c.search("bed",limit=4)
        second=c.search("bed",limit=4,offset=4)
        self.assertLessEqual(len(first["results"]),4)
        self.assertTrue(first["has_more"])
        self.assertEqual(first["next_offset"],4)
        self.assertTrue(set(x["family"] for x in first["results"]).isdisjoint(
            x["family"] for x in second["results"]))

    def test_tool_only_catalog_read_no_db_or_new_tool_schema(self):
        import asyncio
        async def call(args):
            tool=main.mcp._tool_manager.get_tool("create_design")
            return await tool.run(args,convert_result=False)
        with patch.object(main.store,"create_anonymous",side_effect=AssertionError("catalog search wrote DB")):
            search=asyncio.run(call({"request":"茶几","goal":"catalog_search"}))
            self.assertEqual(search["status"],"catalog_results")
            self.assertFalse(search["saved"])
            self.assertEqual(search["catalog"]["results"][0]["family"],"coffee_table")
            forms=asyncio.run(call({"request":"family:armchair","goal":"catalog_search"}))
            self.assertIn("recliner",{f["form"] for f in forms["catalog"]["forms"]})
            one=asyncio.run(call({"request":"form:sofa/three_seat","goal":"catalog_search"}))
            self.assertEqual(one["catalog"]["source_parameters"]["width"]["maximum"],290)


class P1CompilerTests(unittest.TestCase):
    def test_semantic_namespaced_cross_family_collision(self):
        data=parameter_system.COMPILED_PARAMETERS
        self.assertGreater(data["metrics"]["family_scoped_semantic_specs"],0)
        self.assertIn("finish::family::air_fryer",data["global_parameters"])
        self.assertIn("finish::family::air_purifier",data["global_parameters"])
        left=parameter_compiler.resolve(data,"air_fryer","basket")
        right=parameter_compiler.resolve(data,"air_purifier","box")
        self.assertNotEqual(left["finish"]["enum"],right["finish"]["enum"])

    def test_all_source_forms_exact_roundtrip(self):
        source=parameter_system.SOURCE_DOCUMENT
        compiled=parameter_system.COMPILED_PARAMETERS
        self.assertEqual(compiled["source_sha256"],parameter_compiler.digest(source))
        self.assertEqual(compiled["metrics"]["forms"],len(source["forms"]))
        self.assertGreaterEqual(compiled["metrics"]["forms"],224)
        self.assertEqual(compiled["metrics"]["full_source_parameter_occurrences"],sum(len(f["params"]) for f in source["forms"]))
        self.assertEqual(compiled["metrics"]["form_override_fields"],921)  # 710-Form registry (20261226)
        self.assertGreaterEqual(compiled["metrics"]["trait_count"],8)
        self.assertLess(compiled["metrics"]["form_override_fields"],compiled["metrics"]["full_source_parameter_occurrences"])
        for f in source["forms"]:
            with self.subTest(family=f["family"],form=f["form"]):
                self.assertEqual(parameter_compiler.resolve(compiled,f["family"],f["form"]),f["params"])
                self.assertEqual(parameter_system.native_descriptors(f["family"],f["form"]),f["params"])
                self.assertEqual(compiled["forms"][f["family"]+"/"+f["form"]]["generator"],f["generator"])

    def test_shared_family_traits_and_form_deltas(self):
        d=parameter_system.COMPILED_PARAMETERS
        sofa=d["families"]["sofa"]
        self.assertIn("material.upholstery",sofa["traits"])
        # sofa/sleeper (native cm schema) shares no keys with the legacy sofa
        # Forms, so width is a Form-level ref; tablecloth keeps a shared key.
        cloth=d["families"]["tablecloth"]
        self.assertIn("drop",cloth["shared"])
        self.assertIn("drop",d["forms"]["tablecloth/fitted_drop"]["delta"])
        self.assertNotIn("ref",d["forms"]["tablecloth/fitted_drop"]["delta"]["drop"])
        self.assertIn("sofa/three_seat",d["forms"])
        self.assertIn("width",d["forms"]["sofa/three_seat"]["delta"])
        self.assertNotIn("type",d["forms"]["sofa/three_seat"]["delta"]["width"]["override"])
        self.assertEqual(parameter_compiler.resolve(d,"sofa","three_seat")["width"]["maximum"],290)

    def test_form_missing_enum_is_not_accidentally_inherited(self):
        source={"schema_version":1,"forms":[
            {"family":"example","form":"a","generator":"sample:a",
             "params":{"mode":{"type":"string","unit":"unitless","default":"a","enum":["a","b"]}}},
            {"family":"example","form":"b","generator":"sample:b",
             "params":{"mode":{"type":"string","unit":"unitless","default":"a"}}}
        ]}
        compiled=parameter_compiler.compile_registry(source)
        for f in source["forms"]:
            self.assertEqual(parameter_compiler.resolve(compiled,"example",f["form"]),f["params"])


class P2OnboardingTests(unittest.TestCase):
    def test_existing_native_form_is_idempotent(self):
        old=parameter_system.SOURCE_DOCUMENT["forms"][0]
        result=onboard_model.propose({"family":old["family"],"form":old["form"],
                                     "params":old["params"],"generator":old["generator"]})
        self.assertEqual(result["status"],"already_registered")
        self.assertFalse(result["publishable"])
        self.assertTrue(result["generator_source"])

    def test_new_family_form_inherits_real_schema_and_emits_candidate(self):
        old=next(f for f in parameter_system.SOURCE_DOCUMENT["forms"]
                 if f["family"]=="sofa" and f["form"]=="three_seat")
        result=onboard_model.propose({
            "family":"sofa","form":"qa_new_modular",
            "inherit_from":"three_seat",
            "overrides":{"width":{"maximum":350}},
            "generator":old["generator"],
        })
        self.assertEqual(result["status"],"generator_source_found_needs_blender_registration")
        self.assertEqual(result["parameters"]["width"]["maximum"],350)
        self.assertIn("geometry.dimensions",result["traits"])
        self.assertIn("material.upholstery",result["traits"])
        self.assertEqual(len(result["candidate_fingerprint"]),64)
        self.assertFalse(result["publishable"])
        self.assertFalse(result["reviewed"])
        self.assertTrue(result["generator_source"])
        self.assertEqual(result["candidate_fingerprint"],onboard_model.propose({
            "family":"sofa","form":"qa_new_modular",
            "inherit_from":"three_seat",
            "overrides":{"width":{"maximum":350}},
            "generator":old["generator"],
        })["candidate_fingerprint"])

    def test_proposal_rejects_invalid_schema_or_wrong_identity(self):
        old=next(f for f in parameter_system.SOURCE_DOCUMENT["forms"]
                 if f["family"]=="sofa" and f["form"]=="three_seat")
        cases=[
            {"family":"not_in_catalog","form":"new","params":old["params"]},
            {"family":"sofa","form":"three_seat","params":{"width":{"type":"number","default":80}}},
            {"family":"sofa","form":"x","inherit_from":"not_registered"},
            {"family":"sofa","form":"x","inherit_from":"three_seat",
             "overrides":{"width":{"minimum":400}}},
            {"family":"sofa","form":"x","inherit_from":"three_seat",
             "overrides":{"fabric":{"default":"unknown"}}},
            {"family":"sofa","form":"x","inherit_from":"three_seat","traits":["made.up"]},
            {"family":"sofa","form":"x","inherit_from":"three_seat",
             "params":{"evil":{"type":"string","default":"s","inject_code":"eval()"}}},
        ]
        for spec in cases:
            with self.subTest(spec=spec), self.assertRaises(onboard_model.OnboardError):
                onboard_model.propose(spec)

    def test_sync_source_preserves_existing_forms_and_dry_run(self):
        original=copy.deepcopy(parameter_system.SOURCE_DOCUMENT)
        result=onboard_model.sync_source(original)
        self.assertEqual(result["compiled_forms"],len(original["forms"]))
        self.assertEqual(result["new_forms"],[])
        self.assertFalse(result["asset_published"])
        self.assertFalse(result["approval_bypassed"])
        removed=copy.deepcopy(original);removed["forms"].pop()
        removed["count"]-=1
        removed["native_param_count"]=sum(len(x["params"]) for x in removed["forms"])
        with self.assertRaises(onboard_model.OnboardError):
            onboard_model.sync_source(removed)
        modified=copy.deepcopy(original)
        modified["forms"][0]["params"]["width"]["default"]=99
        with self.assertRaises(onboard_model.OnboardError):
            onboard_model.sync_source(modified)
        with self.assertRaises(onboard_model.OnboardError):
            onboard_model.sync_source(original,apply=True,blender_provenance=False)

    def test_new_form_sync_requires_existing_generator_source(self):
        old=copy.deepcopy(parameter_system.SOURCE_DOCUMENT)
        previous=next(f for f in old["forms"] if f["family"]=="sofa" and f["form"]=="three_seat")
        new=copy.deepcopy(previous);new["form"]="qa_new_shape"
        old["forms"].append(new)
        old["count"]+=1
        old["native_param_count"]+=len(new["params"])
        result=onboard_model.sync_source(old)
        self.assertEqual(result["new_forms"],[{"family":"sofa","form":"qa_new_shape"}])
        self.assertFalse(result["asset_published"])
        new["generator"]="untrusted.remote:execute"
        with self.assertRaises(onboard_model.OnboardError):
            onboard_model.sync_source(old)

    def test_approved_new_form_release_has_atomic_catalog_proposal(self):
        from tools.production.publish_ready import prepare_catalog_proposal
        native=next(f for f in parameter_system.SOURCE_DOCUMENT["forms"]
                    if f["family"]=="sofa" and f["form"]=="three_seat")
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"cloud").mkdir()
            (root/"cloud/catalog_index.json").write_text(json.dumps({
                "count":0,"families":[],"items":[]}))
            (root/"cloud/source_form_parameters.v1.json").write_text(
                json.dumps(parameter_system.SOURCE_DOCUMENT))
            default={k:v["default"] for k,v in native["params"].items()}
            item={"metadata":{"mount":"floor","support_surfaces":[]},
                  "bbox_cm":{"size":[235,89,77]},
                  "layout_rules":[{"relation":"zone","room_functions":["living"]}]}
            released={"family":"sofa","form":"three_seat",
                      "params":default}
            manifest={"catalog_forms":0,"catalog_families":0}
            proposal=prepare_catalog_proposal(root,released,item,manifest)
            self.assertEqual(proposal["count"],1)
            self.assertEqual(manifest["catalog_forms"],1)
            self.assertEqual(manifest["catalog_families"],1)
            self.assertEqual(proposal["items"][0]["default_params"],default)
            self.assertEqual(proposal["items"][0]["bbox_cm"]["size"],[235,89,77])
            self.assertEqual(proposal["items"][0]["params"],native["params"])
            self.assertEqual(json.loads((root/"cloud/catalog_index.json").read_text())["count"],0)
            changed=copy.deepcopy(released);changed["params"]["width"]=260
            with self.assertRaisesRegex(ValueError,"default tier"):
                prepare_catalog_proposal(root,changed,item,{"catalog_forms":0})
            no_rules=copy.deepcopy(item);no_rules.pop("layout_rules")
            with self.assertRaisesRegex(ValueError,"metadata, bbox"):
                prepare_catalog_proposal(root,released,no_rules,{"catalog_forms":0})

    def test_existing_catalog_form_release_keeps_catalog_count(self):
        from tools.production.publish_ready import prepare_catalog_proposal
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/"cloud").mkdir()
            catalog={"count":1,"families":["sofa"],
                     "items":[{"family":"sofa","form":"three_seat"}]}
            (root/"cloud/catalog_index.json").write_text(json.dumps(catalog))
            manifest={"catalog_forms":999,"catalog_families":999}
            out=prepare_catalog_proposal(root,{
                "family":"sofa","form":"three_seat","params":{"width":235}}, {},manifest)
            self.assertEqual(out,catalog)
            self.assertEqual(manifest["catalog_forms"],1)
            self.assertEqual(manifest["catalog_families"],1)

    def test_asset_audit_requires_actual_existing_approval_and_glb_sha(self):
        with tempfile.TemporaryDirectory() as folder:
            glb=Path(folder)/"fake.glb";glb.write_bytes(b"invalid")
            with self.assertRaises((ValueError,OSError)):
                onboard_model.audit_published_asset("missing_asset_id",glb)
            approved=engine.MANIFEST["assets"][0]
            with self.assertRaises((ValueError,OSError)):
                onboard_model.audit_published_asset(approved["id"],glb)


if __name__=="__main__":
    unittest.main()
