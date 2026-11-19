# M2 phase 1 — deterministic whole-home floor-plan planner

Status: **implemented, pending independent review**. Internal V2 code only, not wired
into any MCP tool. It is stacked on the approved M1b head `77780bbb` and does **not**
depend on M1 storage (PR #163: no `project_store`, `ops` or receipts).

## 1. What it does

```
brief (interior.wholehome.brief.v0)
  └─ outline: a measured rectangle, or a concept rectangle/L sized to the target area
      └─ for every template × aspect × mirror: slice the outline (1-D intervals, 5 cm grid)
          └─ doors (access rules, spanning tree from the entry) + entrance + windows
              └─ interior.wholehome.floor.v0 plan
                  └─ UNCHANGED validator.evaluate (geometry gates G1–G6) → room minimums → score
  └─ rank, pick 2–3 variants (distinct templates first)
      └─ furnish through UNCHANGED V1 layout_planner/compile_scene → all gates G1–G7
          └─ if only G6 fails (V1 furniture in a door clear zone): move that door, re-run
```

No solver, no MILP and no randomness. The same brief always gives a byte-identical result.

| Module | Role |
|---|---|
| `cloud/wholehome/typology.py` | Room-type table (minimums, weights, access rules, V1 furnish requests), template loader and validator, group assignment, slicing-tree allocation |
| `cloud/wholehome/templates/*.json` | Five hand-authored templates **as data** |
| `cloud/wholehome/floorplan.py` | Brief parsing, outline sizing, door/window placement, room checks, scoring, ranking, door repair |
| `cloud/wholehome/run_m2.py` | CLI: writes plan/result/SVG per variant, summary, template gallery, determinism proof |
| `cloud/wholehome/svg.py` | Reused unchanged except for an optional `title=`; the default output is byte-identical |
| `cloud/wholehome/examples/brief_200_4b2l2b.v0.json` | The scenario brief |

## 2. Brief

```json
{"schema": "interior.wholehome.brief.v0", "id": "m2_200_4b2l2b",
 "target_area_m2": 200, "area_basis": "gross",
 "rooms": {"bedrooms": 4, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1},
 "variants": 3}
```

* `rooms` takes explicit type counts (`living, dining, kitchen, entry, master_bedroom, bedroom,
  study, bathroom, closet, laundry, balcony`). It also accepts two shorthands:
  `bedrooms: N` means 1 master bedroom plus N−1 bedrooms, and `halls: 2` means living plus
  dining (`halls: 1` is living only). Corridors are structural, so templates add them; a
  brief never requests them.
* `area_basis`: `gross` (to the outer wall faces, the default) or `net` (the sum of room net
  areas).
* `outline_cm` (optional) is a measured outline. A rectangle is used as given and marked
  `plan_basis: "measured"`. Without it, the outline is a concept rectangle or L and every
  plan is marked `plan_basis: "concept"`.
* `templates` (optional) restricts the search, which the tests use.

## 3. Templates (slicing trees)

A tree node is one of:

* `split` x/y: its children are laid out west→east or south→north;
* a `group` leaf, which expands into the brief rooms assigned to that group;
* a fixed corridor (`fixed_cm` thick);
* a `void` notch for L outlines.

Each brief room is assigned to one group that accepts its type. A group marked `fill` takes
the room first. Otherwise the room goes to the group with the least assigned weight, and
per-group `max` caps apply. A room that no group accepts makes the template report
`TEMPLATE_CANNOT_HOST`. It is never dropped.

| id | Outline / aspects | Idea |
|---|---|---|
| `t1_south_public_north_private` | rect 1.5, 1.8 | South public band, full-length corridor, north band: master, stacked wet core, bedrooms. Entry at the east end of the public band |
| `t2_master_suite_end` | rect 1.6, 1.9 | South band: living, dining, master, then a wet core at the end (an ensuite reached only from the master, plus a shared bath off the corridor). North band: bedrooms, kitchen, entry |
| `t3_two_wings_living_core` | rect 1.4, 1.6 | Living core (living south; dining and kitchen/entry north) between two bedroom wings, each with its own 135 cm corridor |
| `t4_l_quiet_wing` | L (NE notch 10 %) 1.7, 1.8 | Active rooms along the whole south side; the quiet NW wing sits behind a corridor. The corridor side is mixed interior/exterior, so the planner switches to the M1b `flush_room_faces` alignment |
| `t5_sunny_front_gallery` | rect 1.6, 2.0 | Daylight first: master, living and one bedroom share the south facade. A gallery corridor runs in front of a north service band with the other bedrooms and a stacked wet core |

Each template is tried at both of its aspects, mirrored and unmirrored, so 20 candidates per
brief.

## 4. Area allocation and constraints

* **Weights** (relative area): living 30, dining 14, master 16, bedroom 12, study 9,
  kitchen 9, entry 6, balcony 6, bathroom 5, closet 4, laundry 4. Inside each split, the
  children that are not fixed share the remaining length in proportion to their subtree
  weight. A void's weight is chosen so that its share of the bounding box equals its
  `ratio`.
* **1-D interval constraints.** Every subtree has a minimum length along each axis: a leaf
  needs its net `min_w` + 24 cm (worst case, exterior walls on both sides); a split along
  the axis needs the sum of its children; a split across the axis needs the maximum. The
  allocator runs water-filling with these minimums, then largest-remainder rounding on a
  5 cm grid (ties go to the lower index). If the minimums cannot fit, the result is a
  structured `MIN_WIDTH_UNSATISFIABLE` row (node path, axis, required vs available cm,
  rooms).
* **Room checks on the real net polygon** (after WallGraph). Width is the short side and
  length the long side:

  | Type | Min width (cm) | Min length (cm) | Min area (m²) | Max aspect |
  |---|---|---|---|---|
  | Living | 330 | 400 | 15 | 2.6 |
  | Master bedroom | 300 | 330 | 12 | 2.2 |
  | Bedroom | 270 | 300 | 9 | 2.2 |
  | Study | 240 | 270 | 6.5 | 2.2 |
  | Dining | 240 | 280 | 7 | 2.6 |
  | Kitchen | 180 | 240 | 5 | 3.0 |
  | Bathroom | 160 | 200 | 3.2 | 2.6 |
  | Entry | 140 | 180 | 3 | 3.2 |
  | Corridor | 110 | — | — | — |

  The room checks also enforce the V1 `space.v1` shell limits: net width (x) 120–2000 cm,
  net depth (y) 100–2000 cm. This is why the T3 corridors are 135 cm thick and why very
  long corridors are rejected rather than projected wrongly. The per-type minimum area is
  also written into the plan as `min_net_area_m2`, so G4 checks it independently.
* **Concept outline sizing.** Gross area is computed exactly as A + P·t/2 + 4(t/2)², the
  outward offset of a simple rectilinear polygon. The bounding box is rescaled four times
  and snapped to 10 cm. The `net` basis measures the net area from the real WallGraph.
* **Statuses.**
  * `needs_input`: `AREA_TOO_SMALL` (with `minimum_gross_m2`), `NO_FEASIBLE_LAYOUT` (with
    `reason_codes` and every rejected candidate's structured reasons), `ENTRY_REQUIRED`,
    `LIVING_REQUIRED`.
  * `unsupported`: `NON_RECTILINEAR_UNSUPPORTED` (owner decision B), and in phase 1
    `MEASURED_OUTLINE_NOT_RECTANGLE` for measured L/U outlines.
  * `invalid`: malformed briefs, always structured and strictly JSON-serialisable
    (`json.dumps(allow_nan=False)`): `INVALID_ROOMS` (not an object), `INVALID_ROOM_COUNT`
    (including bool `halls`), `INVALID_TARGET_AREA` (whenever a target is supplied, with or
    without an outline: a finite number 20..2000, not bool / string / NaN / ±inf /
    negative), `INVALID_TEMPLATES`, `INVALID_BRIEF_ID`, `INVALID_OUTLINE`. `brief_id` is
    echoed only when it is a string.

  Room counts are echoed back, and rooms are never dropped.

## 5. Doors, entrance, windows

* **Access rules** per type, in priority order:
  * bedrooms and study: corridor, then living;
  * bathroom: corridor, then master bedroom, then bedroom;
  * kitchen: dining, living, entry, corridor;
  * dining: living, entry, corridor, kitchen;
  * corridor: living, entry, dining, corridor.

  A template can override these per group; for example the T2 ensuite can only be reached
  from the master bedroom.
* **Spanning tree.** Start from the entry. Repeatedly, at the lowest access rank first,
  connect each pending room to an already-reached room of the wanted type that shares an
  interior wall with enough usable length. The usable length is the intersection of both
  rooms' net sides and the centreline, so a door can never cut a wall junction. Any room
  left unreached is reported as `NO_ACCESS_PATH`. A privacy check then confirms that
  private rooms open only onto a corridor or the living room.
* **Doors** are 90 cm, or 80 cm for bathrooms, kitchens, closets and laundries; height
  210 cm. The default placement is **15 cm from the corner**, expressed as M1b
  `from_corner {space, corner, clear_cm: 15}` against the room that binds that end.
  Doors between a corridor and living/dining are placed **mid-wall**. G2 re-derives every
  from_corner clear distance from V1 `derive()` (`from_corner_checked`), and all are
  exactly 15 cm.
* **Entrance.** A 90 cm door on the entry's exterior wall, preferring the template's
  `entrance_side` (swapped east/west when mirrored).
* **Windows.** One per living room, bedroom, study, dining room, kitchen and bathroom, on
  the room's best exterior wall (preference S > E = W > N, then the longest), centred, at
  least 30 cm clear of each end.
* **Door repair.** If the only failure after V1 furnishing is G6 `DOOR_CLEARANCE_BLOCKED`
  (the independent occupancy check found V1 furniture in a 75 cm clear zone), only the
  blocked doors move: corner → far corner → mid, cyclic, at most 4 attempts. Every gate is
  then re-run, and each attempt is recorded in `door_repairs`. The rank-1 scenario variant
  needed two attempts: V1 put a sideboard in `door_dining`'s clear zone even though V1's
  own `DOOR_BLOCKED` check passed. This is the gap the M0.5 occupancy gate was built to
  catch.

## 6. Scoring (higher is better, 0–100)

`total = 100 × (0.25·area + 0.35·daylight + 0.25·separation + 0.15·corridor)`. The full
breakdown and its raw evidence are stored with each variant.

* **area** = 1 − |actual − target| / target / 0.05, floored at 0. Actual is gross or net,
  following the brief. The target and its provenance (`target_source`) are reported
  identically in `score.evidence.area` and the variant's `area` block:
  * `brief`: the caller's `target_area_m2`, on the caller's basis.
  * `measured_outline_gross`: measured outline, gross basis, no target; the measured
    gross area is the target.
  * `null`: measured outline, **net** basis, no target. The measured gross area is never
    copied in as a net target. Area scoring is neutral (`scoring: "neutral_no_target"`,
    component 1.0 for every candidate), and `target_m2` / `error_ratio` are `null`.
  `gross_error_ratio` is reported only for a gross target. With a measured outline,
  feasibility (`AREA_TOO_SMALL`) is checked against the measured gross area.
* **daylight** = 0.7 · min(1, share/0.75) + 0.3 · (living/bedrooms with any exterior
  wall) / (living/bedrooms). Here share is the facade-weighted exterior wall length of
  living and bedroom rooms, divided by the facade-weighted length of all exterior walls
  (S 1.0, E/W 0.5, N 0.25).
* **separation** = 1 − (interior wall length between quiet and active rooms) / (total
  interior wall length) − 0.1 per door joining a quiet room directly to an active room.
* **corridor** = 1 − clamp((corridor net / total net − 0.05) / 0.12).

Ranking key: (−total, template id, aspect, mirrored). Variants are picked for diversity:
the best of each template first, then other aspects, then mirror images.

## 7. Evidence (scenario `m2_200_4b2l2b`, 200 m² gross, 4 bedrooms, 2 halls, 2 bathrooms)

20 candidates were evaluated and all 20 pass the geometry gates. The top three below are
fully furnished and gated.

| Rank | Variant | Template | Box (cm) | Score | area / daylight / separation / corridor | Gross m² (error) | Net + walls m² | Closure | G1–G7 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `m2_200_4b2l2b_v1` | t5_sunny_front_gallery a1.6 | 1760×1100 | **87.381** | 0.948 / 1.000 / 0.872 / 0.459 | 200.5216 (0.26 %) | 178.3108 + 22.2108 | 0.0 | 7/7 ✅ (2 door repairs) |
| 2 | `m2_200_4b2l2b_v2` | t3_two_wings_living_core a1.6 | 1760×1100 | **86.3619** | 0.948 / 1.000 / 1.000 / 0.178 | 200.5216 (0.26 %) | 178.0396 + 22.4820 | 0.0 | 7/7 ✅ |
| 3 | `m2_200_4b2l2b_v3` | t4_l_quiet_wing a1.8 (L) | 1940×1090 | **85.3566** | 0.984 / 0.849 / 1.000 / 0.402 | 200.1596 (0.08 %) | 176.2382 + 23.9214 | 0.0 | 7/7 ✅ |

* Room counts are exact in every variant: 1 master + 3 bedrooms, 1 living + 1 dining,
  2 bathrooms, 1 kitchen, 1 entry, plus 1–2 corridors.
* Furnishing goes through V1 only for living, dining, master bedroom and bedrooms
  (3–5 real published assets each, V1 `compile_scene` validation OK). Kitchen, bathrooms,
  entry and corridors are reported as `no_v1_recipe` with 0 items. V1 `RECIPES` and
  `classify` are untouched.
* **Template gallery** (`docs/wholehome/m2/templates/`): the best valid plan of every
  template for this brief passes 7/7. Scores: t1 85.0347, t2 82.477, t3 86.3619,
  t4 85.3566, t5 87.381.
* **Determinism.** Fingerprint `ca3f316fd45e425ecbb433013b07bb8a4b610bb76650fa6676257f8d24a79eb3`
  is identical for PYTHONHASHSEED 0, 1 and 4242 (recorded in the summary and re-checked by
  `tests/test_wholehome_m2_determinism.py`).
* **Outputs** in `docs/wholehome/m2/`, all computed:
  * `<variant>.plan.json`: the generated floor plan, which `run_m05.py` can re-run;
  * `<variant>.result.json`: the full validator result;
  * `<variant>.plan.svg`: drawn from that result;
  * `m2_200_4b2l2b.summary.json`.

  The scenario test regenerates everything and compares it with the committed files.

Reproduce:

```bash
python cloud/wholehome/run_m2.py cloud/wholehome/examples/brief_200_4b2l2b.v0.json \
    --out docs/wholehome/m2 --gallery --determinism 0,1,4242
```

## 8. Tests

| File | Covers |
|---|---|
| `tests/test_wholehome_m2_templates.py` | Registry and data validation; apportioning and clamping; unsatisfiable widths; exact tiling of an L; every template × 2 nominal briefs gives 2 variants passing 7/7 with exact counts; T4 uses flush faces and a real notch; V1 `RECIPES` gain no V2 types |
| `tests/test_wholehome_m2_scenario.py` | 2–3 ranked variants from distinct templates; every gate passes; gross error reported and < 1 %; exact counts; score maths; access/privacy/entrance rules; from_corner verified by G2; furnish policy; committed outputs equal a fresh run; measured rectangle and net basis; door repair exercised; SVG default title unchanged |
| `tests/test_wholehome_m2_infeasible.py` | `AREA_TOO_SMALL`; `MIN_WIDTH_UNSATISFIABLE` for a 9 m-wide outline; too many bedrooms; `ENTRY_REQUIRED`; `unsupported` for diagonal and measured-L outlines; malformed briefs; adversarial input (#166 review: non-object rooms, string/NaN/inf/negative/bool targets with and without an outline, malformed templates/id/outline, non-dict briefs), each a strict-JSON `invalid`; measured outline + net basis without a target gets no invented target and neutral, consistently reported area scoring; measured gross target is sourced; explicit net target kept; outline bounds feasibility |
| `tests/test_wholehome_m2_determinism.py` | PYTHONHASHSEED 0/1/4242 subprocesses give the same fingerprint as the committed summary; repeat runs are identical |
| `tests/test_wholehome_m2_isolation.py` | No V1 file references `wholehome`; no `project_store`/`ops`/`receipts` import; the diff against `origin/main` touches only V2 paths; frozen V1 paths are unchanged |

`tests/test_v2_isolation.py` exists only on the unapproved M1 branch (#163), so it is not
on this stack. `test_wholehome_m2_isolation.py` applies the same rules here without
depending on #163. When #163 lands, its guard also covers these paths (all M2 files are
under its allowlist).

## 9. Limits (honest)

* **Phase 1 outlines.** A measured outline must be a rectangle. Measured L/U outlines
  return `unsupported`; concept L outlines exist only through the template void. The
  templates are not rotated, so a tall, narrow measured rectangle can fail where its
  90°-rotated twin would pass.
* **Rooms are rectangles.** There are no L-shaped rooms, no open-plan living+dining without
  a door (each pair gets one 90 cm door), and no balcony-specific depth rules.
* **Heuristic score weights.** The weights are not calibrated against user preference.
  Daylight assumes +y is north, with no site orientation, sun path or window-to-floor
  ratio.
* **Door-to-door conflicts are not gated.** Opposite doors across a 118 cm corridor can
  have overlapping 75 cm clear zones (visible in v3). Door swing direction is not
  optimised.
* **V1 limits.** The V1 shell bounds (≤ 2000 cm) reject very long corridors on large
  floors. V1 has no kitchen, bathroom, entry or corridor recipes, so those stay empty by
  design.
* **One floor, fixed walls.** One storey, ceiling 280 cm, walls 24/12 cm. There are no
  structural or shear-wall, shaft or plumbing-stack constraints yet. The wet cores are
  grouped by template, not by a plumbing rule.
* **Blender and browser QA are out of scope.** The SVGs are computed plan evidence, not
  renders.

## 10. What phase 2 needs

1. Measured L/U outlines: map their notches onto template voids, or decompose them into
   slicing rectangles, and add template rotation (90°/180°).
2. Site orientation and facade input: north angle, noise side, entrance side from the
   building core. Daylight should use window area per room.
3. Door-zone interaction checks (door to door, door swing) as a gate, plus open-plan
   connections (arch/opening) for living–dining–kitchen.
4. Wet-core and plumbing-stack constraints, structural grid / load-bearing walls, and
   shafts.
5. Calibrate the score weights on reviewed plans. Optionally let the brief state
   priorities such as daylight vs storage.
6. V2-only recipes for kitchen and bathroom fixtures, once approved assets exist, kept in
   a V2 registry and never in V1 `RECIPES`.
7. Wiring into M1 storage and the MCP surface only after M1 (#163) is approved.
