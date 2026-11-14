# Interior no-auth MCP, separate website accounts

Public MCP: https://interior.world2.co/mcp

Nine public MCP tools; all tools announce noauth. No OAuth or legacy
anonymous route. An anonymous 256-bit design key allows exactly one
private design to be read, modified or deleted. The key is returned once
in model-visible tool output, so it remains an explicit OpenAI review risk.
The database stores only a digest-derived owner; design ID alone is not
authority. Exports and private Blender source downloads are not offered.
Room Viewer links are reusable read-only bearer capabilities, valid up to 30 days or until the underlying draft expires/deletes. They never grant editing rights.

Optional MCP design prompts are exposed through `prompts/list` and `prompts/get`
on the same `/mcp` endpoint. These are **not** additional tools:

- `design_room_concepts(room_type, requirements, dimensions_cm="unknown")`:
  compares two functional/visual directions using approved catalog capabilities,
  known room dimensions, actual openings and verified placement. Recipes include
  `children_bedroom`, `tea_room`, `living`, `bedroom`, `study`.
- `review_design_quality(room_type, requirements)`: evaluates functional coverage,
  clearances, storage, visual balance and style, beyond geometry pass/fail.

Optional prompts only guide hosts that implement MCP prompts. They are not
required for automatic layout: when `create_design` receives measured space
and omits `items`, the Python server now generates and validates multiple
candidate arrangements from approved GLBs, using room-specific roles for
children's bedrooms, adult bedrooms, living rooms, dining rooms, tea rooms and
studies and generic multi-use rooms. Up to 85 placement trials per spatial strategy (three strategies) are
bounded by strict production collision/clearance checks. Candidate scores weigh
functional completeness, approved model preferences, furniture usefulness,
central room openness and validation warnings. Required roles and explicitly
requested dining seats cannot be silently dropped. Auto-layout evidence is
stored internally; existing MCP tools/return DTOs are unchanged. Passing the
`items` list explicitly opts out and preserves agent-chosen placements.

This heuristic is not a continuous egress/accessibility certification, does not
infer missing doors/windows, and may truthfully request a larger room or other
approved furniture. The local `prompts/` development archive is not a public
MCP prompt registry. `get_capabilities` lists both public prompts.

Floor-plan overlay convention: room envelope numbers use metres (two decimal
places); furniture footprint pairs use centimetres (up to one decimal place).
Visible labels are numeric only to reduce clutter. Source units remain in the
scene metadata and accessibility description.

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
Published QA-reviewed cloud furniture GLB counts are read live from the
manifest through `get_capabilities` and `/health`; do not rely on old report counts.

Tool schema: docs/contracts/openai_mcp_v3_noauth_candidate.json.
Release blockers: docs/INTERIOR_NOAUTH_SUBMISSION_GATE_V1.md.
The site account is NOT an OAuth substitute for an authenticated
MCP design-account API. Existing OAuth and historic documents do not
authorize a public noauth account data surface.
