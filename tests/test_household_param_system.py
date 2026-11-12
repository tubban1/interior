"""Whole-home parameter proposals and deterministic overnight new-form sprint audit."""
import importlib.util,copy
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("home_param",ROOT/"tools"/"household_param_system.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
class WholeHomeParametersTest(unittest.TestCase):
 def test_all_families_and_environments(self):
  o=mod.inventory_validate()
  self.assertTrue(o["valid"])
  self.assertEqual((o["root_categories"],o["subcategory_parameter_profiles"]), (24,44))
  self.assertEqual((o["family_profiles"],o["candidate_geometry_forms"]), (500,1208))
  self.assertEqual(o["with_verified_windows_source_param_specs"],72)
  self.assertEqual(o["real_threejs_parameterized"],0)
 def test_unimplemented_extensions_not_claimed_ready(self):
  o=mod.inventory_validate()
  self.assertEqual(o["unimplemented_geometry_ops"],7)
  self.assertEqual(o["material_families_pending"],9)
  groups=mod.load("home_parameter_profiles.v1.json")["groups"]
  self.assertTrue(all(x["approval_state"]=="design_only" for x in groups))
  self.assertTrue(all(f["bounds"]=="pending_form_authoring" for x in groups for f in x["required_params"]))
 def test_night_sprint_exactly_80_true_new_forms(self):
  d=mod.sprint_validate()
  self.assertTrue(d["valid"])
  self.assertEqual(d["target"],80)
  self.assertEqual(d["waves"],8)
  self.assertEqual(d["max_per_wave"],10)
  self.assertEqual(d["actual_built"],0)
  self.assertEqual(d["first10"][0],"ottoman/round")
 def test_sprint_cannot_count_size_variants_or_existing_assets(self):
  sprint=mod.load("night_sprint_20261112.v1.json")
  form=sprint["jobs"][0]
  self.assertFalse(form["outputs_verified"])
  self.assertFalse(form["published"])
  self.assertFalse(form["source_model_existing"])
  self.assertEqual(form["status"],"planned_unclaimed")
  self.assertNotIn("diameter_60",form["form"])
 def test_family_parameter_inheritance(self):
  sofa=mod.describe("sofa")
  self.assertEqual(sofa["family"]["category"],"seating")
  self.assertNotIn("specialty",sofa["family"])
  self.assertGreaterEqual(len(sofa["existing_windows_form_params"]),3)
  self.assertTrue(any(d["name"]=="width_cm" for d in sofa["inherited_profile"]["required_params"]))
  self.assertFalse(sofa["geometry_runtime_verified"])
 def test_failclosed_on_unknown_family(self):
  with self.assertRaises(mod.IncompleteContract):
   mod.describe("imaginary_no_model")
if __name__=="__main__":unittest.main()
