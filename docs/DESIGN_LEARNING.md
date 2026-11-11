# Interior Design Learning — Mac-owned internal stage 1 (2026-11-11)

This work follows `AGENTS.md`, `docs/SYNC_POLICY.md`,
`docs/MAC_WINDOWS_WORKFLOW.md` and `docs/ONE_WORKSPACE_POLICY.md`.

## Architecture

The single Mac worktree remains the only source of API/cloud/schema changes.
Windows' protected task22 checkout and Claude Blender worktree are not used.
**The public nine MCP tools, their schemas, annotations and the native
`ui://interior/scene-card-v1.html` resource are unchanged.**

Stage 1 adds an internal, private, opt-in-at-deployment observation ledger:
- `cloud/design_learning.py`: deterministic event classification and
  privacy-minimized validation metrics (counts and booleans only).
- `cloud/store.py`: after an owner-authorized create/edit/undo succeeds, write
  an event in the same transaction. Failed writes are rolled back together.
  Idempotent retries reuse the existing design and create no duplicate event.
- `cloud/migrations/002_design_events.sql`: event rows FK to a private design,
  cascade deleted when the owner deletes the design or its TTL cleanup runs.
- `tools/design_benchmark.py`: capture the existing 8 valid and 7 negative
  room cases with SHA-256 and compare candidate strategy behavior against the
  exact same fixtures. Negative cases must keep rejecting invalid layouts.

The environment flag `INTERIOR_DESIGN_EVENTS_ENABLED` defaults to **disabled**.
Before enabling it in the isolated Interior Preview environment:
1. Apply and verify migration `002_design_events.sql` on the **Interior
   Preview database**, after `001_owner_designs.sql`.
2. Run genuine Postgres transactional tests for create, idempotent retry,
   edit, undo, owner isolation and delete cascade.
3. Enable the flag only in Preview, repeat MCP HTTP owner-auth tests.
4. Review storage retention and verify real 30-day expiry cleanup.
5. Ship via reviewed PR and production gate; do not update public tool contract.

Events do NOT contain room photos, raw prompts, precise room geometry, owner
identifiers or arbitrary furniture names. Draft ownership remains enforced by
the existing OAuth service before mutation. No public analytics endpoint.
**This is observability, not a trained recommender or automatic policy change.**

Personal preference learning across designs, explicit feedback collection,
cross-user contribution consent/revocation, layout ranking and strategy
promotion require a separate privacy review and offline evaluation. They
must be added behind existing nine tool workflows without inventing an
anonymous creator-secret compatibility path or additional review tools.

## Local tests

```bash
.venv/bin/python -B -m unittest discover -s tests -p 'test_design_learning.py' -v
.venv/bin/python -B tools/design_benchmark.py capture output/design-learning/baseline.json
.venv/bin/python -B tools/design_benchmark.py compare \
  output/design-learning/baseline.json output/design-learning/baseline.json
```

The final compare is expected to fail with exit 2: no actual improvement.
No Blender, CDN, database migration, Vercel deployment or Git push is performed
by these commands.
