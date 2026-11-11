# Windows Component Factory

Owner: Windows Blender 5.2.3 (offline), supported by Mac schema/API reviews.

This package is the designated home for component asset production, render/geometry QA, dimensions, material review, approved manifest generation, and binary audit scripts. Existing `tools/item_cli.py`, `tools/material_lab.py`, `tools/catalog_sheet.py`, and uncommitted task22 `tools/bake_assets.py` remain at their current locations until task22 settles. Do not relocate them during concurrent work.

Publishing stages:
1. Generate candidates with Blender offline (`-b -t 1`, one Blender process).
2. Measure bbox, validate geometry/material/rights, and inspect previews.
3. Upload approved binary artifacts to a controlled internal asset store; record SHA-256.
4. Emit family-specific manifest shards under `assets/manifests/families/` and update index with shard SHA-256.
5. Verify with `python tools/component_factory/validate_manifest.py` and cross-platform tests.
6. Open a Windows component PR. The Mac integration owner reviews and publishes the verified revision.

Do not commit candidate `.glb` or `.blend` binaries, signed asset URLs, tokens, or machine-local paths.
## Working cross-agent entrypoint (implemented)

Codex, Claude and ChatGPT all read root `AGENTS.md` and `docs/COMPONENT_FACTORY.md`.
Use `python tools/component_factory/workflow.py build --run <unique-id> --family table --form round --params '{}'` on the authorized Windows Blender host. It invokes existing `tools/item_cli.py`, writes separate GLB/metadata/preview/logs and verifies GLB with a second Blender re-import. `verify --run <id>` is read-only to model bytes. `stage --run <id> --version 1.0.0 --review <review.json>` requires explicit reviewer, matching SHA and all six QA/evidence fields. Versioned local approved models and `catalog.v1.json` go into the **shared Windows sibling directory** `C:\Users\i95i\mcp-workspace\interior-asset-library\` (override with `INTERIOR_ASSET_LIBRARY_DIR`). This directory is independent of agent worktrees and not part of Git.

The cloud publish/upload tool **does not exist yet**. Successful local staging is NOT equivalent to a published Studio asset. Never claim asset release without remote byte verification and browser QA. Legacy task22 `output/task22/assets` remains untouched.
