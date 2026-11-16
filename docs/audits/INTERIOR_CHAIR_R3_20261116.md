# Interior — office_chair/ergonomic Stage 4 repair, round 3 (2026-11-16)

This is a **technical repair candidate, not independently Ready and not Published**.

Source commit: `0d54e5a4af1cb619fd4c040684b8d21cb4d23ec8`.
Previous Claude-rejected GLB SHA256: `67b46f722ed1fffdbfe8534825cdbdab066c43c662cb0fc4d6399d8ff715186e`.
New source-pinned official GLB SHA256: `18ac51981c760aa52c4df3a401b0826c9c2a8642289b7cfc38564089f0623c15`.

Real Windows source files:
- `interior_engine/catalog/items/office_chair.py`
- Reproducible Blender geometry regression: `tools/qa/verify_office_chair_real_mesh.py`
- Official candidate build under `C:\Users\i95i\mcp-workspace\interior-chair-contract-fix-20261116\output\component_factory\runs\stage4-chair-r3-0d54e5a`
- `inspection.json`, `import_check.json`, `item.json`, `item.glb`, `preview.png` in that run (not published and not checked into Git).
- Actual mesh test: `output/chair_r3_actual_mesh_contact.json`, generated with Blender 5.2.3 LTS.
- Parameter test: `output/chair_r3_param_sweep.json`.

Fixes after the **independent Claude round 2** objections:

1. All three black metal rear supports now travel **below** the upholstered seat pad, reach y=36 cm beyond the rear edge, then rise behind the cushion; a sub-seat carrier joins the center spine to the tilt plate, and longer under-seat support brackets bridge the side braces to the tilt plate. The prior diagonal THROUGH the cushion was removed.
2. Actual back shell plan curve now wraps the torso (wings forward, not recessed). Midheight wing/front y is approx 22.30 cm versus center/front y 24.62 cm, a 2.32 cm inward wrap.
3. The lumbar zone is a smooth closed part of the curved shell with 40 polygons assigned the separately parameterized lumbar PBR material; the detached rectangular pillow was removed entirely.
4. Three small distinct rear metal mounting bosses bridge tube ends to the shell, rather than showing cut-off tubes abruptly against the back.

Objective actual evidence:
- Blender 5.2.3 produced and reimported the final exact SHA with 36 scene meshes, 3 materials, 5 embedded PBR images, valid UVs, 0 new source metadata drift.
- **Three Blender geometric configurations** (default/min/max), **zero triangle-triangle BVH intersections** between each of the 3 rear metal tubes and the actual upholstered seat surface, independent of AABB tests. **36/36** assembly AABB contacts verified.
- Curved shell is closed (0 non-manifold edges), each configuration has at least 1.6 cm forward wing wrap, lumbar region is physically integrated with 40 independent material-assigned polygons.
- **14/14 valid param constructions, 22/22 invalid rejected**, frame/fabric/lumbar choices change native materials and width/seat/back dimensions respond.
- `onboard_model.py sync-source` verified all 241 original source Form definitions preserved, 194 Family shards, compiler/shards both verify.

**Stage 4 boundary:** This source was modified by ChatGPT. Independent Claude visual review of the **new GLB SHA** and source replay is still required. Neither the old Claude rejection nor its old screenshots may be repurposed as approval of the new geometry. No Stage 5 admission, no release manifest or remote blob upload until independent Ready.

Source QA and Git CI are separate from material safety or mechanical chair certification.
