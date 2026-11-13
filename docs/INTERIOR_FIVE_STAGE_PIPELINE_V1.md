# Interior | Canonical Five-Stage Production Contract v2
Date: 2026-11-13. Old S0-S10 steps are internal implementation history, not the active production queue.

## Source of truth

0. **Universe and parameter contract:** catalog/home_inventory_open_world.v4.json has 2,973 currently named Family entries in 30 categories, with source provenance and parameter-semantic links. It is extensible. The complete number of independent Form models is still unknown. Retain useful old Form geometry parameters as source facts only.
1. **Execution worklist:** catalog/execution_worklist.v1.json generated deterministically by tools/production/build_execution_worklist.py from the current 2,973-Family inventory and catalog/model_500_priority_plan.v1.json. Contains exactly 500 unique first-form targets with stable task_id (family:<family_id>), optional real first-Form proposal, rank, blocker, planned batch and pinned source hash. No old 1,208 Form planner or IR-xxx queue is an active input.
2. **Execution:** ChatGPT/Claude/Codex on Mac/Windows can author code, call host-local Blender under its single-process lock, re-import GLB, check materials and geometry and record source commit, attempt ID and SHA of each candidate.
3. **QA / optimization / QA / Ready:** deterministic geometry/material checks plus an independent vision-capable Agent reviewing real multiple-angle images tied to the exact GLB SHA. If defective, create a new repair attempt; two retries by default, then another reviewer or exceptional human escalation. Vision approval requires all four scores >=4/5, confidence >=0.85, image proof SHA and no unresolved issues. Rights and remote hashes are NOT verifiable from an image.
4. **Publish:** SHA-addressed immutable GLB URL, pinned approval receipt, real remote GET hash, browser/mobile Viewer smoke, MCP check and rollback evidence. Git merge is not publication proof.

## Numbers with distinct meanings

| Object | Count | Interpretation |
| --- | ---: | --- |
| Family names | 2,973 | Open-world named coverage, not 3D assets |
| First-500 selection | 500 | Planned first-form targets, not completed jobs |
| Authoring candidates | 209 | Still require explicit Form and parameter preflight |
| Blocked on Form definition | 170 | No invented Form topology |
| Blocked on geometry foundation | 121 | Engine dependencies before building |
| Target rate | 50/night | Capacity plan, not guaranteed QA Ready |
| Planned nights | 10 | Schedule targets, not execution results |
| Published assets | 0 | Until verified cloud publication |

The historical 1,208 original Form enumerations and 37 old IR tasks are no longer the Stage-1 backlog. Original geometry/ontology data may still inform a Form definition, but cannot be used as dispatch authority. Deleted old queue/planner modules must not be reintroduced for compatibility.

## Input/output evidence

The stages may initially be connected manually by a user or authorized Agent. Internal procedures may be flexible and parallel across Mac, Windows, ChatGPT, Claude, Codex, Blender, but results must be verifiable. Future automation should move the same receipts rather than creating another queue.

Each stage carries task_id, attempt_id, stage result, executor.agent, executor.host, contract_sha256, source_commit, previous_packet_sha256, evidence paths, evidence SHA256 and time. Repair attempts are immutable.

- Stage-1 generator: tools/production/build_execution_worklist.py.
- Mac/Windows portable receipt: tools/production/five_stage_packet.py make and verify.
- Real progress report: tools/production/five_stage_dashboard.py reads the Family universe, active 500 worklist, optional verified current handoff packets and cloud manifest ONLY.
- Vision default reviewer contract: tools/component_factory/visual_review_contract.py.
- Publication proof: tools/component_factory/production_release_guard.py.
- Structured visual-review instructions: prompts/VISION_MODEL_REVIEW_V1.md.

Unknown attempts, real model calls, Ready and live proof are null/unmeasured unless exact evidence exists. A source commit, local Blender build or image-only guess must not be counted as a published or QA-ready GLB.

## Stage-2 asset corpus consolidation and release inventory (2026-11-13)

All discovered historical GLB file versions must be indexed by actual bytes before
cleanup. The deduplicated index is assets/manifests/source_corpus.v1.json,
produced and verified by tools/production/asset_corpus.py from host-local SHA
receipts. Its initial audit had 752 unique SHA versions (1,735 historical file copies).
After deleting 976 verified redundant/reproducible outputs, it tracks 643
unique SHA versions / 759 local file copies, including 36 Mac-only versions.
These are NOT counts of successful or approved Forms.
The Stage-2 dashboard reports these numbers separately from technical
candidates, Stage-3 independent Ready and Stage-4 Published.

Parameter source files remain canonical in Git main, not duplicate Neon rows.
Each new verified GLB version must be included in the corpus before selecting
an approved production candidate. After each model build, reconcile the two
host metadata receipts and update the single Git index; no new job queue.
An index is not a cloud backup. The cleanup guard may immediately delete
verified SHA-identical copies and reproducible test binaries, but it protects
Ready/Manifest bytes and blocks removal of the last non-reproducible candidate
before its Form QA disposition. A terminally rejected binary may be deleted
once the generator source/parameters and rejection receipt are preserved.
Only a signed Ready candidate may be staged for publication; public rollout
requires real remote SHA GET plus the full seven-gate evidence and rollback.
See docs/ASSET_CORPUS_CLOSEOUT_20261113.md for verified counts and remaining
backups/connector/domain blockers.

## Resource and collaboration rules

Different Agents and physical hosts can execute stages 2 or 3. The Agent that built the model must NOT sign its own visual approval. A vision model cannot sign legal rights, GLB parsing, network byte identity or rollback. The host-local Blender lock is never bypassed.

The current 500 jobs remain planned_not_dispatched; this change does not trigger any automatic Blender or external Agent jobs. The previous local SQLite may be archived as historical evidence but must never be read as the active queue. All implementation changes merge by GitHub PR into the single main branch.
