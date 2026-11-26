# M2 phase 2 — wet-room fixtures and furnished circulation (G8)

Status: **implemented, pending independent review**. Internal V2 code only, not wired into
any MCP tool. It is stacked on the approved M2 phase-1 head `6bbbf58` (#166) and still does
**not** depend on M1 storage (#163). V1 files are unchanged, and the nine-tool contract and
V1 battery sha (`ad634de5…56aa`) match `main`.

Phase 1 left kitchens, bathrooms and the entry empty (`no_v1_recipe`). It also proved
connectivity only through doors, never with the furniture in place. Phase 2 closes both gaps.

| Module | Role |
|---|---|
| `cloud/wholehome/fixtures.py` | **New.** V2-only fixture recipes for `kitchen`, `bathroom` and `entry`, placed with published assets and plain V1 relations, then verified by the unchanged V1 `compile_scene` |
| `cloud/wholehome/circulation.py` | **New.** G8 furnished-circulation gate, plus the room-local walkability check the fixture search uses |
| `cloud/wholehome/furnish.py` | One dispatch: a room whose `furnish` has `v2_recipe` goes to `fixtures`. The V1 path is byte-identical |
| `cloud/wholehome/validator.py` | Opt-in G8 via the plan key `extra_gates: ["G8_circulation"]`; G7 rows carry `asset_gaps` for V2 rooms only |
| `cloud/wholehome/floorplan.py` | Furnishes wet rooms and the entry with V2 recipes, stores `extra_gates` in each plan, and extends door repair to G8 |
| `cloud/wholehome/svg.py` | Use zones and reserved stations are drawn only when V2 data is present (older SVGs are unchanged) |

## 1. Fixture recipes (V2 registry, V1 `RECIPES` frozen)

Every item is a **published, reviewed** asset from `engine.TIERS` with an `https://` GLB.

| Room | Items (family/form) | Reserved floor |
|---|---|---|
| Bathroom | `toilet/floor_compact`, `vanity/single` (integrated basin), `shower_screen/fixed` + `shower_head/handheld`; `mirror_cabinet/single` above the vanity unless a window is there | 100 × 100 shower tray in a corner; shower entry 60 deep; toilet slot 80 wide (centre ≥ 40 cm from side obstacles) + 60 front; vanity front 70 |
| Kitchen | `refrigerator/freestanding`, 3 × `kitchen_base/door` (sink, prep and cooking stations), `dishwasher/freestanding` (dropped first if it does not fit) | 100 cm working aisle in front of the run |
| Entry | `shoe_cabinet/bench`, falling back to `shoe_rack/shelf` | 60 cm front |

**Placement.** Fixtures go on walls with V1 `{"wall", "along": <number>, "gap_cm"}`; the
screen uses `{"zone", "at": "editor", "offset_cm"}` with a quarter-turn yaw. The search is
an ordered enumeration with no randomness:

* **Bathroom:** shower corner (4 corners × 2 screen sides) → toilet slot → vanity, walls
  longest first, 10 cm steps plus both wall ends.
* **Kitchen:** a straight run on one wall, else an L-run with a blind corner. Each is tried
  with the dishwasher, then without.

A layout is accepted only when all of these hold:

1. **Local reservations.**
   * Bodies stay inside the room.
   * Bodies never enter a 75 cm door clear zone (the same zone as G6).
   * Bodies never enter another reserved floor area.
   * Anything taller than a window sill stays out of that window's span.
   * Use zones are free of bodies (they may share floor with door zones and with each other).
2. **Room-local walkability** (the same rule as G8, §2). From the room's door clear zones,
   every use zone is reachable with 70 cm clear width.
3. **V1.** `engine.compile_scene` validates, including V1 3D collision and door checks.

The search is bounded: at most 800 local checks and 24 V1 compiles per room. If nothing
qualifies, the room reports `failed` / `FIXTURE_LAYOUT_UNSATISFIABLE`, G7 fails, and the
planner moves on to the next candidate.

**Asset gap, explicit and never faked.** No published asset can hold a `kitchen_sink` or
`cooktop`: `kitchen_base/door` and `countertop/straight` declare no `support_surfaces`, and
V1 rejects `on` such hosts with `NO_SUPPORT_SURFACE`. The sink and cooking stations are
therefore reserved on their base cabinets and reported in every kitchen as:

```json
"stations":   [{"station": "sink", "on": "sink_base", "status": "reserved_asset_gap"}, ...],
"asset_gaps": [{"station": "sink", "code": "NO_PUBLISHED_HOST_SURFACE",
                "wanted_asset": ["kitchen_sink", "single_bowl"], ...}, ...]
```

The same data appears in the variant's `furnish_policy` row and in G7. A test asserts that
the gap is still real, so it fails once Windows publishes a host surface, and the stations
must then be furnished. That fix is asset work (Windows Blender, `docs/COMPONENT_FACTORY.md`),
not part of this PR.

## 2. G8 — furnished circulation

G6 proves rooms connect through doors and that each door's 75 cm zone is free. G8 proves a
person can actually **walk** there with the furniture in place.

* **Walkable floor.** A 5 cm raster over the floor counts these cells as walkable:
  * room net polygons;
  * passable openings through the wall thickness;
  * a 75 cm landing outside the entrance.

  Any furniture body below 2 m (G6's `_occupies_passage`) blocks the cells its footprint
  covers. Wall-mounted items above head height do not.
* **Clear width 70 cm.** A cell is clear when no blocked cell centre lies within 7 cells
  (exact chessboard distance transform). The check is conservative by construction:
  * a gap of 70 cm or less never passes, at any grid alignment;
  * a gap of 80 cm or more always passes;
  * 70–80 cm depends on alignment.

  A test checks all three cases.
* **Search.** Breadth-first search from the entrance landing over clear cells.
* **Targets.** Each target needs at least one reached clear cell:
  * both sides of every passable door (`DOOR_UNREACHABLE_FURNISHED`);
  * every fixture use zone (`USE_ZONE_UNREACHABLE`).

  Reserved-only zones (shower tray, toilet slot) are kept free but are not walk-to targets.
* **Diagnostics** (not gated): the reached clear-centre area of each room.

**Opt-in, stored with the plan.** `floorplan` writes `"extra_gates": ["G8_circulation"]`
into each furnished plan, so re-validating a committed plan reproduces G8 byte-for-byte.
A malformed `extra_gates` value is `INVALID_EXTRA_GATES`. Plans without the key, including
all M0.5 and M1b evidence, are evaluated exactly as before (7 gates).

**Door repair, extended.** Phase 1 moved a door only when G6 found furniture in its clear
zone. Phase 2 can also move:

* a G8 frontier door (reached on one side only);
* the arrival door of a room that its furniture cuts in two (some door sides reached,
  others not). V1 then lays the room out around the new door position.

The same corner → far corner → mid cycle applies, at most 4 attempts, and every attempt is
recorded in `door_repairs`.

### What G8 caught that G6 could not

In t4 (`t4_l_quiet_wing`, aspect 1.8), V1 placed the master bedroom's nightstand in the
walking line beside the entry door. The gaps to the wall and the bed are 36 cm and 22 cm,
so the ensuite (`door_bathroom_2`) and its toilet, vanity and shower zones could not be
reached. G6 still passed, because its 75 cm door zone was clear. Repair moved
`door_master_bedroom` to `corner_high` in one attempt, and V1 re-laid the bedroom. This is
`test_t4_master_bedroom_pinch_is_caught_then_repaired`.

## 3. Evidence (scenario `m2_200_4b2l2b`, regenerated in `docs/wholehome/m2/`)

The same three templates as phase 1, now with **all 8 gates** and furnished wet rooms.

| Rank | Variant | Template | Score | Gates | Items (phase 1) | Door repairs | G8 door sides / use zones |
|---|---|---|---|---|---|---|---|
| 1 | `m2_200_4b2l2b_v1` | t5_sunny_front_gallery a1.6 | 87.381 | 8/8 ✅ | 39 (24) | `door_dining` ×2 (sideboard, as in phase 1) | 21 / 8 |
| 2 | `m2_200_4b2l2b_v2` | t3_two_wings_living_core a1.6 | 86.3619 | 8/8 ✅ | 41 (25) | — | 23 / 8 |
| 3 | `m2_200_4b2l2b_v3` | t4_l_quiet_wing a1.8 | 85.3566 | 8/8 ✅ | 41 (25) | `door_master_bedroom` ×1 (G8 pinch above) | 21 / 8 |

Per room, every variant has:

| Room | Items | Notes |
|---|---|---|
| Each bathroom | 4–5 | toilet, vanity, screen, head; mirror cabinet unless a window is over the vanity (v1 `bathroom_2`) |
| Kitchen | 5 | fridge, 3 bases, dishwasher; sink and cooking stations reserved as asset gaps |
| Entry | 1 | shoe cabinet bench |

Further evidence:

* Every fixture room compiled in V1 on its first accepted layout (`candidates_checked` 1).
  Local walkability checks: 1–94 per room.
* Scores are unchanged from phase 1, since phase 2 does not change scoring.
* Result fingerprint `3ade18505efb78a447f1e32f27e6b7481004f5c65f3f548ea923be325f7ac36a`;
  PYTHONHASHSEED 0, 1 and 4242 give identical results.
* `generate` takes about 13 s for this brief on the Mac (phase 1: about 8 s).
* Template gallery: each template's best plan passes 8/8, and the template test runs every
  template × 2 briefs.

## 4. Tests

| File | Covers |
|---|---|
| `tests/test_wholehome_m2b_fixtures_circulation.py` (14) | Wet rooms and entry use only published fixtures and validate in V1; kitchen asset gaps are explicit and the absence of a host surface is re-checked against the manifest; use and reserved zones are inside the room and free of bodies; bodies avoid door zones (the reservation itself is unit-tested, not only via V1); G8 reaches every door side and use zone; a furniture bar across the corridor fails G8, and the same bar above 2 m passes; a stored plan re-validates to the same fingerprint; the t4 pinch is caught by G8 only, and repaired by moving the arrival door; plans without `extra_gates` are unchanged, and bad values are `INVALID_EXTRA_GATES`; V1 `RECIPES` not extended; fixtures are deterministic; a 150 × 150 bathroom fails explicitly; tall items stay out of window spans; the 70 cm threshold is never accepted at ≤ 70 cm at any alignment and always accepted at ≥ 80 cm |
| `tests/test_wholehome_m2_scenario.py`, `test_wholehome_m2_templates.py` | Updated contract: 8 gates; kitchen, bathroom and entry are `furnish_v2_fixtures` / `ok` with items |

**Reverse checks.** Each safeguard was broken on purpose in a scratch copy, and each
mutant fails at least one new test:

| Mutation | Caught by |
|---|---|
| 65 cm gap accepted (old radius) | `test_clear_width_threshold` |
| G8 ignores furniture | `test_g8_fails_when_furniture_cuts_the_corridor` |
| No arrival-door repair | `test_t4_master_bedroom_pinch_is_caught_then_repaired` |
| Fixtures may enter door zones | `test_bodies_never_enter_door_clear_zones` |
| Window spans ignored | `test_tall_items_stay_out_of_window_spans` |
| Use zones may hold bodies | `test_use_zones_are_free_and_bodies_avoid_door_zones` |
| Kitchen gap hidden | `test_kitchen_asset_gaps_are_explicit_never_faked` |
| `extra_gates` unvalidated | `test_plans_without_extra_gates_are_unchanged` |

Full suite: **565/565** locally.

## 5. Limits (explicit)

* **Kitchen sink and cooktop are not placed.** This is an asset gap, not a planner gap; see §1.
* **Door swing is not modelled.** The 75 cm clear zones and G8 assume the leaf parks along
  the wall. Swing direction and door-to-door leaf collisions remain a later gate.
* **G8 uses a square body model.** It enforces a 70 cm clear width, not wheelchair turning
  circles (150 cm). Accessibility is a separate, stricter profile.
* **Fixture recipes are fixed.** There is one bathroom form (shower, no bathtub variant
  yet) and one straight or L kitchen run (no galley or island). There is no plumbing-stack
  or wet-wall constraint.
* **Not wired into M1 storage or MCP.** Merging still waits for the real-deployment V1/V2
  bundle proof (the pre-merge gate in `M1_PROJECT_STORE.md`).

## 6. Next

1. Asset request (Windows/Blender): a counter or base module with a declared top
   `support_surface` that can host `kitchen_sink/single_bowl` and `cooktop/electric`; then
   furnish the reserved stations.
2. Door swing and leaf collision as a gate, with swing-aware repair.
3. Bathtub and double-vanity variants for larger bathrooms; a wet-wall / plumbing-stack rule.
4. Whole-home 3D viewer over the gated plan: V2-only, reusing published GLBs.
