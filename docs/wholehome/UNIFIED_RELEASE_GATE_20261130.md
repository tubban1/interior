# Unified Interior — implementation and acceptance gate (2026-11-30)

Candidate: PR #215, existing feat/house-m3-structural-stairs-20261129. No production rollout, database provisioning, or asset replication in this change. Production remains on the preceding contract pending independent Claude review.

## Implemented
- Room, Home, Project and House use one saved-project API and revision store. Explicit analytic sites allow genuine elliptical/semicircular single-floor Room/Home, with multi-room partitions, facade openings and published floor furniture; no rectangular substitution. The planner checks geometry and preserves scope through read/edit/undo.
- Unified nine-tool MCP: three public discovery/planning tools and six OAuth-protected private project tools. No project_key or model-supplied owner_id in unified schemas. JWT EdDSA signature, configured issuer, resource audience, expiry, subject, client and scope checks. Stable issuer+subject owner identity, owner-based quota, cross-owner write/read rejection, no signed public viewer links for private projects.
- Protected-resource discovery and authorization challenges in both MCP transports; login/consent pages and fixed upstream Neon Auth operations with bounded requests, same-origin protections, strict CSP, secure cookies, validated redirects. No tokens in the editor.

## Evidence
- Previous analytic geometry commit 3b669fc: GitHub Actions run 46444746291 succeeded on Windows and Ubuntu, including OpenAI review-contract and submission-package checks.
- Local analytic geometry/store focused regression: 50/50. Local OAuth first regression: 58/58; portal/transport/legacy HTTP/UI group: 23/23 (overlaps; do not sum). Final OAuth portal and signed-token transport tests: 8/8; final PostgreSQL OAuth save/replay/edit/undo and cross-account get/edit/undo/delete rejection test: 1/1. Combined final regression hit the shell's 20-second cap and is not represented as passed.
- Real Chrome: authenticated-editor simulated host save/edit/revalidate/undo/reload; audited 2-storey geometry 2/2 desktop/narrow; actual published GLB partition/facade furniture 2/2; physical stair-walk 2/2, 300 cm continuous climb and 19 collision-checked shoe heights. Browser transport fixture is local, not a real ChatGPT-hosted OAuth roundtrip.

## Independent acceptance blockers
- Verify final commit's complete CI run (previous green result does not cover subsequent OAuth changes).
- Exercise the actual hosted Neon authorization code + PKCE flow through ChatGPT on the configured resource, including cancellation, login, consent, token renewal and wrong audience. Mocked issuer tests and signed JWT tests do not establish live provider interoperability. Production login/consent currently belongs to the old deployment. Do not claim OpenAI review approval or deploy before independent acceptance.
- House geometry and authored floor-mounted GLB placement are supported; automatic whole-house furnishing, actual door/window product installation, general wall/ceiling/support-surface mounting and arbitrary automatic layout are not established. Do not label these complete or claim construction/egress certification. Analytic planning requires the agent to supply explicit site geometry and placements.
- No new Vercel/Neon resources, no new PR or branch, and no production data mutations. Reuse the existing configured issuer and asset manifest.
