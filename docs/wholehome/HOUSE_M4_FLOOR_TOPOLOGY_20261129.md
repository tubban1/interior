# House M4.1 — authored floor-aware room topology

Increment on the canonical Draft PR #215, not a release. Reuses the
existing analytic curved_wallgraph and realworld geometry audit; no new
MCP tool, project store, database, or compatibility layer.

- Exact straight shared-wall endpoints are normalized into atomic parts,
  including T-junctions and rotated floor plans. No offset wall snapping.
- Each storey can declare room_layout: {spaces, wall_thickness_cm}; each
  space has id, purpose, category=indoor, and an analytic closed boundary.
  Room and wall identities are scoped by the containing level_id.
- required_features including room_topology requires a valid room graph on
  every storey. Without an authored layout no rooms are invented.
- Authored structural voids/columns are subtracted from usable room area.
  A room partition crossing an exclusion fails closed. A wholly enclosed
  exclusion is deducted without pretending its source boundary is a hole-free floor.
- Existing House revision source validation calls the same scene builder.
  Persisted evaluation includes only room count/status, not derived graphs.
- Room topology is data-only. No interior partition mesh, egress, room
  generation, furniture, UI room editing or live persistence is accepted.
  Partial analytic curved-wall overlap normalization remains open.

Local Mac Python 3.12 / Shapely 2.2.0:
48/48 focused tests passed across T-junctions, House floor topology,
curved wallgraph, curved geometry and real-world profile audit.
Synthetic two-level fixture: 3 rooms per level, 80 m2 gross each,
ground 79.84 m2 usable (column), upper 76 m2 usable (stairwell).
Tests reject overlapping rooms, cross-column partition, unsupported fields,
missing mandatory storey layout, and false measured provenance.
No production data or new resources touched.
Full integration/DB/browser and independent CI remain release gates.
