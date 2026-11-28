# Interior V2 — analytic curved-geometry kernel (Issue #208, stage C0)

**Technical prototype only. NOT full curved-home support, NOT deployed.**
This stage is stacked on PR #207, which must still reject unsupported ellipse
requests in the published tools. It is deliberately separate from the
rectilinear V1 and M2 geometry and cannot claim the user's 180㎡ ellipse is
already created.

## Implemented and tested

- `cloud/wholehome/curved_geometry.py`: an analytic, source-preserving
  boundary contract `interior.curved.boundary.v0` composed of connected
  straight lines, circular arcs, and rotated elliptical arcs.
- Physical lengths in centimetres. The signed area is **analytic** via Green's
  theorem, so a 180㎡ ellipse is not mistaken for its 229㎡ bounding rectangle.
  A cached Simpson arc-length table provides tangent/normal/physical-distance
  anchors for curved doors and windows, not XY offsets along a fake straight wall.
- Fail-closed guards for non-finite coordinates/radii, unclosed paths, invalid
  sweep, small area, and sampled self-intersections. Coordinate provenance
  is explicit (`concept` vs. `user_measured`).
- `cloud/wholehome/curved_mesh.py`: deterministic, indexed 3D floor and
  curved-wall triangle meshes. Wall mesh preserves door/window sill/head
  voids and reports physical arclength spans. It uses capped **per-chord
  prisms**, not final watertight CAD solids.
- Independent kernel regressions include a rotated 180㎡ ellipse, a true
  semicircle plus its diameter, clockwise orientation, opening anchors,
  invalid shapes, actual opening holes, and strict JSON mesh serialization.

## Example source boundary, cm

```json
{"schema":"interior.curved.boundary.v0","coordinate_basis":"concept",
 "segments":[{"kind":"ellipse_arc","center_cm":[200,-300],
              "radius_x_cm":1000,"radius_y_cm":572.9577951308232,
              "rotation_deg":23,"start_deg":0,"sweep_deg":360}]}
```

This gives analytically 180㎡, independent of rotation. No rectangular fallback.

## Remaining blockers before acceptance of Issue #208

1. **Curved WallGraph**: shared walls, bounded-tolerance thick-wall offsets,
   real room/terrace containment, exact area closure, structural collision.
2. **Actual curved openings**: G1–G8 and door-swing checking, doors/windows
   with geometry based on physical arclength, on both sides of shared walls.
3. **Native editable Viewer**: load mesh buffers, materials and GLBs,
   change curved wall/opening, persist, reopen and undo without losing the
   parametric source or an identical geometric fingerprint.
4. **Full generative planning**: three distinct 180㎡ ellipse layouts with
   real terrace (not a balcony), 60㎡ semicircle/mixed line-arc, and
   non-axis-aligned ellipses. All must pass property-based and E2E tests.
5. **Production readiness**: old rectangular/U tests, public V1 nine-tool
   contract, true host bundle and live MCP end-to-end acceptance.

## Important numerical qualifications

Area is analytic. Physical arclength uses 1024 cached Simpson intervals and
a local quadrature; geometry sampling uses 0.5 cm midpoint-chord tolerance by
default. Self-intersection screening uses a coarser 2 cm sampled curve and is
**not** mathematical proof against near-tangent sub-centimetre crossings.
Floor mesh area and relative error are reported separately. This is a
prototype render mesh, not certified watertight 3D manufacturing geometry.
