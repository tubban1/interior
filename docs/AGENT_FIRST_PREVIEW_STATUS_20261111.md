# Agent-first Preview — evidence & release gates (2026-11-11)

Status: **PREVIEW BUILD READY, FUNCTIONAL E2E BLOCKED**, not a production launch.

## Exact deployment and source

- Implementation branch `mac/agent-first-implementation`; initial reviewed commit `a3db5955313f6440ebe5a10c067be4d3290229f9`, Draft PR #7 at https://github.com/tubban1/interior/pull/7.
- Cross-platform GitHub Actions https://github.com/tubban1/interior/actions/runs/43011350892: Linux **success**, Windows **success**.
- Isolated Vercel project `interior-agent-preview` (`prj_VYXujjf5o2LFj174SQAhpurNSYtf`), root directory `cloud/`, framework FastAPI. **Preview** deployment `dpl_4MwD1avdYvcRZofXhVUQAAkfxiah` built as READY from commit `a3db595`.
- Protected deployment URL: https://interior-agent-preview-crnky80kq-tubbans-projects-c58b36e6.vercel.app — requests without Vercel authentication redirect to Vercel Authentication (302). Deployment Protection has **not been disabled**. A READY build is **not** evidence that an authenticated MCP application request works.
- Original Vercel `interior-mcp` project (`prj_5oeLYbJyEY0AHjZawlpDYpE1jh1l`) unchanged. Its Preview and Production `DATABASE_URL` were shared, so it was deliberately **not** used for this Preview.

## Database isolation

- Neon project `interior-mcp` (`calm-truth-45938970`), new branch `agent-first-preview-20261111` (`br-quiet-recipe-b92t3dsg`) cloned from main without touching it.
- Preview branch read-only check: tables `drafts` and `rate_limits` exist; both contained 0 rows at check.
- Connection configuration was intentionally **not added to Vercel**: safe tool-to-tool credential handoff was blocked. **Do not set the old shared production DATABASE_URL as a workaround.** The isolated Preview project currently has no `DATABASE_URL` or `INTERIOR_VIEW_SIGNING_KEY`. Mutating tools therefore cannot complete live persistent E2E; the service is designed to fail closed.
- Need to configure isolated branch `DATABASE_URL` and a new random high-entropy `INTERIOR_VIEW_SIGNING_KEY` as **Preview-only encrypted** environment variables on project `interior-agent-preview`, without exposing values in logs or source code. Then create a fresh deployment and test /mcp and authorized /view.

## Validated locally (Python 3.14)

- 52/52 repository tests pass (12 unit + API + MCP protocol among them).
- Streamable HTTP `initialize`, `tools/list` and real JSON-RPC `tools/call` returned HTTP 200 with MCP SDK 1.30.0.
- Two *simulated* independent harness identities exercised `create_design → refine_design → get_scene` using an in-memory fake DB; wrong creator secret and stale revision were denied, anonymous scene/asset endpoints could not enumerate private records.
- 8/8 valid scene cases and 7/7 invalid cases, schema validation, manifest metadata and branch ownership checks all passed.
- 90 task22 GLB candidates remain **unpublished** and have not passed visual/Viewer approval. `published_approved_assets=0`. Production API now returns `needs_input` instead of falsely marking a requested furnished room as ready, unless an Agent explicitly requests `allow_empty_room=true`.
- Private uploaded-photo intake not yet available (`photo_upload_available=false`). Natural-language semantic ranking not yet available.

## Must pass before production

1. Securely configure Preview-only database and Viewer signing key; verify URL signing, database persistence and actual Viewer 3D in a protected preview session.
2. Complete approved model QA: GLB material/geometry correctness, real remote bytes hash check, 12–20 reviewed assets and rendering screenshot verification.
3. Connect real ChatGPT and Claude/Claude Code agents to one URL and run cross-Agent create → refine → get_scene with explicit permissions. Expand to DeepSeek Harness, WorkBuddy, OpenClaw, Grok; treat Muse / Grok Bot as separately unverified.
4. Privacy, capability revocation, upload security, abuse limits, malicious input, lost/expired secret, concurrent revision and async recovery tests. Current preflight is not a comprehensive security audit.
5. Stage a tested production build and switch **only** the `interior.world2.co` record after acceptance. Keep task21 Tunnel for rollback until verified cutover. Do not modify Bloomroom or unrelated `world2.co` records.

**No merge into main, live DNS changes, Tunnel removal, production user data writes, or published GLB changes occurred in this stage.**

## 2026-11-11 clean-slate update

- Codex asset triage: docs/ASSET_TRIAGE_20261111.md; P3 13 forms retained rather than blanket redesigned; 0 reviewed-and-published URLs does not mean 0 usable shapes.
- Removed historical low-level MCP tool implementations, old REST routes, old single-item Studio mode, and dead engine catalog/UI helpers. Public MCP = only 5 Agent-first tools; Viewer = only /view and /api/view.
- Removed unused space-only draft kind from code and the new schema. On the **isolated Preview-only Neon branch**, after checking 0 drafts, dropped the obsolete kind column. Production/main database unchanged.
- Final test evidence and Git SHA are reported in the later PR commit and CI result; existing Preview URLs will redeploy automatically only on this isolated Vercel project.
