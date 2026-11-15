# Interior Night70 — Stage 4 source repair handoff (2026-11-15)

Status: THREE new GLB SHA candidates. Technical pass; independent visual review PENDING. Do not mark Ready or publish.

Source commit ba635723ab8fc402275b9e3a58fed53adc556fc8 was created BEFORE the final official Windows Blender 5.2.3 Component Factory builds. Every final inspection binds to that exact Git commit.

| Priority | Family/Form | Original SHA256 | New SHA256 | New measured bbox (cm) |
|---|---|---|---|---|
| P0 | ladder_rack/ceiling | 4727f7c9213cb631a48c6867422c91cdbf3c7b0610c4964ed4bea9d90108fc09 | b34a3290860d4aff6f5b7b51cff2b0aa4c56655c10578ffae9a9fc08f69137cf | 135 x 47 x 42.314 |
| P0 | office_chair/ergonomic | fee508b6cf005a604496e08032745eb96513e90441f980e101718065d209e242 | 10672450b4351fe07d7961ae8c71a3972bf6e07ae16a9e411ac4869d91343cde | 66.2 x 66.77 x 100.482 |
| P1 | media_console/low | ca5c3b00b0ef6956d66ad6bd8f896204c268cc7002779599b70c1cd8b57c8828 | 586b925e5237480013c29a39820bfa3271e89f220214edd541e938927d96328c | 172 x 43 x 54 |

Source repairs:
- ladder_rack.py: declared outside width measured 124cm previously vs 135cm contract; now 135cm. Ceiling shoes span the full depth and actually capture both upper hanger ends; crossbars overlap the hanger tube centers at both ends, and safety retaining stops are lowered to the ladder support. Static default bbox updated from real Blender facts. Ceiling load/anchor certification remains unverified.
- office_chair.py: nested pneumatic spindle and underseat tilt plate bridge original 2cm visible gap; adjustment lever connects to plate rather than floating vertically. Static default bbox updated from real generated GLB. Seat width is not a declared external caster dimension. Not certified for actual occupant load.
- media_console.py: door frontage moved within declared outside width; flush handle geometry fits the depth envelope. Old actual 177.16cm wide and 45.8cm deep vs 172x43 contract. New default and every width/depth/height endpoint match declared dimensions. Static bbox updated.

Evidence root on Windows:
C:\Users\i95i\mcp-workspace\interior-repair-p0-20261115\output

- stage4_repair_night70_20261115/progress.json: three candidate SHA, source commit, GLB file path, PBR, reimport, previews, metadata.
- component_factory/runs/s4p0-rack-ba63572/
- component_factory/runs/s4p0-office-ba63572/
- component_factory/runs/s4p1-console-ba63572/
All three contain build.json, inspection.json, import_check.json, item.json, actual item.glb, and preview.png. Exact SHA checks and Blender 5.2.3 reimport passed; no original reviewed asset was changed.

Technical param sweeps:
- stage4p0_two_sweep.json: 26/26 valid Blender parameter cases and 46/46 invalid input rejections, with ladder exterior width and depth min/max exact and both model material enums responsive.
- stage4p1_media_console_sweep.json: 17/17 valid cases and 22/22 invalid rejections. Exterior width, depth, height default/min/max exact; all three body/front/legs material enums responsive.
- stage4_repair_night70_20261115/structural_contact_blender.json: 6 Blender scenes, 30/30 evaluated-mesh axis-aligned overlap checks on named structural parts for rack and office chair. Objective contact evidence only, NOT independent vision or mechanical load testing.
- Official native P2 onboarding dry-run: 241 existing native Forms preserved and no new Forms; 194 Family shards. Compiler and shards verify pass; unified parameter unit suite 12/12 pass.

Stage 4 handoff: ChatGPT is repairer, not an independent visual reviewer. Claude must inspect exact new GLBs, render four angles, compare original QA findings, review model semantics, materials and completeness; score 4 dimensions at least 4/5, confidence at least 0.85, and unresolved issues zero, or reject with explicit issues. New SHA cannot inherit original review. Independent source/SHA review and handoff packets are still required. Stage 5 release NOT performed; 118 previously published signed assets and cloud manifest unchanged.
