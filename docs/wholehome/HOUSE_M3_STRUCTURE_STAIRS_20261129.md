# Interior House M3 — persistent architectural revisions and explicit 3D stair flights

**Status:** local development / Draft PR, NOT deployed and NOT a completed/certified house. Dependencies #210 (real-world analytic geometry), #211 (unified UI), #212 (geometry-only House card).

## One project, one card, one revision store

`scope=house` on the existing eight unified MCP tools now:
- `plan_design` validates the entire real-world site and emits actual multi-storey preview;
- `create_design` persists the source geometry in **the existing** `wholehome_projects` and append-only `wholehome_project_revisions`, with anonymous bearer authority and source/network quotas; no V1 drafts and no new database tables;
- `get_design` reads the original measured/concept source and the compact validator receipts; `get_scene` recomputes exact 3D triangles from persisted geometry, verifying the source fingerprint, no fake cached house;
- `edit_design` accepts named House structural operations, all requiring `confirm_geometry_change=true` and exact `expected_revision`; `undo_design` appends a new revision restoring the prior source/result; deletion uses unchanged single project tools;
- `house_set_level_elevation/envelope/voids/fixed_obstacles`, `house_set_vertical_connection`, `house_remove_vertical_connection`, `house_set_stair_run`, and `house_remove_stair_run` re-audit the **entire** site (storeys, voids, vertical link landing and slab clearance). Per-level SHA digests include linked connectors; changing unlisted levels fails `SCOPE_VIOLATION` before commit.

**Scope limits:** the House `saved=true` flag means **only structure geometry and version history were saved**. House remains `full_3d_complete=false`, `release_approved=false`, `status=geometry_validated_only`; building-code compliance is not certified. The Room/Home workflows and original validation contracts have not been weakened, and production House public signed `viewer_url` is still disabled.

## Physically explicit straight stair flights

Adding `stair_run` to an existing connector requires exact four fields:
`{"start_cm":[x,y],"end_cm":[x,y],"width_cm":100,"riser_count":18}`.
No stair geometry is extrapolated from a connector name. Validators enforce:
- Actual lower/upper elevation and source/target landings, horizontal run >=200cm, width 80–220cm, 6–40 integer risers;
- Rise 14–21cm and going 23–40cm; each tread lies within the authenticated connector polygon;
- True opening in the **upper slab**, structural blockage, and 210cm vertical headroom through the stairwell;
- The flight must intersect the **authored analytic upper stairwell boundary near the upper landing**. Its precise arc-length intersection produces a 3D stairwell **door opening** at least 115cm wide for a 100cm flight, with 0cm sill and 210cm height. `wall_mesh(..., openings=[...])` builds a real triangle gap while keeping surrounding solid wall and upper lintel. A seam/corner crossing fails instead of removing the whole wall.

Generated stairs are real mesh triangles, with source `explicit_verified_stair_run`. Known gaps include landings/handrails/guardrails for detailed compliance, switchback/spiral flights, structural loads, and legal approval. `code_compliance_verified=false`, `handrails_verified=false` must remain.

## First-person real traversal

The same `interior-navigation.js` used by Room/Home extends to House by optional `floorHeightAt` + `onPosition`. Camera shoe height follows verified step run continuously (not a floor-select teleport), and only reaches the next floor when inside the real upper free floor and near true end elevation. Physics integrates lagging browser frames with bounded 50ms collision-tested substeps (max 400ms elapsed per frame). Raycast origin uses live shoe height; floor slab/columns/room boundary geometry stay collidable.

The same native Interior card shows `houseSave`/`houseUndo`/`houseReload` with private project key from trusted host tool input, and only permits structural edits via existing MCP methods. `houseSave` is disabled on preview-only House.

## Independent local acceptance, not a release substitute

- Private Unix-socket disposable PostgreSQL with unmodified production migrations: authoritative owner/key, create/retry replay, per-level edits, invalid shape/slab rejection, stale revision, persisted stairs, re-open and undo. Never connects Neon.
- Node physics tests include actual continuously rising camera values; refusal to pass invalid geometry.
- Synthetic real-world site + local Chrome/Playwright desktop/390px QA: 2D, 3D meshes, first-person continuous W climb across genuine stairwell gap, and native-card authorized update/undo/reload. **Check logs and count before claiming PASS.**
- Independent Windows/Linux CI remains blocked until GitHub account Billing & plans spending/payment issue is resolved.

## Remaining product gates

Full multi-storey House still needs true floor-wise **rooms, internal partitions, doors, windows/curved wall openings, published GLBs**, their positions and door-swing/G1–G8/furniture constraints per level, rich 3D stair/handrail variants, accessible routing, verified room/door/window edits with save/undo and local code checks, signed full-House external viewer and actual authenticated ChatGPT end-to-end. This phase does not create fictional objects or declare general-world building compliance.
