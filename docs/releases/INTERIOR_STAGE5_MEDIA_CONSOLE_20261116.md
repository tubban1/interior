# Interior — exact-SHA Stage 5: media console (2026-11-16)

One newly admitted reviewed GLB only: `media_console/low`.

- SHA256: `d013c027f4e813429288a217fc5d122ed417790e04a6c74d805085d3ba468971`
- Source commit: `259338610aaa1da5ec95d1b446678f3b2b895eae` (merged by PR #106)
- Independent Claude Stage 4 visual: 4/4/4/4; confidence 0.90; issues 0.
- Three actual-source clean builds and source replay bytes independently matched.
- Windows Blender 5.2.3 reimport, PBR, bbox 172×43×54 cm, 17/17 valid and 22/22 invalid native cases.
- Real Mac SDK Blob upload + full remote GET; independent Windows full HTTPS GET exact SHA.
- Real Chrome remote GLTFLoader WebGL2 desktop and mobile touch-emulated viewport, SHA, full framing and screenshots.
- Seven signed release gates with SHA-pinned proof entries; rollback proof is an existing same-domain rollback/restore, not a fresh one for this model.
- New total signed published assets: 119 (118 old entries unchanged), catalog Forms 142, material inventory 119.
- This release does NOT sign the reviewed-but-blocked ladder_rack/ceiling or NEEDS_FIX office_chair/ergonomic.
- A Git merge alone is not proof of production rollout. Post-merge verify Vercel READY + production /health + live MCP create/get_scene/delete.
