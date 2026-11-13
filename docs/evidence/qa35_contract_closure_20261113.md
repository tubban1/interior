# QA35 contract reconciliation (2026-11-13)

## Scope
Follow-up to QA34 PR #30, with no changes to historical GLBs or QA34 evidence.
The user selected the product meaning of `floor_mat/door`: a textile entrance mat with woven scraper ribs. A separate metal grate is a future, distinct Form; it has not been built or approved.

## Concrete source decisions
- `floor_mat/door.edge` is a flexible binding: `rubber_black` (default), `vinyl_charcoal`, `woven_binding_ink`.
- `non_slip_backing` is a separate `rubber_black` preview material, never an independently certified slip-rating claim.
- `pile` and `scraper_ridge_*` remain the same woven textile material. Geometry width, depth, thickness and rib layout unchanged.
- Three new materials are explicitly implemented across `pbr.py` palette, noise frequency, color ramps and bump strength; no unknown-material alias.
- `catalog/qa35_material_runtime_contract.v1.json` records the product meaning and typed material choices.

## QA34 sidecar interpretation
- `bench/entry`: the stretchable seat part is conditional on the chosen seat material; wood uses `seat_panel`, upholstery uses `seat_cushion`. Never claim both mesh parts are present in one GLB.
- `curtain/straight`: authored `authored_m` UV uses fabric arc length and height in metres; the exporter's `UVMap` uses this physical coordinate divided by material tile size.
- All newly exported glTF fabrics use `KHR_materials_sheen.sheenColorFactor = sheen_tint * sheen_weight`, not the unweighted tint. Old immutable GLBs retain their SHA and require independent rebuild + QA for the fix.
- `candle/tealight`: corrected the shared `vessel_profile`, but this source fix does not prove all other vessel-using forms were visually retested.

## S0/S1 contract refresh
- Blender 5.2.3 registry probe from committed QA35 tree: `output/qa35/s0_raw.json`, 46 families / 88 forms / 601 native parameter specs.
- Rebuilt `catalog/s0_runtime_source_parameter_snapshot.v1.json` and `catalog/s0_acceptance_receipt.v1.json` with `tools.production.s0_finalize`. No taxonomy or identity rewrite.
- Historical S0 input source semantic digests stay the same; only runtime source tree OID, actual mat enum and regenerated receipt metadata change.
- The S0 and S1 test suites, including 8 previously failing cases, were rerun on Windows and passed.

## Build/asset release status
The QA34 candidates are still `candidate_verified`. No human visual approval, no Mac Chrome Studio screenshot for new hashes, no stage to immutable local library, no cloud object SHA readback, no committed published asset manifest. These gates are deliberately not bypassed.

## Additional safeguards
- `tools.production.qa35_probe_run` takes the existing shared Windows Blender lock and checks explicit stdout success markers and Python tracebacks. Blender 5.2.3 may exit with code 0 even after a Python exception; exit code by itself is insufficient.
- `tests/test_qa35_material_contract.py` statically verifies new materials are present in all four shader tables and that the material contract matches the actual mat Form enum.
- `tests/blender_qa35_mat_probe.py` probes all three bindings in real Blender and verifies distinct rubber backing, textile ribs and non-metallic material properties.

## Remaining independently gated work
1. New `floor_mat/door` rubber-default GLB **was rebuilt and independently `verify`-checked** in Windows 5.2.3, `run_id=qa35-door-mat-rubber-01`, SHA-256 `eaa00fc6276642db50497c64a04f718ff9aa1a43ec7c09f11a7c76a3fe7eb1e0`, bbox `75 x 45 x 1.655 cm`; source commit `0185961`. See local `output/component_factory/runs/qa35-door-mat-rubber-01/{inspection.json,import_check.json}`. No visual approval is inferred.
2. Mac Chrome Studio actual screenshots for all new QA34/QA35 SHAs and named human visual/rights signoff.
3. Fix shared close-up textile dot pattern with controlled before/after QA, not a speculative mass rebuild.
4. Enumerate potentially impacted `vessel_profile` users (vases, planters, tableware, flowers) and re-QA only affected parameters.
5. Local immutable library staging and cloud publisher must verify SHA, approval, remote readback, viewer, manifest and rollback. Do not fill public URLs without real remote bytes.
6. App review submission is an independent server-side and Dashboard gate (9-tool live scan, 5 positives, 3 negatives, permissions, privacy, status receipt).
