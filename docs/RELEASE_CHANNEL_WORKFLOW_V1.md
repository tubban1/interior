# Interior owner-approved Blob release workflow (v1)

This implements the "Proposed reusable channel" in `RELEASE_CHANNEL_ISSUE120.md`.
It replaces ad-hoc HTTP ingress:
- no public upload URL;
- no token on any workstation or agent;
- a per-batch approval by the owner.

**Status: code merged, NOT ACTIVE.** The channel may only be activated after every item in "Activation prerequisites" below is done by the owner. Until then, no secret exists and the workflow cannot upload.

## Pieces

| Piece | Where | Holds secrets? |
|---|---|---|
| Queue tool (`make` / `describe` / `verify` / `upload`) | `tools/production/release_queue.py` | no |
| Uploader (existing, pinned `@vercel/blob` 2.9.0, overwrite off) | `tools/production/stage_blob.py`, `tools/production/blob-upload/` | Node child only |
| Workflow (manual dispatch, `main` only) | `.github/workflows/interior-blob-release.yml` | one step |
| Queue manifests (no binaries) | `docs/release-queues/<queue_id>.json` | no |
| Revocations | `docs/release-queues/revoked.json` (`queue_ids`, `glb_sha256`) | no |
| Consumed-queue receipts | `docs/release-queues/receipts/<queue_id>.json` | no |
| Bundle (GLB + Ready folders) | asset on GitHub release `release-queue-<queue_id>` in this private repo | no |

## Per-batch flow

1. **Operator (Windows):**

       python tools/production/release_queue.py make --pack <ready dirs...> \
         --tag release-queue-YYYYMMDD-<slug> --out-bundle <zip> \
         --out-queue docs/release-queues/YYYYMMDD-<slug>.json

   - `make` runs the real `stage_blob` Ready and rights checks on every folder before packing.
   - Packing is deterministic.
2. **Operator:** create a non-draft pre-release with the tag and attach the zip.
3. **Operator:** open a PR that adds only the manifest.
4. **Owner:** review and merge that PR. This is the batch approval. Agents never merge queue PRs.
5. **Dispatch:** run the workflow on `main` with `queue_id` and the exact `queue_sha256`.
   - The owner then approves the `interior-blob-release` environment deployment in the GitHub UI.
6. **Verify job** (no secrets, `contents: read`). Checks, in order:
   - the input SHA against the manifest on main;
   - `describe`: the queue ID is bound to the file name, and the queue is neither revoked nor already consumed;
   - the bundle SHA and size;
   - safe extraction: two-level allow-listed names, stored-only members, size and count caps, no traversal;
   - per item: the GLB, packet and rights SHA, a `stage_blob` dry-run, and that the source commit is an ancestor of main.
7. **Upload job** (protected environment):
   - re-downloads and re-verifies everything;
   - runs `npm ci --ignore-scripts` from the npmjs.org lockfile;
   - per item, does a cache-busted GET of the content-addressed URL:
     - matching bytes → `reconciled_existing`;
     - different bytes → the run stops;
     - 404 → upload with `allowOverwrite:false`, then re-hash the HTTPS bytes;
   - the token is passed only to the Node child (minimal env);
   - receipts are kept as a 90-day artifact. The operator then commits `receipts/<queue_id>.json` through a PR, which consumes the queue.
8. **Stage 5 is separate.** Receipts mean *staged, not published*. `publish_ready.py`, the seven gates, Viewer desktop and mobile, CI and the production MCP are still required.

## Activation prerequisites (owner only; blocking per security review 2026-11-17)

1. **Separate agent identity.** Agents currently push with the owner's GitHub login. With that login they could merge a queue, change the workflow, dispatch it and approve the deployment. That would defeat every approval above.
   - Before activation, give agents their own identity: a machine user or a fine-grained token.
   - That identity gets contents and pull-request write only.
   - It gets no admin, no `workflow` scope, no Actions write and no environment-review rights.
2. **Protect `main`.**
   - Require a PR with one approving review.
   - Turn on "Require review from Code Owners" (`.github/CODEOWNERS` covers workflows, queues, `tools/production`, `tools/component_factory` and the storage policy).
   - No bypass for the agent identity.
3. **Protected environment `interior-blob-release`.**
   - Deployment branches: `main` only.
   - Required reviewer: owner.
   - Store `INTERIOR_BLOB_RW_TOKEN` there only. **Never as a repository secret**: a repository secret is readable by a workflow pushed to any branch.
   - Private repositories need a plan that supports environment protection rules. If yours doesn't, **do not activate the channel**.
4. Default `GITHUB_TOKEN` permission: read.
5. Record the activation (date, settings checked) in this file through a PR.

## Security review summary (independent reviewer, 2026-11-17: APPROVE_WITH_FIXES)

**Fixed in code**
- The queue ID is bound to the manifest file name, and the tag and asset are read only through validated `describe`.
- Revocation and consumed-queue refusal.
- Token only in the Node child environment.
- Lockfile resolved from registry.npmjs.org; integrity is identical for all 32 packages.
- Real Ready checks run at pack time, and folders with evidence subfolders are refused.
- Cache-busted existence GET.

**Requires owner settings**
- Separate identity, branch protection, CODEOWNERS enforcement and a protected environment. See the prerequisites above.

**Accepted limits**
- Stage-3 packets are **hash-bound JSON, not cryptographically signed**. The owner's merge of the hash manifest is the real approval.
- `source_commit` on main proves the commit exists there, not that the GLB was built from it. That is established by the independent review evidence in the pack.
- The Vercel Blob read-write token is store-wide and long-lived. "Overwrite off" is enforced client-side by our code. The protection comes from:
  - the step scope;
  - the main-only environment;
  - code-owner review of the code that holds the token.
- Emergency revocation:
  1. rotate the token in Vercel;
  2. delete the environment secret, or disable the workflow;
  3. add the queue or GLB to `revoked.json`.
- The concurrency group keeps one pending run; a further dispatch replaces the pending one. Dispatch one queue at a time.

**Scope.** The owner approved building this workflow on 2026-11-17. That grants no standing upload authority.
