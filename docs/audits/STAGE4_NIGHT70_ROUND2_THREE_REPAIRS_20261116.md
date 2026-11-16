# Interior Stage 4 round 2: three exact-source repairs

**Technical candidates only; independent vision PENDING, none are Ready or Published.**

Source commit: 259338610aaa1da5ec95d1b446678f3b2b895eae
Original Claude reject report: C:\Users\i95i\mcp-workspace\interior\output\chatgpt_indoor_night_20261115\stage4_claude_recheck_3\issues_3.json

## Rebuilt SHA manifest

### ladder_rack/ceiling
Old independently rejected GLB SHA256: b34a3290860d4aff6f5b7b51cff2b0aa4c56655c10578ffae9a9fc08f69137cf
New GLB SHA256: efdf5080ebde8af509bf907006b179bef27539fbe773b8c75170f9f6191ee018
Measured default bbox (cm): [135.0, 47.0, 41.614]
Exact GLB: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-rack-2593386\items\ladder_rack_ceiling_0c6e42d8cdc3c90d\item.glb
Official inspection: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-rack-2593386\inspection.json
Preview: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-rack-2593386\items\ladder_rack_ceiling_0c6e42d8cdc3c90d\preview.png

### office_chair/ergonomic
Old independently rejected GLB SHA256: 10672450b4351fe07d7961ae8c71a3972bf6e07ae16a9e411ac4869d91343cde
New GLB SHA256: 67b46f722ed1fffdbfe8534825cdbdab066c43c662cb0fc4d6399d8ff715186e
Measured default bbox (cm): [74.2, 69.083, 98.73]
Exact GLB: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-chair-2593386\items\office_chair_ergonomic_769c047c244dc558\item.glb
Official inspection: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-chair-2593386\inspection.json
Preview: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-chair-2593386\items\office_chair_ergonomic_769c047c244dc558\preview.png

### media_console/low
Old independently rejected GLB SHA256: 586b925e5237480013c29a39820bfa3271e89f220214edd541e938927d96328c
New GLB SHA256: d013c027f4e813429288a217fc5d122ed417790e04a6c74d805085d3ba468971
Measured default bbox (cm): [172.0, 43.0, 54.0]
Exact GLB: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-console-2593386\items\media_console_low_0947afb87d0f163f\item.glb
Official inspection: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-console-2593386\inspection.json
Preview: C:\Users\i95i\mcp-workspace\interior-stage4-reviewfix3-20261116\output\component_factory\runs\s4r2-console-2593386\items\media_console_low_0947afb87d0f163f\preview.png

## Source repairs
- ladder_rack: bolt heads embedded under the ceiling shoes and flush top; wall and zone ceiling resolver uses actual bbox.max.z. Width contract wording unchanged for immutable P2. Older P2 prose says overall two-hanger clear span while geometry measures outside shoe span: clarify formally only through approved versioned migration.
- office_chair: closed 3D curved back shell, supports anchored to underside and into rear of back (not through front), exterior arm bracket to arm post, flush-ground casters.
- media_console: shelf connected to partitions and rear panel, rear top closure, panels physically joined, four front/rear load feet.

## Actual QA
- 3/3 official Windows Blender 5.2.3 LTS builds with real GLB SHA and independent reimport, after immutable Git commit.
- 9 targeted Blender default/min/max configurations, 114/114 evaluated-mesh AABB contacts for bolts, braces, arm brackets, shelf, rear and feet; curved back closed mesh with nonmanifold=0; casters contact floor.
- 43/43 valid native Form configurations built, 68/68 invalid inputs rejected, dimensional endpoints verified.
- 3 ceiling solver nonzero bbox regression tests, 15 layout regressions, 12 unified parameter tests pass.
- Existing 241 Form schemas unchanged; native sync-source dry run confirmed 241 preserved; no P2 mutation without versioned migration.
- No source or GLB from the previously signed 118 Published assets changed.

## Independent handoff
Claude must compare source commit and exact new SHA to the previous independently rejected SHA; visually inspect four angles plus closeups on the exact new GLB; verify real browser desktop/mobile with SHA; score 4 dimensions >=4/5, confidence>=0.85, issues=0; recheck provenance and Stage4 handoff.
If P2 wording is a blocker, label VERSIONED_PARAMETER_MIGRATION_REQUIRED, not Ready. No Stage 5 until independent Ready receipts.
