"""The signed 88 S0 source modules must not be erased or changed by S3 growth."""
import unittest
from pathlib import Path
from tools.production.s0_source_extensions import verify_additive_tree
from tools.production.s1_prioritize import ROOT, read, git


class FrozenS0AdditiveSourceTests(unittest.TestCase):
    def test_signed_baseline_identical_while_s3_modules_added(self):
        signed=read(ROOT/"catalog/s0_runtime_source_parameter_snapshot.v1.json")
        result=verify_additive_tree(ROOT,signed["items_tree_oid"],
                                    git("HEAD:interior_engine/catalog/items"))
        self.assertTrue(result["signed_source_unchanged"])
        self.assertGreaterEqual(result["current_files"],result["signed_files"])

    def test_invalid_oid_rejected(self):
        with self.assertRaisesRegex(ValueError,"source tree mismatch"):
            verify_additive_tree(ROOT,"0"*40,git("HEAD:interior_engine/catalog/items"))
