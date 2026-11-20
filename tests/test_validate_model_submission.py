"""Regression tests for the read-only taskbook preflight/handoff gate."""
import hashlib,json,pathlib,tempfile,unittest,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"/"production"))
from validate_model_submission import check,digest

class GateTest(unittest.TestCase):
    def setUp(self):
        self.context=tempfile.TemporaryDirectory()
        self.addCleanup(self.context.cleanup)
        base=pathlib.Path(self.context.name)
        self.root=base/"repo"
        self.candidate=base/"candidate";self.candidate.mkdir()
        self.registry=self.root/"cloud"/"parameter_registry"/"families"
        self.registry.mkdir(parents=True)
        self.task=base/"INT-A-002.json"
        self.task.write_text(json.dumps({"task_id":"INT-A-002",
            "identity":{"family":"bed_rail","form":"safety"},
            "parameter_contract":{"semantics":{"sleep_width_cm":{},"length_cm":{}}}}),encoding="utf8")
        self._put(self.registry/"bed_rail.json",{"forms":{"decorative":{"generator":"repo:decorative"}}})
    def _put(self,p,data):
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(data),encoding="utf8")
        return p
    def valid_preflight(self):
        self._put(self.registry/"bed_rail.json",{"forms":{"safety":{"generator":"repo:safety","param_keys":["length_cm"]}}})
        item={"version":"1.0","family":"bed_rail","form":"safety","generator":"repo:safety",
            "params":{"length_cm":{"type":"number","description":"length","unit":"cm","default":110,"minimum":70,"maximum":150}},
            "metadata":{"bbox_cm":{"size":[110,10,50]},"mount":"host","clearance_cm":{},"support_surfaces":[],"role":"digital_rail"},
            "layout_rules":[],"thumbnail":"preview.png"}
        itempath=self._put(self.candidate/"item.json",item)
        self._put(self.candidate/"form_preflight_approval.json",{"family":"bed_rail","form":"safety",
            "approved":True,"reviewer":"Independent reviewer","item_json_sha256":digest(itempath)})
        self._put(self.candidate/"parameter_resolution.json",{
            "not_applicable":{"sleep_width_cm":"The rail does not span the bed width in this Form."}})
        self._put(self.candidate/"risk_profile.json",{
            "intended_use":"digital_visualization_only",
            "target_user":"generic adult digital room",
            "compatible_bed_type":"test bed",
            "host_mount_anchor":"bed.frame.siderail",
            "installation_height_cm":35,
            "measured_opening_gaps_cm":[7,8],
            "gap_measurement_evidence":"not_a_real_certificate_test",
            "applicable_requirements_or_not_certified":"Physical protection not certified",
            "reviewer":"Independent reviewer",
            "decision":"APPROVED_FOR_DIGITAL_VISUALIZATION",
            "physical_safety_certified":False})
    def test_missing_form_is_blocking(self):
        report=check(self.task,self.root,self.candidate,"preflight")
        self.assertEqual(report["status"],"BLOCKED")
        self.assertIn("FORM_NOT_REGISTERED",str(report))
    def test_valid_structural_preflight(self):
        self.valid_preflight()
        self.assertEqual(check(self.task,self.root,self.candidate,"preflight")["status"],"PREFLIGHT_OK")
    def test_missing_risk_profile_blocks(self):
        self.valid_preflight()
        (self.candidate/"risk_profile.json").unlink()
        self.assertEqual(check(self.task,self.root,self.candidate,"preflight")["status"],"BLOCKED")
    def test_glb_only_handoff_is_blocking(self):
        self.valid_preflight()
        (self.candidate/"item.glb").write_bytes(b"glTF"+(2).to_bytes(4,"little")+(12).to_bytes(4,"little"))
        report=check(self.task,self.root,self.candidate,"handoff")
        self.assertEqual(report["status"],"BLOCKED")
        self.assertIn("parameter_effect_tests.json",str(report))
    def test_wrong_item_sha_is_blocking(self):
        self.valid_preflight()
        (self.candidate/"item.json").write_text("{}",encoding="utf8")
        report=check(self.task,self.root,self.candidate,"preflight")
        self.assertEqual(report["status"],"BLOCKED")
        self.assertIn("SHA mismatch",str(report))
if __name__=="__main__":unittest.main()
