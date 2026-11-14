# Interior no-auth MCP, separate website accounts

Public MCP: https://interior.world2.co/mcp

Nine public MCP tools; all tools announce noauth. No OAuth or legacy
anonymous route. An anonymous 256-bit design key allows exactly one
private design to be read, modified or deleted. The key is returned once
in model-visible tool output, so it remains an explicit OpenAI review risk.
The database stores only a digest-derived owner; design ID alone is not
authority. Exports and private Blender source downloads are not offered.
Room Viewer links are reusable read-only bearer capabilities, valid up to 30 days or until the underlying draft expires/deletes. They never grant editing rights.

The optional Interior Account website uses Neon Managed Auth behind its
own first-party sign-in UI. The site validates a managed session server
side before listing, claiming or deleting account-owned designs.
A claim requires both an authenticated website session and the original
design key, under a row lock. Once claimed, anonymous key access is
revoked: the Agent cannot continue modifying the claimed design through
the no-auth MCP. This is a limitation of this release and requires a
separate delegation design if cross-Agent account editing is required.

Public legal and support: /privacy, /terms, /support.
Optional account: /account.
Domain verification: /.well-known/openai-apps-challenge. It returns 404
until the actual portal-issued token is configured. Never invent a token.

Review package: review_package/plugin.json, review_package/mcp.json,
review_package/review_test_cases.json (exactly 5 positive and 3 negative).
Provisional brand icon must be replaced by the approved logo.
No demo recording or verified operator identity has been supplied.
Published QA-reviewed cloud furniture GLBs remain zero.

Tool schema: docs/contracts/openai_mcp_v3_noauth_candidate.json.
Release blockers: docs/INTERIOR_NOAUTH_SUBMISSION_GATE_V1.md.
The site account is NOT an OAuth substitute for an authenticated
MCP design-account API. Existing OAuth and historic documents do not
authorize a public noauth account data surface.
