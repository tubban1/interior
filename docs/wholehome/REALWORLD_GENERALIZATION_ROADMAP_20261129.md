# Interior — Real-world residential geometry and generalization program

Updated: 2026-11-29. Engineering document for Issue #208 and draft PRs
#199 (rectilinear measured-L and planner role search), #207 (no silent
ellipse downgrade), #209 (analytic curved WallGraph), and this new
real-world profile. **Do not merge incompatible draft branches without
their integration gates.**

## What the source material establishes

- buildingSMART IFC 4.3's `IfcArbitraryClosedProfileDef` represents an
  arbitrary closed 2D profile; `IfcIndexedPolyCurve` describes line and
  circular-arc segments; `IfcBuildingStorey` and `IfcRelSpaceBoundary`
  formalize floors and space surfaces. This is *standards-inspired design*,
  not an IFC parser or IFC compliance certificate.
- ResPlan: 17,000 residential plans with metric vectorized room polygons
  and typed room-connection graphs. Published statistics: **43.2% of room
  polygons** (not dwelling shells, not worldwide homes) are rectangular.
  Dataset is concentrated in South Asian markets; regional transfer degrades.
  Authors specify CC BY 4.0 over their contributions (data), MIT (code).
  Duplicates and curation limitations must be accounted for.
- CubiCasa5K: 5,000 annotated floorplans and >80 object categories; it
  carries **CC BY-NC 4.0**, unsuitable for unrestricted commercial
  ingestion. Use only segregated noncommercial research, if permitted.
- Structural diversity must be grounded in measured sources. The
  priority order below is an *engineering risk/utility ranking* and
  **not** a purported frequency distribution across countries.

Source links:
- https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/HTML/lexical/IfcArbitraryClosedProfileDef.htm
- https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/HTML/lexical/IfcIndexedPolyCurve.htm
- https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/HTML/lexical/IfcBuildingStorey.htm
- https://github.com/m-agour/ResPlan (README + LICENSE)
- https://github.com/CubiCasa/CubiCasa5k (README + LICENSE)

## Shape-agnostic contract

One internal geometry representation for all real-world forms:
`line | circle_arc | ellipse_arc` connected into analytical closed
boundaries, with separate void and structural elements. No new
`ellipse_house_solver`, `L_house_solver`, or artificial bounding-rectangle
stand-in. User-measured coordinates are never silently reinterpreted as
fabricated design dimensions.

Real-world site schema: `interior.realworld.site.v1`

- `jurisdiction`: locality and ISO country evidence; country-specific
  construction-code compliance is **not** inferred from shape validation.
- `required_features`: typed hard constraints; missing or unknown
  constraints fail closed.
- `storeys`: explicit elevation, clear height, analytic envelope,
  `voids` (courtyard, atrium, shafts, stair openings), `fixed_obstacles`
  (columns, cores, shafts, retained walls); **no automatic repair
  that moves a load-bearing member**.
- `vertical_connections`: physical footprint and separate accessible
  landing points on both levels. Upper-floor stair holes are legitimate;
  naive `must have slab at both ends` checking is incorrect.
- Geometry-only output contains actual 3D indexed triangle floor, facade,
  courtyard and solid-obstacle meshes with elevations, and **explicit**
  `full_3d_complete=false`, `release_approved=false`. No viewer, GLB,
  saved project or building-code claim is implied.

## Practical coverage priority, not fake world prevalence

| Tier | What reality requires | Expected geometry validation |
|---|---|---|
| A | Rectangular, rotated rectangular, L/U/T, setbacks, convex/concave outlines | Complete analytic outline and topology; no forced rectangle |
| A | Oblique / angled walls, trapezoid, narrow apartment wings | Arbitrary line orientations, true angles and offsets |
| B | Columns, retained load-bearing walls, shafts, inner courtyards | Physical obstacles and floor voids, true negative area |
| B | Multiple levels, stairwell void, elevation difference | Per-storey geometry and real landing/connection validation |
| B | Exterior terraces, balconies, patios, open-to-sky spaces | Separate outdoor classification and physical access validation |
| C | Curved façades, rounded bays, semicircles, ellipses, mixed arcs | Exact parametric curves; bounded render tessellation |
| C | Sloping roofs, split levels, dormers, nonuniform walls, heritage curves | Explicit further engine stages, no false success |

A/B/C reflects staged implementation. It is not a claim that "A"
constitutes a measured percentage of worldwide stock.

## Delivered in this increment (geometry-only, no product completion)

`cloud/wholehome/realworld_profile.py` validates and reports:
- Rectangular, rotated, L/U/T, oblique convex/concave, ellipse,
  semicircle and mixed arc contours, using the SAME boundary primitives.
- Single/multiple storeys, measured boundaries, internal courtyards,
  real small columns down to 0.01 m², retained cores and shafts.
- Analytic gross and floor areas, void subtraction, unobstructed
  floor area after fixed elements; true mesh preview at per-floor Z.
- Physically separate stair/lift/ramp footprints and accessible
  landings. No automatic invention of steps or stair meshes.
- Type-safe, source-preserving, deterministic strict validation
  and truthful not-completed response (C2–C5 remain open).

`tools/wholehome_realworld_probe.py`:
- Read-only NDJSON probe for externally supplied, licensed cases.
- Separates **invalid provenance**, **geometry rejected**, and
  **geometry accepted**, and does not present accepted as full 3D.
- Reports per-storey shape families, failure codes, country and
  licensing provenance. Deduplicates by case ID.
- Default denies CubiCasa's noncommercial data; `--research-only`
  allows segregation for noncommercial research without implying
  commercial rights. **No dataset files redistributed.**

## Next exact implementation gates

**P1 — Integrate generic geometry and WallGraph**
- Combine PR #199 measured L solver with PR #209 analytic boundary
  kernel into one shape-independent planning pipeline. Shared/retained
  structural walls, void faces and outdoor terraces must be preserved.
- G1–G8 rerun on exact shape, no axis-aligned replacement. First
  minimum: 12 shape+obstacle cases all pass or clearly fail unsupported.

**P2 — Real furnished 3D scene**
- Generate actual structural and partition geometry with openings,
  floor slabs (including inner holes), stairs, GLBs and measurements.
  Confirm no furniture occupies a column, shaft or window clearance.
- Expose one native editor scene, not a fake preview or a standalone
  web page. Verify 50/150 object load times and mobile capabilities.

**P3 — Multi-room, multi-level planning**
- Room counts and unusual purpose names remain open-ended; place rooms
  with adjacency/privacy/wet-service constraints on measured polygons.
- Produce three genuinely distinct ranked candidate layouts where
  feasible, or return `needs_input`/`unsupported` with offending
  constraints; do not invent 3 variants to pad output.

**P4 — Edit/save/reopen/Undo E2E**
- Edit wall curve, door, fixture or stair and preserve source geometry,
  physical ownership, deterministic fingerprints, revision receipts and
  permission boundaries. No rectangular or legacy compatibility shim.
- Reopen on a second session, compare actual 3D geometry and furniture.

**P5 — Real-world acceptance and launch**
- Cross-platform regression, old 200m² rectangular/orthogonal-U,
  180m² ellipse + *actual* separate terrace, 60m² semicircle,
  L/U/T/angled/inner-courtyard/2-level new cases.
- Independent, deduplicated licensed **real** floorplan samples,
  stratified by region, plan type and geometry. Begin with 200 plans
  across at least 3 region cohorts where rights allow. Compare actual
  results to the synthetic suite; publish denominator and failure
  categories. This target is a starting sample, **not statistical
  proof of world coverage**.
- Restore GitHub Actions account payment/spending authorization,
  require Ubuntu/Windows full CI and real host MCP integration. No
  production merge, deploy or "all done" until these gates pass.

## Separation of truth

A shape can be classified and meshed without being a completed home.
The result MUST remain `geometry_validated_only` until doors, rooms,
furniture, stairs, G1–G8, editor persistence and real host evidence
independently succeed. Real-world versatility is a measured coverage
claim, never inferred solely from 35 unit tests.
