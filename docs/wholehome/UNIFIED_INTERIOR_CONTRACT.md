# Interior unified project / MCP contract (development, not yet released)

**Product name:** Interior. There are no user-facing V1/V2 products or selectors.

## One model

A `Project` has one or more `Space` entries, real WallGraph geometry,
published GLB assets, and append-only revisions. New unified projects **only**
write to the existing `wholehome_projects` and `wholehome_project_revisions` store,
including single rooms. They use the V2 project-capability key, existing
per-source/network quotas, idempotency and optimistic revision guard.

Existing `drafts` (previous V1 records) are **not modified** by this branch.
A release switch must handle currently active 30-day private drafts explicitly
before retiring the old MCP tool names. No dual writes and no silent
migration without authorization; a one-time migration or clear 30-day
sunset is required before a production cutover.

## One eight-tool MCP

- `get_capabilities`: one discovery/routing entry
- `plan_design`: room or whole dwelling, **read only**
- `create_design`: one project key, one revision history
- `get_design`: get the current project and its version
- `edit_design`: add/remove/update furniture, direct movement, room/door/window
  changes, full-plan replacement (explicitly confirmed room-to-home upgrade)
- `get_scene`: one native 2D/3D interactive editor
- `undo_design`: immutable revision
- `delete_design`: delete owned project

Tools are registered via `unified_mcp.create_server` only when
`INTERIOR_UNIFIED_ENABLED=1`; the production default is **off**.
Under this flag the legacy V1/V2 MCP tool registries are **not** registered.
One reused HTML editor changes its RPC bindings at resource render time,
without duplicating GLB files or the 3D render engine.

## Agent responsibility

The caller translates normal language into `scope=room` only for a single
existing room. Requests about a dwelling, one-bedroom-one-living-room home,
separate rooms, floor outline or inter-room openings use `scope=home`.
Users never need to know tool names.

Single-room dimensions `clear_width_cm` and `clear_depth_cm` mean
**clear internal size**. `assumed_wall_thickness_cm` defaults to 20cm and is
explicitly tagged as an **assumption**, NOT a measured existing structural
fact. The solver never invents an exterior entrance or a window in room mode.
A room with no furnishings must opt into `allow_empty_room=True`.

The planner must reject mandatory `curved`/`semicircular` outlines with
`CURVED_OUTLINE_UNSUPPORTED`; never turn a half-arc home into a finished
rectangular `multi_use` room. External jurisdictional building-code checks
belong to the Agent/professional, not to a fabricated internal rule set.

## Validation and safety

The previous V2 G1 and G5 **shared-wall/indoor-door** requirements are
`not_applicable` only for a plan explicitly declared `plan_scope=room`
with **exactly one** room. G2/G3/G4 and published-furniture G7 are still
checked. G6 verifies actually supplied doors where present but does not
manufacture an entrance to a room-only design. V2 dwelling gates are unchanged.

V1's actual `engine.compile_scene` validates every added/removed/updated
furniture item. Raw XYZ, unpublished forms, unreviewed material slots and
missing parameter tiers do not bypass validation. Deleting an anchor item
with dependent relative placements raises `FURNITURE_HAS_DEPENDENTS`.
A change from one room to whole home requires an explicit
`confirm_scope_upgrade=True` on `replace_plan`, and the resulting entire
home must pass all ordinary gates.

Color edits use existing vetted `appearance.material_colors`; those exact
semantic material slots are propagated to the 3D editor and applied to
cloned mesh materials (no cross-instance tint leakage). Old uncolored V2 plans
keep the original projected shape/fingerprint.

## Evidence from this development branch

| Check | Outcome |
| --- | --- |
| New unified core tests | 9/9 PASS |
| Real MCP HTTP/ASGI protocol tests (fake DB) | 5/5 PASS |
| Original V1 noauth protocol | 15/15 PASS |
| Original V2 furniture edit gates | 4/4 PASS |
| Original V2 ChatGPT app/resource checks | 6/6 PASS |
| Native editor JS UTF-8 Node syntax check | PASS |
| Imported `main` with unified flag | 8 tools, PASS |
| Production Neon migrations / actual user data | NOT RUN |
| Real ChatGPT card drag/edit/save/reopen | NOT RUN |
| Full 200m² / deterministic across process hashes | NOT COMPLETE (NAS execution too slow) |

## **NO-GO** cutover gates

1. Complete the remaining V1 room finishes/wall themes, geometry-tier parameter
   interactions and user-facing editing controls in the unified card; a
   successfully stored paint color must be visible on the actual GLB.
2. Real Postgres tests for user-owned private projects, 30-day TTL,
   idempotent create/edit/undo, concurrent version conflict, quota isolation,
   anonymous keys and one-time migration/sunset policy.
3. 200m² existing V2 golden fingerprint, minimum ordinary and compact homes,
   doors/windows, G8, browser 2D/3D, real GLB loading and input source guard.
4. Integrate the separately reviewed global planning work from draft PR #199
   only after it passes its own gates; do not mix unreviewed work into this PR.
5. Independent review; explicit production GO. The source branch itself
   does not deploy or set `INTERIOR_UNIFIED_ENABLED`.

Reference tests: `tests/test_unified_design_core.py`,
`tests/test_unified_mcp_protocol.py`.
