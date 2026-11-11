# Interior — Agent Production Contract (Codex / Claude / ChatGPT)

This file is the authoritative cross-agent instruction for this repository. Read
**docs/COMPONENT_FACTORY.md**, **docs/SYNC_POLICY.md**, **docs/SCHEMA_DISCOVERY.md**
and **reference/benchmark/visual_standard.md** before creating or optimizing any 3D item.

## Hard requirements

1. **One source, one Blender**. Source files are `interior_engine/catalog/items/<family>.py`.
   Blender **5.2.3 LTS** on the authorized Windows PC is the only model generator.
   All agents use `tools/component_factory/workflow.py` via OWL LAB Windows terminal
   or an authorized local Windows shell. There is no separate Codex, Claude or ChatGPT
   model generator, and agents must not claim to run Blender if Windows is unavailable.
2. **Never edit another agent's active worktree**. The original Windows
   `C:\Users\i95i\mcp-workspace\interior` contains task22 uncommitted cloud work.
   Use a clean, independent `win/component-<family-or-batch>` branch + worktree.
   `git status --porcelain` must be empty before switching or merging; no reset,
   clean, force push, auto-stash or checkout over active edits.
3. **Work offline, reproducibly**. Run Blender `-b -t 1`, only one Blender
   process at once. Shared `output/.interior_blender.lock` is respected.
   Use built-in Blender and original generated geometry; no downloading external models
   or third-party copyrighted textures. All dimensions in cm externally, meters in Blender.
   Forms and parameters must be declared by the existing registry and Schema.
4. **Every candidate needs evidence**. One run records `request.json`,
   `build.json`, `build.log`, `item.json`, `item.glb`, `preview.png`,
   `import_check.json`, `inspection.json`. Verify mesh, GLB, dimensions,
   browser Studio appearance, material, visual fidelity and rights.
   Consult `reference/benchmark/visual_standard.md`; do not self-assign subjective
   passes in lieu of named human review.
5. **Immutable versions**. Never overwrite previously staged assets.
   Approved local assets live at Windows' shared `C:\Users\i95i\mcp-workspace\interior-asset-library\` with
   `metadata.json` + SHA-256. Only uploaded, remotely byte-verified and
   Studio-verified versions may be proposed in `assets/manifests/` via PR.
   GLB binaries, previews and drafts NEVER enter Git. Do not pretend empty
   `assets/manifests/index.v1.json` represents published assets.
6. **No public GLB export**. Offline Blender exports model candidates internally.
   Online Agent-facing MCP must NOT expose export/download GLB tools.
   The cloud scene workflow ends with `get_scene`.
7. **Report facts**. A passing Python test is not a passing Blender visual check.
   Missing preview, missing reviewer, missing cloud storage credentials or untested
   remote asset means NOT approved / NOT published. Always report exact file,
   run id, commit hash, QA evidence and blockers.

## Single canonical command

Run on Windows, in a clean task worktree (not the task22 worktree):

```powershell
& C:\Python314\python.exe tools\component_factory\workflow.py build --run table-round-001 --family table --form round --params '{}'
& C:\Python314\python.exe tools\component_factory\workflow.py verify --run table-round-001
```

To stage an **already human-approved** asset into the immutable local library,
provide a review JSON with named reviewer, all six QA flags, rights/license,
the exact source GLB SHA, and existing visual/material/Studio evidence files:

```powershell
& C:\Python314\python.exe tools\component_factory\workflow.py stage --run table-round-001 --version 1.0.0 --review output\component_factory\runs\table-round-001\review.json
```

The final cloud publish step is **not yet automated**, must be separately verified,
and must never be inferred from successful local staging.

## Coordination

Mac owns shared Schema/MCP/Studio API & cloud integration. Windows owns Blender
generators, offline assets and asset QA. GitHub Private `tubban1/interior` is
the code/metadata source of truth. Use `python tools/sync.py status` and PRs.
No automatic cross-machine source overwrite, no background publication.
## Unattended Night Factory (Mac + Windows)

Read `docs/NIGHT_FACTORY.md`. Two OS-local scheduled runners read the same Git-versioned plan (`tools/night_factory/jobs.v1.json`), with deterministic disjoint host assignment and separate durable SQLite state. Never edit a running worker's Git checkout, claim that GLBs are cloud-published, or start additional Blender outside the shared locks. Nighttime parameter variants are **not** novel family/form designs. Codex/Claude/ChatGPT may do complex daytime source optimization via separate PRs; do not consume limited provider quotas in the local Blender production loop.
