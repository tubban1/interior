# Interior OpenAI plugin package — release candidate 0.1.1

This directory contains an **unsubmitted** portable plugin ZIP source:
- `plugin.json`: listing, icons, five positive/three negative review cases, release notes
- `mcp.json`: remote Streamable HTTP endpoint `https://interior.world2.co/mcp`
- `assets/logo.png`, `assets/icon.png`: owner-provided `interior` mark
- `review_test_cases.json`: exact review-case mirror for verification

Static validation: `python tools/review/check_submission_package.py` from repository root.
Live schema freeze: `python tools/review/check_tool_contract.py`.

**Do not upload as a final public listing without real acceptance.** Missing external evidence includes a reviewer-accessible demo recording URL, verified developer/publisher identity, real ChatGPT/Claude agent test receipts, final privacy and security owner signoff, tool scan and domain challenge values issued by the portal. For Claude MCP App carousel, capture 3–5 real app-response-only PNG images width >=1000px.

Do not invent URLs, login details, OAuth approval, or platform review decisions. Review the per-design model-visible authorization key with each platform; the key is not an account password, but its handling is still a privacy/security review concern.

See `docs/OPENAI_CLAUDE_DIRECTORY_HANDOFF_20261115.md` for complete release order and evidence requirements. All nine MCP tool names remain unchanged from the prior deployed version; submission still depends on Codex's authorized deployment and post-deploy tests.
