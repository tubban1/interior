# Release queues

Owner-approved, immutable batch manifests for `.github/workflows/interior-blob-release.yml`.

- Each file is created by `tools/production/release_queue.py make`.
- Merging a queue PR is the owner's approval for that batch only.
- Agents must not merge queue PRs.
- Never edit a merged queue. Create a new queue ID instead.

See `docs/RELEASE_CHANNEL_WORKFLOW_V1.md`.
