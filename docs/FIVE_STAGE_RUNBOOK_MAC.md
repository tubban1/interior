# Five stage production runbook (Mac / Windows)

The model unit is one `(Family, Form)` geometry generator. Family identifies the object class; Form identifies a distinct registered topology; Params describe instances. A Family target count is never a model count. `python tools/production/live_worklist.py` reconciles the canonical 500 Family selection against `registry.list_items()` (which imports each `install(register)` module), and reports registration separately from build, QA and publication evidence. Multiple registered Forms under a priority Family produce separate stable `family:<id>/form:<form>` rows. Undefined Forms remain explicitly unbuildable.

## Host planning and execution

Run `python tools/production/host_probe.py --out host.json` on each participating host and collect probe JSON files into an array. The probe reads physical/available RAM, CPU count, Blender process occupancy and optional NVIDIA GPU data. Then run `python tools/production/dispatch_plan.py --hosts hosts.json --limit 10`. Planning is deterministic: idle hosts with at least 8 GiB available are sorted by available RAM then host name; no idle eligible host means blocked assignments. This prints a plan only and never claims remote agents exist.

Local build is opt-in and only runs on the host represented as idle in the supplied JSON: `python tools/production/dispatch_plan.py --hosts hosts.json --execute-local --task-id family:table/form:round`. It calls the existing `workflow.py build` and `verify`, creates a unique run ID, and writes a dispatch log. The established Blender lock remains authoritative. Do not use this switch on Mac without an authorized local Blender; do not edit another host's worktree.

## QA, independent review and Ready

Run `python tools/production/vision_review.py --run <run-id> --producer <agent-id>` on a host authorized to run the existing factory. It invokes `workflow.py qa-render`, reviews the actual overview PNG through installed Codex CLI with a structured output schema, and binds the assessment to the exact GLB and image SHA-256. It retries two repair rounds (new QA renders) after the initial review. If Codex CLI is unavailable or the output does not meet the existing `visual_review_contract.py`, the result is blocked. The review JSON alone is not a Stage-3 packet: make and verify the packet with `five_stage_packet.py`, carrying machine QA, review and image evidence. Rights remain a separate admission gate; no vision output grants rights or release approval.

## Publish proposal

`python tools/production/publish_ready.py --packet <ready.packet.json> --glb <item.glb> --admission <existing-seven-gate-receipt.json>` is network-free. It verifies Stage-3 Ready, exact GLB bytes and the supplied existing admission evidence, then prints the immutable SHA8 key proposal. To upload, add `--publish` after installing the official `@vercel/blob` Node SDK and exporting `BLOB_READ_WRITE_TOKEN`. The CLI uploads with random suffix disabled, GETs the public object and compares its SHA-256, then emits manifest/receipt proposal files under `output/production/publish-proposals`. It does not edit manifests or declare live publication. Release admission still must pass `production_release_guard.py`, including all seven evidence gates, before a Git PR; the remote upload is not an automatic release.

Dry-run and unit tests never access network or credentials. Do not fabricate review, rights, staging, Studio, device or rollback proof to make a gate pass.
