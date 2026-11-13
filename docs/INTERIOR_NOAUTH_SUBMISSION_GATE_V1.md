# Interior review readiness, 2026-11-12

State: draft, not submitted or approved.

Area | Implemented | Still missing
--- | --- | ---
MCP | Nine tools, one noauth endpoint, private design key checks | OpenAI approval for model-visible private write capability keys
Accounts | Website session validation, claim/list/delete | Actual provider login and two-account browser E2E
Privacy | Interior-specific public privacy, terms, support pages | Verified legal operator identity and legal review
Domain | Exact-token challenge route | Actual OpenAI challenge from submission portal
UI | Native schematic card and read-only browser viewer | Real mobile and GLB visual review
Furniture | Honest catalog, QA pipeline and geometry tooling | Zero QA-published GLBs
Abuse | Input bounds and per-instance quotas | Distributed/edge WAF limits and anti-abuse monitoring
Package | Draft ZIP data and 5+3 cases | Approved icon, demo video, verified developer, portal tool scan
Deploy | Git PR with CI and Vercel | Fixed production alias SHA and real identity/DB/browser acceptance

The Interior Account session never authorizes a noauth MCP call.
Claiming a design requires a logged-in website session and matching
anonymous key. The account owner is taken exclusively from the
verified identity provider session. Claim transfer revokes the old
anonymous key and ends further noauth Agent edits to that design.
Do not advertise cross-Agent persistent editing after claim.

The official OpenAI plugin authentication guidance prefers OAuth 2.1
for customer-specific data and writes. Moving accounts to the website
does not itself satisfy that requirement. Model-visible design_key must
receive independent review rather than claiming unconditional readiness.

No OAuth user data is exposed by the noauth MCP. The old OAuth branch,
old endpoint and old tool snapshot have been removed from this design.
Do not ship unapproved GLBs, model-source exports, made-up legal entity
names, made-up review tokens or an inaccessible demo recording.
\n\nBloomroom release precedent (2026-11-13): verified anonymous drafts with handle/creator secret, separate first-party website accounts, and immutable SHA-pinned GLBs. A model-visible design_key is therefore an advisory security-review issue rather than an automatic OAuth blocker. Real independent negative permission checks and OpenAI review are still required. See docs/BLOOMROOM_RELEASE_REFERENCE_20261113.md.\n