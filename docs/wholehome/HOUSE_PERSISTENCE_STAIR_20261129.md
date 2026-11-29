# Interior House — ONE persistence and stair implementation (2026-11-29)

**Status: Draft PR, not merged or production deployed.** This work adds
private revisioned House geometry to the **same** Interior Room/Home/House
MCP tools and native ChatGPT editor. It is stacked on #213, which owns the
single authoritative real stair geometry and first-person traversal system,
and #212/#211/#210 underneath. **No second stair module, forked UI, V1
compatibility shim, Neon project, Vercel deployment or database migration.**

## Architecture and provenance

A private `scope=house` request uses `interior.realworld.site.v1` as
its geometric source. `interior.house.project.v1` binds that source and
the *original mandatory exterior shape*. On every edit, geometric
validation re-runs all level envelopes, real floor slabs/holes, fixed
columns, physical stair/lift/ramp connectors and the mandatory contour:
an original ellipse cannot silently become a rectangle.

The existing `wholehome_projects`, `wholehome_project_revisions`,
`wholehome_project_receipts`, and `wholehome_creation_events` tables
provide the same auth, source/network quotas, transactionally serialized
creation, optimistic `expected_revision` checks, immutable idempotency
receipts (including late replays), pruning, 30-day retention and Undo
semantics as Room/Home. Anonymous project keys are private capability
strings, never placed in URLs or user-facing copy.

`create_design(scope=house)` now creates a **geometry-only** private draft
after validation. `get_design`, `edit_design`, `get_scene`,
`undo_design` and `delete_design` all reuse these existing unified tool
names and the shared project store. House editing operations are typed
and narrow:

- `set_house_level`: replace a source-provenanced existing level, with
  `confirm_measured_outline_change=true` required to alter
  user-declared measured exterior geometry;
- `set_house_connector`: replace an existing physical connector,
  rechecking upper slab openings and landings;
- `replace_house_site`: explicitly replace all source levels only with
  `confirm_replace_site=true` and **no weakening** of mandatory shape.

Every changed level/connector has its own source digest. The store checks
the edit's declared scope and revalidates before opening its commit lock.
A stale revision must fail; Undo appends a **new revision** restoring
prior source rather than mutating history.

**Storage optimization:** Each durable revision stores analytic building
source, approved area/provenance metrics and fingerprints. Display-only
triangle arrays are discarded from the stored `result`; after a valid
private project key is verified, `get_scene` reconstructs the physical
3D scene from the exact source geometry. This avoids repeatedly storing
huge derived meshes in Neon JSONB and revision receipts.

## Single 3D stair engine

Do not import a second, subtly different straight-stair parameter scheme.
Use **only PR #213** `cloud/wholehome/house_stairs.py` and its
`interior.house.stair.straight.v1` `stair_profile` source. That module
validates explicit width, source provenance, step count, riser/tread
bounds, real lower/upper landings and upper-floor void, then returns
real 3D solid treads and an upper platform. The same shared
`interior-house-traverse.js` and `interior-navigation.js` navigate
between actual verified storeys; an abrupt floor-height jump or a stair
without a verified profile is never interpreted as a real climb.

No synthetic Blender furniture models or independent web editor are
created. Source authority stays with the parametric geometric kernel.

## Verification

- Real, **isolated local PostgreSQL** test
  `tests/test_house_real_store_e2e.py` runs existing schema migrations in
  a disposable cluster, verifies successful create, exact idempotent
  retry, owner auth denial, scoped edit, optimistic revision conflict,
  invalid geometric change refused, Undo, delete, and late retry refusal.
  Production Neon is NOT touched by this test.
- `tests/test_house_compact_persistence.py` asserts no derived 3D
  triangle arrays are saved in project revisions and that authorized
  `get_scene` re-generates the same #213 physical stair mesh.
- Room/Home/House targeted cross-module suite and #213 Node tests cover
  the original first-person controls and true 3D staircase.
- `tests/browser_house_edit_qa.js` verifies the **same** native
  ChatGPT editor's House geometric source changes, private tool
  invocation, refresh and Undo against a **mock connected-tool host**.
  It does not certify live ChatGPT permissions or production Neon writes.
- #213 Chrome browser test checks an authenticated-looking **synthetic**
  House stair scene; it is not a proof of actual building code compliance.

## Mandatory release gates

The House is a **saved architectural GEOMETRY draft**, not a complete
furnished/certified multi-storey construction-ready 3D building.
`full_3d_complete=false`, `release_approved=false` remain enforced.
Still missing: complete cross-floor RoomGraph and G1–G8, published
furniture GLBs on every floor, curved-wall doors/windows, stair handrails
and headroom, lifts/ramps and non-straight stairs, regional regulations
and real end-to-end production create/edit/reopen. GitHub Actions
Ubuntu/Windows jobs currently cannot start because of account billing
or a spending-limit restriction. **Do not merge or deploy solely on
local evidence.**
