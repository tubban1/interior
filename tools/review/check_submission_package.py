"""Validate the public OpenAI package without claiming platform approval.

Requires no network, credentials or imports from the production service.
Do not treat this as a substitute for reviewer-agent and browser acceptance.
"""
from __future__ import annotations

import json
from pathlib import Path
import struct
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "review_package"
NINE = {
    "get_capabilities", "create_design", "get_design", "refine_design",
    "add_furniture", "remove_furniture", "undo_design", "delete_design", "get_scene"
}


def validate() -> None:
    plugin = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
    mcp = json.loads((PACKAGE / "mcp.json").read_text(encoding="utf-8"))
    cases = json.loads((PACKAGE / "review_test_cases.json").read_text(encoding="utf-8"))
    ext = plugin["extensions"]["com.openai"]
    interface = ext["interface"]
    review = ext["review"]
    assert plugin["name"] == "interior", "The canonical package/server identifier must stay interior"
    # The public human-readable displayName (e.g. World2 Interior) is separate
    # from the stable internal lowercase package id; its length is checked below.
    assert cases["test_cases"] == review["test_cases"], "Review case mirror drift"
    positive = review["test_cases"]["positive"]
    negative = review["test_cases"]["negative"]
    assert len(positive) == 5 and len(negative) == 3
    assert len({case["prompt"] for case in positive + negative}) == 8
    for case in positive:
        assert all(case.get(k, "").strip() for k in (
            "description", "prompt", "tools_triggered", "expected_behavior"))
        names = {part.strip() for part in case["tools_triggered"].split(",")}
        assert names <= NINE, names - NINE
    for case in negative:
        assert case.get("description", "").strip() and case.get("prompt", "").strip()
    for field, limit in (("displayName", 30), ("shortDescription", 30),
                         ("longDescription", 4000), ("developerName", 80)):
        value = interface[field]
        assert isinstance(value, str) and 0 < len(value.strip()) <= limit, field
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        u = urlsplit(interface[field])
        assert u.scheme == "https" and u.hostname == "interior.world2.co"
        assert not u.username and not u.password and not u.fragment, field
    assert mcp["mcpServers"]["interior"]["url"] == "https://interior.world2.co/mcp"
    assert mcp["mcpServers"]["interior"]["type"] == "streamable-http"
    assert mcp["mcpServers"]["interior"]["extensions"]["com.openai"]["auth"]["type"] == "none"
    for filename in ("privacy.html", "terms.html", "support.html"):
        assert (ROOT / "cloud/ui" / filename).is_file(), filename
    assert (ROOT / "cloud/ui/favicon.png").is_file()
    assert (ROOT / "cloud/ui/logo.png").is_file()
    # A secure code path allows 30-day Viewer capabilities: documentation must agree.
    assert "up to 30 days" in (ROOT / "cloud/ui/support.html").read_text()
    assert "30 days" in (ROOT / "cloud/ui/privacy.html").read_text()
    for field in ("composerIcon", "logo"):
        rel = interface[field]
        assert rel.startswith("./assets/"), rel
        img = PACKAGE / rel.removeprefix("./")
        data = img.read_bytes()
        assert len(data) <= 5 * 1024 * 1024, img
        assert data[:8] == b"\x89PNG\r\n\x1a\n", img
        w, h = struct.unpack(">II", data[16:24])
        assert w == h and 48 <= w <= 4096, (img, w, h)
    assert not any(k in plugin for k in ("apps", "hooks", "lifecycleHooks"))
    print("PASS: nine-tool URL, 5 positive/3 negative cases, public policies, icons, manifest shape")
    print("NOT VERIFIED: owner identity, demo recording, portal scan, human review, independent Claude use")


if __name__ == "__main__":
    validate()
