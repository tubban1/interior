# Interior Cloud — OpenAI review candidate (not submitted or published)

This is the **only Interior Agent-first cloud implementation** in the Mac `interior/` repository. No old MCP/REST compatibility layer. Windows Claude is an independent *model build worker*, not a second product backend. This commit is not yet the publicly approved production release.

## Native inline MCP Apps UI

The native card source lives in `ui/` inside the Python bundle, not CDN `public/`. The `get_scene` tool links a versioned native card through `_meta.ui.resourceUri=ui://interior/scene-card-v1.html`. A host reads the `text/html;profile=mcp-app` resource with `resources/read` and renders an inline room-result card with a schematic floor/isometric preview, furniture selection and an authorized 3D Viewer link. All other business tools remain data-first and do not mount a UI. Non-UI MCP hosts still receive the same useful structured scene result. See `docs/MCP_APPS_NATIVE_UI.md`.

## Product contract

User-facing UX is intentionally minimal: the user speaks to an existing Agent and opens a temporary, read-only result viewer. No built-in AI chat/editor or GLB export API. External Agent integrations use one versioned Streamable HTTP MCP endpoint `/mcp`, exposing exactly nine purpose-specific tools: capabilities, create, read design/scene, refine, add, remove, undo, delete. The precise metadata and input/output JSON schemas are versioned in docs/contracts/openai_mcp_v2_candidate.json. Full contract in `../docs/AGENT_FIRST_PRODUCT.md`.

This preview accepts a structured measured room and uses a private conservative room-purpose selector (dining, living, bedroom) for approved available furniture; advanced Agents can also supply explicit approved items. Empty scenes require `allow_empty_room=true` explicitly, so a furnished-room request cannot silently produce an empty room. The server validates schemas and relational positions; unknown dimensions return `needs_input`. It does **not yet** interpret free-form descriptions autonomously, ingest photos, rank a full catalog, or create new Blender geometry during a web request. The current baked manifest has 90 unpublished models and **zero approved published entries**; successful empty-room tests are not furnishing tests.

`create_design` stores a design owned by the verified OAuth token subject, and returns a random `design_id` (never credentials). Read/write/delete tools require appropriate OAuth scopes; database queries verify owner_id. A signed read-only Viewer capability is embedded in the URL fragment and valid for 15 minutes; it is passed as a header, not a query parameter. `refine_design` requires an `expected_revision` checked inside a Postgres row lock. All public scene/asset DTOs are explicitly allowlisted, unreviewed assets are rejected, and old handle-only API routes are removed.

## Runtime and test commands

From repository root on Python 3.14:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r cloud/requirements.txt httpx
.venv/bin/python -m unittest discover -s tests -p 'test_agent_first*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v
```

Use `cd cloud && python -m uvicorn main:app --host 127.0.0.1 --port 8000` for local HTTP only. Do not configure the production DB, OAuth signing key or Blob token for local tests. The test suite patches a verified AccessToken and a fake store; no live OAuth issuer/database has been tested. Tests mock the backing database and do not modify Neon or Vercel.

Environment variables:
- `DATABASE_URL`: dedicated preview-only Neon branch; schema verified, but secret not configured on isolated Vercel preview project.
- `INTERIOR_VIEW_SIGNING_KEY`: secret at least 32 characters for read-only Viewer signing; missing value makes `viewer_url=null` and denies viewing (**fail closed**).
- `INTERIOR_PUBLIC_BASE_URL`: exact deployment origin, used for Viewer links and OAuth audience matching.
- `INTERIOR_OAUTH_ISSUER`: HTTPS issuer URL, verified against token iss claim.
- `INTERIOR_OAUTH_JWKS_URL`: HTTPS JWKS URL of issuer, used to verify RS256/ES256 signatures.
- `INTERIOR_OAUTH_AUDIENCE`: exactly INTERIOR_PUBLIC_BASE_URL + /mcp. The resource-server verifier refuses mismatched audience, issuer, expired or invalid JWTs.
- Scopes: `interior:design:read`, `interior:design:write` and `interior:design:delete`. All credentials live in OAuth transport, not MCP tool schemas.
- `INTERIOR_ALLOWED_ORIGINS`: optional comma-separated browser origins. Avoid a wildcard.

## Plain-language user journey — candidate status

A user can say “Design a Scandinavian 5×4 m living room” without writing internal Blender or spatial JSON. The server parses **explicit units only**, generates the measured rectangular footprint, labels unknown ceiling/doors/windows as provisional, applies a limited room-surface palette and privately selects a starter set from **QA-approved/published** model tiers. Natural additions such as “add a floor lamp near the sofa” trigger private catalog selection and bounded collision checks. “Make the sofa smaller” chooses the nearest approved tier, reporting linked furniture adjustments.

Authenticated users can call `get_design` without `design_id` to discover recent designs. Designs last 30 days and Viewer links expire independently after 15 minutes. Optional `idempotency_key` prevents duplicated room creation after a network timeout. No additional public MCP tools, no old /anonymous/mcp API adapter. Exact evidence and limitations: `../docs/USER_JOURNEY_E2E_20261111.md`.

**There are currently zero real QA-approved/published GLBs in the cloud manifest.** Local full-lifecycle tests use simulated approved assets and token subjects; they do NOT prove the public product is ready.

## Deployment gate

1. Review the single Draft PR #8 and its CI. The isolated Preview build is READY but its private OAuth and asset flows remain unverified; exact evidence: `../docs/AGENT_FIRST_PREVIEW_STATUS_20261111.md`.
2. Preview Vercel project is `interior-agent-preview` (separate from original `interior-mcp`); Neon branch is `agent-first-preview-20261111`. **Preview branch has Better Auth enabled, but the OAuth Provider and encrypted Vercel database/signer credentials are not yet configured, so persistent E2E is blocked**. Never run Preview against the existing shared production database.
3. Supply the OAuth issuer/JWKS/audience, separated DB connection and `INTERIOR_VIEW_SIGNING_KEY` through encrypted project config (do not commit it).
4. Apply only the clean-slate owner-designs SQL schema to the Preview DB, then validate real MCP `create_design → refine_design → get_scene` and Viewer refresh with two **actual** supported Agent clients. The two simulated harnesses in tests are not evidence of ChatGPT/Claude platform compatibility.
5. Review & publish a coherent small set of QA-passed GLBs with correct texture/UV. Until then `furniture_ready=false` and no end-to-end furnished room can be called ready.
6. Only after Preview, privacy, storage, Viewer and actual clients pass can `interior.world2.co` be reassigned. Keep current Cloudflare Tunnel active for rollback until formally retired.

**Do not change other `world2.co` or Bloomroom resources.**

## Current work

See docs/AGENT_FLOW_AND_MCP_V2.md and docs/ASSET_RELEASE_PIPELINE_V1.md for the current unified-auth flow, exact QA gates, and asset publishing pipeline. Historic 2026-11-11 preview deployment notes above are not live acceptance results.
