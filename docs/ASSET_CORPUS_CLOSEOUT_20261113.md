# Interior asset closeout (2026-11-13)

**Release update (2026-11-14):** 103 additional independently approved Form assets passed real desktop/mobile Chrome and remote Vercel Blob GET/SHA. The fully signed release proposes **105 Published** assets / **132 schema Forms**; the latest source inventory is **715 unique GLB SHA / 1,001 historical copies**, zero Mac-only. All former 90 unreviewed candidate rows are removed from the production Manifest; their historical provenance remains outside runtime. See docs/RELEASE_105_20261114.md. The numbers below describe the original 2026-11-13 audit unless explicitly dated otherwise.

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

## Actual cleanup run, and final-only release policy

Three SHA-checked Windows cleanup batches deleted **976 redundant or reproducible GLB copies (323,051,404 bytes)**: determinism, regression, QA roundtrip, generated scene/space test assets, and byte-identical task snapshots. The cumulative receipt is at `output/production/glb_cleanup_receipt_20261113.json` on Windows. **No production Manifest SHA or signed Ready GLB was deleted.** Current counts (post-cleanup): Windows **685** GLB copies / **607** unique SHA, Mac **74** / **73**; combined **759 copies / 643 unique SHA**, including 36 Mac-only. The 643 hashes are **not** 643 Ready models.

Model identity must be counted by **Family + Form + intended parameter profile**, not GLB hash. Across the remaining mapped Windows files, 180 Family/Form combinations were observed (133 Families); 17 GLBs lacked a sidecar, most being scenes and rejected-packet candidates at that checkpoint. These are discovery facts, not approval counts.

Two Stage-3 Ready packets independently validated on Windows: `headboard/freestanding` GLB SHA `72a44161caf3280610f01727ddd277a7d5794276864aeed29af08ffd6951e201` and `bar_table/rect` SHA `3b486cc9e44505b84592be3ee26fa28ab6de0c1e66dca7c29b1cf1a732d6683e`. Both include machine, visual, browser and rights provenance; `stage_blob.py` Stage-4 dry-run passed for both. Neither is cloud-published until remote upload and the full seven-gate release are verified.

**Permanent cleanup rule:** Stage 2 may discard deterministic test outputs and exact duplicate bytes immediately after verifying pinned copies. Stage 3 selects the single best candidate per Form/profile, repairs or terminally rejects other variants, and records its decision. Stage 4 stages/publishes only signed Ready versions. **After confirmed remote GET SHA + production rollback proof**, delete superseded local GLB copies, failed attempts and unused generated binaries; retain parameter/generator source and small signed provenance receipts. Never allow historic duplicate files to become published assets. Unreviewed, non-reproducible unique candidates cannot yet be removed safely without first evaluating their model identity and readiness.

Windows cleanup is invoked as `python tools/production/prune_glb_tests.py --root <repo> --archive <old-evidence-archive>` for dry run; use `--apply --confirm-prune-reproducible-tests --receipt <output-json>` for deletion. The tool protects exact Ready/Manifest SHA and refuses to erase the last copy of one. Recompute host receipts and source corpus after cleanup. It never uploads anything or grants approval.

## Deterministic maintenance

For each host, independently hash the actual GLB bytes, preserve the local host-specific evidence receipt, exchange the metadata-only receipts, then run the existing-host reconciliation CLI:

    python tools/production/asset_corpus.py --windows output/production/windows_glb_inventory_20261113.json --mac output/production/mac_glb_inventory_20261113.json --verify-local mac --out assets/manifests/source_corpus.v1.json

On Windows use --verify-local windows after placing the same two metadata receipts there. Verify the resulting Git-tracked ledger and parameter SHA drift with:

    python tools/production/asset_corpus.py --verify-index assets/manifests/source_corpus.v1.json

The five-stage dashboard validates this **historical migration ledger** when present. Do NOT append each short-lived GLB iteration: the live work slot inspection is the current candidate SHA. Refresh the historical ledger only while cleaning pre-existing binaries. Once all Form candidates have been dispositioned and published assets verified, retire the migration ledger rather than maintaining a permanent copy history. Commit only signed Ready/Published versions and stable parameter source, not temporary build revisions. All machine-specific evidence stays in ignored output or the existing archive. Sync both hosts to the same merged main and remove the temporary branch.

**Do not delete the last unrecoverable source of an unreviewed Form.** Proven SHA-identical duplicates and reproducible test copies do not need cloud backup and may be removed after the cleanup guard proves Manifest/Ready sources remain intact. Original source/parameter code and review receipts remain versioned. Do not keep every historical binary forever.

**Do not publish unreviewed source archive GLBs.** Signed Stage-3 Ready is a precondition for Stage-4 Blob upload. Terminally rejected binaries should be removed after preserving their lightweight review verdict and verifying source rebuildability, not carried as public or permanent historical models.

## Outstanding blockers (do not mark complete prematurely)

- **Resolved 2026-11-14:** all 73 Mac GLB SHA versions are now held by Windows, including 36 transferred and verified byte-for-byte. The remaining 643 historical unique SHA variants are *not* 643 approved furniture forms and require Family/Form candidate disposition. Historical cleanup is separate from published catalog.
- 643 historical SHA variants remain the legacy migration corpus; the two signed Stage-3 Ready models have now completed independent Stage-4 seven-gate admissions and immutable Blob SHA verification (2026-11-14). They are the only two formally Published models. The remaining historical variants are NOT yet approved.
- Vercel Blob contains 2 uploaded, remote-SHA-verified GLB bytes; production manifest includes these same two pinned published entries. The 36 Mac-only legacy GLB versions were physically handed over to Windows with SHA-verified receipts on 2026-11-14. Latest physical census: Windows 721 files/643 SHA, Mac 74 files/73 SHA, 73 hashes shared, zero Mac-only, combined 795 copies / 643 unique SHA; 92/92 cloud Manifest SHA locally found. Do not count any unreviewed historic copies as Ready.
- Public HTTPS MCP initialize and tools/list work, but ChatGPT's installed Interior connector returns a world2.co SSE 404. A native ChatGPT create/edit/get_scene/delete test is still blocked.
- Vercel's saved domain branch mapping remains mac/openai-review-contract even though its current access alias is on main.
- Neon Preview has 2 active drafts and 7 old auth users/sessions. These are not GLB or parameter tables, but must not be deleted as a side effect of catalog maintenance.

Done means all unique assets have verified remote backup, every Form has a decisive QA state, all Ready assets have real publication and rollback proof, the plugin works natively in ChatGPT, and the single main is clean on both hosts.
