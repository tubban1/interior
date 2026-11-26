# Whole-home V2 — kitchen sink and cooktop host model acceptance task
Date: 2026-11-26
Owner: model repair agent (Codex). Software code and MCP deployment remain ChatGPT's responsibility.

## Published asset evidence (verified in Interior V1 MANIFEST)
| Role | family/form | published asset ID | Bounding dimensions (cm) | mount |
|---|---|---|---|---|
| Cabinet | kitchen_base/door | kitchen_base_door_aa2dc31d20f93d20 | 60 x 60 x 87 | floor |
| Worktop | countertop/straight | countertop_straight_9a312be96c78966f | 180 x 62 x 13 | wall |
| Sink | kitchen_sink/single_bowl | kitchen_sink_single_bowl_b3d56433f54012dc | 58 x 48 x 20.22 | countertop |
| Cooker | cooktop/electric | cooktop_electric_77a72e749b400da1 | 61 x 53 x 4.99 | surface |

Current V1 manifest reports no `metadata.support_surfaces` on cabinet or countertop. Cooktop is **1 cm wider than the 60 cm cabinet**. Sink has its own geometry extending about 20.22 cm below its mounting plane. There is no basis to claim physical installation today. The original 200 m² plan correctly reports two `NO_PUBLISHED_HOST_SURFACE` gaps.

## Required delivery — fix real GLBs, not warning labels
1. Inspect the source Blender models + exported GLBs, verify scale, orientation, actual geometry and SHA256. Do not blindly attach metadata to a closed cabinet that lacks a cutout.
2. **Sink station**: Deliver a published, reviewed base/worktop with a *physical hole* through the top sized for the 58 x 48 cm single-bowl fixture, with positive structural rim clearance and bowl clearance down to at least 20.22 cm below mounting plane. The chosen cabinet/host must truly support the model; no mesh intersections or floating objects.
3. **Cooking station**: Deliver a published, reviewed host with worktop support >= 61 x 53 cm and a matching real cooktop recess if the GLB requires one. The existing 60 cm wide cabinet is too narrow. Repair or publish a suitable cabinet asset with dimensions that the manifest and GLB both agree on, and update the active family/form selection to choose that asset, not the old incompatible one.
4. Host `metadata.support_surfaces` must contain a measured top surface. Minimum V2 contract:
   - `name: worktop`
   - `kind: worktop` or `countertop`
   - `surface_height_cm` matching the actual GLB mounting plane
   - `size_cm: [measured_width_cm, measured_depth_cm]` within the real host bounding box and no smaller than the selected mounted item
   - `installation_verified: true` **only after human/model QA of the real geometry**
   - For the sink host additionally `cutout_cm: [measured_opening_width_cm, measured_opening_depth_cm]` with a real cutout, within host surface size, sized to the selected sink.
5. Re-export GLB, create evidence screenshots (top, cutaway, side, dimension ruler, collision clearances), dimensions table, public CDN URL, manifest record and SHA256. The compiled asset must be published/reviewed in the active manifest.
6. Re-run the end-to-end kitchen V1 compilation and V2 Whole-home kitchen layout. A model only passes when both stations have status `installed_verified`, the corresponding actual `kitchen_sink` and `cooktop` GLB rows are in the scene, there are zero corresponding kitchen `asset_gaps`, and G1–G8 plus 70 cm walkability all pass.
7. Run independent visual render in a real browser. Do not use stand-in boxes, empty placeholders, fabricated support surfaces or auto-clear asset gaps.

## Software integration already prepared
- `cloud/wholehome/fixtures.py` will attempt to compile each verified station when reviewed metadata and bounding dimensions support it; it falls back to explicit gaps if the V1 compiler rejects the installation.
- `tests/test_wholehome_v2_kitchen_mount.py` checks current no-host failure, cooktop >60 cm failure, measured sink cutout, and positive eligible host conditions.
- Any family/form or asset tier changes require verifying `_asset()` chooses the actual newly published compatible GLB; otherwise report it as still blocked.
- Existing V1 tool contract is frozen. Do not modify production `main` or production database for model work.

### Acceptance result requested from model repair agent
Return PASS/FAIL for sink and cooktop separately, exact before/after asset IDs, GLB+manifest SHA256, measured host surface/cutout dimensions, V1/V2 collision and walkability evidence, full renders, and any remaining gaps.