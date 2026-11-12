"""Ensure capability is checked inside store read/write/delete transactions."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock,patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cloud"))
import anonymous_access
import store
from engine import CloudError

HANDLE="imd_"+"0"*32


class TestAnonymousStoreAuthorization(unittest.TestCase):
    def setUp(self):
        self.key=anonymous_access.issue_key()
        self.row={
            "handle":HANDLE,
            "owner_id":"anonymous:"+anonymous_access.digest(self.key),
            "title":"Private room",
            "data":{"space":{},"items":[]},
            "layout":{},"solution":{"items":[]},"validation":{},
            "version":1, "history":[],
            "created_at":datetime.now(timezone.utc),
            "updated_at":datetime.now(timezone.utc),
            "expires_at":datetime.now(timezone.utc),
        }
        self.cur=Mock()
        self.conn=Mock()
        self.conn.cursor.return_value.__enter__=Mock(return_value=self.cur)
        self.conn.cursor.return_value.__exit__=Mock(return_value=False)

        @contextmanager
        def db():
            yield self.conn

        p1=patch.object(store,"db_connection",db)
        p2=patch.object(store,"_lookup",return_value=self.row)
        self.lookup=p2.start()
        p1.start()
        self.addCleanup(p2.stop)
        self.addCleanup(p1.stop)

    def test_anonymous_read_does_not_expose_digest(self):
        public=store.get_for_anonymous(HANDLE,self.key)
        self.assertEqual(public["handle"],HANDLE)
        self.assertNotIn("anonymous_key_digest",public)
        self.lookup.assert_called_once_with(self.cur,HANDLE,lock=False)

    def test_wrong_key_prevents_mutate_before_any_sql_write(self):
        with self.assertRaises(CloudError) as cm:
            store.mutate_anonymous(HANDLE,anonymous_access.issue_key(),
                                   lambda _: self.fail("transform must not run"),
                                   expected_revision=1)
        self.assertEqual(cm.exception.code,"DESIGN_ACCESS_DENIED")
        self.lookup.assert_called_once_with(self.cur,HANDLE,lock=True)
        self.cur.execute.assert_not_called()
        self.conn.commit.assert_not_called()

    def test_wrong_key_prevents_delete_before_any_sql_write(self):
        with self.assertRaises(CloudError) as cm:
            store.delete_anonymous(HANDLE,anonymous_access.issue_key())
        self.assertEqual(cm.exception.code,"DESIGN_ACCESS_DENIED")
        self.lookup.assert_called_once_with(self.cur,HANDLE,lock=True)
        self.cur.execute.assert_not_called()
        self.conn.commit.assert_not_called()

    def test_existing_neon_schema_insert_has_no_new_column(self):
        """Regression: production owner-bound drafts lack anonymous_key_digest."""
        from unittest.mock import patch
        import os
        self.cur.fetchone.side_effect=[{"count":0},self.row]
        with patch.dict(os.environ,{"INTERIOR_DESIGN_EVENTS_ENABLED":"0"}):
            result=store.create(
                "test-oauth-user",
                self.row["data"],
                {"layout":self.row["layout"],
                 "solution":self.row["solution"],
                 "validation":self.row["validation"]},
                title="Schema-compatible room")
        self.assertEqual(result["handle"],HANDLE)
        inserts=[c.args[0] for c in self.cur.execute.call_args_list
                 if "INSERT INTO drafts" in c.args[0]]
        self.assertEqual(len(inserts),1)
        self.assertNotIn("anonymous_key_digest",inserts[0])
        self.assertIn("owner_id",inserts[0])
        self.conn.commit.assert_called_once()

    def test_anonymous_key_yields_stable_private_owner(self):
        other=anonymous_access.issue_key()
        self.assertEqual(
            store._anonymous_owner(self.key),
            "anonymous:"+anonymous_access.digest(self.key))
        self.assertNotEqual(store._anonymous_owner(self.key),store._anonymous_owner(other))
        self.assertNotIn(self.key,store._anonymous_owner(self.key))

    def test_oauth_draft_cannot_be_read_with_anonymous_key(self):
        self.row["owner_id"]="existing-oauth-account"
        with self.assertRaises(CloudError) as cm:
            store.get_for_anonymous(HANDLE,self.key)
        self.assertEqual(cm.exception.code,"DESIGN_ACCESS_DENIED")


if __name__=="__main__":
    unittest.main()
