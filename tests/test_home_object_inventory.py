"""Coverage and gap tests for physical indoor/outdoor archetype inventory."""
import importlib.util
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location("interior_home_inventory_audit",ROOT/"tools"/"audit_home_inventory.py")
audit=importlib.util.module_from_spec(s);s.loader.exec_module(audit)

class HomeObjectInventoryTest(TestCase):
    def test_integrity_and_current_registry_complete(self):
        r=audit.audit()
        n=r["counts"]
        self.assertTrue(r["ok"])
        self.assertTrue(r["not_exhaustive"])
        self.assertEqual(n["top_level_categories"],24)
        self.assertEqual(n["subcategories"],44)
        self.assertEqual(n["archetype_families"],500)
        self.assertEqual(n["archetype_forms"],1208)
        self.assertEqual(n["existing_windows_families"],31)
        self.assertEqual(n["existing_windows_forms"],72)
        self.assertEqual(n["not_in_blender_families"],469)
        # Historical 72-form snapshot vs 1208 design forms; the real registry has 88.
        self.assertEqual(n["not_in_blender_forms"],1136)
        self.assertEqual(len(r["family_adaptation_matrix"]),500)
        self.assertFalse(any(x["browser_parameterized"] for x in r["family_adaptation_matrix"]))

    def test_explicit_gap_inventory_not_falsely_marked_ready(self):
        r=audit.audit()
        needed={"surface_tiling","terrain_heightfield","spline_extrusion",
                "cutout_boolean","scatter_instances","fabric_tension","water_surface"}
        self.assertEqual(set(r["new_geometry_capabilities_required"]),needed)
        self.assertGreater(r["counts"]["clusters_needing_new_geometry_primitives"],0)
        self.assertGreater(r["counts"]["clusters_needing_category_material_admission"],0)
        self.assertTrue({"rubber","concrete_cement","soil_substrate",
                         "water_liquid","composite"} <=
                        set(r["proposed_physical_material_families"]))
        for cluster in r["cluster_gaps"]:
            self.assertFalse(cluster["geometry_runtime_verified"])

    def test_balcony_garden_courtyard_utilities_and_wet_zones_present(self):
        inv=audit.load("home_object_inventory.v1.json")
        contexts={x for c in inv["clusters"] for x in c["environment_profiles"]}
        self.assertTrue({"indoor","balcony","terrace","garden","courtyard",
                         "roof_terrace","greenhouse","garage","driveway","spa"} <= contexts)
        names={c["cluster"] for c in inv["clusters"]}
        self.assertTrue({"outdoor_shade","outdoor_structures","outdoor_groundworks",
                         "landscape_plants","irrigation_drainage","outdoor_water_features",
                         "outdoor_cooking","outdoor_boundary","solar_power_outdoor"} <= names)
        self.assertEqual(len({y["id"] for c in inv["clusters"]
                              for y in c["candidate_families"]}),500)

    def test_existing_roadmap_is_not_full_family_backlog(self):
        r=audit.audit()
        self.assertEqual(r["counts"]["roadmap_jobs"],37)
        self.assertGreater(len(r["roadmap_unmatched"]),0)
        self.assertGreater(len(r["roadmap_sizecoded"]),0)
        self.assertTrue(any(x["form"]=="drawer_60" for x in r["roadmap_sizecoded"]))
        # Explicitly refuse to treat these 1208 candidate Form labels as 1208 distinct
        # model-producing jobs without topology vs parameter-variant deduplication.
        self.assertEqual(r["counts"]["threejs_parametric_forms_verified"],0)

    def test_duplicate_family_is_rejected(self):
        inv=audit.load("home_object_inventory.v1.json")
        inv["clusters"][1]["candidate_families"].append(
          {"id":inv["clusters"][0]["candidate_families"][0]["id"],"forms":["duplicate"]})
        original=audit.load
        with patch.object(audit,"load",side_effect=lambda name: inv if name=="home_object_inventory.v1.json"
                          else original(name)):
            with self.assertRaisesRegex(ValueError,"Duplicate family"):
                audit.audit()

    def test_existing_windows_form_cannot_be_dropped(self):
        inv=audit.load("home_object_inventory.v1.json")
        for c in inv["clusters"]:
            for f in c["candidate_families"]:
                if f["id"]=="sofa":
                    f["forms"].remove("two_seat")
        original=audit.load
        with patch.object(audit,"load",side_effect=lambda name: inv if name=="home_object_inventory.v1.json"
                          else original(name)):
            with self.assertRaisesRegex(ValueError,"Canonical current forms absent"):
                audit.audit()
