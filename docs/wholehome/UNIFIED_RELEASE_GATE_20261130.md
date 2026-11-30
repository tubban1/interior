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

## Latest furnishing and editor increment
- Source request auto_furniture resolves explicit catalog asset IDs by room and count using bounded deterministic geometry search, then re-audits the exact persisted site. No invented assets or room boundaries.
- Explicit storeys[].fixtures supports static exact-size opening products and physically bounded straight-wall, ceiling, measured top-surface mounts. Closed door products block passage; no operational hardware claim. Existing catalog discovery includes support and clearance metadata.
- Native editor can move and rotate floor furniture, adjust facade or partition opening dimensions and offsets, with revision checks and server validation. Actual published models are rendered without synthetic substitutes.
- Local tests: 14/14 fixture, automatic placement and UI tests, 16/16 MCP and OAuth protocol tests, 9/9 HTTP tests, real disposable PostgreSQL fixture save/reopen/rejection/undo 1/1. Chrome desktop 1180px and narrow 390px: 2/2 actual six GLBs, accepted furniture move, rejected incompatible opening resize and accepted opening move, reread; local simulated host, not live ChatGPT.
- Previous combined calls timed out; only completed groups above are counted. Latest complete CI and full independent review still required.

## User-intent/generalization increment
- Optional typed analytic_requirements checks actual requested area and basis, floor count, exact semantic room-purpose counts, minimum room net area and required floor-to-facade geometric clearance. Mandatory unverified constraints fail closed. Requirements persist in plan source and are revalidated in every revision and reopened scene; they are not a natural-language interpretation engine or code certification.
- Two parameterized 60/85 m2 semicircular five-room concept homes (entry, living, bedroom, kitchen, bathroom) with true arcs, four internal passages, open facade entrance and five actual catalog furniture models each passed area/room/count/clearance gates. These test fixtures do not prove universal natural-language routing.
- Semantic constraints 3/3 plus real isolated PostgreSQL revision preservation/rejection/undo 1/1; earlier analytic scopes/automatic furniture group 8/8. Discoverable analytic grammar added to get_capabilities.
- Read-only Neon default main branch database interior inventory: five required schema tables exist, active legacy drafts 0, active wholehome projects 0. No migration or writes. Verify actual deployment database binding at cutover; this result is only for that identified branch.

## Review package
- Candidate package 0.2.0 now declares mixed OAuth/CIMD with openid and the existing HTTPS MCP resource, and includes five positive/three negative cases for the unified scopes and private project operations.
- The CI review checker now snapshots actual unified tools/list discovery metadata (not the legacy deployed registry); nine tools, public/private schemes, annotations, input/output schemas and editor resource metadata verified. Old snapshot remains historical evidence only.
- Candidate privacy, terms and support pages describe OAuth, private projects, no public sharing link issuance and 30-day rolling retention. They must be published with the unified cutover, not separately as a claim about the current deployment. Legal owner signoff and portal review remain required.
- Reference: https://developers.openai.com/plugins/build/plugins and https://developers.openai.com/plugins/build/auth . No submission or production change performed.

## Independent acceptance blockers
- OAuth candidate 6f649c3 passed both Windows and Ubuntu complete CI in run 46447666812. Re-run CI for subsequent placement/fixture changes.
- Exercise the actual hosted Neon authorization code + PKCE flow through ChatGPT on the configured resource, including cancellation, login, consent, token renewal and wrong audience. Mocked issuer tests and signed JWT tests do not establish live provider interoperability. Production login/consent currently belongs to the old deployment. Do not claim OpenAI review approval or deploy before independent acceptance.
- Analytic geometry still requires an authored site. A bounded deterministic placement search now accepts explicit room/model/count requests without hand-authored coordinates. Static exact-size GLB doors/windows, straight wall mounts, ceiling mounts with verified headroom and measured top-surface supports are implemented. Arbitrary automatic floorplan synthesis, working door hardware, all mounting types, and construction/egress certification are not established.
- No new Vercel/Neon resources, no new PR or branch, and no production data mutations. Reuse the existing configured issuer and asset manifest.
