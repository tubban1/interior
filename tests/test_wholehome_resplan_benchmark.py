"""Offline, archived-vector benchmark ingestion must be auditable and safe."""
from __future__ import annotations

import io
import math
import pathlib
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

from shapely.geometry import Polygon, MultiPolygon

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome.curved_geometry import CurveError
from wholehome.realworld_profile import audit
from wholehome_resplan_benchmark import (
    ARCHIVE_SHA256, RestrictedResPlanUnpickler, load_verified, site_from_plan,
)


class ResPlanSourceBoundaryTests(unittest.TestCase):
    def test_provenanced_net_area_is_preserved_as_concept_not_measured_facade(self):
        plan = {
            "inner": Polygon([(3, 10), (203, 10), (203, 130), (3, 130)]),
            "net_area": 78.5,
            "area": 100.0,
        }
        site, basis, digest, removed = site_from_plan(plan)
        self.assertEqual(removed, 0)
        self.assertEqual(basis, "net_area")
        self.assertEqual(site["storeys"][0]["envelope"]["coordinate_basis"], "concept")
        outcome = audit(site)
        self.assertAlmostEqual(outcome["totals"]["floor_area_m2"], 78.5, places=3)
        self.assertFalse(outcome["full_3d_complete"])
        self.assertFalse(outcome["release_approved"])
        self.assertEqual(len(digest), 64)

    def test_total_area_fallback_is_explicitly_unverified_proxy(self):
        plan = {
            "inner": Polygon([(0, 0), (180, 0), (180, 100), (0, 100)]),
            "net_area": 0,
            "area": 102.5,
        }
        site, basis, _, removed = site_from_plan(plan)
        self.assertEqual(removed, 0)
        self.assertEqual(basis, "gross_area_proxy_not_measured_net")
        self.assertAlmostEqual(audit(site)["totals"]["floor_area_m2"], 102.5, places=3)

    def test_duplicate_raster_vertex_ignored_with_explicit_cleanup_proof(self):
        plan = {
            "inner": Polygon([(0, 0), (100, 0), (100, 0.00001),
                              (100, 100), (0, 100)]),
            "net_area": 100.0,
        }
        site, basis, digest, removed = site_from_plan(plan)
        self.assertEqual(basis, "net_area")
        self.assertEqual(removed, 1)
        self.assertEqual(len(site["storeys"][0]["envelope"]["segments"]), 4)
        self.assertAlmostEqual(audit(site)["totals"]["floor_area_m2"], 100, places=3)

    def test_multi_component_plan_is_rejected_not_cropped(self):
        polygons = [
            Polygon([(0, 0), (100, 0), (100, 100), (0, 100)]),
            Polygon([(200, 0), (250, 0), (250, 50), (200, 50)]),
        ]
        with self.assertRaisesRegex(ValueError, "MULTIPOLYGON_OUTLINE"):
            site_from_plan({"inner": MultiPolygon(polygons), "net_area": 80})

    def test_unknown_inner_hole_must_not_be_called_a_courtyard(self):
        with self.assertRaisesRegex(ValueError, "VOID_SEMANTICS_UNKNOWN"):
            site_from_plan({
                "inner": Polygon(
                    [(0, 0), (200, 0), (200, 200), (0, 200)],
                    [[(50, 50), (150, 50), (150, 150), (50, 150)]],
                ),
                "net_area": 60,
            })

    def test_missing_metric_area_has_no_invented_scale(self):
        g = Polygon([(0, 0), (100, 0), (100, 100), (0, 100)])
        with self.assertRaisesRegex(ValueError, "NO_RELIABLE_METRIC_AREA"):
            site_from_plan({"inner": g, "net_area": 0, "area": 0})

    def test_unverified_or_changed_pickle_zip_is_rejected_before_load(self):
        with tempfile.TemporaryDirectory() as d:
            fake = pathlib.Path(d) / "fake.zip"
            with zipfile.ZipFile(fake, "w") as out:
                out.writestr("ResPlan.pkl", b"cos\nsystem\n(S'echo unsafe'\ntR.")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_verified(fake)

    def test_untrusted_pickle_global_has_no_import_escape(self):
        import pickle
        class RestrictedError(pickle.UnpicklingError):
            pass
        malicious = b"cos\nsystem\n(S'echo unsafe'\ntR."
        with self.assertRaises(ValueError):
            RestrictedResPlanUnpickler(io.BytesIO(malicious)).load()


if __name__ == "__main__":
    unittest.main()
