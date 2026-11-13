# Interior asset release pipeline

Evidence 2026-11-12: 174 Claude build runs, 174 pending independent visual QA,
0 locally approved, 0 published. A build run is NOT a unique model.

| Stage | Owner | Mandatory gate |
| --- | --- | --- |
| source_registered | Producer | committed Blender item source and parameter profile |
| candidate_verified | Factory | GLB reimport, UV, material, size, SHA |
| visual_review_required | Reviewer | before-after and 3D Studio appearance evidence |
| local_approved_not_cloud_published | Independent Vision Agent by default | source-pinned review.json, multi-angle evidence, six QA flags and exact GLB SHA |
| cloud_binary_verified | Publisher | remote GLB upload, HTTPS GET and actual SHA-256 |
| browser_verified | QA | real browser mesh, PBR, anchors, screenshot |
| cloud_published | Integrator | immutable public manifest PR and live MCP furnished-scene check |

Source: C:\Users\i95i\mcp-workspace\interior-claude-optimize
GLBs: output\component_factory\runs\claude-*\items\*\item.glb
Reports: output\claude_p0\REPORT_P0.md and output\claude_p1\REPORT_P1.md, REPORT_P2.md
Library: C:\Users\i95i\mcp-workspace\interior-asset-library\catalog.v1.json
Cloud runtime: cloud/manifest.json
Published immutable catalog: assets/manifests/index.v1.json

## Operator sequence
1. Readiness: python tools/component_factory/release_readiness.py --runs PATH_TO_CLAUDE_RUNS --library PATH_TO_LIBRARY --manifest cloud/manifest.json --out output/readiness.json --list 15
2. Choose latest accurate model SHA for a cohesive room: tea table, four
   chairs, storage, light, teaware, plant. Never publish all duplicate runs.
3. Independent vision model reviews actual geometry/materials and Browser Studio images; human only on exception.
   Record reviewer, source SHA and visual evidence. Without independent visual and mechanical QA gates,
   keep stage visual_review_required.
4. Stage immutable version with workflow.py stage --run RUN_ID --version
   1.0.0 --review PATH; check status local_approved_not_cloud_published.
5. Publisher uploads reviewed GLB, GETs remote original, verifies SHA-256
   matches, checks browser GLTFLoader display and material proof.
6. Publish the specific GLB SHA and HTTPS URL via approved manifest PR.
   Run validate_manifest.py, Windows/Ubuntu CI and production readback.
7. ChatGPT must successfully furnish, view and modify real room. On error,
   rollback only manifest references, not the original inspected assets.

Producer/Vision Reviewer/Publisher/Integrator own distinct evidence-hashed handoffs. An
automated machine PASS is never a human review. A parameter contract covering
hundreds of families does not mean those families have approved real meshes.
See docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md.



## Bloomroom release parity (2026-11-13)

Reference and actual audit: docs/BLOOMROOM_RELEASE_REFERENCE_20261113.md.

The read-only Windows asset audit has no Blender dependency:

    python tools/component_factory/asset_release_audit.py --manifest cloud/manifest.json --artifacts C:/Users/i95i/mcp-workspace/interior/output/task22/assets --runs C:/Users/i95i/mcp-workspace/interior-night-worker/output/component_factory/runs --catalog-previews C:/Users/i95i/mcp-workspace/interior/output/catalog --out output/component_factory/review_readiness.json --html output/component_factory/release_review_gallery.html

Do not interpret source hashes as reviewed assets. A candidate machine PASS
only enters the independent visual/Browser QA queue. A thumbnail of an
entire catalog family is not individual GLB proof.

Published cloud/manifest.json records now require:
- reviewed=true, immutable HTTPS public_url containing actual GLB SHA8;
- exact docs/asset-admissions/<family>/<form>/<version>-<sha8>.json receipt;
- SHA256 of receipt itself plus SHA256 for each committed evidence file;
- seven actual gates: geometry, visual, rights, studio, devices, staging,
  rollback. Positive reviewer identities, material reimport, mobile/desktop
  browser tests, remote staging SHA, rollback and rights must all pass.

The cross-platform gate is:

    python tools/component_factory/production_release_guard.py

A GitHub CI pass is not a live binary readback. Revalidate public GET bytes
and browser materials after production deployment. Never fabricate a
human reviewer or overwrite previous versioned GLB bytes.



## Five-stage workflow / AI-first review policy (2026-11-13)

The canonical lifecycle is in docs/INTERIOR_FIVE_STAGE_PIPELINE_V1.md.
Default visual reviewer is an independent, named vision-capable AI model.
This **replaces the old per-model mandatory human visual approval rule**.
The release gate still requires correct GLB hash, independent current
render proof, scores and machine-bound rights, browser, staging and
rollback evidence. A vision model cannot self-certify legal rights or
remote binary SHA. Human review is exceptional escalation only.

The in-process reviewer check is
tools/component_factory/visual_review_contract.py.
The portable cross-host handoff check is
tools/production/five_stage_packet.py; both have negative tests.
