# Immutable approved asset manifests

Version-controlled **metadata only**, separate from the legacy task22 `cloud/manifest.json` (90 baked asset candidates at the time of audit). That cloud file is **not automatically trusted** as an approved release catalog.

- `index.v1.json` is the index of family shards and their SHA-256 file digests.
- `families/<family>.v1.json` (introduced per approved family) lists component ID, form, immutable object key, GLB SHA-256, dimensions, material slots, and completed QA/rights evidence.
- `index.v1.json` initially has `state=bootstrap_no_published_assets` and no approved assets. Do not interpret this as an empty production catalog or replace cloud assets with it.
- The object store (R2/S3 or equivalent) contains the binaries; no `.glb` or `.blend` is committed to Git.
- Run `python tools/component_factory/validate_manifest.py` on Mac and Windows. This validates metadata and shard checksums but **does not** verify remote binary content; actual binaries need separate byte-wise SHA checks and in-browser visual QA.
- A published index is a content-addressed release: stage first, validate, then update index SHA; never edit a released shard in place without updating its digest/review.
