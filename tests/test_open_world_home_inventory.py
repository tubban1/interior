"""Verify expansion without a round-number cap or fake Form counts."""
import collections
import json
import hashlib
from pathlib import Path
import unittest

from tools.production import build_full_home_name_inventory as catalog

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/"catalog"

class OpenWorldInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory, cls.issues, cls.parameters=catalog.build()
        cls.old=json.loads((CAT/"home_parameter_profiles.v1.json").read_text(encoding="utf8"))
        cls.saved=json.loads((CAT/"home_inventory_open_world.v4.json").read_text(encoding="utf8"))

    def test_no_fixed_target_and_all_sources_enumerated(self):
        rows=self.inventory["families"]
        old=self.old["families"]
        counts=self.inventory["counts"]
        self.assertTrue(self.inventory["no_fixed_family_target"])
        self.assertTrue(self.inventory["no_fixed_category_target"])
        self.assertEqual(counts["original_Family"],len(old))
        self.assertEqual(counts["new_family_unique"],len(rows)-len(old))
        self.assertEqual(counts["total_named_Family"],len(rows))
        self.assertEqual(len({r["family_id"] for r in rows}),len(rows))
        self.assertEqual(counts["new_Family_without_Form_topology_list"],
                         sum(r["form_status"]=="form_topologies_not_yet_enumerated" for r in rows))
        self.assertEqual(counts["raw_new_candidate_names"],
                         sum(len(catalog.load(p)["rows"]) for p in (CAT/"coverage_expansion").glob("part??.json")))

    def test_name_coverage_all_families_have_unique_chinese_label(self):
        names=self.inventory["families"]
        self.assertTrue(all(r["name_zh"] and r["name_en"] for r in names))
        self.assertTrue(all(any("\u4e00"<=ch<="\u9fff" for ch in r["name_zh"])
                            for r in names))
        self.assertFalse(any("?" in r["name_zh"] or "\ufffd" in r["name_zh"]
                             for r in names))
        self.assertEqual(len({r["name_zh"] for r in names}),len(names))
        self.assertEqual(len({r["family_id"] for r in names}),len(names))
        self.assertEqual(len(names),self.inventory["counts"]["total_named_Family"])

    def test_categories_and_parameter_domains_have_no_missing_relationship(self):
        rows=self.inventory["families"]
        categories={x["id"] for x in self.inventory["categories"]}
        self.assertEqual(len(categories),self.inventory["counts"]["total_categories"])
        domain={x["group"]:x for x in self.parameters["group_domains"]}
        self.assertEqual(len(domain),self.inventory["counts"]["total_source_groups"])
        self.assertEqual(self.parameters["total_design_parameter_vocabulary"],
                         self.parameters["global_ontology_existing"]+self.parameters["new_semantic_proposals"])
        base=set(catalog.load(CAT/"home_parameter_ontology.v1.json")["parameters"])
        new=set(self.parameters["added_semantics"])
        self.assertEqual(self.parameters["total_design_parameter_vocabulary"],len(base)+len(new))
        allowed=base|new
        for row in rows:
            self.assertIn(row["category"],categories)
            self.assertIn(row["source_group"],domain)
            self.assertEqual(domain[row["source_group"]]["category"],row["category"])
            self.assertEqual(row["design_parameter_keys"],domain[row["source_group"]]["semantic_keys"])
            self.assertTrue(set(row["design_parameter_keys"])<=allowed)

    def test_original_form_ids_preserved_and_new_form_count_not_invented(self):
        original={(r["family"],form["id"]) for r in self.old["families"]
                  for form in r["forms"]}
        v4={(r["family_id"],form) for r in self.inventory["families"] for form in r["forms"]}
        self.assertEqual(original,v4)
        self.assertEqual(len(v4),1208)
        self.assertFalse(self.inventory["counts"]["Form_total_exactly_known"])
        self.assertTrue(all(not x["forms"] and x["form_status"]=="form_topologies_not_yet_enumerated"
                            for x in self.inventory["families"]
                            if x["origin"]=="expanded_name_candidate"))

    def test_identity_review_is_transparent_not_automatically_concluded(self):
        z=self.issues
        self.assertEqual(z["total_exact_id_collisions"],1)
        self.assertEqual(len(z["existing_form_aliases"]),58)
        self.assertEqual(len(z["reviewed_semantic_scene_aliases"]),11)
        self.assertEqual(len(z["potential_family_vs_form_relationships"]),413)
        self.assertTrue(z["remaining_generic_token_overlap_needs_review"])
        self.assertEqual(z["rows"][0]["family_id"],"pool_light")
        self.assertTrue(all(x["status"]=="needs_semantic_form_vs_family_review_not_auto_deduped"
                            for x in z["potential_family_vs_form_relationships"]))

    def test_input_provenance_and_deterministic_outputs(self):
        i=self.inventory
        self.assertEqual(i["source_snapshot_version"],"2026-11-12-v4")
        for rel,expected in i["source_input_json_sha256"].items():
            raw=catalog.load(ROOT/rel)
            dig=hashlib.sha256(json.dumps(raw,sort_keys=True,
                      separators=(",",":"),ensure_ascii=False).encode("utf8")).hexdigest()
            self.assertEqual(dig,expected,rel)
        self.assertEqual(self.saved,i)
        same,issues,params=catalog.build()
        self.assertEqual(i,same)
        self.assertEqual(self.issues,issues)
        self.assertEqual(self.parameters,params)

    def test_stage1_now_derives_500_targets_from_2973_family_universe(self):
        from tools.production import build_execution_worklist
        p=build_execution_worklist.load(build_execution_worklist.DEFAULT_OUTPUT)
        self.assertEqual(p["family_universe_count"],2973)
        self.assertEqual(p["target_count"],500)
        self.assertTrue(p["status"]=="planned_not_dispatched")
        self.assertEqual(p["inventory_sha256"],
                         build_execution_worklist.sha(self.inventory))
        self.assertFalse(self.inventory["counts"]["Form_total_exactly_known"])


if __name__=="__main__":
    unittest.main()