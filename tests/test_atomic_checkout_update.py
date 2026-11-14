"""No real project metadata mutated: isolated transactional update tests."""
from __future__ import annotations
import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tools.production import atomic_checkout_update as tx

class RegistryTransactionTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root=Path(self.t.name)
        (self.root/"cloud").mkdir()

    def test_success_multiple_files_staged_then_committed(self):
        old=self.root/"cloud/original.json"
        new=self.root/"cloud/registry/family.json"
        old.write_text("old")
        tx.apply(self.root,{old:"new",new:'{"form":1}'})
        self.assertEqual(old.read_text(),"new")
        self.assertEqual(new.read_text(),'{"form":1}')
        self.assertFalse((self.root/"cloud"/tx.MARKER).exists())
        with self.assertRaises(ValueError):tx.recover(self.root)

    def test_crash_mid_commit_rolls_back_to_original(self):
        old=self.root/"cloud/original.json"
        new=self.root/"cloud/registry/family.json"
        old.write_text("old")
        calls=0
        replace=os.replace
        def interrupted(src,dst):
            nonlocal calls
            calls+=1
            if calls==2:raise OSError("simulated process interruption")
            return replace(src,dst)
        with patch.object(tx.os,"replace",side_effect=interrupted):
            with self.assertRaisesRegex(OSError,"interruption"):
                tx.apply(self.root,{old:"new",new:'{"form":1}'})
        self.assertEqual(old.read_text(),"old")
        self.assertFalse(new.exists())
        self.assertFalse((self.root/"cloud"/tx.MARKER).exists())

    def test_stale_journal_fails_closed_until_recovered(self):
        file=self.root/"cloud/parameters.json"
        file.write_text("good")
        backup=self.root/"output/onboarding/transactions/txn-manual/backup/parameters.json"
        backup.parent.mkdir(parents=True,exist_ok=True)
        backup.write_text("good")
        file.write_text("half-committed")
        marker=self.root/"cloud"/tx.MARKER
        marker.write_text(json.dumps({
            "schema_version":1,
            "backup":str(backup.parent.parent),
            "files":[{"relative":"parameters.json","original_exists":True}]}))
        with self.assertRaisesRegex(ValueError,"incomplete"):
            tx.apply(self.root,{file:"new"})
        report=tx.recover(self.root)
        self.assertEqual(report["recovered_files"],1)
        self.assertEqual(file.read_text(),"good")

    def test_no_outside_cloud_write(self):
        outside=self.root/"out.json"
        with self.assertRaisesRegex(ValueError,"outside"):
            tx.apply(self.root,{outside:"bad"})
        self.assertFalse(outside.exists())

if __name__=="__main__":unittest.main()
