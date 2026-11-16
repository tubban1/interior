# Authorized release ingress, 2026-11-16

This endpoint is limited to the 12 byte-verified GLBs in the owner-authorized
ready_queue.json. Its allowlist was independently checked against every signed
Ready packet, exact SHA, and byte count. Staging does not admit an asset.

The capability is generated only after owner authorization and security checks,
stored with Windows DPAPI CurrentUser outside Git, and never printed. Only its
SHA-256 verifier belongs in the Vercel production environment variable
INTERIOR_RELEASE_20261116_AUTH_SHA256. Missing, malformed, expired and wrong
credentials deny before reading a body. Do not put the capability in URLs,
source, command-line arguments, PRs or logs. No Blob credential leaves Vercel.

The handler accepts only bounded zlib streams, rejects trailing streams, proves
the decompressed size, GLB header and pinned SHA, and derives the immutable
storage path exclusively from the allowlist. SDK allow_overwrite is false.
A failed storage operation never implies success; recover using remote GET SHA.

After the last verified upload, POST /api/internal/release-ingress-20261116/close
with the local capability. This writes an immutable batch-close marker to Blob.
All deployment versions check that marker without caching and fail closed if
they cannot determine its state. Verify authenticated replay gets 410, then
remove the router and production verifier environment setting via a cleanup PR.
The hard deadline 2026-11-17T00:00:00Z is a backstop, not the shutdown schedule.

Security validation covers expired/disabled/wrong auth, immutable path, length
misreporting, compression bombs and trailing payloads, close/replay and storage
failure. Browser/device QA, source rights, seven gates, Manifest PR/CI and live
MCP checks remain separately mandatory for Published.

For subsequent releases, use a reusable operator-controlled upload workflow with
existing provider authentication, a hash-pinned reviewed queue, scoped runtime
storage permissions and automatic revocation. Do not retain this date-specific
HTTP endpoint or broaden its allowlist. Standing authorization of the release
workflow covers ordinary future batches; account access changes still need the
account owner. Reuse stage_blob and publish_ready rather than another publisher.

## Removal (2026-11-16)

- **Batch closed.** The close marker was written and an authenticated replay returned HTTP 410. Receipts are in the Windows release worktree under `output/release12/closed_verified.json`.
- **Published.** The twelve staged GLBs went live as assets 127–138 (PR #117), with no re-upload.
- **Removed:**
  - the router;
  - the SHA allowlist;
  - the ingress tests;
  - the `vercel-blob` runtime dependency.
- **Kept, regression-tested.** `tests/test_release_ingress_removed_20261116.py` keeps the path rejecting uploads.
- **Not deleted:**
  - the immutable close marker;
  - the staged GLBs, which signed admissions still reference.
- **Still to do.** The verifier variable `INTERIOR_RELEASE_20261116_AUTH_SHA256` no longer has any code that reads it. The account owner can delete it from the Vercel project settings.
