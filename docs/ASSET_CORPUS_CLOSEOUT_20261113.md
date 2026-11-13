# Interior asset closeout (2026-11-13)

The existing 0–4 stages remain authoritative. This is not a sixth stage, a new job queue or another permanent worktree.

## Authority by stage

- **0** GitHub main holds the canonical Family/Form parameter definitions, ontology and source. There are 2,973 named Families and 1,208 S0 reference Form definitions; these are not completed GLB counts.
- **1** Only the existing first-500 worklist governs planned new source.
- **2** The source GLB SHA ledger is at assets/manifests/source_corpus.v1.json. It indexes *every discovered GLB version* without counting duplicate copies as different models. The index carries no machine-private paths.
- **3** Only real independent image/machine QA linked to the exact source SHA grants Ready; asset version inventory cannot grant review approval.
- **4** Only Ready GLBs, with rights/Studio/devices/staging/rollback proof and a real public HTTPS GET of identical bytes, enter the immutable published Manifest. The MCP still ends in get_scene, not GLB export.
- **Neon main** is for actual drafts/usage. GLB bytes belong in object storage and parameter definitions in versioned Git source, not cloned PostgreSQL JSON tables.

## Verified historical census

Windows: 1,246 main-output GLB file copies + 415 archive file copies = 716 distinct SHA versions. Windows host source receipt is at C:\Users\i95i\mcp-workspace\interior-evidence-archive\inventory-main-20261113.json.

Mac: 74 file copies / 73 distinct SHA versions, of which 37 overlap Windows and 36 are Mac-only. Mac source receipt is output/production/mac_glb_inventory_20261113.json.

Union: **1,735 file copies / 752 unique SHA versions**. All 90 current offline Manifest SHA references have local matching source bytes. These 752 include historical tests, scene GLBs, reimports and abandoned builds; they are NOT 752 approved furniture Forms. The Vercel Blob connected store had 0 objects and Neon main had no asset library tables at audit.

## Deterministic maintenance

For each host, independently hash the actual GLB bytes, preserve the local host-specific evidence receipt, exchange the metadata-only receipts, then run the existing-host reconciliation CLI:

    python tools/production/asset_corpus.py --windows output/production/windows_glb_inventory_20261113.json --mac output/production/mac_glb_inventory_20261113.json --verify-local mac --out assets/manifests/source_corpus.v1.json

On Windows use --verify-local windows after placing the same two metadata receipts there. Verify the resulting Git-tracked ledger and parameter SHA drift with:

    python tools/production/asset_corpus.py --verify-index assets/manifests/source_corpus.v1.json

The five-stage dashboard validates the ledger when present. Update this census after each genuine new GLB source build, and commit only the stable manifest/index in one reviewed PR. All machine-specific evidence stays in ignored output or the existing archive. Sync both hosts to the same merged main and remove the temporary branch.

**Do not delete any local GLB copy until a complete remote provider object-storage backup exists for every unique SHA and real download/SHA readback matches.** The registry is an index, not an off-device backup.

**Do not publish unreviewed source archive GLBs.** Stage-3 Ready is a precondition for Stage-4 Blob upload and release; duplicates and bad builds remain archived as evidence, not public assets.

## Outstanding blockers (do not mark complete prematurely)

- 36 Mac-only GLB SHAs lack proof of a Windows copy or independent off-device backup.
- The 752 distinct source GLB bytes lack a verified cloud backup.
- Production reports 0 Ready and 0 Published; real seven-gate releases have not occurred.
- Public HTTPS MCP initialize and tools/list work, but ChatGPT's installed Interior connector returns a world2.co SSE 404. A native ChatGPT create/edit/get_scene/delete test is still blocked.
- Vercel's saved domain branch mapping remains mac/openai-review-contract even though its current access alias is on main.
- Neon Preview has 2 active drafts and 7 old auth users/sessions. These are not GLB or parameter tables, but must not be deleted as a side effect of catalog maintenance.

Done means all unique assets have verified remote backup, every Form has a decisive QA state, all Ready assets have real publication and rollback proof, the plugin works natively in ChatGPT, and the single main is clean on both hosts.
