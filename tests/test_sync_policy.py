"""Safety regression for Interior cross-host Git synchronization."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sync  # noqa: E402


class SyncTests(unittest.TestCase):
    def test_remote_allowlist(self):
        with patch.object(sync, "git") as fake:
            fake.return_value.returncode = 0
            fake.return_value.stdout = "https://github.com/other/interior.git\n"
            with self.assertRaises(sync.SyncError):
                sync.remote_is_expected()

    def test_component_branch_cannot_modify_mcp_or_cloud(self):
        with patch.object(sync, "remote_is_expected", return_value="ok"), \
             patch.object(sync, "ref", return_value="abcd"), \
             patch.object(sync, "git") as fake:
            fake.return_value.stdout = "interior_engine/catalog/items/sofa.py\ncloud/main.py\n"
            with self.assertRaisesRegex(sync.SyncError, "cloud/main.py"):
                sync.ownership_check("origin/main", "win/component-sofa")

    def test_component_branch_allows_only_owned_paths(self):
        with patch.object(sync, "remote_is_expected", return_value="ok"), \
             patch.object(sync, "ref", return_value="abcd"), \
             patch.object(sync, "git") as fake:
            fake.return_value.stdout = "interior_engine/catalog/items/sofa.py\nassets/manifests/families/sofa.v1.json\ntests/test_sofa.py\n"
            result = sync.ownership_check("origin/main", "win/component-sofa")
            self.assertEqual(result["ownership_violations"], 0)

    def test_dirty_main_never_fetches_or_merges(self):
        with patch.object(sync, "remote_is_expected", return_value="ok"), \
             patch.object(sync, "current_branch", return_value="main"), \
             patch.object(sync, "is_clean", return_value=False), \
             patch.object(sync, "git") as fake:
            with self.assertRaisesRegex(sync.SyncError, "Dirty"):
                sync.pull_main()
            fake.assert_not_called()

    def test_feature_branch_cannot_pull_main(self):
        with patch.object(sync, "remote_is_expected", return_value="ok"), \
             patch.object(sync, "current_branch", return_value="win/component-table"), \
             patch.object(sync, "git") as fake:
            with self.assertRaisesRegex(sync.SyncError, "only on local main"):
                sync.pull_main()
            fake.assert_not_called()

    def test_required_layout(self):
        self.assertTrue(sync.layout_check()["ok"])


if __name__ == "__main__":
    unittest.main()
