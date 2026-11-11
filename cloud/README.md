# Interior Cloud — Agent-first MCP Preview (not published)

This directory is the **isolated, tracked integration of the task22 cloud prototype** on the `mac/agent-first-implementation` branch. The original uncommitted Windows task22 and active Claude model worktrees have not been overwritten. This is **not** a production Vercel release.

## Product contract

User-facing UX is intentionally minimal: the user speaks to an existing Agent and opens a temporary, read-only result viewer. No built-in AI chat/editor or GLB export API. External Agent integrations use one versioned Streamable HTTP MCP endpoint `/mcp`, exposing only `get_capabilities`, `create_design`, `get_design`, `refine_design`, `get_scene`. Full contract in `../docs/AGENT_FIRST_PRODUCT.md`.

This preview accepts a structured, measured room `space` and explicitly selected, approved and publicly available models. Empty scenes require `allow_empty_room=true` explicitly, so a furnished-room request cannot silently produce an empty room. The server validates schemas and relational positions; unknown dimensions return `needs_input`. It does **not yet** interpret free-form descriptions autonomously, ingest photos, rank a full catalog, or create new Blender geometry during a web request. The current baked manifest has 90 unpublished models and **zero approved published entries**; successful empty-room tests are not furnishing tests.

`create_design` gives the Agent a one-time `creator_secret`, required for subsequent private reads/edits, and a random `design_id`. A signed read-only viewer capability is embedded in the URL fragment and valid for 15 minutes; it is passed as an HTTP header, not a query parameter. No creator secret is put in a URL. `refine_design` requires an `expected_revision` checked inside a Postgres row lock. All public scene/asset DTOs are explicitly allowlisted, unreviewed assets are rejected, and old handle-only API routes are removed.

## Runtime and test commands

From repository root on Python 3.14:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r cloud/requirements.txt httpx
.venv/bin/python -m unittest discover -s tests -p 'test_agent_first*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v
```

Use `cd cloud && python -m uvicorn main:app --host 127.0.0.1 --port 8000` for local HTTP only. Do not configure the production DB/Blob token for local tests. Tests mock the backing database and do not modify Neon or Vercel.

Environment variables:
- `DATABASE_URL`: dedicated preview-only Neon branch; schema verified, but secret not configured on isolated Vercel preview project.
- `INTERIOR_VIEW_SIGNING_KEY`: secret at least 32 characters for read-only Viewer signing; missing value makes `viewer_url=null` and denies viewing (**fail closed**).
- `INTERIOR_PUBLIC_BASE_URL`: exact tested deployment URL, e.g. isolated Vercel preview, used for Viewer links.
- `INTERIOR_ALLOWED_ORIGINS`: optional comma-separated browser origins. Avoid a wildcard.

## Deployment gate

1. Review GitHub Draft PR #7/CI. **Preview build is READY**, not fully functional; exact evidence: `../docs/AGENT_FIRST_PREVIEW_STATUS_20261111.md`.
2. Preview Vercel project is `interior-agent-preview` (separate from original `interior-mcp`); Neon branch is `agent-first-preview-20261111`. **Preview credentials could not be securely configured automatically, so persistent E2E is blocked**. Never run Preview against the existing shared production database.
3. Supply `INTERIOR_VIEW_SIGNING_KEY` through the provider's encrypted project configuration (do not commit it).
4. Apply idempotent SQL migrations to the Preview DB, then validate real MCP `create_design → refine_design → get_scene` and Viewer refresh with two **actual** supported Agent clients. The two simulated harnesses in tests are not evidence of ChatGPT/Claude platform compatibility.
5. Review & publish a small group of QA-passed GLBs with correct texture/UV. Until then `furniture_ready=false` and no end-to-end furnished room can be called ready.
6. Only after Preview, privacy, storage, Viewer and actual clients pass can `interior.world2.co` be reassigned. Keep current Cloudflare Tunnel active for rollback until formally retired.

**Do not change other `world2.co` or Bloomroom resources.**
