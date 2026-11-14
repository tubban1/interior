# Interior · Continuous Stage 4 → Stage 5 release handoff

Date: 2026-11-14. This implements **continuation**, not an additional numbered production stage. Source of truth remains [INTERIOR_FIVE_STAGE_PIPELINE_V1.md](INTERIOR_FIVE_STAGE_PIPELINE_V1.md).

## One-way operating rule

1. **Stage 4: independent QA / optimization / independent re-review.** Machine geometry, dimensions and material evidence plus real Blender/Browser screenshot and an independent named vision reviewer on the identical SHA. All four scores >=4/5, confidence >=0.85, no unresolved blocking issue, own source/rights provenance. Producer cannot independently approve itself.
2. **Failed review:** diagnose exact issue; repair actual parameter, Blender geometry, PBR or Viewer source and rebuild fresh GLB SHA. At most two *genuine* source-change + build + independent re-review cycles at this scope; an unchanged rerender is not a repair. If still failing, keep Blocked/Rejected and escalate named Claude/Codex work, preserve original evidence. Never fake a Ready receipt.
3. **Ready:** immediately place the immutable signed Stage-3 packet/GLB SHA in the Stage-5 continuation queue. Do not require a new manual approval after the named independent visual agent already approved. Bounded worker action is **per asset** so one blocked item cannot head-of-line block other Ready assets.
4. **Stage 5:** validate signed Ready and rights, upload exact immutable GLB to configured authorized Blob store, re-GET and hash the original bytes, do actual remote desktop and mobile/touch WebGL/Three.js mesh/PBR checks, store seven genuine geometry/visual/rights/studio/devices/staging/rollback proofs, create admission and manifest PR, pass Windows+Ubuntu CI, merge, verify production alias, MCP `get_capabilities`, real Viewer, and permitted parameter variants. Then and **only then** report Published. If live smoke fails, roll back the manifest reference without mutating original admitted binary/receipts.
5. **Never leave Ready idle:** when runtime credentials or network/browser evidence are missing, label the exact infrastructure step and assign a platform/publisher owner. **Do not re-optimize valid GLBs because a token or browser step is missing.** Continue other Ready candidates and check again on the next scheduled execution.

## Implementation / command

`python tools/production/release_continuation.py --source C:/Users/i95i/mcp-workspace/interior/output/release_stage3_20261114 --out C:/Users/i95i/mcp-workspace/interior/output/release_stage3_20261114/continuation_status.json`

To automatically perform Stage-5 **staging + remote GET/SHA** for each signed Ready item from a secure runtime in which its own Vercel Blob environment variable is already available:

`python tools/production/release_continuation.py --stage --source C:/Users/i95i/mcp-workspace/interior/output/release_stage3_20261114 --out C:/Users/i95i/mcp-workspace/interior/output/release_stage3_20261114/continuation_status.json`

Later, revalidate staged URLs with `--audit-remote` before preparing admission/PR. The script does not ever request, copy, store, print or move secret tokens between connected external apps. If the runtime lacks Blob authorization, it reports `waiting_runtime_blob_credentials` and keeps moving on other work. The existing signed Ready GLB SHA remains immutable.

**Existing store warning:** `catalog/release_storage_policy.v1.json` currently allows **public** Vercel Blob and the existing 105 Published assets already use public immutable URLs. Publishing to that host exposes exact GLB bytes. A private-Blob migration requires an explicit compatible browser access design and verified storage policy change; do not quietly fake privacy.

## Repeatable promotion states

| State | Who acts / what happens |
| --- | --- |
| `no_signed_ready_packet` | QA reviewer: complete genuine Stage 4 evidence |
| `waiting_rights_evidence` | Source rights auditor: verify provenance without rewriting signed packet |
| `ready_to_stage` | Publisher: run secure local `--stage` and real remote SHA |
| `waiting_runtime_blob_credentials` | Platform integrator: attach legitimate Blob credential to authorized runtime, never transfer it between unrelated connectors |
| `staged_awaiting_browser_and_admission` | Browser QA and release integrator: real remote desktop/mobile Viewer + seven proof gates |
| `admitted_awaiting_remote_recheck` | Publisher: fresh HTTPS GET SHA |
| `admitted_ready_for_manifest_pr` | Integrator: PR/CI/merge/production MCP smoke |
| `published_manifest` | Live QA: verify actual production MCP, not just manifest metadata |
| `blocked_existing_form_version` | Integrator: explicit immutable version update; never overwrite prior SHA |
| `blocked_evidence_or_remote` | Named issue + owner, no fabricated PASS; retries are scoped to infrastructure vs model |

## Baseline evidence

On 2026-11-14, Windows recorded 180 reviewed Forms: 112 Ready, 21 Blocked, 47 Rejected. Live Interior MCP reported 105 Published. The Stage-3 file scan saw 110 signed Ready packets, 103 matching existing published entries and **7 exact unpublished Ready candidates** (two initial released models have separate historical admissions). Each of those seven passed the official offline rights and Blob staging preflight with independent GLB bytes; no remote upload, browser/mobile remote admission, new release manifest PR, or production readback is claimed.

Independent reviewer found three more source candidates visually promising after shared-materials PR #56 but their own signed Stage-3 Ready packets are not yet assembled; they are not counted among the seven.

The hourly ChatGPT automation `Interior 模型闭环发布` continues this work with connected OWL LAB and GitHub rather than merely reporting metrics. Actual automation runs must show tool receipts; simply creating a scheduled task is not execution proof.
