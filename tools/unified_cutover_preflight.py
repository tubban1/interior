"""Read-only production preflight for the one-Interior MCP cutover.

No migrations, writes, resets, downloads, secrets or Vercel flag changes.
Execute inside the trusted deployment environment using its DATABASE_URL:
    python tools/unified_cutover_preflight.py
Only counts and schema presence are displayed. Active legacy drafts BLOCK
disabling V1 unless explicitly migrated or allowed to expire.
"""
from __future__ import annotations

import json
import os
import sys


REQUIRED = ("drafts", "wholehome_projects", "wholehome_project_revisions",
            "wholehome_project_receipts", "wholehome_creation_events")


def assess(tables: set[str], active_legacy: int | None,
           active_unified: int | None) -> dict:
    missing = sorted(set(REQUIRED) - set(tables))
    reasons = []
    if missing:
        reasons.append("REQUIRED_SCHEMA_MISSING")
    if active_legacy is None:
        reasons.append("LEGACY_INVENTORY_NOT_VERIFIED")
    elif active_legacy:
        reasons.append("ACTIVE_LEGACY_DRAFTS_NEED_MIGRATION_OR_EXPIRY")
    if active_unified is None:
        reasons.append("UNIFIED_PROJECT_INVENTORY_NOT_VERIFIED")
    return {
        "schema": "interior.unified.cutover_preflight.v1",
        "read_only": True,
        "eligible_for_legacy_tool_retirement": not reasons,
        "active_legacy_drafts": active_legacy,
        "active_unified_projects": active_unified,
        "missing_schema_tables": missing,
        "blockers": reasons,
        "note": "This is a database-only gate; browser/UI, asset, quota and CI gates remain mandatory.",
    }


def inspect_live() -> dict:
    if not os.getenv("DATABASE_URL"):
        return assess(set(), None, None)
    # Never print DATABASE_URL or SQL connection info.
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.join(root, "cloud"))
    import store
    with store.db_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema='public' AND table_name = ANY(%s)",
            (list(REQUIRED),))
        tables = {row["table_name"] for row in cur.fetchall()}
        legacy, new = None, None
        if "drafts" in tables:
            cur.execute("SELECT count(*) AS n FROM drafts WHERE expires_at > now()")
            legacy = int(cur.fetchone()["n"])
        if "wholehome_projects" in tables:
            cur.execute("SELECT count(*) AS n FROM wholehome_projects WHERE expires_at > now()")
            new = int(cur.fetchone()["n"])
    return assess(tables, legacy, new)


if __name__ == "__main__":
    try:
        report = inspect_live()
    except Exception:
        # Keep credentials/SQL error details out of automated logs.
        report = assess(set(), None, None)
        report["blockers"].append("DATABASE_PREFLIGHT_FAILED")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    sys.exit(0 if report["eligible_for_legacy_tool_retirement"] else 2)
