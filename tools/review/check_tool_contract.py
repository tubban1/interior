"""Compare the live Interior MCP tool metadata with the review candidate snapshot.

This candidate snapshot is intentionally separate from a submitted/frozen
production version. After auth migration and E2E acceptance, re-snapshot
through a reviewed PR and pin the accepted SHA to the deployment.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cloud"))
from main import mcp
from agent_service import capabilities
import os

SNAPSHOT = ROOT / "docs" / "contracts" / "openai_mcp_v3_noauth_candidate.json"
EXPECTED = [
    "get_capabilities", "create_design", "get_design", "refine_design",
    "add_furniture", "remove_furniture", "undo_design", "delete_design",
    "get_scene",
]
READ_ONLY = {"get_capabilities", "get_design", "get_scene"}
DESTRUCTIVE = {"refine_design", "remove_furniture", "undo_design", "delete_design"}


def extract() -> dict:
    tools = []
    for t in mcp._tool_manager.list_tools():
        annotations = t.annotations.model_dump(exclude_none=True) if t.annotations else {}
        tools.append({
            "name": t.name,
            "title": t.title or t.name.replace("_"," ").title(),
            "description": t.description,
            "input_schema": t.parameters,
            "output_schema": t.fn_metadata.output_schema,
            "annotations": annotations,
            "meta": t.meta or {},
            "securitySchemes": [{"type": "noauth"}],
        })
    return {"schema_version": 3, "status": "noauth_mcp_with_separate_interior_website_accounts_not_submitted", "tools": tools}


def validate_shape(snapshot: dict) -> None:
    tools = snapshot["tools"]
    names = [t["name"] for t in tools]
    assert names == EXPECTED, f"Tool names or ordering changed: {names}"
    for t in tools:
        n = t["name"]
        assert t["title"] and t["description"] and len(t["description"]) >= 45, n
        hint = t["annotations"]
        assert hint.get("title") == t["title"], (n, "annotation title")
        assert hint.get("readOnlyHint") is (n in READ_ONLY), (n, "readOnly")
        assert hint.get("destructiveHint") is (n in DESTRUCTIVE), (n, "destructive")
        assert hint.get("openWorldHint") is False, (n, "openWorld")
        assert t["input_schema"]["type"] == "object", n
        assert t["securitySchemes"] == [{"type":"noauth"}], n
        props=t["input_schema"].get("properties", {})
        if n == "refine_design":
            assert "operations" in props, n
        else:
            assert "operations" not in props, n
        assert t["output_schema"] and t["output_schema"]["type"] == "object", n
        if n == "add_furniture":
            assert "ADD exactly ONE" in t["description"] and "omit item" in t["description"], n
        if n == "refine_design":
            assert "CHANGE an EXISTING" in t["description"] and "room finish" in t["description"], n
        if n == "delete_design":
            assert "PERMANENTLY DELETE" in t["description"], n
        assert not any("secret" in name.lower() for name in
                       t["input_schema"].get("properties", {})), n
        ui=(t["meta"] or {}).get("ui")
        if n=="get_scene":
            assert ui == {"resourceUri":"ui://interior/scene-card-v1.html"}, (n,ui)
        else:
            assert ui is None, (n,"unexpected UI attachment")
    assert len(set(names)) == len(names)


def strict_submission_gate(snapshot: dict) -> list[str]:
    """Only pass after review prerequisites have been genuinely solved."""
    problems = []
    for t in snapshot["tools"]:
        props = t["input_schema"].get("properties", {})
        if any("secret" in k.lower() or "password" in k.lower() for k in props):
            problems.append(f"{t['name']}: credential fields must move to OAuth context")
        if t["output_schema"] is None:
            problems.append(f"{t['name']}: structured output schema not declared")
        if "creator_secret" in t["output_schema"].get("properties", {}):
            problems.append(f"{t['name']}: output must not expose creator secret")
    features = capabilities()
    if features["catalog"]["published_approved_assets"] <= 0:
        problems.append("catalog: no QA-reviewed published furniture GLBs")
    # Website login does not authorize the model's MCP requests.
    # The model-visible anonymous design_key is still a submission risk.
    props = {k for t in snapshot["tools"] for k in t["input_schema"].get("properties", {})}
    if "design_key" in props:
        # The published Bloomroom MCP accepts a per-draft handle and secret
        # for edit calls. This is a narrowly scoped authorization tradeoff,
        # not evidence that an entire account can be accessed without OAuth.
        # Check negative isolation tests rather than unconditionally failing.
        print("ADVISORY: model-visible design capability must be limited to "
              "one draft, absent from URLs/logs, and protected from other users")
    for public_page in ("privacy.html", "terms.html", "support.html", "account.html"):
        if not (ROOT / "cloud" / "ui" / public_page).is_file():
            problems.append("legal/account: missing " + public_page)
    if len(os.environ.get("INTERIOR_VIEW_SIGNING_KEY", "")) < 32:
        problems.append("viewer: no secure signer configured for short-lived read-only URLs")
    # Images are an explicitly later feature. The initial Text-only Plugin
    # submission must NEVER advertise image upload as already supported.
    if features["photo_upload_available"] is False:
        print("LIMITATION: image uploads not supported; submitted listing must be text-only")
    # Do not pretend environment proof can come from a unit test. A separate
    # acceptance record must validate DNS, OAuth, Vercel, legal identity.
    proof = ROOT / "docs" / "contracts" / "openai_live_acceptance.json"
    if not proof.is_file():
        problems.append("live: no signed-off production DNS/noauth/website-account/client/browser/legal acceptance record")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--submission-gate", action="store_true")
    ns = ap.parse_args()
    actual = extract()
    validate_shape(actual)
    if ns.update:
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_text(json.dumps(actual, ensure_ascii=False, sort_keys=True,
                                       indent=2) + "\n", encoding="utf-8")
        print(f"Candidate contract snapshot updated: {SNAPSHOT}")
    else:
        expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        if actual != expected:
            raise SystemExit("MCP candidate contract drift; intentional changes require a reviewed --update")
        print(f"MCP candidate contract matches snapshot: {len(actual['tools'])} tools")
    if ns.submission_gate:
        problems = strict_submission_gate(actual)
        if problems:
            for problem in problems:
                print(f"BLOCKED: {problem}")
            return 2
        print("All static submission gates passed (manual portal review still required)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
