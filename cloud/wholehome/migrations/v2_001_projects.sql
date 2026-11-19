-- Interior V2 whole-home projects (append-only revisions).
-- ISOLATED PREVIEW DATABASE / NEON BRANCH ONLY. Never run against the V1
-- production database until V2 release is explicitly approved.
-- Touches no V1 table: drafts / design_events are neither read nor altered.
BEGIN;

CREATE TABLE IF NOT EXISTS projects (
    handle TEXT PRIMARY KEY CHECK (handle ~ '^imp_[0-9a-f]{32}$'),
    owner_id TEXT NOT NULL CHECK (length(owner_id) BETWEEN 1 AND 180),
    idempotency_key TEXT,
    request_fingerprint TEXT,
    title TEXT NOT NULL DEFAULT '',
    head_revision INTEGER NOT NULL DEFAULT 1 CHECK (head_revision >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT now() + INTERVAL '30 days'
);
CREATE INDEX IF NOT EXISTS projects_owner_idx ON projects (owner_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS projects_expires_idx ON projects (expires_at);
CREATE UNIQUE INDEX IF NOT EXISTS projects_owner_retry_idx
    ON projects (owner_id, idempotency_key) WHERE idempotency_key IS NOT NULL;

CREATE TABLE IF NOT EXISTS project_revisions (
    project TEXT NOT NULL REFERENCES projects(handle) ON DELETE CASCADE,
    revision INTEGER NOT NULL CHECK (revision >= 1),
    parent_revision INTEGER CHECK (parent_revision IS NULL OR parent_revision < revision),
    op JSONB NOT NULL,                 -- {kind, affected_spaces, ...}; undo records restored revision
    plan JSONB NOT NULL,               -- interior.wholehome.floor.v0 input
    result JSONB NOT NULL,             -- validator.evaluate output (graph, rooms, gates)
    space_digests JSONB NOT NULL,      -- {space_id: sha256} for scope guard and partial refresh
    fingerprint TEXT NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    idempotency_key TEXT,
    request_fingerprint TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (project, revision)
);
CREATE UNIQUE INDEX IF NOT EXISTS project_revisions_retry_idx
    ON project_revisions (project, idempotency_key) WHERE idempotency_key IS NOT NULL;

-- History is append-only: revisions may be pruned by age/limit, never edited.
CREATE OR REPLACE FUNCTION project_revisions_no_update() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'project_revisions is append-only';
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS project_revisions_append_only ON project_revisions;
CREATE TRIGGER project_revisions_append_only BEFORE UPDATE ON project_revisions
    FOR EACH ROW EXECUTE FUNCTION project_revisions_no_update();

COMMIT;
