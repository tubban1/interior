# Interior House stage 3 — persisted drafts and straight-flight geometry
2026-11-29 · Engineering acceptance — NOT a complete certified 3D House

## Architecture: ONE Room / Home / House system

Base: existing draft PR #212 which contains #211 shared native MCP app and
#210 real-world analytic geometry kernel. Changes stay in the same unified
`plan_design/create_design/get_design/edit_design/get_scene/undo_design`
MCP tools; **no House-only tool registry, V1 compatibility layer, Neon
branch, new Vercel project or second project table**.

`scope=house` stores `interior.house.project.v1` in the existing
`wholehome_projects` + `wholehome_project_revisions` (JSONB, append-only).
Persistence uses exactly the existing private capability ownership and
verified-source daily/network quotas, 30-day retention, optimistic revision
locking, idempotency receipts and append-only Undo. It never stores a
project key as a public URL. Only a **geometry-only draft** is saved;
`full_3d_complete=false`, `release_approved=false` always.

Existing Room/Home behavior and validations continue unchanged.
New House `edit_design` operations (typed, no legacy fallback):
- `set_house_level`: existing complete level and matching ID, preserving
  other levels' exact source digests. Changing a `user_measured` envelope
  requires `confirm_measured_outline_change=true`.
- `set_house_connector`: complete existing connector, matching source ID.
  No unverified new stair connections without revalidation.
- `replace_house_site`: complete new source requires explicit
  `confirm_replace_site=true`.

Every write is rechecked against the same physical geometry, upper-floor
stairwell openings, structural obstructions, jurisdiction source and
mandatory user outline (elliptical/circular/etc). Invalid mutations never
create a revision. The unified native MCP card exposes narrow House controls
for updating *level elevation and clear height*; they call the same
authorized tool with `expected_revision`, then refetch and display the
saved version; Undo restores the prior structural geometry. Other
architectural changes use the typed MCP operations.

## Real straight-flight stairs (opt-in and fail closed)

For a connector `kind=stair` the source may specify:

```json
{
  "stair_geometry": {
    "kind": "straight_flight",
    "run_start_cm": [380, 130],
    "run_end_cm": [380, 580],
    "width_cm": 90,
    "riser_count": 18
  }
}
```

This does NOT fabricate a stair from a mere connector icon. The geometry
validator checks: lower→upper source direction, physical measured
run/rise, usable 24–36 cm tread depth and 10–21 cm rise, 75–250 cm
width, correct end landings within 100 cm, full width wholly in the
verified connector footprint and one real upper slab opening, both
envelopes and no fixed load-bearing structure interference.
These are **engineering sanity thresholds, not Swiss/other code rules**.

For an accepted 3m rise / 4.5m run and 18 risers, deterministic 3D
meshes contain precisely 18 real raised solids / 216 triangles, 25cm
tread depth and ~16.67cm riser. A missing stair geometry remains
`footprint_and_landings_only`; the UI does NOT render hypothetical
treads or allow it to be walked.

The same native Three.js scene now renders actual tread mesh.
`InteriorNavigation` gets an optional floor-height callback from
the validated flight, samples its stair risers and checks the selected
floor/flight footprint as the person walks; level ID changes only when
reaching a validated upper/lower endpoint. On a source without validated
3D flight, the original explicit floor-selector remains view-only.
The UI adds a **From stair entrance** control only when a real flight
is present, so the user can start at the defined bottom rather than
guessing where the flight is.

**Still unsupported / release BLOCKED:** switchback/spiral stairs,
risers and handrails checked against regional law, lifts and ramps
with live physical traversal, glass/safety rails, full room topology
and furniture on each level, curved-wall openings and all G1–G8
live real-world verifications, actual saved House with complete editing
on all structural elements, independent Windows/Linux CI and
live ChatGPT user-authorized production acceptance.

## Reproducible QA

- PostgreSQL: `tests/test_house_real_store_e2e.py` runs
  `001_owner_designs.sql`, `v2_001_projects.sql`,
  `v2_002_creation_guard.sql` in a **private throwaway local PG cluster**;
  verifies create/replay, owner secrecy, no duplicate writes, safe geometry
  edit, unexpected edit rejection, optimistic version conflict, Undo,
  repeated Undo and deletion/tombstone semantics.
- Geometry: `tests/test_house_straight_stairs.py` checks 3D step count,
  stair height and tread depth, rejected unsafe run, uncovered upper
  slab, invalid landing, excessive width and no silent geometry fallback.
- Native UI/trust boundary: `tests/test_interior_house_view.js`,
  `tests/test_interior_view_controls.js`, plus the app resource
  injection tests.
- Browser: `tests/browser_house_stair_walk_qa.js` uses a locally
  audited two-storey House (never a production project) and requires
  a real upper-floor change caused by first-person walking, not by
  changing a dropdown. `tests/browser_house_qa.js` checks other
  source contracts and Room/Home tests remain independent.

Review the exact current CI run; GitHub Actions previously could not
start on Ubuntu/Windows due account payment / spending limit.
Keep this PR **draft** until missing production and safety gates pass.
