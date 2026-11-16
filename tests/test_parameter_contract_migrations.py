"""Versioned parameter-contract migration for ladder_rack/ceiling width (v1 -> v2).

The measured geometry is: width is the OUTER edge of both ceiling shoes; the
clear span between the hanger tubes is width - 17.8 cm. The numeric meaning of
width (default 135, range 105..180) must never change silently.
"""
import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "cloud")]
import onboard_model  # noqa: E402
import parameter_system  # noqa: E402
from parameter_compiler import digest  # noqa: E402

LEGACY = "Overall two-hanger clear span"


def _entry(source, family="ladder_rack", form="ceiling"):
    return next(f for f in source["forms"] if (f["family"], f["form"]) == (family, form))


class ContractMigrationTests(unittest.TestCase):
    def setUp(self):
        self.migrations = onboard_model.load_migrations()
        self.record = next(m for m in self.migrations if m["id"] == "ladder_rack-ceiling-width-v2")
        self.live = copy.deepcopy(parameter_system.SOURCE_DOCUMENT)
        self.v2 = _entry(self.live)
        self.v1 = copy.deepcopy(self.v2)
        self.v1["params"]["width"]["description"] = LEGACY

    def test_record_pins_exact_before_and_after_descriptors(self):
        self.assertEqual(self.record["from_descriptor_sha256"], digest(self.v1["params"]["width"]))
        self.assertEqual(self.record["to_descriptor_sha256"], digest(self.v2["params"]["width"]))
        self.assertEqual(self.record["legacy_description"], LEGACY)
        self.assertEqual(self.record["numeric_behavior"], "unchanged")
        self.assertEqual(self.record["contract_version_to"], self.record["contract_version_from"] + 1)

    def test_numeric_behaviour_of_width_is_unchanged(self):
        width = self.v2["params"]["width"]
        self.assertEqual((width["default"], width["minimum"], width["maximum"], width["type"], width["unit"]),
                         (135, 105, 180, "number", "cm"))
        # Clear span at the default is the measured 117.2 cm.
        self.assertAlmostEqual(width["default"] - self.record["measured_geometry"]["clear_span_offset_cm"], 117.2, 6)
        self.assertEqual(self.record["measured_geometry"]["hanger_clear_span_cm"], 117.2)
        self.assertNotIn("clear span between", width["description"].lower())

    def test_generator_text_matches_frozen_source(self):
        text = (ROOT / "interior_engine/catalog/items/ladder_rack.py").read_text(encoding="utf-8")
        found = re.search(r'number\("width",135,105,180,"([^"]+)"\)', text)
        self.assertIsNotNone(found)
        self.assertEqual(found.group(1), self.v2["params"]["width"]["description"])

    def _sync_against(self, current_entry, incoming_entry, migrations=None):
        """Run sync_source with a temp 'current' document holding current_entry."""
        current = copy.deepcopy(self.live)
        incoming = copy.deepcopy(self.live)
        current["forms"][current["forms"].index(_entry(current))] = copy.deepcopy(current_entry)
        incoming["forms"][incoming["forms"].index(_entry(incoming))] = copy.deepcopy(incoming_entry)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "current.json"
            path.write_text(json.dumps(current), encoding="utf-8")
            original, original_loader = onboard_model.SOURCE, onboard_model.load_migrations
            onboard_model.SOURCE = path
            if migrations is not None:
                onboard_model.load_migrations = lambda: migrations
            try:
                return onboard_model.sync_source(incoming)
            finally:
                onboard_model.SOURCE = original
                onboard_model.load_migrations = original_loader

    def test_v1_to_v2_is_accepted_only_through_the_record(self):
        result = self._sync_against(self.v1, self.v2)
        self.assertEqual(result["migrated_contracts"], ["ladder_rack-ceiling-width-v2"])
        self.assertFalse(result["asset_published"])
        with self.assertRaises(onboard_model.OnboardError):
            self._sync_against(self.v1, self.v2, migrations=[])

    def test_unrecorded_or_numeric_changes_are_still_rejected(self):
        other = copy.deepcopy(self.v2)
        other["params"]["width"]["description"] = "Something else entirely"
        with self.assertRaises(onboard_model.OnboardError):
            self._sync_against(self.v1, other)
        numeric = copy.deepcopy(self.v2)
        numeric["params"]["width"]["default"] = 140
        with self.assertRaises(onboard_model.OnboardError):
            self._sync_against(self.v1, numeric)
        both = copy.deepcopy(self.v2)
        both["params"]["width"]["maximum"] = 200
        with self.assertRaises(onboard_model.OnboardError):
            self._sync_against(self.v1, both)

    def test_downgrade_back_to_legacy_wording_is_rejected(self):
        with self.assertRaises(onboard_model.OnboardError):
            self._sync_against(self.v2, self.v1)

    def test_live_registry_equals_current_source_without_migration_pending(self):
        result = onboard_model.sync_source(copy.deepcopy(parameter_system.SOURCE_DOCUMENT))
        self.assertEqual(result["migrated_contracts"], [])

    def test_agent_contract_exposes_version_and_legacy_semantics(self):
        contract = parameter_system.parameter_contract("ladder_rack", "ceiling")
        self.assertEqual(contract["contract_version"], 2)
        self.assertEqual(contract["contract_migrations"][0]["legacy_description"], LEGACY)
        self.assertEqual(contract["source_parameters"]["width"]["default"], 135)
        self.assertNotIn("contract_version", parameter_system.parameter_contract("sofa", "three_seat"))


if __name__ == "__main__":
    unittest.main()
