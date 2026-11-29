# Interior House: source-explicit straight-stair 3D and traversal (2026-11-29)

**Scope:** stacked on draft PR #212. Geometry-only House retains
`full_3d_complete=false` and `release_approved=false`. No new site,
database, legacy adapter, made-up tread, railing, source measurement,
door/window or published GLB.

## Source geometry

Existing `interior.realworld.site.v1` vertical connector remains the
authoritative stair-to-storey relationship. The optional
`stair_profile` is deliberately **not inferred** from its footprint.

Supported physical straight-run profile (one straight flight per
validated connector):

```json
{
  "id": "stair_a",
  "kind": "stair",
  "from": "ground",
  "to": "upper",
  "footprint": "<unchanged source-verified curved.boundary.v0>",
  "from_landing_cm": [400, 120],
  "to_landing_cm": [400, 665],
  "stair_profile": {
    "schema": "interior.house.stair.straight.v1",
    "coordinate_basis": "user_measured",
    "run_start_cm": [400, 155],
    "run_end_cm": [400, 603],
    "width_cm": 100,
    "steps": 16,
    "top_platform_width_cm": 100,
    "top_platform_thickness_cm": 12
  }
}
```

The system derives 16 actual tread prisms + one real upper bridge
platform between the explicitly supplied run end and already-audited
upper landing. In this test example: 300cm floor elevation change,
18.75cm rise and 28cm going per step. Real geometry comprises
136 vertices and 204 triangles, not a stock staircase GLB.

## Fail-closed gates

1. Real-world audit still checks stacked floor elevation separation,
   all envelopes, upper floor slab openings, structural conflicts and
   accessible lower/upper landings.
2. If source declares a stair profile, validation checks mandatory
   coordinate provenance, 10–40 explicit steps, finite/positive
   dimensions, width 70–200cm, rise 12–20cm, going 25–35cm,
   connector footprint containment, full flight inside a genuine
   *upper stairwell* hole, fixed-structure nonintersection, both
   landings within 80cm, and aligned upper bridge width/thickness.
   This gate runs even in geometry-only `audit`, so the common
   project store cannot accept an invalid profile and later fail
   when rendering its 3D meshes.
3. If there is no profile, `stair=null` and
   `geometry_status=footprint_and_landings_only`; the renderer does
   not invent 3D treads and the walk resolver cannot cross floors.
4. Stair's upper bridge is a **solid** with actual supplied thickness.
   Without the bridge, the end of a stair inside a stairwell hole
   must not become invisible walkable space.
5. Physical walk resolves each XY step's *actual tread top elevation*
   and rejects upward/downward changes >21cm per move. Walking into
   an upper void or the underside of a high step cannot fall back
   to the ground plane or teleport between stacked floors.
6. The native Interior ChatGPT card reuses the same first-person
   controller. It adds a clearly labeled **start at bottom of stair**
   action; choosing it is a visible start-point jump, while actual
   traversal thereafter updates the camera altitude continuously
   step-by-step and selects the upper level on arrival.

### NOT certified

Only one explicitly defined **straight flight** per link is supported.
L- and U-shaped staircases, split-level multi-flight/spiral stairs,
winder treads, elevators, ramps and stairs lacking a real profile
remain unwalkable. Even a validated straight profile is NOT a
building-code approval: no handrail/guardrail, headroom, fire egress,
accessibility, construction reinforcement, wind/snow loads or
occupancy-specific local regulations have been checked.
Room subdivision, door/window geometry, full GLB furnishing,
complete-house persistence and project save/reopen/Undo are separate
gates, with the persistence work isolated in its own branch. The
`full_3d_complete` flag stays false for all House scenes.

## Quality gates

- Python stair geometry regression: 9 cases, including actual
  16-tread mesh and explicit platform, invalid crossing of the
  connector footprint, landing mismatch, unsupported source,
  impossible riser, impossible going, and absent stair evidence.
- Existing physical-realworld and House contracts: 38/38 focused
  backend tests with this geometric change.
- Node: `tests/test_house_stair_traversal.js` verifies step-wise
  ascent and descent to 300cm, no arbitrary level jumps, no falling
  into a void, and no crossing when a profile is missing.
- Actual browser test:
  `tests/browser_house_stair_walk_qa.js` with the local auditable
  fixture served only by `tests/qa_unified_ui_server.py`.
  It starts at a source-provided lower landing and checks that
  pressing W reaches height 300cm and switches active floor to
  `upper`, without selecting a new level manually.
  Record pass/fail separately; never treat a static canvas or
  passing unit test as proof of live stair traversal.

## Branch and release

Stair changes are in an independent short-lived branch based on
draft #212. The other active multi-storey project-store worktree
was intentionally not modified. Integrate these only once its
changes are committed and tested; avoid duplicate worktrees and
unsupported production merges. No production service was touched.
