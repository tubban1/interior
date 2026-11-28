# Curved WallGraph C1 — actual parametric shared walls and real terrace topology

**Status: development prototype, not released; C1 partial.**

All new code uses only `interior.curved.project.v1`; no rectangular
fallback and no compatibility shim for old `boundary_cm` geometry.

## Implemented

- `curved_wallgraph.build(project)`: takes the analytic
  `residential_shell` plus explicit analytic room/terrace boundaries.
  Room tiling and containment are topological operations on 0.25cm
  chord-sampled polygons, with 0.5% maximum area closure discrepancy.
- Indoor enclosed area is analytically sourced from the original line/
  circular arc/rotated elliptical arc boundaries. Render polygons are
  never used to *redefine* the user's required ellipse.
- A wall registry hashes direction-independent quarter/half/end geometry
  samples to create **one physical wall entity** for matching room faces.
  Two indoor rooms share one actual chord wall; a room and an outdoor terrace
  share the same curved facade wall entity rather than fabricating a second
  edge. Any surface claimed by three rooms is rejected.
- A terrace is an **outdoor** `category="terrace"` space, wholly separate
  from indoor floor area, and must share >=75cm physically with an indoor
  room along the real facade. It cannot be silently renamed to balcony.
- Openings use physical arclength along the true parametric facade,
  attach to a real wall ID, validate no overlapping openings, enforce
  75cm minimum passable width, and confirm a declared terrace is actually
  connected to a relevant facade opening.
- Optional mesh output uses the same parametric shell and actual opening
  voids produced in C0; not a bounding rectangle.
- `shapely==2.2.0` is a pinned geometry dependency of this new kernel.

## Independent 180m² ellipse test

The C1 fixture is a 180m² ellipse partitioned into two analytic half-ellipse
rooms, plus a separately modelled outdoor upper semi-elliptical ring terrace
with a genuine curved common wall and a 100cm French-window connection.
The three selected orientations are 0°, 27°, and 110°.

This tests wall sharing, indoor area closure, terrace classification,
curved opening anchors and consistency. It is **not** the requested
completed 11-space furnished 180m² apartment.

## Still blocked — must not be marked as completed C1–C5

- Complete arbitrary curve-offset wall solids, near-tangent robust
  intersections and separate inner/outer wall-face surfaces.
- Real G1–G8 applied to all curved rooms, fixture-front clearance,
  door-swing and published GLB placement; current C1 uses only geometric
  containment and non-overlap, not the production residential solver.
- Complete 180m² 11-space ellipse with a terrace, *three* different ranked
  layouts; 60m² mixed semicircle and randomized unknown shapes.
- Native ChatGPT Viewer and edit tools rendering these triangle meshes;
  save/reopen/Undo and deterministic multi-revision geometry fingerprints.
- Cross-platform full suite and live production MCP/hosting E2E;
  Actions are currently billing-blocked. No merge or deployment permitted
  until these pass.

## Exact test commands

```bash
python -m unittest tests.test_wholehome_curved_geometry \
  tests.test_wholehome_curved_wallgraph -v
```

All numeric geometry in cm, provenance in
`residential_shell.coordinate_basis`. Invalid mandatory shapes fail closed.
