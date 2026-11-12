"""S0 sealed catalog integration checks, no Blender process or model production."""
import collections
import hashlib
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
C=ROOT/"catalog"

def read(name):
    return json.loads((C/name).read_text(encoding="utf8"))

class S0FinalInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory=read("s0_item_model_inventory.v1.json")
        cls.source=read("s0_runtime_source_parameter_snapshot.v1.json")
        cls.receipt=read("s0_acceptance_receipt.v1.json")
        cls.decisions=read("s0_identity_decisions.v1.json")

    def test_exact_1208_unique_model_items_and_500_families(self):
        rows=self.inventory["items"]
        self.assertEqual(self.inventory["model_count"],1208)
        self.assertEqual(len(rows),1208)
        keys=[r["item_id"] for r in rows]
        self.assertEqual(len(keys),len(set(keys)))
        self.assertEqual(len({r["family"] for r in rows}),500)
        self.assertEqual(self.receipt["taxonomy"]["distinct_form_item_contracts"],1208)
        self.assertTrue(all(r["item_id"]==r["family"]+"/"+r["form"] for r in rows))
        self.assertFalse(any(r["GLB_export_or_publish_approved"] for r in rows))

    def test_missing_models_exactly_1120_and_one_source_rename(self):
        counts=collections.Counter(r["source_status"] for r in self.inventory["items"])
        self.assertEqual(counts,{"source_registered_canonical":87,
                                 "source_registered_rename_required":1,
                                 "requires_new_model_source":1120})
        self.assertEqual(self.receipt["source_geometry"]["not_yet_registered"],1120)
        x=[r for r in self.inventory["items"] if r["source_status"]=="source_registered_rename_required"]
        self.assertEqual(x[0]["item_id"],"bench/dining")
        self.assertEqual(x[0]["source_registry_ref"],"bench/dining_straight")

    def test_all_29_roadmap_identity_decisions_and_two_new_forms(self):
        rows=self.decisions["decisions"]
        self.assertEqual(len(rows),29)
        self.assertEqual(len({d["task_id"] for d in rows}),29)
        modelids={r["item_id"] for r in self.inventory["items"]}
        self.assertTrue(all(d["canonical_ref"] in modelids for d in rows))
        new={d["canonical_ref"] for d in rows if d["decision"]=="new_topology"}
        self.assertEqual(new,{"lamp/linear_pendant","partition_screen/open_slat"})
        self.assertEqual(sum(d["decision"] in ("scene_composition_only","compose_existing_items") for d in rows),2)
        self.assertEqual(self.receipt["unresolved_S0_identity_decisions"],0)

    def test_88_registry_specs_601_typed_native_params_and_no_invented_bounds(self):
        run=self.source
        self.assertEqual((run["family_count"],run["form_count"],run["native_param_count"]), (46,88,601))
        self.assertEqual(len(run["forms"]),88)
        self.assertEqual(sum(len(f["params"]) for f in run["forms"]),601)
        self.assertEqual(len({f["family"]+"/"+f["form"] for f in run["forms"]}),88)
        for f in run["forms"]:
            for p in f["params"].values():
                self.assertIn("type",p)
                self.assertIn("default",p)
                if p["type"] in ("number","integer"):
                    self.assertIn("minimum",p)
                    self.assertIn("maximum",p)
        self.assertFalse(self.receipt["scope"]["Blender_source_rendered_or_QA_approved_by_S0"])

    def test_original_taxonomy_and_derived_inventory_are_consistent(self):
        p=read("home_parameter_profiles.v1.json")
        f={(x["family"],t["id"]) for x in p["families"] for t in x["forms"]}
        canon={(x["family"],x["form"]) for x in self.inventory["items"]}
        self.assertEqual(f,canon)
        self.assertEqual(p["counts"]["forms"],1208)
        self.assertEqual(len(p["families"]),500)
        groups={g["id"]:g["parent"] for g in p["groups"]}
        for x in self.inventory["items"]:
            f=next(item for item in p["families"] if item["family"]==x["family"])
            self.assertEqual(x["category"],groups[f["group"]])
            if f["group"]!=x["category"]:
                self.assertEqual(x["subcategory"],f["group"])
            else:
                self.assertNotIn("subcategory",x)

    def test_source_sha_pinning_and_separation_of_scope(self):
        for name,digest in self.receipt["source_input_sha256"].items():
            data=json.loads((C/name).read_text(encoding="utf8"))
            canonical=json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False)
            self.assertEqual(hashlib.sha256(canonical.encode("utf8")).hexdigest(),digest)
        scope=self.receipt["scope"]
        self.assertTrue(scope["S0_taxonomy_identity_and_typed_semantics_frozen"])
        self.assertTrue(scope["S3_numeric_ranges_and_material_binding_per_form_deferred"])
        self.assertFalse(scope["asset_published_by_S0"])
        self.assertEqual(self.receipt["taxonomy"]["shared_typed_semantic_keys"],173)
        self.assertFalse(any("Group" in x["item_id"] for x in self.inventory["items"]))

if __name__=="__main__":unittest.main()
