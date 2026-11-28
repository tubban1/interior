# Interior general-design field audit — 2026-11-28

**Status:** development branch only. Real production plugin remains V1/V2 dual
registry. This is a capability smoke audit, NOT a certification of universal
floor-plan coverage or local building-code compliance. No production project
was created, deleted or modified during this audit.

## Actual live World2 Interior MCP tests (read-only)

| Exact case | Production World2 Interior |
| --- | --- |
| 60 m², entry/living/kitchen/master/bath | `NO_FEASIBLE_LAYOUT` |
| 90 m², add second bedroom | `NO_FEASIBLE_LAYOUT` |
| 120 m², three bedrooms, dining, two bathrooms | `NO_FEASIBLE_LAYOUT` |
| 200 m², four bedrooms, dining, two baths | 3 validated variants, **2 asset gaps in each** |
| Measured rectilinear 6-corner L | `MEASURED_OUTLINE_NOT_RECTANGLE` |

Production `get_capabilities` still advertises the nine V1 tools at top level,
with V2 in `whole_home`. 335 published assets across 30 categories do not
mean that arbitrary office/retail/kitchen or any building outline can be
planned autonomously. Read-only catalog searches find desk, sofa, kitchen and
bathroom families, but not all natural-language compound terms.

## Development changes actually implemented

- **Brief-driven corridor-spine topologies:** two sides of a continuous
  passage, validated entry/corridor/room door graph. Supports multiple room
  counts without hardcoded country-specific building codes.
- **Bilateral bedroom distribution:** for briefs with at least two secondary
  bedrooms, permits one bedroom across the corridor to avoid an infeasible
  one-wing sequence.
- **Furnishing-aware candidate priority:** favors geometrically feasible
  candidate layouts with floor-area margin for *published* beds/wardrobes
  instead of wasting validation attempts on sliver rooms.
- **Compact apartment fallback:** tries the mirrored best-sized verified
  one-bedroom layout before increasingly thin shapes. This creates
  alternative placement/orientation, **not necessarily a different adjacency
  graph**.
- **Fail-closed short-circuit:** expensive G8 flood-fill is marked
  `not_evaluated` + failed when any prerequisite G1–G7 already fails; it is
  **always evaluated** for every accepted plan. Existing stock plans use
  unmodified full evaluation.
- **Coverage probe validity:** bounded scan samples alternative topology
  families before exhausting the cap; a false negative previously excluded
  the feasible 100m² bilateral family.

## Reproducible evidence from Windows on NAS worktree

`INTERIOR_RUN_FULL_PLANNER_TESTS=1 python -m unittest
tests.test_wholehome_general_topology -v`

- 60 m² one-bedroom: **2 fully-gated variants**
- 90 m² two-bedroom: **2 fully-gated variants**
- 100 m² three-bedroom: **3 fully-gated variants**
- 120 m² three-bedroom + two bathrooms: **3 fully-gated variants**
- Full test module: **7/7 passed** in 146.065s; the four heavy cases were
  executed, not skipped. Runtime is still too high for some interactive use.
- Stock 200m² four-bedroom: **3 variants**; same
  `fingerprint` as `docs/wholehome/m2/m2_200_4b2l2b.summary.json`
  in a separate full local run (39.47s). No existing golden regression.
- Fast additional tests: 4 executed + 4 full opt-in skipped;
  **all executed passed**.
- Synthetic `tools/wholehome_coverage_matrix.py --mode geometry`:
  **12/16** found ≥1 geometric candidate, but this is NOT a real-world
  population coverage percentage. 40m² micro apartment and 350m² multi-suite
  yielded no candidates in this bounded search; U and nonorthogonal shapes
  remain explicitly unsupported.

## Release blockers (DO NOT silently mark complete)

1. Four full suite cases took 146 seconds combined; improve P95 hosted
   latency and enforce a feasible search budget without false 'impossible'.
2. Multiple fully-gated results may differ only in aspect/mirror; report
   independently verified adjacency-topology diversity, not just 3 named
   templates. No claim of three *topologically* different solutions yet.
3. U/T/curved, immutable load-bearing partitions/columns, multilevel
   generative planning remains unfinished. Never approximate a mandatory
   measured outline without permission.
4. The production kitchen sink/cooktop host-surface catalog gap (#198) is
   unrelated to graph search and still needs asset-level correction.
5. Real ChatGPT agent natural-language routing, native 2D/3D drag/save/reopen,
   auth, source provenance and deployment smoke gates still required.
6. This draft planning PR (#199) and the unified V1+V2 project/editor PR (#203)
   remain independent. Integrate deliberately and rerun both suites; no
   silent production feature-flag change.

**Architecture:** Agent interprets the user's local language and externally
sourced regional information. Interior executes only typed constraints it can
verify and must explicitly reject unsupported mandatory constraints. Do not
ship an unverified national-law rule table or present AI search as proof of
legal compliance.
