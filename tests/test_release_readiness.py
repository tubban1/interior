"""Machine QA never silently promotes a candidate to published."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"/"component_factory"))
from release_readiness import audit


class ReleaseReadinessTests(unittest.TestCase):
    def test_unreviewed_machine_pass_remains_unpublished(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            run=root/"runs"/"pass"
            run.mkdir(parents=True)
            (run/"build.json").write_text(json.dumps({"status":"done"}))
            (run/"inspection.json").write_text(json.dumps({
                "ok":True,"family":"table","form":"round",
                "file_sha256":"a"*64,"source_commit":"abc"}))
            (run/"import_check.json").write_text(json.dumps({"ok":True}))
            result=audit(root/"runs",root/"library",root/"manifest.json")
            self.assertEqual(result["stage_counts"],{"visual_review_required":1})
            self.assertEqual(result["published_manifest_entries"],0)
            self.assertEqual(len(result["review_queue"]),1)

    def test_malformed_review_cannot_promote(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            run=root/"runs"/"only"
            run.mkdir(parents=True)
            for name,body in (
                ("build.json",{"status":"done"}),
                ("inspection.json",{"ok":True,"family":"chair","form":"wood",
                                    "file_sha256":"b"*64}),
                ("import_check.json",{"ok":True}),
                ("review.json",{"approved":True,"source_glb_sha256":"b"*64,
                                "reviewer":"agent:fake",
                                "qa":dict.fromkeys(("geometry","dimensions",
                                                   "materials","visual","studio","rights"),True),
                                "rights":{"approved":True}}),
            ):
                (run/name).write_text(json.dumps(body))
            result=audit(root/"runs",root/"lib",root/"manifest.json")
            self.assertEqual(result["stage_counts"],{"review_not_approved":1})

if __name__=="__main__":
    unittest.main()
