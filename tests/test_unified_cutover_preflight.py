"""Strict cutover inventory and no-secret-output tests; no live database."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import unified_cutover_preflight as pf

class CutoverPreflight(unittest.TestCase):
    def test_active_old_drafts_block_removal_of_old_tools(self):
        r=pf.assess(set(pf.REQUIRED),37,10)
        self.assertFalse(r["eligible_for_legacy_tool_retirement"])
        self.assertIn("ACTIVE_LEGACY_DRAFTS_NEED_MIGRATION_OR_EXPIRY",r["blockers"])
        self.assertEqual(r["active_legacy_drafts"],37)
    def test_all_required_tables_no_legacy_active_is_only_db_gate(self):
        r=pf.assess(set(pf.REQUIRED),0,7)
        self.assertTrue(r["eligible_for_legacy_tool_retirement"])
        self.assertIn("browser/UI",r["note"])
    def test_schema_missing_blocks_even_with_no_active_drafts(self):
        r=pf.assess({"drafts"},0,None)
        self.assertFalse(r["eligible_for_legacy_tool_retirement"])
        self.assertIn("REQUIRED_SCHEMA_MISSING",r["blockers"])
    def test_missing_database_url_fails_closed_without_disclosing_secret(self):
        with patch.dict("os.environ",{"DATABASE_URL":""}):
            r=pf.inspect_live()
        self.assertFalse(r["eligible_for_legacy_tool_retirement"])
        self.assertNotIn("DATABASE_URL",json.dumps(r))
if __name__=="__main__":
    unittest.main()
