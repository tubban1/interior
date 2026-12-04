# Unified Interior House UI — integration and acceptance (2026-11-29)

> Historical M2 geometry-only milestone. The subsequent M3 iteration adds
> private structural save/edit/revisions/Undo and explicit verified straight
> stair treads. See `HOUSE_M3_STRUCTURE_STAIRS_20261129.md`. M2's
> persistence limitations below describe the original #212 state only.

## Scope and layering

House is a **focus level of the SAME Interior MCP card**, not a fourth
independent product. It joins Room (one room) and Home (one dwelling level):

- `scope=room`: verified single room and existing revisioned editor;
- `scope=home`: existing verified single-floor residence + revisions;
- `scope=project`: arbitrary-purpose project **at one floor**;
- `scope=house`: new physical 1–12 storey building **geometry preview**
  via `plan_design` using `interior.realworld.site.v1` source. Not saved.

**Dependencies:** PR #210 real-world/curved WallGraph kernel (which depends
on #209/#207) plus PR #211 unified room/home UI and brand. This branch
combines both without modifying either deployed production entrypoint.
Do not merge the combined branch before its dependencies and full release
gates pass. No Vercel/Neon resources created.

## End-to-end contract

`plan_design` with `{"schema":"interior.design.brief.v1",
"scope":"house","house":{"schema":"interior.realworld.site.v1", ...}}`
calls the same source validator as PR #210, with
`audit(site,include_meshes=True)`. The actual source must supply:

- Each storey: precise elevation, clear height, ordered analytic
  `line/circle_arc/ellipse_arc` closed boundary, typed floor voids
  (`stairs_void`, `shaft`, `atrium`, `courtyard`) and solid structure
  (`column`, `core`, `retained_wall`).
- Vertical connectors: real floor IDs, footprint and accessible
  landings, with **≥50% uncovered upper-slab opening** and no
  intersection with fixed structure.
- Source provenance: explicit `concept` or `user_measured` on
  **every** outline, void, structural element and connector. Mixed
  origins are labelled `mixed_declared_sources` rather than measured.
- Mandatory user shape: `required_outline_kind` is re-verified
  against **actual** contour families; requesting `elliptical`
  for a rectangular level fails, even if the server could draw that
  rectangle.

The response is `interior.house.scene.v1`, always
`status=geometry_validated_only`, `saved=false`,
`full_3d_complete=false`, `release_approved=false`. A separate
`cloud/wholehome/house_scene.py` exports the *source-validated* floor
triangles with true holes, wall triangles, construction cores and
per-storey metadata. It keeps exact analytic perimeter lengths and
arc radii in addition to display-only sampled contours. It refuses
preview mesh complexity >24,000 triangles instead of truncating.

The existing ChatGPT MCP App resource is reused. `wholehome/ui_runtime.py`
inlines the identical shared dimension, first-person and House viewer
runtimes inside the sandbox; the standalone public room/home viewers
continue to reuse the first two runtimes. The House-specific geometry
controller is only activated on a validated House scene.

## Actual front-end interactions

- House select floor (elevation and floor ID) and switch between 2D
  floor, 3D building (individual floor or stacked all floors), and
  first-person on the selected floor. No fake shared floor outline.
- Real 2D floor triangles keep the stairwell/atrium/courtyard hole
  **empty**; voids outlined orange and fixed structure darker.
  Exact exterior boundary segment lengths are on by default.
  Ellipse/circle arcs retain analytic radius and length labels even
  though their start=end.
- Click a fixed obstacle or opening to show occupied width/depth;
  click it again to hide; never misrepresent footprint as a measured
  manufactured part. Room/Home click policy remains unchanged.
- 3D uses the same Three.js rendering stack and real validated triangle
  indices; double-sided external walls, opening sides, and columns are
  actual collision meshes. No substitute doors, roofs, stairs or GLBs.
- First-person spawns on usable space *excluding* voids/fixed obstacles,
  has WASD/mouse and phone controls, ray-tests wall meshes and is
  constrained to the selected floor polygon. Changing storeys from
  first-person exits into a **new storey overview**; it does not assert
  that a staircase without a 3D tread model is physically traversable.

## Deliberate safety gate (fail closed)

`create_design(scope=house)` returns
`HOUSE_PERSISTENCE_NOT_VERIFIED` and no project ID/key.
MCP card has no edit/save/Undo controls in House mode. This avoids
presenting a disposable preview as a genuine saved multi-level project.
No independent review has yet verified real House materials, windows,
stairs, furniture or production projects. No local building-code or
BIM/IFC certification. The single-floored Room/Home persistence is
untouched.

## Local QA evidence

- **10** backend geometry/capability tests: real two-storey & slab
  opening, column, elliptical 180㎡, nonconforming mandatory shape,
  invalid site, exactly-one-scope checks, explicit save refusal,
  unmeasured and mixed provenance.
- Node trust-boundary and exact dimension/navigation tests: actual
  mesh indices required, never report finished House, full-circle
  ellipse numeric radius/length, visibility and walkable spawn.
- Browser Chrome/Playwright (local **synthetic audited site**, not
  production): 1180×850 desktop and 390×844 phone **both PASS**
  real geometry floor selection, clickable stairwell measurements,
  actual stacked triangle models, first-person W movement and explicit
  storey teleport. Test scripts `tests/browser_house_qa.js`
  / `tests/qa_unified_ui_server.py`. The browser specimen contains
  no real GLB or live authorized project.
- Regression result from the current branch should be appended after
  running the repo's focused unittest suite and GitHub Actions.

## Remaining release criteria (not waived)

A production **complete** House needs real stair treads, door/window
openings on curved walls, floor-aware room planning and collision
graphs, published GLB furniture on all floors, first-person **actual
stair traversal** across validated levels, persistent projects with
revision/Undo, a robust independent Windows/Ubuntu CI matrix and
live ChatGPT authorization/saved/reopened E2E. This PR does not claim
those capabilities. Require separate signed-off evidence before merging
or deploying House.
