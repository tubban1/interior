# Anonymous-first design access — isolated implementation plan

Worktree: interior-anonymous; branch: win/anonymous-first-mcp. Base: main at 9ae2745.
This document is NOT an approval to migrate Neon, modify the production URL, or
replace the current OAuth MCP connection.

## Security contract
- No login for anonymous create; each anonymous draft gets a random 256-bit
  idk1_ key issued once. Store only SHA-256, not the key.
- Require design_id and matching design_key on every anonymous read,
  edit, undo, and delete. A design ID alone grants no authority.
- Signed read-only Viewer URLs remain short-lived and distinct from edit keys.
- Missing/incorrect keys are denied without revealing if an ID exists.
- Anonymous key never enters a Viewer URL, logs, telemetry, document metadata,
  web assets, or published manifests. Do not echo it during diagnostics.
- Anonymous drafts expire after 30 days; a lost key cannot be recovered without
  an optional future account-binding flow.
- Anonymous access does not list all designs: get_design with no design ID
  still requires an authenticated account.
- Create and mutate each draft transactionally and check the hashed key under
  the same SQL row lock as the revision update. Never pre-authorize in a
  separate DB operation.
- Preserve Neon Auth and existing owner-bound documents; never infer
  anonymous ownership from a caller-supplied owner ID or cookie.
- OAuth-protected /mcp remains unchanged during development. Test a separate
  unauthenticated /anonymous/mcp endpoint before making any route switch.
- Per-instance throttling is not sufficient in production: enforce shared
  IP/abuse quotas, resource budgets, body limits, and 30-day retention before
  enabling writes publicly.

## Release gates
1. Pure capability randomness/digest/revocation/mismatch tests.
2. Postgres fake + Neon staging integration: atomic create, read, revise,
   undo, delete, cross-design isolation, concurrency, expiry, malformed key.
3. Two MCP clients via real anonymous HTTP endpoint; no OAuth redirects.
4. No existing OAuth regressions or leaks to old owner-bound designs.
5. Live Browser Viewer with published approved furniture; account flow optional.
6. Review, production migrations and deployment only in a coordinated release.

## Current isolated branch status (2026-11-12)
- Source code: public no-auth MCP at /anonymous/mcp, nine parallel tools;
  original OAuth /mcp unchanged. Both use the same server-side solver.
- Design key generated once, only SHA-256 persisted. Store checks key inside
  the database transaction and row lock. Design ID alone never authorizes.
- Anonymous clients cannot enumerate drafts and receive uniform access-denied
  errors for nonexistent IDs and wrong keys.
- Unit and local fake-storage protocol regression: 92/92 passed.
- Not tested: actual Neon migration, remote browser Viewer, distributed quotas,
  real ChatGPT no-auth connector, production deployment, and real published GLBs.
- Do not merge, deploy, migrate production or remove OAuth based only on
  in-memory tests. Coordinate release after the other Interior session finishes.

## Production safety gate (2026-11-12)
- INTERIOR_ANONYMOUS_MCP_ENABLED defaults to disabled. A main branch push
  cannot activate /anonymous/mcp without explicitly setting the environment
  variable to 1 and deploying. No anonymous migration has been applied.
- Existing /mcp and account-bound designs remain unchanged.
- Do not enable before distributed abuse controls, isolated Postgres migration
  tests, key-loss UX, real Agent clients and review of data-leak/retention risks.


## No-login production compatibility fix
The production Neon Auth design branch has drafts.owner_id but does
not yet have anonymous_key_digest. Anonymous designs now store only
anonymous:SHA256(256-bit design_key) as the synthetic owner_id; all
reads, revisions, and deletes compare the derived owner under the same
row-level transactional lock. This needs no database migration and
does not alter existing OAuth owners or their rows. Never execute the
unneeded 003_anonymous_design_keys.sql migration for this release.

For ChatGPT custom MCP choose No authentication and use the
separate URL https://interior.world2.co/anonymous/mcp. The OAuth
endpoint stays at /mcp. The no-auth route requires the explicit
INTERIOR_ANONYMOUS_MCP_ENABLED=1 production environment flag.

Anonymous keys are bearer capabilities: only send to the same trusted
Interior MCP endpoint; never include in Viewer URLs or diagnostic logs.
