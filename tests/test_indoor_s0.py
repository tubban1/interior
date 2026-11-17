"""Additive S0 indoor/office/retail design policy contract: no runtime side effects."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "tools/production/plan_indoor_s0.py"
spec = importlib.util.spec_from_file_location("plan_indoor_s0", MODULE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class IndoorS0ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = lambda name: json.loads((ROOT / name).read_text(encoding="utf8"))
        cls.inventory = data("catalog/home_inventory_open_world.v4.json")
        cls.extension = data("catalog/s0_indoor_commercial_extension.v1.json")
        cls.registry = data("cloud/parameter_registry/index.v1.json")
        cls.manifest = data("cloud/manifest.json")
        cls.plan, cls.semantics = mod.make_plan(
            cls.inventory, data("catalog/home_parameter_ontology.v1.json"),
            data("catalog/home_parameter_domains_open_world.v4.json"),
            cls.extension, cls.registry, cls.manifest)

    def test_additive_universe_keeps_all_original_2973_families(self):
        self.assertEqual(len(self.inventory["families"]), 2973)
        self.assertEqual(len(self.extension["proposed_families"]), 73)
        self.assertEqual(self.plan["candidate_universe_size"], 3046)
        self.assertEqual(self.plan["canonical_universe_untouched"], 2973)
        self.assertFalse(
            {x["family_id"] for x in self.inventory["families"]} &
            {x["family_id"] for x in self.extension["proposed_families"]})

    def test_only_unique_indoor_family_targets(self):
        items = self.plan["tasks"]
        self.assertEqual(len(items), 500)
        self.assertEqual([x["rank"] for x in items], list(range(1, 501)))
        self.assertEqual(len({x["family_id"] for x in items}), 500)
        for x in items:
            self.assertNotIn(x["category"], mod.NO_INDOOR_CATEGORIES)
            self.assertFalse(any(t in x["family_id"] for t in mod.NO_INDOOR_TOKENS))
            self.assertFalse(x["ready"])
            self.assertFalse(x["published"])
            self.assertEqual(x["build_count"], 0)

    def test_priority_first_batch_has_office_retail_home_hospitality(self):
        ids = [x["family_id"] for x in self.plan["tasks"][:10]]
        self.assertEqual(ids[:4],
                         ["conference_table", "checkout_counter",
                          "reception_desk", "retail_gondola_unit"])
        self.assertEqual(len({x["family_id"] for x in self.plan["tasks"][:10]}), 10)
        self.assertEqual(self.plan["scenario_balance_per_10_preference"],
                         {"office": 4, "retail": 4, "home": 1, "hospitality": 1})

    def test_typed_semantics_and_runtime_registry_remain_separate(self):
        c = self.semantics["source_global_counts"]
        self.assertEqual((c["original"], c["v4_design_extension"],
                          c["indoor_office_retail_addendum"]), (173, 33, 10))
        self.assertEqual(c["total"], 216)
        self.assertEqual(c["actual_runtime_native_global_descriptors_kept_separate"],
                         len(self.registry["global_parameters"]))
        self.assertEqual(self.plan["actual_native_form_source_count_unchanged"],
                         sum(len(x["forms"]) for x in self.registry["families"].values()))
        self.assertTrue(self.semantics["runtime_registry_is_not_replaced"])
        for name, descriptor in self.semantics["global"].items():
            self.assertIn("value_kind", descriptor, name)
            self.assertIn("unit", descriptor, name)

    def test_real_manifest_assets_not_promoted_by_s0(self):
        self.assertEqual(self.plan["published_asset_count_unchanged"],
                         self.manifest["asset_count"])
        published = {(x["family"], x["form"]) for x in self.manifest["assets"]}
        self.assertTrue(all((x["family_id"], x["form"]) not in published
                            for x in self.plan["tasks"] if x["form"] is not None))
        self.assertEqual(self.plan["status"], "proposed_not_scheduled_nor_built")


if __name__ == "__main__":
    unittest.main()
