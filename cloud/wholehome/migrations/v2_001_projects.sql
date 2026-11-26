-- Interior V2 whole-home wholehome_projects (append-only revisions).
-- ISOLATED PREVIEW DATABASE / NEON BRANCH ONLY. Never run against the V1
-- production database until V2 release is explicitly approved.
-- Touches no V1 table: drafts / design_events are neither read nor altered.
BEGIN;

CREATE TABLE IF NOT EXISTS wholehome_projects (
    handle TEXT PRIMARY KEY CHECK (handle ~ '^imp_[0-9a-f]{32}$'),
    owner_id TEXT NOT NULL CHECK (length(owner_id) BETWEEN 1 AND 180),
    source_hash TEXT CHECK (source_hash IS NULL OR source_hash ~ '^[0-9a-f]{64}$'),
    CONSTRAINT wholehome_anonymous_source_required
        CHECK (owner_id NOT LIKE 'anonymous:%' OR source_hash IS NOT NULL),
    title TEXT NOT NULL DEFAULT '',
    head_revision INTEGER NOT NULL DEFAULT 1 CHECK (head_revision >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT now() + INTERVAL '30 days'
);
CREATE INDEX IF NOT EXISTS wholehome_projects_owner_idx ON wholehome_projects (owner_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS wholehome_projects_expires_idx ON wholehome_projects (expires_at);
CREATE INDEX IF NOT EXISTS wholehome_projects_source_idx
    ON wholehome_projects (source_hash, expires_at) WHERE source_hash IS NOT NULL;

CREATE TABLE IF NOT EXISTS wholehome_project_revisions (
    project TEXT NOT NULL REFERENCES wholehome_projects(handle) ON DELETE CASCADE,
    revision INTEGER NOT NULL CHECK (revision >= 1),
    parent_revision INTEGER CHECK (parent_revision IS NULL OR parent_revision < revision),
    op JSONB NOT NULL,                 -- {kind, affected_spaces, ...}; undo records restored revision
    plan JSONB NOT NULL,               -- interior.wholehome.floor.v0 input
    result JSONB NOT NULL,             -- validator.evaluate output (graph, rooms, gates)
    space_digests JSONB NOT NULL,      -- {space_id: sha256} for scope guard and partial refresh
    fingerprint TEXT NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (project, revision)
);

-- Idempotency receipts: the EXACT response of the first successful call,
-- kept independently of revision pruning. Contract: a retry with the same
-- (owner, scope, key) and the same request within RECEIPT TTL (30 days)
-- returns that stored response byte-for-byte and never writes again.
-- scope = 'create' or the project handle (edit/undo). No FK on purpose: a
-- create receipt outlives project deletion so a late retry cannot silently
-- create a duplicate project (it gets PROJECT_DELETED instead).
CREATE TABLE IF NOT EXISTS wholehome_project_receipts (
    owner_id TEXT NOT NULL,
    scope TEXT NOT NULL CHECK (scope = 'create' OR scope ~ '^imp_[0-9a-f]{32}$'),
    idempotency_key TEXT NOT NULL CHECK (idempotency_key ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$'),
    request_fingerprint TEXT NOT NULL CHECK (request_fingerprint ~ '^[0-9a-f]{64}$'),
    project TEXT NOT NULL,
    response JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT now() + INTERVAL '30 days',
    PRIMARY KEY (owner_id, scope, idempotency_key)
);
CREATE INDEX IF NOT EXISTS wholehome_project_receipts_expires_idx ON wholehome_project_receipts (expires_at);
CREATE OR REPLACE FUNCTION wholehome_project_receipts_no_update() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'wholehome_project_receipts are immutable';
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS wholehome_project_receipts_immutable ON wholehome_project_receipts;
CREATE TRIGGER wholehome_project_receipts_immutable BEFORE UPDATE ON wholehome_project_receipts
    FOR EACH ROW EXECUTE FUNCTION wholehome_project_receipts_no_update();

-- History is append-only: revisions may be pruned by age/limit, never edited.
CREATE OR REPLACE FUNCTION wholehome_project_revisions_no_update() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'wholehome_project_revisions is append-only';
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS wholehome_project_revisions_append_only ON wholehome_project_revisions;
CREATE TRIGGER wholehome_project_revisions_append_only BEFORE UPDATE ON wholehome_project_revisions
    FOR EACH ROW EXECUTE FUNCTION wholehome_project_revisions_no_update();

COMMIT;
