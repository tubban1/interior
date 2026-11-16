# Claude full native closure — grounded state report (2026-11-16)

Branch `claude/full-native-closure-20261116` (base `7842952`). Machine-readable per-item data: `CLAUDE_FULL_NATIVE_CLOSURE_20261116.json`.
Executor: Claude (Mac). **Published today: 0 new.** Nothing in this report is a Ready receipt, an upload, or a publication.

## 1. Headline numbers

| Measure | Value | Evidence |
|---|---|---|
| Live production MCP `get_capabilities` (read-only) | 241 native forms, **120 published** | probe at session start; `origin/main` still `e09959e` |
| Published after this session | **120 (unchanged)** | no credentials; nothing uploaded |
| Listed items inspected | 121 / 121 | table below |
| Source repaired / contract work committed | 3 (beanbag shell, ladder_rack contract migration, tests) | commit `0c1ce76` |
| Mac exploratory geometry build+reimport pass | 108 / 121 listed; 90 / 90 of the omitted frozen forms | section 5 |
| Cannot build at all (no generator source in any git ref) | 13 / 121 | section 4 |
| Signed Ready / Stage 5 complete | 0 | section 6 |

## 2. Material correction to the 121 list

`docs/audits/INTERIOR_UNPUBLISHED_121_20261116.json` says "241 unique forms = 120 published + 121 unpublished". Cross-checking `cloud/source_form_parameters.v1.json` (241 frozen forms) and `cloud/manifest.json` (120 published forms, all inside the 241):

- Frozen forms not published: **121** (matches the arithmetic), but only **31** of them are in the list.
- **90 frozen, unpublished forms are missing from the list** (e.g. `kettle/electric`, `cushion/*`, `door/flush`). They have never been triaged by this list. Section 5 builds them.
- **90 listed keys are not frozen native forms**: 88 Mac80/Night70 candidates were never onboarded into the registry (`docs/MAC80_FIRST_NATIVE_ONBOARD_20261114.md`: "the other 79 source Forms remain only in the immutable local snapshot"), plus `drying_rack/freestanding` and `knife_block/magnetic`, which Codex added in `450620f` but which are absent from the 241 contract.

So "all 241 published" requires: (a) onboarding ~90 candidate forms into the frozen contract, and (b) publishing the 121 frozen forms, 90 of which are not on the list. Neither is done; the list should be regenerated from `frozen − published`.

## 3. What was actually done

1. **ladder_rack/ceiling versioned contract migration (implemented + tested).**
   - Measured: `width` is the outer shoe edge; hanger clear span = `width − 17.8` cm (117.2 at 135).
   - `cloud/parameter_contract_migrations.v1.json`: description-only v1→v2 record with exact before/after descriptor SHA-256 values. Numeric behaviour (default 135, 105..180, type, unit) is unchanged and asserted by tests.
   - `tools/onboard_model.py sync_source` now accepts a changed frozen form only through a matching record; numeric/enum/type edits, unrecorded wording and downgrades are still rejected.
   - `parameter_contract` exposes `contract_version` and `contract_migrations` for migrated forms only.
   - Compiled registry and the ladder shard were regenerated with the official tools; `--verify` passes. A fresh live Blender export (243 forms) matches the frozen source for all 241 existing forms (`migrated_contracts: []`, i.e. nothing pending).
   - 8 new tests in `tests/test_parameter_contract_migrations.py`. Full suite: **421 tests OK**.
   - Not claimed: the candidate GLB `efdf5080…` is geometry-identical (description text only) but I did not re-sign it; an independent reviewer must verify.
2. **beanbag/round independent review, then repair.**
   - Reviewer build (Mac Blender 5.2.1, so SHA `b2bca1c7…` ≠ Windows `30b02283…`): reimport OK, 95.048 × 95.048 × 59.115 cm, 2 materials with textures, no UV/material errors.
   - Findings on the unmodified source: (a) silhouette was a visibly faceted 15-ring polyline; (b) the seat dish was only about 5 cm and not readable from top/side; (c) panel-boundary weave-density discontinuities at extreme close-up (not fixed).
   - Repair: Catmull-Rom refined profile (61 rings), deeper scooped seat. Bounding box unchanged (95.048 × 95.048 × 59.116). New Mac build SHA `509fc5ee…`, reimport OK; all-min (75.088×70.967×48.116) and all-max (120×115.74×74.116) parameter builds reimport OK. Mixed extremes were not completed (background job hit its time limit).
   - Status: **repaired by Claude, therefore Claude cannot also approve it**. Needs a non-Claude independent re-review and a Windows 5.2.3 rebuild for the signed SHA.
3. **Geometry triage of 121 + 90 forms** with Mac Blender 5.2.1 `-b -t 1`, single process, in an isolated `/tmp` overlay (night worktree read from, never written; no other Blender was running). The 75 Mac80 generator files I overlaid are byte-identical to the signed `mac_night_20261114_transfer/transfer_manifest.json` hashes (77/77 checked; the 4 mismatches are repo files that differ by design: `drying_rack`, `knife_block`, `seedling_tray`, `wall_clock`).

## 4. Blockers (classified, with owner and action)

| Blocker | Items | Owner / next action |
|---|---|---|
| No generator source in this repo or any git ref (Windows Night70 output only) | 13: shower_head/handheld, toilet/floor_compact, towel_rail/bar, vanity/single, washbasin/pedestal (P0); air_conditioner/ceiling_cassette, bathtub/freestanding, ceiling_panel/acoustic, floor_finish/carpet, radiator/panel, shower/enclosed, thermostat/surface, toilet_paper_holder/stand (P2) | Windows: commit the Night70 generators and source SHAs. Cannot be repaired or verified from here. |
| 75 Mac80 forms exist only as uncommitted files in the Mac night worktree | 75 (19 P0, 50 P1, 6 P2) | Onboard via `onboard_model.py sync-source` with Windows 5.2.3 provenance, then Stage 4. I did not copy them into the branch: that adds 75 frozen forms and needs fresh Blender provenance and independent QA first. |
| `drying_rack/freestanding`, `knife_block/magnetic` not in frozen contract | 2 | Dry-run is valid (`new_forms` = those two, 241 preserved); `--apply` needs Windows 5.2.3 provenance. |
| Blender version | all | Mac is 5.2.1; AGENTS.md makes Windows 5.2.3 the only canonical generator. All my builds are exploratory. |
| No signed Ready packet for any of the 7 Codex repairs | 7 | Stage 4 remaining sign-off; Windows GLB SHAs not accessible on Mac. |
| Stage 5 credentials | all | No Blob/Vercel token in this environment, no `gh` or `vercel` CLI. Per `RELEASE_CONTINUATION_AUTO_V1.md` this is a platform-integrator step; no upload, PR or CI was attempted. |
| Material/PBR evidence for the batch | 119 listed (all except beanbag and chaise) + 90 omitted | The batch skipped the ~3 min/item texture bake. Only the beanbag and chaise went through the official bake path. Needs the official Windows run. |
| Unit tests needing `mcp` | env | `requirements-dev.txt` needs Python ≥3.10; with a 3.13 venv all 421 pass (system Python 3.9 gives 12 import errors). |

False alarm worth recording: my first pass flagged `chaise_longue`, `fitness_bench`, `sofa_bed` and `kettle` for 0.7–1 cm dimension mismatch. A vertex-level bbox shows the GLBs match the declared bbox exactly; the discrepancy was my object-level `bound_box` check. The chaise official-path reimport passed.

## 5. Per-item state, listed 121

State legend: `IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW` = native source in branch, builds/reimports on Mac, needs independent Stage 4 review. `MAC_GEOMETRY_PASS_NOT_ONBOARDED…` = builds from the signed Mac80 snapshot generator but is not in the branch/contract. `CHATGPT_VISUAL_APPROVED…` = ChatGPT visual approval recorded in the list; I did not re-review these.

| # | Key | Pri | Group | Source in branch? | Frozen 241? | Mac fast geometry build | bbox cm (Mac 5.2.1) | State | Published |
|---|---|---|---|---|---|---|---|---|---|
| 1 | bed_base/adjustable | P0 | Night70 | yes | yes | geometry_build_pass | [157.0, 196.0, 33.9] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 2 | bed_rail/decorative | P0 | Night70 | yes | yes | geometry_build_pass | [197.0, 14.5, 48.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 3 | counter_table/straight | P0 | Night70 | yes | yes | geometry_build_pass | [173.0, 63.0, 92.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 4 | dish_rack/countertop | P0 | Night70 | yes | yes | geometry_build_pass | [48.0, 35.0, 28.094] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 5 | fitness_bench/adjustable | P0 | Night70 | yes | yes | geometry_build_pass_vertex_bbox_verified | [54.0, 120.126, 76.364] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 6 | floor_chair/foldable | P0 | Night70 | yes | yes | geometry_build_pass | [63.0, 86.752, 73.03] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 7 | shoe_cabinet/bench | P0 | Night70 | yes | yes | geometry_build_pass | [108.0, 40.9, 51.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 8 | shower_head/handheld | P0 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 9 | sofa_bed/clickclack | P0 | Night70 | yes | yes | geometry_build_pass_vertex_bbox_verified | [185.0, 96.845, 91.899] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 10 | storage_bench/entry | P0 | Night70 | yes | yes | geometry_build_pass | [119.0, 48.6, 49.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 11 | storage_loft/ceiling | P0 | Night70 | yes | yes | geometry_build_pass | [190.0, 75.0, 62.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 12 | toilet/floor_compact | P0 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 13 | towel_rail/bar | P0 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 14 | vanity/single | P0 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 15 | washbasin/pedestal | P0 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 16 | upholstery_cover/armchair | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [84.084, 76.54, 91.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 17 | air_compressor/small | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [52.285, 26.516, 50.774] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 18 | folding_ladder/two_step | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [37.461, 57.831, 74.955] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 19 | camera_security/ceiling | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [14.06, 17.73, 18.765] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 20 | wall_sculpture/metal | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [93.69, 9.1, 87.239] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 21 | wall_tapestry/macrame | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [72.0, 4.0, 96.655] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 22 | bicycle_shelter/small | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [247.5, 187.757, 231.346] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 23 | emergency_light/ceiling | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.16, 12.72, 11.32] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 24 | basketball_hoop/freestanding | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [112.8, 132.65, 288.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 25 | drum_kit/acoustic | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [164.8, 105.0, 115.01] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 26 | figurine/small | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [12.9, 12.9, 27.26] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 27 | garden_game/cornhole | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [114.4, 60.614, 25.6] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 28 | guitar_stand/single | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [35.966, 31.912, 70.065] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 29 | outdoor_climbing_frame/metal | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [223.18, 115.123, 192.151] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 30 | pet_crate/soft | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [77.0, 56.766, 56.54] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 31 | pet_feeder/single | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [45.0, 29.0, 16.18] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 32 | cutlery_set/fork_knife_spoon | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [19.68, 22.23, 1.15] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 33 | water_jug/glass | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [23.427, 15.4, 25.439] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 34 | fence_gate_latch/manual | P0 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [15.48, 3.609, 10.8] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 35 | bucket/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.2, 26.2, 41.18] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 36 | cleaning_closet/broom | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [78.988, 58.562, 184.5] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 37 | hose_reel/wall | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [40.4, 34.56, 34.56] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 38 | ironing_board/foldable | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [126.69, 33.93, 89.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 39 | laundry_basket/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [50.716, 38.0, 60.391] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 40 | canvas_art/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [76.0, 2.95, 96.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 41 | charging_station/desk | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [43.0, 27.109, 13.967] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 42 | decorative_screen/slatted | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [183.6, 21.28, 169.5] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 43 | home_speaker/floor | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [30.0, 38.65, 108.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 44 | intercom/doorbell | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [10.0, 4.868, 23.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 45 | projector/ceiling | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [36.38, 32.6, 29.41] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 46 | projector_screen/fixed | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [180.0, 4.585, 100.76] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 47 | router/tabletop | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [28.0, 19.69, 19.168] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 48 | smart_hub/tabletop | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [13.158, 13.158, 14.17] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 49 | wall_clock/round | P1 | Mac80 | yes | yes | geometry_build_pass | [38.0, 6.51, 38.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 50 | whiteboard/rolling | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [120.0, 46.75, 165.2] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 51 | clothesline/rotary | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [230.36, 230.36, 201.5] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 52 | garden_cart/utility | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [102.631, 62.84, 63.64] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 53 | hanging_basket/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [52.6, 28.4, 45.401] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 54 | seedling_tray/cell_grid | P1 | Mac80 | yes | yes | geometry_build_pass | [54.0, 32.0, 11.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 55 | door_lock/electronic | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [13.32, 5.72, 23.76] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 56 | first_aid_cabinet/portable | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.285, 18.6, 37.424] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 57 | window_guard/fixed | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [120.7, 12.0, 125.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 58 | baby_gate/doorway | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [95.6, 7.65, 78.02] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 59 | cat_tree/multi_level | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [77.25, 63.75, 145.8] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 60 | coat_hook/single | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [6.0, 12.1, 14.62] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 61 | craft_cart/rolling | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [41.92, 30.6, 81.623] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 62 | decorative_box/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.5, 25.5, 16.77] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 63 | diffuser/electric | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [12.92, 13.21, 25.7] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 64 | dog_house/standard | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [107.481, 94.5, 95.325] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 65 | easel/studio | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [52.895, 50.588, 169.418] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 66 | football_goal/fixed | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [238.2, 97.75, 153.427] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 67 | highchair/baby | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [52.2, 59.1, 91.754] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 68 | incense_holder/ceramic | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [28.0, 12.0, 12.124] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 69 | key_holder/tabletop | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [29.0, 13.0, 24.75] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 70 | keyboard_stand/X_frame | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [82.28, 37.6, 75.632] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 71 | magazine_rack/floor | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [39.511, 24.94, 45.128] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 72 | model_display/cabinet | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [91.36, 42.8, 174.72] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 73 | outdoor_pingpong/fixed | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [274.0, 152.0, 93.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 74 | pet_litter_box/open | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [55.6, 42.8, 24.871] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 75 | pet_ramp/fixed | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [42.08, 101.253, 40.943] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 76 | pet_run/open | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [221.9, 158.683, 150.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 77 | coaster/round | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [10.34, 10.34, 0.935] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 78 | coffee_press/filter_drip | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [16.943, 13.68, 27.05] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 79 | pan_set/saucepan | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [45.665, 27.72, 14.22] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 80 | placemat/rect | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [44.16, 31.96, 0.647] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 81 | serving_board/stone | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.56, 23.04, 2.555] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 82 | teapot/ceramic | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [27.372, 15.84, 14.805] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 83 | co_alarm/ceiling | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [11.76, 11.76, 3.9] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 84 | fire_blanket/case | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [23.5, 7.76, 30.08] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 85 | table_centerpiece/candle | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [34.2, 18.26, 26.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 86 | cabinet_front/flat | P1 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [58.8, 4.171, 79.2] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 87 | air_conditioner/ceiling_cassette | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 88 | bathtub/freestanding | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 89 | ceiling_panel/acoustic | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 90 | ceiling_spot/single | P2 | Night70 | yes | yes | geometry_build_pass | [14.5, 14.0, 11.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 91 | daybed/single | P2 | Night70 | yes | yes | geometry_build_pass | [93.0, 200.0, 80.5] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 92 | desk_lamp/gooseneck | P2 | Night70 | yes | yes | geometry_build_pass | [55.301, 20.0, 51.872] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 93 | entry_mat_system/recessed | P2 | Night70 | yes | yes | geometry_build_pass | [120.0, 74.0, 2.5] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 94 | floor_finish/carpet | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 95 | kitchen_base/door | P2 | Night70 | yes | yes | geometry_build_pass | [60.0, 63.6, 87.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 96 | kitchen_faucet/pullout | P2 | Night70 | yes | yes | geometry_build_pass | [15.695, 30.0, 43.892] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 97 | kitchen_island/cooktop | P2 | Night70 | yes | yes | geometry_build_pass | [180.0, 95.0, 93.425] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 98 | mattress/single | P2 | Night70 | yes | yes | geometry_build_pass | [90.1, 200.0, 23.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 99 | oven/freestanding | P2 | Night70 | yes | yes | geometry_build_pass | [60.0, 64.5, 87.65] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 100 | pantry_pullout/narrow | P2 | Night70 | yes | yes | geometry_build_pass | [35.0, 60.5, 180.0] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 101 | radiator/panel | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 102 | range_hood/integrated | P2 | Night70 | yes | yes | geometry_build_pass | [60.0, 47.9, 46.05] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 103 | shower/enclosed | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 104 | soap_holder/freestanding | P2 | Night70 | yes | yes | geometry_build_pass | [14.0, 10.0, 5.24] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 105 | strip_light/cove | P2 | Night70 | yes | yes | geometry_build_pass | [185.0, 8.5, 3.5] | IN_BRANCH_MAC_GEOMETRY_PASS_NEEDS_STAGE4_REVIEW | no |
| 106 | thermostat/surface | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 107 | toilet_paper_holder/stand | P2 | Night70 | NO (none) | no | build_fail | - | BLOCKED_NO_GENERATOR_SOURCE_IN_ANY_GIT_REF_NEEDS_WINDOWS_NIGHT70_SOURCE | no |
| 108 | folding_station/counter | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [120.0, 61.0, 93.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 109 | mop_holder/freestanding | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [83.0, 36.0, 155.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 110 | network_rack/mini | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [55.0, 42.779, 70.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 111 | pinboard/cork | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [84.0, 4.71, 65.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 112 | smart_switch/flush | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [9.0, 4.38, 9.0] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 113 | napkin_holder/box | P2 | Mac80 | no (Mac80 snapshot only) | no | geometry_build_pass | [22.0, 13.44, 12.283] | MAC_GEOMETRY_PASS_NOT_ONBOARDED_NEEDS_ONBOARD_AND_STAGE4 | no |
| 114 | umbrella_cabinet/open | P0 | Codex_P0_repairs_20261116 | yes | yes | geometry_build_pass | [35.0, 27.0, 73.0] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED | no |
| 115 | beanbag/round | P0 | Codex_P0_repairs_20261116 | yes | yes | geometry_build_pass | [95.048, 95.048, 59.116] | CLAUDE_REPAIRED_AWAITING_INDEPENDENT_REREVIEW | no |
| 116 | chaise_longue/single | P0 | Codex_P0_repairs_20261116 | yes | yes | geometry_build_pass_vertex_bbox_verified | [73.0, 178.626, 72.0] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED | no |
| 117 | drying_rack/freestanding | P0 | Codex_P0_repairs_20261116 | yes | no | geometry_build_pass | [127.617, 60.0, 98.897] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED+NOT_IN_FROZEN_241_CONTRACT | no |
| 118 | knife_block/magnetic | P0 | Codex_P0_repairs_20261116 | yes | no | geometry_build_pass | [35.0, 13.0, 30.0] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED+NOT_IN_FROZEN_241_CONTRACT | no |
| 119 | tray_table/removable_tray | P0 | Codex_P0_repairs_20261116 | yes | yes | geometry_build_pass | [57.0, 39.0, 61.0] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED | no |
| 120 | step_light/recessed | P0 | Codex_P0_repairs_20261116 | yes | yes | geometry_build_pass | [23.0, 9.0, 10.0] | CHATGPT_VISUAL_APPROVED_NO_SIGNED_READY_STAGE5_BLOCKED | no |
| 121 | ladder_rack/ceiling | P0 | ladder_width_contract | yes | yes | geometry_build_pass | [135.0, 47.0, 41.614] | CONTRACT_MIGRATION_IMPLEMENTED_AWAITING_INDEPENDENT_VERIFY | no |

### Frozen unpublished forms that were not on the list (90)

| # | Key | Mac geometry build | bbox cm | min/max sweep |
|---|---|---|---|---|
| 1 | air_fryer/basket | geometry_build_pass | [30.0, 35.4, 34.0] | ok |
| 2 | armchair/lounge | geometry_build_pass | [82.0, 85.086, 80.09] | ok |
| 3 | balcony_table/folding_rail | geometry_build_pass | [95.0, 50.0, 74.0] | ok |
| 4 | bed_linen/duvet_cover | geometry_build_pass | [200.74, 221.02, 5.894] | ok |
| 5 | bike_rack/floor | geometry_build_pass | [99.0, 63.0, 75.407] | ok |
| 6 | blind/roller | geometry_build_pass | [110.0, 12.0, 180.0] | ok |
| 7 | board_game_table/rect | geometry_build_pass | [119.0, 93.0, 77.05] | ok |
| 8 | bookend/pair | geometry_build_pass | [34.32, 14.0, 18.0] | ok |
| 9 | books/row | geometry_build_pass | [26.651, 18.475, 23.898] | ok |
| 10 | boot_tray/metal | geometry_build_pass | [75.0, 42.0, 4.35] | ok |
| 11 | boxing_bag/hanging | geometry_build_pass | [37.5, 37.5, 120.0] | ok |
| 12 | breakfast_bar/island | geometry_build_pass | [150.0, 75.0, 95.0] | ok |
| 13 | breakfast_nook/fixed | geometry_build_pass | [225.0, 165.0, 87.5] | ok |
| 14 | cake/round_single | geometry_build_pass | [26.0, 26.0, 26.5] | ok |
| 15 | candle/tealight | geometry_build_pass | [7.0, 7.0, 7.15] | ok |
| 16 | canopy_fabric/shade_sail | geometry_build_pass | [280.0, 260.0, 20.0] | ok |
| 17 | carafe/ceramic | geometry_build_pass | [15.0, 21.18, 25.5] | ok |
| 18 | charging_wallbox/pedestal | geometry_build_pass | [41.524, 44.95, 141.5] | ok |
| 19 | closet_system/rail_shelf | geometry_build_pass | [145.0, 55.2, 219.0] | ok |
| 20 | coffee_machine/drip | geometry_build_pass | [26.0, 34.0, 37.0] | ok |
| 21 | cooktop/electric | geometry_build_pass | [61.0, 53.0, 4.99] | ok |
| 22 | cot/camp | geometry_build_pass | [67.6, 185.0, 46.712] | ok |
| 23 | countertop/straight | geometry_build_pass | [180.0, 62.0, 17.0] | ok |
| 24 | cpu_tower/full | geometry_build_pass | [23.0, 48.995, 52.0] | ok |
| 25 | crib/convertible | geometry_build_pass | [131.5, 72.5, 106.0] | ok |
| 26 | curtain/straight | geometry_build_pass | [230.0, 19.513, 243.543] | ok |
| 27 | cushion/lumbar | geometry_build_pass | [56.012, 16.682, 31.12] | ok |
| 28 | cushion/round | geometry_build_pass | [41.177, 16.305, 38.755] | ok |
| 29 | cushion/square | geometry_build_pass | [46.179, 21.395, 43.461] | ok |
| 30 | desk_hutch/shelf | geometry_build_pass | [120.0, 27.0, 82.0] | ok |
| 31 | dishwasher/freestanding | geometry_build_pass | [60.0, 63.5, 85.0] | ok |
| 32 | document_tray/desktop | geometry_build_pass | [35.06, 26.8, 24.0] | ok |
| 33 | door/flush | geometry_build_pass | [90.5, 15.0, 210.0] | ok |
| 34 | dryer/front_load | geometry_build_pass | [60.0, 63.0, 85.0] | ok |
| 35 | entryway_unit/bench_hooks | geometry_build_pass | [138.0, 42.65, 196.0] | ok |
| 36 | exercise_bike/recumbent | geometry_build_pass | [145.6, 65.0, 109.069] | ok |
| 37 | exercise_mat/fitness | geometry_build_pass | [180.0, 65.0, 2.0] | ok |
| 38 | floor_mat/door | geometry_build_pass | [75.0, 45.0, 1.66] | ok |
| 39 | flowers/bouquet_in_vase | geometry_build_pass | [28.84, 27.206, 45.673] | ok |
| 40 | food_prep_station/butcher_block | geometry_build_pass | [100.0, 65.0, 92.5] | ok |
| 41 | gaming_chair/office | geometry_build_pass | [69.0, 69.182, 130.082] | ok |
| 42 | garage_cabinet/tall | geometry_build_pass | [105.0, 60.9, 187.0] | ok |
| 43 | garden_bollard/short | geometry_build_pass | [18.48, 18.48, 63.0] | ok |
| 44 | garden_fire_bowl/rect | geometry_build_pass | [87.0, 62.0, 43.0] | ok |
| 45 | garden_planter/rect | geometry_build_pass | [104.0, 46.0, 68.0] | ok |
| 46 | garden_storage_box/small | geometry_build_pass | [104.0, 54.0, 61.0] | ok |
| 47 | gift_box/flat | geometry_build_pass | [30.238, 22.479, 14.07] | ok |
| 48 | hallway_console/floating | geometry_build_pass | [136.0, 34.95, 25.0] | ok |
| 49 | hammock_chair/stand | geometry_build_pass | [144.1, 165.0, 190.0] | ok |
| 50 | hose_cabinet/ground | geometry_build_pass | [78.0, 48.0, 111.0] | ok |
| 51 | humidifier/evaporative | geometry_build_pass | [35.4, 28.55, 62.0] | ok |
| 52 | kettle/electric | geometry_build_pass | [22.569, 20.44, 27.0] | ok |
| 53 | keyboard_tray/foldaway | geometry_build_pass | [75.0, 35.0, 12.0] | ok |
| 54 | kitchen_tall/appliance | geometry_build_pass | [65.0, 62.0, 215.0] | ok |
| 55 | lamp/pendant_globe | geometry_build_pass | [25.0, 25.0, 106.855] | ok |
| 56 | lamp/table_ceramic | geometry_build_pass | [36.44, 47.796, 54.0] | ok |
| 57 | locker/single | geometry_build_pass | [48.0, 54.7, 190.0] | ok |
| 58 | mail_sorter/tabletop | geometry_build_pass | [40.0, 24.0, 27.0] | ok |
| 59 | monitor/curved | geometry_build_pass | [81.534, 15.65, 51.7] | ok |
| 60 | mosquito_net/door | geometry_build_pass | [100.0, 5.0, 210.0] | ok |
| 61 | mouse_pad/standard | geometry_build_pass | [29.744, 23.744, 0.976] | ok |
| 62 | ottoman/round | geometry_build_pass | [60.0, 60.0, 42.0] | ok |
| 63 | outdoor_cushion/bench | geometry_build_pass | [130.0, 63.24, 7.929] | ok |
| 64 | parking_stop/concrete | geometry_build_pass | [172.0, 16.903, 12.775] | ok |
| 65 | pet_door/door | geometry_build_pass | [45.0, 18.0, 65.0] | ok |
| 66 | picnic_table/integrated_bench | geometry_build_pass | [177.0, 144.4, 75.935] | ok |
| 67 | plant/tabletop | geometry_build_pass | [20.383, 14.096, 37.076] | ok |
| 68 | planter/long_box | geometry_build_pass | [130.0, 40.0, 39.0] | ok |
| 69 | pool_light/recessed | geometry_build_pass | [22.0, 22.0, 12.05] | ok |
| 70 | refrigerator/freestanding | geometry_build_pass | [65.0, 71.1, 180.0] | ok |
| 71 | rug/rect | geometry_build_pass | [240.0, 170.0, 1.81] | ok |
| 72 | rug/round | geometry_build_pass | [200.084, 200.096, 1.746] | ok |
| 73 | rug/runner | geometry_build_pass | [250.121, 75.0, 1.61] | ok |
| 74 | serving_cart/two_tier | geometry_build_pass | [78.666, 43.0, 84.922] | ok |
| 75 | sewing_cabinet/drop_leaf | geometry_build_pass | [110.0, 57.0, 88.0] | ok |
| 76 | ski_storage/rack | geometry_build_pass | [112.0, 35.5, 185.0] | ok |
| 77 | string_lights/wall_drape | geometry_build_pass | [204.651, 4.8, 30.285] | ok |
| 78 | tablecloth/runner | geometry_build_pass | [171.952, 35.003, 27.441] | ok |
| 79 | tableware/glass | geometry_build_pass | [7.5, 7.5, 9.625] | ok |
| 80 | tableware/place_setting | geometry_build_pass | [50.891, 34.475, 9.625] | ok |
| 81 | tap/single_lever | geometry_build_pass | [14.9, 25.9, 32.766] | ok |
| 82 | tv/wall_mount | geometry_build_pass | [125.0, 10.38, 75.0] | ok |
| 83 | utility_cart/three_tier | geometry_build_pass | [72.55, 45.6, 90.874] | ok |
| 84 | vase/bud | geometry_build_pass | [9.8, 7.274, 28.19] | ok |
| 85 | vase/cylinder | geometry_build_pass | [30.919, 29.808, 44.893] | ok |
| 86 | wall_key_panel/hooks | geometry_build_pass | [54.0, 8.0, 24.0] | ok |
| 87 | wardrobe/two_door | geometry_build_pass | [100.0, 62.8, 210.0] | ok |
| 88 | washing_machine/front_load | geometry_build_pass | [60.0, 62.7, 86.0] | ok |
| 89 | water_dispenser/floor | geometry_build_pass | [40.0, 42.0, 125.012] | ok |
| 90 | window/fixed | geometry_build_pass | [126.0, 17.0, 140.0] | ok |

## 6. Counts

- Repaired this session: 2 source changes (beanbag shell; ladder_rack contract wording + migration).
- Technical (Mac, exploratory): 108/121 listed + 90/90 omitted pass geometry build, GLB reimport and min/max sweep. This is not Windows 5.2.3 technical QA and covers no materials.
- Ready (signed): 0. Published: 0 (live count stays 120).
- Vibe Monitor: session start reported an advisory structure-pressure signal on `cloud/agent_service.py` (no action taken, not related to this work); the post-change checkpoint was deferred by its scan budget, so there is no post-change assessment.

## 7. Next concrete actions

1. Windows: commit Night70 sources (13 blocked), apply the `drying_rack`/`knife_block` sync, then run `tools/onboard_model.py sync-source` for the 75 Mac80 forms in batches.
2. Independent (non-Claude) re-review of beanbag (new source) and verification of the ladder_rack migration; rebuild both on Windows 5.2.3 for signed SHAs.
3. Regenerate the work list as `frozen − published` (121 forms, 90 currently unlisted).
4. Run the official `workflow.py build/verify` (with texture bake) on the P0 set; the exploratory pass is only a triage aid.
5. Stage 5 only where a Blob credential exists in the publisher's own runtime.
