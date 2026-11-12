"""Parametric category coverage, strict Blender constraints, material and authoring QA."""
import importlib.util
import json
import pathlib
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("interior_parametric_contract",ROOT/"tools"/"parametric_contract.py")
sys=importlib.util.module_from_spec(spec);spec.loader.exec_module(sys)


class ParametricContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tax,cls.rules,cls.source,cls.adapters,cls.template=sys.load()

    def test_every_current_form_and_all_future_categories(self):
        result=sys.catalog_validate()
        self.assertEqual(result["category_policies"],24)
        self.assertEqual(result["existing_families"],31)
        self.assertEqual(result["forms"],72)
        self.assertEqual(result["source_params"],504)
        self.assertEqual(result["future_categories_without_models"],11)
        self.assertEqual(result["runtime_verified_forms"],0)
        self.assertEqual(len({x["id"] for x in self.adapters["forms"]}),72)
        self.assertEqual(len(self.adapters["category_readiness"]),24)

    def test_runtime_capabilities_are_not_falsely_claimed(self):
        self.assertTrue(all(f["runtime_state"]=="static_glb_only_not_parameterized"
                            for f in self.adapters["forms"]))
        self.assertTrue(all(not x["runtime_ready"] for x in self.adapters["category_readiness"]))
        for item in self.adapters["forms"]:
            self.assertEqual(item["component_anchor_status"],"windows_component_export_required")
            self.assertEqual(item["material_slot_status"],"browser_binding_unverified")

    def test_normalize_blender_source_params_strict(self):
        normal=sys.normalize_params("sofa","two_seat",{"width":180,"depth":89,"fabric":"linen"})
        self.assertEqual(normal["params"]["width"],180)
        self.assertEqual(normal["params"]["fabric"],"linen")
        self.assertFalse(normal["threejs_runtime_applied"])
        for bad in ({"width":149},{"width":209},{"fabric":"ultra-random-velvet"},{"width":True},{"width":"180"},{"width":float('nan')},{"furniture_width":180}):
            with self.subTest(bad=bad):
                with self.assertRaises(sys.ContractError):
                    sys.normalize_params("sofa","two_seat",bad)
        self.assertEqual(sys.describe("wardrobe","sliding")["category_policy"]["id"],"storage")
        with self.assertRaises(sys.ContractError):
            sys.describe("not_an_item","not_a_form")

    def test_material_colorway_and_pattern_are_separate_from_physics(self):
        a={"slot":"upholstery","category":"seating","material_family":"fabric","material_type":"linen",
           "colorway":{"mode":"solid","colors":["#B7A78A"]}}
        self.assertTrue(sys.validate_material(a)["valid"])
        a["colorway"]={"mode":"multi","colors":["#B7A78A","#456789"],"region_mask_ref":"seating.regions.v1"}
        self.assertTrue(sys.validate_material(a)["valid"])
        a["colorway"].pop("region_mask_ref")
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        a["colorway"]={"mode":"heather","colors":["#B7A78A","#D9CDBB"]}
        self.assertTrue(sys.validate_material(a)["valid"])
        a["colorway"]={"mode":"pattern","colors":["#D8D3C4","#526B82"]}
        a["pattern"]={"pattern_type":"stripe","repeat_cm":4,"rotation_deg":90}
        x=sys.validate_material(a)
        self.assertTrue(x["physical_texture_scale_required"])
        self.assertFalse(x["browser_implementation_verified"])
        a["pattern"]["repeat_cm"]=0
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        a["pattern"]["repeat_cm"]=4
        a["material_family"]="glass";a["material_type"]="clear"
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        # Category policies cannot be bypassed with material/slot combinations.
        a["material_family"]="fabric";a["material_type"]="linen"
        a["category"]="appliances"
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        a["category"]="seating"
        a["pattern"]["source_url"]="https://untrusted.example.org/material.png"
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        a["pattern"].pop("source_url")
        a["forbidden_url"]="https://untrusted.example.org/shader"
        with self.assertRaises(sys.ContractError):
            sys.validate_material(a)
        # Non-textile material 'blend' is distinct from woven heather.
        b={"category":"tabletop","slot":"body","material_family":"ceramic",
           "material_type":"stoneware","colorway":{"mode":"blend",
                          "colors":["#CDBBA2","#EDE5CF"]}}
        self.assertTrue(sys.validate_material(b)["valid"])
        b["colorway"]["mode"]="heather"
        with self.assertRaises(sys.ContractError):
            sys.validate_material(b)

    def test_target_authoring_schema_require_actual_parts_and_slots(self):
        import jsonschema
        example={
          "schema_version":1,"category":"seating","family":"sofa","form":"straight",
          "authoring_status":"draft",
          "dimensions":{"reference_cm":{"width":180,"depth":89,"height":80},
                        "parametric_keys":["width","depth"],"measured_geometry_required":True,
                        "runtime_bounds_policy":"post_assembly_measured_oriented_bounds"},
          "parts":[
             {"part_id":"left_arm","geometry_operation":"fixed_parts",
              "material_slot":"upholstery","anchor":"left_outer","axis":"none"},
             {"part_id":"seat_module","geometry_operation":"repeat_modules",
              "material_slot":"upholstery","anchor":"center_slot",
              "min_modules":2,"max_modules":4,"min_module_width_cm":48,
              "max_module_width_cm":76,"dependent_parameters":["width"]}
          ],
          "material_slots":{"upholstery":{"material_family":"fabric",
                    "material_type":"linen","colorway":{"mode":"solid","colors":["#E9DBCC"]},
                    "pattern":{"pattern_type":"stripe","repeat_cm":4},
                    "texture_basis":"local_cm","roughness":0.8}},
          "spatial_constraints":{"mount":"floor","clearance_profile":"seating",
                                 "requires_solver_validation":True,"load_bearing_claim":False}
        }
        jsonschema.validate(example,self.template)
        checked=sys.validate_template(example)
        self.assertTrue(checked["valid"])
        self.assertFalse(checked["human_approved"])
        self.assertEqual(checked["parts"],2)
        bad=json.loads(json.dumps(example))
        bad["parts"][0]["geometry_operation"]="stretch_everything"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad,self.template)
        bad=json.loads(json.dumps(example))
        bad["material_slots"]["upholstery"]["pattern"]["repeat_cm"]=-3
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad,self.template)
        bad=json.loads(json.dumps(example))
        bad["parts"][0]["material_slot"]="undeclared"
        with self.assertRaises(sys.ContractError):
            sys.validate_template(bad)
        bad=json.loads(json.dumps(example))
        bad["parts"][1].pop("min_modules")
        with self.assertRaises(sys.ContractError):
            sys.validate_template(bad)
        bad=json.loads(json.dumps(example))
        bad["authoring_status"]="blender_reference_verified"
        with self.assertRaises(sys.ContractError):
            sys.validate_template(bad)
        bad=json.loads(json.dumps(example))
        bad["authoring_status"]="human_approved"
        with self.assertRaises(sys.ContractError):
            sys.validate_template(bad)

    def test_no_variant_count_in_new_model_roadmap(self):
        model=json.loads((ROOT/"catalog"/"model_roadmap.v1.json").read_text(encoding="utf-8"))
        variants=json.loads((ROOT/"catalog"/"parameter_scenarios.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(model["jobs"]),37)
        self.assertEqual(len(variants["tests"]),18)
        self.assertTrue(all(x["job_type"]=="new_form" for x in model["jobs"]))
        self.assertEqual(variants["new_model_count"],0)

    def test_category_material_slots_and_physical_pitch(self):
        for c in self.rules["category_policies"]:
            self.assertGreater(len(c["proposed_slots"]),0)
            self.assertGreater(len(c["allowed_material_families"]),0)
            self.assertTrue(set(c["allowed_operations"]) <= set(self.rules["geometry_operations"]))
        self.assertIn("must not rescale yarn pitch",self.rules["material_system"]["physical_rule"].lower())
        self.assertIn("not",self.rules["material_system"]["browser_parity"].lower())
        self.assertTrue(self.rules["material_system"]["admission"].startswith("No new shader"))


if __name__=="__main__":
    unittest.main()
