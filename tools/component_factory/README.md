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
