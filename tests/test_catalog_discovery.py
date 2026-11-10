"""Cross-platform unit tests for the pure Python catalog discovery contract."""
import copy
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcp"))
from interior_mcp.discovery import (  # noqa: E402
    MAX_PAGE_SIZE, DiscoveryError, browse_catalog_index, catalog_revision,
)


def make_index(n=105):
    return {
        "schemaVersion": 1,
        "families": ["chair", "table", "sofa"],
        "items": [
            {
                "family": ["chair", "table", "sofa"][i % 3],
                "form": "variant_%04d" % i,
                "metadata": {"description": "Parametric furniture model", "tags": ["indoor"]},
                "dimension_parameters": {
                    "width": {"default": 40 + i, "minimum": 10, "maximum": 400},
                    "depth": {"default": 55},
                },
                "params": {"secret_generator_detail": {"default": "do-not-leak"}},
            }
            for i in range(n)
        ],
    }


class DiscoveryTests(unittest.TestCase):
    def test_family_summary_is_compact(self):
        result = browse_catalog_index(make_index())
        self.assertEqual(result["total"], 3)
        self.assertEqual([x["family"] for x in result["items"]], ["chair", "sofa", "table"])
        self.assertTrue(all(x["forms"] == 35 for x in result["items"]))
        self.assertIsNone(result["next_cursor"])

    def test_pages_cover_all_once_in_deterministic_order(self):
        index = make_index()
        first = browse_catalog_index(index, view="forms", limit=12)
        result1 = []
        cursor = None
        while True:
            result = browse_catalog_index(index, view="forms", limit=12, cursor=cursor)
            result1.extend((r["family"], r["form"]) for r in result["items"])
            cursor = result["next_cursor"]
            if not cursor:
                break
        self.assertEqual(len(result1), 105)
        self.assertEqual(len(set(result1)), 105)
        self.assertEqual(result1, sorted(result1))
        self.assertEqual(first["items"], browse_catalog_index(index, view="forms", limit=12)["items"])

    def test_filters_and_cursor_binding(self):
        index = make_index()
        result = browse_catalog_index(index, view="forms", family="chair", limit=1)
        self.assertEqual(result["total"], 35)
        self.assertEqual(result["items"][0]["family"], "chair")
        self.assertEqual(browse_catalog_index(index, view="forms", query="variant_0002")["total"], 1)
        with self.assertRaises(DiscoveryError) as ctx:
            browse_catalog_index(index, view="forms", family="table", cursor=result["next_cursor"])
        self.assertEqual(ctx.exception.code, "STALE_CURSOR")
        with self.assertRaises(DiscoveryError) as ctx:
            browse_catalog_index({**index, "changed": True}, view="forms", family="chair", cursor=result["next_cursor"])
        self.assertEqual(ctx.exception.code, "STALE_CURSOR")

    def test_small_response_and_no_schema_or_index_mutation(self):
        index = make_index(1000)
        before = copy.deepcopy(index)
        result = browse_catalog_index(index, view="forms")
        self.assertLessEqual(len(result["items"]), 12)
        self.assertNotIn("secret_generator_detail", str(result))
        self.assertLess(len(str(result)), 5000)
        self.assertEqual(index, before)
        self.assertEqual(result["catalog_revision"], catalog_revision(index))

    def test_invalid_inputs_fail_closed(self):
        index = make_index()
        for kwargs in (
            {"limit": 0}, {"limit": MAX_PAGE_SIZE + 1}, {"limit": True},
            {"query": "x" * 121}, {"view": "everything"}, {"family": "unknown"},
            {"view": "forms", "cursor": "not-base64$$"},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(DiscoveryError):
                    browse_catalog_index(index, **kwargs)


if __name__ == "__main__":
    unittest.main()
