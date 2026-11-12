# Interior asset release pipeline

Evidence 2026-11-12: 174 Claude build runs, 174 pending human visual QA,
0 locally approved, 0 published. A build run is NOT a unique model.

| Stage | Owner | Mandatory gate |
| --- | --- | --- |
| source_registered | Producer | committed Blender item source and parameter profile |
| candidate_verified | Factory | GLB reimport, UV, material, size, SHA |
| visual_review_required | Reviewer | before-after and 3D Studio appearance evidence |
| local_approved_not_cloud_published | Human reviewer | explicit review.json with six QA booleans true and exact GLB SHA |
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
3. Human visually reviews actual geometry/materials and private 3D Studio.
   Record reviewer, source SHA and visual evidence. Without all six QA gates,
   keep stage visual_review_required.
4. Stage immutable version with workflow.py stage --run RUN_ID --version
   1.0.0 --review PATH; check status local_approved_not_cloud_published.
5. Publisher uploads reviewed GLB, GETs remote original, verifies SHA-256
   matches, checks browser GLTFLoader display and material proof.
6. Publish the specific GLB SHA and HTTPS URL via approved manifest PR.
   Run validate_manifest.py, Windows/Ubuntu CI and production readback.
7. ChatGPT must successfully furnish, view and modify real room. On error,
   rollback only manifest references, not the original inspected assets.

Producer/Reviewer/Publisher/Integrator own distinct signed handoffs. An
automated machine PASS is never a human review. A parameter contract covering
hundreds of families does not mean those families have approved real meshes.
See docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md.
