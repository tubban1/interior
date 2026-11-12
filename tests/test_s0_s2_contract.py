"""S0→S2 taxonomy, runtime-evidence and atomic queue contract; no Blender/AI calls."""
from __future__ import annotations
from contextlib import closing
import json
from pathlib import Path
import tempfile
import time
import unittest

from tools.production import audit_s0_s2 as audit
from tools.production import task_queue_s2 as queue


class S0S2ContractTests(unittest.TestCase):
    def setUp(self):
        (audit.ROOT/"output").mkdir(exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=audit.ROOT/"output")
        self.root=Path(self.tmp.name)
        self.audit_dir=self.root/"audit"
        self.runtime=self.root/"runtime.json"
        snapshot=json.loads((audit.ROOT/"catalog/s0_runtime_source_parameter_snapshot.v1.json").read_text("utf8"))
        self.runtime.write_text(json.dumps({
            "schema_version":1,"source_commit":audit.git("HEAD"),
            "blender_version":snapshot["blender_version"],
            "items_tree_oid":snapshot["items_tree_oid"],
            "registry_blob_oid":snapshot["registry_blob_oid"],
            "form_count":snapshot["form_count"],"family_count":snapshot["family_count"],
            "forms":[{**f,"param_count":len(f["params"])} for f in snapshot["forms"]]
        }),encoding="utf8")
        self.db=self.root/"test_queue.sqlite3"

    def tearDown(self):
        self.tmp.cleanup()

    def plan(self):
        self.assertEqual(audit.audit(self.runtime,self.audit_dir),0)
        return audit.read(self.audit_dir/"02_s2_task_plan.json")

    def test_exact_category_group_family_form_hierarchy(self):
        self.plan()
        s0=audit.read(self.audit_dir/"00_s0_verified.json")
        self.assertTrue(s0["passed"])
        self.assertEqual(s0["counts"],{
            "categories":24,"groups":44,"optional_subcategories":20,
            "canonical_group_nodes_eliminated":24,"families":500,"candidate_forms":1208,
            "ontology_parameters":173,"source_files":15})
        self.assertTrue((self.audit_dir/"00_s0_canonical.v2.json").is_file())
        self.assertTrue(s0["taxonomy_contract_passed"])
        self.assertTrue(s0["S0_taxonomy_form_inventory_signed"])
        self.assertFalse(s0["form_specific_numeric_bounds_completed"])
        self.assertEqual(sum(len(x["groups"]) for x in s0["hierarchy"]),44)
        self.assertTrue(s0["crosschecks"]["family_form_bijection"])

    def test_roadmap_distinguishes_runtime_baseline_and_proposal(self):
        self.plan()
        s1=audit.read(self.audit_dir/"01_s1_runtime_gap.json")
        self.assertEqual(s1["counts"],{
            "registered_verified":3,"ready_for_authoring":10,
            "blocked_space_contract":18,"deferred_future":6})
        self.assertEqual(s1["roadmap_outside_baseline"],28)
        self.assertEqual(len(s1["jobs"]),37)
        self.assertEqual(len(set(x["task_id"] for x in s1["jobs"])),37)

    def test_runtime_wrong_source_tree_is_rejected(self):
        data=audit.read(self.runtime)
        data["items_tree_oid"]="0"*40
        self.runtime.write_text(json.dumps(data),encoding="utf8")
        with self.assertRaisesRegex(ValueError,"source tree mismatch"):
            self.plan()

    def test_seed_idempotent_and_37_tasks_stable(self):
        plan=self.plan()
        with closing(queue.connect(self.db)) as conn:
            first=queue.seed(conn,plan)
            second=queue.seed(conn,plan)
            self.assertEqual(first["seeded"],37)
            self.assertEqual(second["seeded"],0)
            self.assertEqual(second["unchanged"],37)
            self.assertEqual(first["queue_counts"],{
                "registered":3,"ready":10,"blocked_space":18,"future":6})
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM events").fetchone()[0],37)

    def test_claim_lease_release_stale_token_and_reclaim(self):
        plan=self.plan()
        with closing(queue.connect(self.db)) as conn:
            queue.seed(conn,plan)
            lease=queue.claim(conn,"ChatGPT:author","IR-021",ttl=120)
            self.assertEqual(lease["task_id"],"IR-021")
            with self.assertRaisesRegex(ValueError,"active lease"):
                queue.claim(conn,"ChatGPT:author2","IR-021",ttl=120)
            with self.assertRaisesRegex(ValueError,"Invalid/obsolete"):
                queue.transition(conn,"release","IR-021","invalid","ChatGPT:author",receipt="mistake")
            queue.transition(conn,"renew","IR-021",lease["lease_token"],"ChatGPT:author",seconds=120)
            conn.execute("UPDATE tasks SET lease_until=? WHERE task_id=?",(time.time()-1,"IR-021"))
            replacement=queue.claim(conn,"ChatGPT:other","IR-021",ttl=120)
            self.assertNotEqual(replacement["lease_token"],lease["lease_token"])
            with self.assertRaisesRegex(ValueError,"Invalid/obsolete"):
                queue.transition(conn,"release","IR-021",lease["lease_token"],"ChatGPT:author",receipt="old")
            released=queue.transition(conn,"release","IR-021",replacement["lease_token"],"ChatGPT:other",receipt="not_started")
            self.assertEqual(released["status"],"ready")
            self.assertEqual(queue.status(conn)["counts"]["ready"],10)

    def test_cannot_claim_blocked_registered_or_future(self):
        plan=self.plan()
        with closing(queue.connect(self.db)) as conn:
            queue.seed(conn,plan)
            for tid in ("IR-019","IR-032","IR-054"):
                with self.subTest(tid=tid):
                    with self.assertRaisesRegex(ValueError,"not ready"):
                        queue.claim(conn,"ChatGPT:author",tid)

    def test_handoff_receipt_requires_lease_and_does_not_claim_AI_execution(self):
        plan=self.plan()
        with closing(queue.connect(self.db)) as conn:
            queue.seed(conn,plan)
            t=queue.claim(conn,"ChatGPT:author","IR-022")
            with self.assertRaises(ValueError):
                queue.transition(conn,"handoff","IR-022",t["lease_token"],"ChatGPT:author",receipt={})
            r=queue.transition(conn,"handoff","IR-022",t["lease_token"],"ChatGPT:author",
                               receipt={"source_branch":"win/task-IR-022","task_document":"prompts/IR-022.md"})
            self.assertEqual(r["status"],"handed_off")
            self.assertFalse(r["AI_started"])
            with self.assertRaisesRegex(ValueError,"not ready"):
                queue.claim(conn,"ChatGPT:author","IR-022")

    def test_seed_refuses_to_overwrite_inflight_work(self):
        plan=self.plan()
        with closing(queue.connect(self.db)) as conn:
            queue.seed(conn,plan)
            queue.claim(conn,"ChatGPT:author","IR-021")
            other=json.loads(json.dumps(plan))
            for row in other["tasks"]:
                if row["task_id"]=="IR-021":row["status"]="blocked_space_contract"
            with self.assertRaisesRegex(ValueError,"active/handed-off"):
                queue.seed(conn,other)
            self.assertEqual(queue.status(conn)["counts"]["leased"],1)

if __name__=="__main__":
    unittest.main()
