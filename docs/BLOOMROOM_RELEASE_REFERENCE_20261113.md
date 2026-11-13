# Interior release parity with published Bloomroom
Date: 2026-11-13. Read-only reference: GitHub repository tubban1/bloomroom.

## Verified patterns

Bloomroom MCP app/mcp/route.ts, lib/mcp/tools.ts and lib/mcp/draft-store.ts
use public anonymous drafts. compile_bouquet returns a handle and creator
secret; edit_bouquet verifies the same pair. Account login and claim live in
separate website routes. Interior follows this limited per-design capability
pattern. Bloomroom approval does NOT prove automatic Interior approval.

Bloomroom lib/botanical-assets/source-inventory.json stores source GLB hashes.
lib/botanical-assets/versions.json pins versions. Its
scripts/botanical-release-admission.cjs enforces seven evidence gates:
geometry, visual, rights, studio, devices, staging, rollback. Proof files
and the receipt are SHA256-pinned. scripts/verify-production-release.cjs and
scripts/verify-botanical-releases.cjs block unauthorized production builds.
scripts/ship-botanical-model.cjs publishes one immutable model at a time;
push success is not live success until production GET/Studio/MCP checks.

Bloomroom production domain flower.fde.fan has no old Git branch binding.
Interior production domain still has a legacy branch association even though
the currently assigned deployment SHA is the intended version.

## Interior verified 2026-11-13 offline audit

Task22 baseline: 90 original GLBs. All 90 exist and match byte count/SHA256.
Current strict glTF verifier fails 89 of 90 on colorless exported materials
(no baseColorFactor or baseColorTexture in relevant PBR materials).

Night factory: 25 candidate runs; 23 machine failures (mostly old exporter)
and two passing. Overall: 115 original/candidate run records, 3 strict
machine passes, 112 failures. None approved for production, zero published.
This is NOT a count of distinct families/forms. Rebuilding from current
source is necessary. Stale existing bytes cannot be repaired by a source
commit. Independent visual review still required after machine pass.

The shared Windows Blender byte-range lock refused read at lock acquisition.
The new workflow errors clearly as BLENDER_OR_LIBRARY_BUSY rather than
bypassing a potentially active renderer. Do not delete or bypass shared lock.

## Interior implementation

tools/component_factory/asset_release_audit.py:
  read-only SHA/GLB/material/reimport audit, JSON and local HTML review gallery.
tools/component_factory/production_release_guard.py:
  pinned per-GLB approval receipts, immutable SHA8 URLs, seven gates, hashed
  durable evidence, source identity, remote SHA readback, studio/browser
  desktop+mobile evidence, rollback, rights. Checks cloud/manifest.json.
.github/workflows/verify.yml:
  mandatory Windows and Ubuntu production receipt verification.

A machine PASS is not a human approval and never uploads/publishes an asset.
CI proves committed provenance, not the current health of remote GLB bytes.
Immediately prior to and after deployment a fresh HTTPS GET SHA and actual
browser/Studio test must confirm the released asset and viewer.
