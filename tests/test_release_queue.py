import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/production"))
import release_queue as rq  # noqa: E402

COMMIT = "a" * 40


def fake_pack(base: Path, family="vase", form="bud", body=b"glTF" + b"\0" * 60):
    d = base / f"{family}__{form}"
    d.mkdir(parents=True)
    (d / "asset.glb").write_bytes(body)
    (d / "stage3.packet.json").write_text(json.dumps({
        "stage": 3, "result": "ready", "task_id": f"family:{family}/form:{form}",
        "source_commit": COMMIT}), encoding="utf-8")
    (d / "rights_verified.json").write_text("{}", encoding="utf-8")
    (d / "reviewed_image.png").write_bytes(b"\x89PNG")
    return d


def fake_stage(packet, glb, *, family, form, version, rights_path, out, dry_run=True, upload=None, download=None):
    digest = rq.sha_file(glb)
    key = f"interior/{family}/{form}/{version}/{digest}.glb"
    res = {"glb_sha256": digest, "key": key}
    if not dry_run:
        url = upload(glb, key) if upload else "https://host.example/" + key
        res.update({"staged_url": url, "remote_sha256": digest})
        Path(out).write_text("{}", encoding="utf-8")
    return res


class ReleaseQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.packs = [fake_pack(self.base / "p", "vase", "bud"), fake_pack(self.base / "p", "rug", "round")]
        self.bundle = self.base / "b.zip"
        self.queue = self.base / "20261117-test.json"
        self.made = rq.make(self.packs, tag="release-queue-20261117-test", out_bundle=self.bundle, out_queue=self.queue, stage_fn=fake_stage)

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, work="w", **kw):
        return rq.verify(self.queue, self.bundle, self.base / work, stage_fn=fake_stage,
                         on_main=kw.pop("on_main", lambda c: True), **kw)

    def test_make_is_deterministic_and_verifies(self):
        bundle2, queue2 = self.base / "b2.zip", self.base / "q2.json"
        rq.make(self.packs, tag="release-queue-20261117-test", out_bundle=bundle2, out_queue=queue2, stage_fn=fake_stage)
        self.assertEqual(rq.sha_file(bundle2), rq.sha_file(self.bundle))
        self.assertEqual(json.loads(queue2.read_text())["items"], json.loads(self.queue.read_text())["items"])
        r = self.verify()
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["queue_sha256"], self.made["queue_sha256"])

    def test_queue_and_bundle_are_immutable(self):
        with self.assertRaises(rq.QueueRejected):
            rq.make(self.packs, tag="release-queue-20261117-test", out_bundle=self.bundle, out_queue=self.base / "x.json", stage_fn=fake_stage)

    def test_rejects_substituted_bundle(self):
        with zipfile.ZipFile(self.bundle, "a") as z:
            z.writestr("vase__bud/extra.json", "{}")
        with self.assertRaisesRegex(rq.QueueRejected, "differ from the owner-approved"):
            self.verify()

    def test_rejects_glb_substitution_even_with_rebound_bundle_hash(self):
        q = json.loads(self.queue.read_text(encoding="utf-8"))
        evil = self.base / "evil.zip"
        with zipfile.ZipFile(self.bundle) as src, zipfile.ZipFile(evil, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if info.filename == "vase__bud/asset.glb":
                    data = b"glTF" + b"\1" * 60
                dst.writestr(info, data)
        q["bundle_sha256"], q["bundle_bytes"] = rq.sha_file(evil), evil.stat().st_size
        self.queue.write_text(json.dumps(q), encoding="utf-8")
        self.bundle = evil
        with self.assertRaisesRegex(rq.QueueRejected, "GLB differs"):
            self.verify()

    def test_rejects_path_traversal_member(self):
        q = json.loads(self.queue.read_text(encoding="utf-8"))
        evil = self.base / "trav.zip"
        with zipfile.ZipFile(evil, "w") as z:
            z.writestr("vase__bud/../../escape.json", "{}")
        q["bundle_sha256"], q["bundle_bytes"] = rq.sha_file(evil), evil.stat().st_size
        self.queue.write_text(json.dumps(q), encoding="utf-8")
        self.bundle = evil
        with self.assertRaisesRegex(rq.QueueRejected, "Unsafe bundle member"):
            self.verify()
        self.assertFalse((self.base / "escape.json").exists())

    def test_rejects_compressed_members(self):
        q = json.loads(self.queue.read_text(encoding="utf-8"))
        evil = self.base / "deflate.zip"
        with zipfile.ZipFile(evil, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("vase__bud/asset.glb", b"glTF" + b"\0" * 60)
        q["bundle_sha256"], q["bundle_bytes"] = rq.sha_file(evil), evil.stat().st_size
        self.queue.write_text(json.dumps(q), encoding="utf-8")
        self.bundle = evil
        with self.assertRaisesRegex(rq.QueueRejected, "stored"):
            self.verify()

    def test_rejects_source_not_on_main(self):
        with self.assertRaisesRegex(rq.QueueRejected, "not on main"):
            self.verify(on_main=lambda c: False)

    def test_rejects_unsafe_family_and_duplicates(self):
        q = json.loads(self.queue.read_text(encoding="utf-8"))
        q["items"][0]["family"] = "../x"
        with self.assertRaises(rq.QueueRejected):
            rq.validate_queue(q)
        q = json.loads(self.queue.read_text(encoding="utf-8"))
        q["items"].append(dict(q["items"][0]))
        q["count"] = 3
        with self.assertRaisesRegex(rq.QueueRejected, "Duplicate"):
            rq.validate_queue(q)

    def test_upload_reconciles_existing_and_refuses_conflicts(self):
        self.verify()
        digests = {it["folder"]: it["glb_sha256"] for it in json.loads(self.queue.read_text())["items"]}
        seen = []

        def fetch(url):
            seen.append(url)
            return digests["rug__round"] if "/rug/round/" in url else None

        s = rq.upload(self.queue, self.base / "w", self.base / "r", stage_fn=fake_stage, fetch=fetch)
        modes = {i["folder"]: i["mode"] for i in s["items"]}
        self.assertEqual(modes, {"rug__round": "reconciled_existing", "vase__bud": "uploaded"})
        self.assertEqual(s["state"], "staged_not_published")
        self.assertTrue(all(re.match(r"^https://[a-z0-9.-]+/interior/", u) for u in seen))
        with self.assertRaisesRegex(rq.QueueRejected, "different bytes"):
            rq.upload(self.queue, self.base / "w", self.base / "r2", stage_fn=fake_stage, fetch=lambda u: "b" * 64)

    def test_queue_id_bound_to_file_name(self):
        other = self.base / "20261118-other.json"
        other.write_bytes(self.queue.read_bytes())
        with self.assertRaisesRegex(rq.QueueRejected, "file name"):
            rq.load_bound_queue(other)

    def test_revoked_and_consumed_queues_refused(self):
        rev = self.base / "revoked.json"
        rev.write_text(json.dumps({"queue_ids": ["20261117-test"]}), encoding="utf-8")
        with self.assertRaisesRegex(rq.QueueRejected, "revoked"):
            self.verify()
        sha = json.loads(self.queue.read_text())["items"][0]["glb_sha256"]
        rev.write_text(json.dumps({"glb_sha256": [sha]}), encoding="utf-8")
        with self.assertRaisesRegex(rq.QueueRejected, "revoked GLB"):
            self.verify(work="w2")
        rev.unlink()
        (self.base / "receipts").mkdir()
        (self.base / "receipts" / "20261117-test.json").write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(rq.QueueRejected, "consumed"):
            self.verify(work="w3")

    def test_make_runs_real_ready_checks(self):
        def refuse(*a, **k):
            raise ValueError("Stage-3 Ready receipt required before staging")
        with self.assertRaisesRegex(ValueError, "Stage-3 Ready"):
            rq.make(self.packs, tag="release-queue-20261117-t2", out_bundle=self.base / "b3.zip",
                    out_queue=self.base / "20261117-t2.json", stage_fn=refuse)
    def test_read_after_write_retries_until_visible(self):
        calls = []

        def fetch(url):
            calls.append(url)
            return None if len(calls) < 3 else "c" * 64

        self.assertEqual(rq.remote_sha_after_write("https://h/x.glb", fetch=fetch, wait=lambda n: None), "c" * 64)
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(set(calls)), 3)  # fresh cache-busting query each time
        with self.assertRaisesRegex(rq.QueueRejected, "still missing"):
            rq.remote_sha_after_write("https://h/y.glb", fetch=lambda u: None, attempts=2, wait=lambda n: None)

class WorkflowContractTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / ".github/workflows/interior-blob-release.yml").read_text(encoding="utf-8")

    def test_only_manual_dispatch_and_main(self):
        self.assertIn("workflow_dispatch:", self.text)
        for trigger in ("pull_request", "push:", "schedule:", "workflow_run", "repository_dispatch"):
            self.assertNotIn(trigger, self.text)
        self.assertEqual(self.text.count("if: github.ref == 'refs/heads/main'"), 2)

    def test_least_privilege_and_pinned_actions(self):
        self.assertIn("permissions: {}", self.text)
        self.assertIsNone(re.search(r":\s*write\b", self.text))
        self.assertEqual(re.findall(r"contents:\s*(\w+)", self.text), ["read", "read"])
        for use in re.findall(r"uses:\s*(\S+)", self.text):
            self.assertRegex(use, r"@[0-9a-f]{40}$")
        self.assertIn("persist-credentials: false", self.text)
        self.assertIn("cancel-in-progress: false", self.text)

    def test_secret_scoped_to_single_upload_step(self):
        self.assertEqual(self.text.count("secrets."), 1)
        self.assertIn("environment: interior-blob-release", self.text)
        upload_job = self.text.split("\n  upload:", 1)[1]
        self.assertIn("secrets.INTERIOR_BLOB_RW_TOKEN", upload_job)

    def test_inputs_never_interpolated_into_shell(self):
        for block in re.findall(r"run: \|\n((?:\s{10}.*\n)+)", self.text):
            self.assertNotIn("${{", block)


if __name__ == "__main__":
    unittest.main()
