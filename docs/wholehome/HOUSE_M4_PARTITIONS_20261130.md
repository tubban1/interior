# M4.2 partial: physical floor partitions and authored internal openings

Existing unified House path, no new service or store. Shared RoomGraph produces one wall for each two-sided exact analytic edge, including straight T-junctions and matching arcs. Unmatched interior seams fail closed. Reuse the existing wall mesh algorithm on an open analytic path. Optional `room_layout.partition_openings` contains `{id, wall_id, kind, offset_cm, width_cm, height_cm, sill_cm}`. Use the returned physical `offset_origin_cm` (canonical smaller endpoint) and length. No fabricated openings. Reject invalid, overlapping, too-close-to-junction, or too-small passable openings, structural intersections and connector footprints/landing clashes. Curve curvature must accommodate wall thickness. Validated openings are voids, not furnished door/window products.

The same House viewer draws solid spans in 2D, physical triangle meshes in 3D, includes walls in navigation colliders and avoids spawning inside partitions. Typed `house_set_room_layout` uses existing project revision store, explicit confirmation, whole-building revalidation and Undo. Stored result remains compact. Geometry status is intentionally not completion or egress certification. Exact shared arcs supported; partial arc matching is not generalized; facade openings, furniture, physical leaf/swing, egress, full curved Room/Home planning and full live auth/UI are still release blockers.

## Evidence
- 97/97 local focused Python MCP HTTP/core/geometry tests including seven partition-specific tests (straight and curved openings, stable direction, invalid overlap, physical column clash, typed edits).
- 7/7 real disposable PostgreSQL integration tests, including save, reopen, invalid rollback and Undo of room partition layout; no production database.
- 53/53 additional UI contract, parameter, modern MCP, general planning and cutover checks; Node House trust boundary and shared navigation checks passed.
- New partition UI not yet exercised in actual WebGL browser, live ChatGPT or full cross-platform CI. No production deployment.
- Full handoff remains NO-GO pending remaining functionality and independent end-to-end acceptance. See UNIFIED_MCP_RELEASE_GATE_20261130.md.
