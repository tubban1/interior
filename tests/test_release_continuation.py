"""Fail-closed Stage-5 advancement tests; synthetic data, never actual GLB approval."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.production import release_continuation as cont


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)
        self.src = self.root / "ready"
        self.folder = self.src / "books__stack"
        self.folder.mkdir(parents=True)
        self.sha = "a" * 64
        self.commit = "b" * 40
        self.packet = {"task_id": "family:books/form:stack",
                       "source_commit": self.commit, "stage": 3, "result": "ready"}
        (self.folder / "stage3.packet.json").write_text("{}", encoding="utf-8")
        (self.folder / "asset.glb").write_bytes(b"synthetic, not a valid glTF")
        self.rights = self.folder / "rights_verified_stage4.json"
        self.rights.write_text("{}", encoding="utf-8")
        self.details = {"key": "interior/books/stack/1.0.0/" + self.sha + ".glb",
                        "glb_sha256": self.sha}
        self.pkg = patch.object(cont.stage_blob, "check_ready", return_value=(self.packet, self.sha))
        self.stage = patch.object(cont.stage_blob, "stage", return_value=self.details)
        self.pkg.start()
        self.staged = self.stage.start()
        self.addCleanup(self.pkg.stop)
        self.addCleanup(self.stage.stop)

    def test_empty_unsigned_packet_is_not_ready(self):
        (self.folder / "stage3.packet.json").unlink()
        x = cont.inspect_one(self.folder, {}, repo=self.root)
        self.assertEqual(x["status"], "no_signed_ready_packet")
        self.assertFalse(self.staged.called)

    def test_ready_is_automatically_stageable_not_published(self):
        x = cont.inspect_one(self.folder, {}, repo=self.root)
        self.assertEqual(x["status"], "ready_to_stage")
        self.assertNotEqual(x["status"], "published_manifest")
        self.assertEqual(self.staged.call_count, 1)
        self.assertTrue(self.staged.call_args.kwargs["dry_run"])

    def test_missing_platform_credentials_never_uploads(self):
        with patch.dict(os.environ, {}, clear=True):
            x = cont.inspect_one(self.folder, {}, repo=self.root, upload=True)
        self.assertEqual(x["status"], "waiting_runtime_blob_credentials")
        self.assertEqual(self.staged.call_count, 1)
        self.assertTrue(self.staged.call_args.kwargs["dry_run"])

    def test_missing_license_attestation_cannot_stage(self):
        self.rights.unlink()
        x = cont.inspect_one(self.folder, {}, repo=self.root, upload=True)
        self.assertEqual(x["status"], "waiting_rights_evidence")
        self.assertFalse(self.staged.called)

    def test_existing_published_different_sha_requires_explicit_version(self):
        x = cont.inspect_one(self.folder, {("books", "stack"): {"glb_sha256": "0" * 64}}, repo=self.root)
        self.assertEqual(x["status"], "blocked_existing_form_version")
        self.assertFalse(self.staged.called)

    def test_staged_without_browser_cannot_claim_published(self):
        staged_path = self.folder / "stage4_staging_receipt.json"
        staged_path.write_text(json.dumps({
            "network_called": True, "state": "staging_only_not_published",
            "glb_sha256": self.sha, "remote_sha256": self.sha,
            "key": self.details["key"], "source_commit": self.commit,
            "staged_url": "https://test.public.blob.vercel-storage.com/" + self.details["key"]
        }), encoding="utf-8")
        x = cont.inspect_one(self.folder, {}, repo=self.root)
        self.assertEqual(x["status"], "staged_awaiting_browser_and_admission")
        self.assertNotIn("remote_verified_now", x)

    def test_run_is_readonly_and_separates_live_count(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"assets": [{"family": "table", "form": "rect",
            "reviewed": True, "public_url": "https://example.com/a.glb"}]}))
        x = cont.run(self.src, manifest, repo=self.root)
        self.assertEqual(x["manifest_published_count"], 1)
        self.assertEqual(x["status_counts"], {"ready_to_stage": 1})
        self.assertFalse(x["published_count_verified_live"])


if __name__ == "__main__":
    unittest.main()
