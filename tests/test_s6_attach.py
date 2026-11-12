"""S6 artifact handoff tests; no browser launches, uploads, staging or approvals."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from tools.production.s6_attach import attach

RUN="night-candle-taper-test-a1"
SHA="a"*64

def save(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value),encoding="utf8")

class TestS6Import(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.queue=self.root/"04_visual_browser_queue.json"
        self.reports=self.root/"reports"
        self.reports.mkdir()
        self.out=self.root/"out"
        save(self.queue,{"batch_id":"testbatch","status":"pending_not_dispatched",
                         "tasks":[{"task_id":"testbatch:t1","run_id":RUN,"glb_sha256":SHA}]})
    def tearDown(self):
        self.tmp.cleanup()
    def evidence(self,wrong_sha=False,missing=None):
        screenshots=[]
        for view in ("front","side","top"):
            f=self.reports/(RUN+"-"+view+".png")
            if missing!=view:f.write_bytes(b"\x89PNG\r\n\x1a\n"+(view.encode("ascii")*1024))
            screenshots.append({"view":view,"path":"/foreign/Mac/"+f.name,
                "sha256":hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else "0"*64})
        save(self.reports/(RUN+"-browser.v1.json"),{
            "schema_version":1,"stage":"S6_browser","run_id":RUN,
            "glb_sha256":"b"*64 if wrong_sha else SHA,
            "browser_pass":True,"visual_approved":False,"human_approved":False,
            "published":False,"screenshots":screenshots})
    def test_valid_artifact_import_still_requires_visual(self):
        self.evidence()
        res=attach(self.queue,self.reports,self.out)
        self.assertEqual(res["counts"],{"browser_technical_pass":1})
        self.assertEqual(res["human_visual_approvals"],0)
        self.assertFalse(res["items"][0]["S8_approved"])
        self.assertTrue((self.out/"07_browser_technical.json").is_file())
    def test_missing_report_blocks(self):
        res=attach(self.queue,self.reports,self.out)
        self.assertEqual(res["counts"],{"browser_blocked":1})
    def test_wrong_source_sha_blocks(self):
        self.evidence(wrong_sha=True)
        res=attach(self.queue,self.reports,self.out)
        self.assertIn("source_run_or_GLBSHA_mismatch",res["items"][0]["blockers"])
    def test_missing_screenshot_blocks(self):
        self.evidence(missing="top")
        res=attach(self.queue,self.reports,self.out)
        self.assertIn("screenshot_missing_top",res["items"][0]["blockers"])
    def test_screenshot_tamper_blocks(self):
        self.evidence()
        f=self.reports/(RUN+"-side.png")
        f.write_bytes(f.read_bytes()+b"modified")
        res=attach(self.queue,self.reports,self.out)
        self.assertIn("screenshot_sha_mismatch_side",res["items"][0]["blockers"])

if __name__=="__main__": unittest.main()
