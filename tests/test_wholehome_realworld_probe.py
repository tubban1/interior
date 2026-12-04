"""Read-only coverage reporting must not conflate geometry with full delivery."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from wholehome_realworld_probe import evaluate
from tests.test_wholehome_realworld_profile import site, rectangle, SHAPES


def record(name, boundary, required=None, origin="synthetic", license="SYNTHETIC"):
    sample = {"case_id": name, "origin": origin, "license": license,
              "site": site(boundary, required)}
    if origin == "real":
        sample["source_url"] = "https://example.org/license-approved-plan"
    return sample


class RealWorldProbeTests(unittest.TestCase):
    def test_stratified_report_never_claims_complete_3d(self):
        examples = [
            record("a", rectangle()),
            record("b", SHAPES["l_shape"][0], ["concave"]),
            record("c", SHAPES["trapezoid"][0], ["non_orthogonal"]),
            record("d", rectangle(), ["curved"]),
        ]
        report = evaluate(examples)
        self.assertEqual(report["geometry_accepted"], 3)
        self.assertEqual(report["geometry_rejected"], 1)
        self.assertEqual(report["shape_histogram_per_storey"]["orthogonal_concave"], 1)
        self.assertEqual(report["complete_editable_3d_projects"], 0)
        self.assertFalse(report["production_approved"])
        self.assertEqual(report["failure_codes"]["REALWORLD_REQUIRED_FEATURE_MISSING"], 1)
        json.dumps(report, allow_nan=False)

    def test_noncommercial_cubicasa_rejected_in_default_flow(self):
        case = record("n", rectangle(), origin="real", license="CC-BY-NC-4.0")
        denied = evaluate([case])
        self.assertEqual(denied["source_valid_records"], 0)
        self.assertEqual(denied["rejected_data_records"], 1)
        research = evaluate([case], research_only=True)
        self.assertEqual(research["geometry_accepted"], 1)
        self.assertFalse(research["commercial_dataset_reuse"])

    def test_real_data_requires_license_and_source_url(self):
        case = record("real_one", rectangle(), origin="real", license="CC-BY-4.0")
        self.assertEqual(evaluate([case])["geometry_accepted"], 1)
        case.pop("source_url")
        self.assertEqual(evaluate([case])["rejected_data_records"], 1)
        case["source_url"] = "https://example.org/valid"
        case["license"] = "UNVERIFIED"
        self.assertEqual(evaluate([case])["rejected_data_records"], 1)

    def test_duplicates_are_not_inflating_coverage(self):
        case = record("duplicate", rectangle())
        result = evaluate([case, copy.deepcopy(case)])
        self.assertEqual(result["geometry_accepted"], 1)
        self.assertEqual(result["failure_codes"]["DUPLICATE_CASE_ID"], 1)
        self.assertEqual(result["rejected_data_records"], 1)


if __name__ == "__main__":
    unittest.main()
