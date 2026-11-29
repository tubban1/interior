# Interior — independent ResPlan 17,000-plan geometry benchmark

Date: 2026-11-29. **Geometry only, NOT full design or 3D acceptance.**

## Authentic source and reproducibility

- Dataset: [ResPlan](https://github.com/m-agour/ResPlan), 17,000
  vectorized residence plans derived from real-estate listing floorplan
  renderings, **not** surveyed structural BIM as-builts.
- Data terms: [CC BY 4.0](https://github.com/m-agour/ResPlan/blob/main/LICENSE)
  over contributors' annotations and data rights; attribution required.
  Geographic representation is not worldwide or independently verified.
- File: `ResPlan.zip`, 100,106,537 compressed bytes; SHA-256:
  `f718de8865e51bbe93b49b584798e3c536ed6b4b8a5d32f01b56812f389aeb46`.
  Raw dataset/pickle **NOT** checked into Interior Git.
- Only `inner` boundary polygons are tested: these approximate the inner
  footprint of a listing floor plan, **not the outer construction facade**.
  Per-plan coordinates are transformed from dataset pixels to conceptual
  centimetres using a declared `net_area` when available; missing net
  area uses `area` as a clearly labeled **gross proxy**, not invented net
  area. There is no room or wall type extraction, 3D, structural
  certification, actual jurisdiction, or furniture placement.
- Research CLI pins archive digest and restricts pickle globals to the
  three classes/functions seen in this exact archive. Run offline on an
  isolated computer; never accept arbitrary user-uploaded pickle.
- Deterministic run:
  `python tools/wholehome_resplan_benchmark.py --zip ResPlan.zip --limit 0`.
  Main JSON metadata is `realworld_resplan_benchmark_v1.json`.

## Results — 17,000 out of 17,000 source records examined

| Measure | Initial kernel | After source-provenance-preserving cleanup |
|---|---:|---:|
| Total floorplans | 17,000 | 17,000 |
| Polygon geometry accepted | 15,561 | **15,768 (92.7529%)** |
| Total not accepted | 1,439 | **1,232** |
| Exact duplicate plan vectors excluded | 745 | 745 |
| Multiple disconnected components | 124 | 124 |
| Unknown internal-hole semantics | 281 | 281 |
| Too many vertices (>128) | 4 | 4 |
| Degenerate analytical area | 77 | 77 |
| Out-of-range coordinate after area scaling | 1 | 1 |
| Zero-length annotated edges | 207 | **0** (explicitly logged) |

Exactly **207** annotation-level edges shorter than **0.01 cm**
after conversion were removed from 207 otherwise valid conceptual
polygon inputs. The importer checks relative area drift ≤0.01% and
logs both changed input records and removed micro-edges. This is
**not** a rule for user-measured construction coordinates, which remain
unmodified and must fail if inconsistent.

Of the **15,768** accepted *geometry* records:
- 10,657 have dataset `net_area` scaling evidence.
- 5,111 use dataset total `area` as an explicit gross proxy.
- Source-shape families are mostly orthogonal concave because this
  benchmark uses *interior floor outlines*, not exterior footprint
  shells. Do **not** infer prevalence of worldwide house shapes.

**Critically: 0 of these cases has passed full three-layout generation,
V1/V2 G1–G8 furnishing/circulation, native editable GLB-based 3D,
save/reopen/undo or live MCP acceptance.** This is a geometry stress
test, not a residential 3D product quality score. All unsupported
multipolygons and ambiguous holes remain counted as failures rather
than silently discarding part of the house.

## Failure-driven next stages

1. **Disjoint wings, mezzanines and attached exterior spaces:** model
   multiple connected/disconnected regions explicitly without
   cropping source or inventing walls.
2. **Unknown hole semantics:** accept only with labelled stairwell,
   shaft, atrium or courtyard evidence; do not declare unknown holes
   to be courtyards.
3. **Measured scale provenance:** do not claim survey-grade geometry
   where only raster metadata or gross-area proxies exist.
4. **Physical 3D and floor circulation:** G1–G8 on actual walls,
   obstacle clearance, stairs through a real upper-slab opening,
   accurate door-window meshes and published furniture/fixtures.
5. **Full system:** unify #199 (real measured rectilinear L and
   role-based search) with #209/#210 analytic geometry, implement
   editor/save/Undo, run multi-region licensed plans and full
   Windows/Ubuntu CI, then release only on independent production
   acceptance. GitHub Actions job starts remain billing blocked.

No claim of global generalization or production acceptance is made.
