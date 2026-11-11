-- Interior Agent-first anonymous 24-hour draft store (Neon/Postgres 18).
-- Idempotent initialization for a dedicated preview database branch ONLY.
-- Do not run against a shared production database, Bloomroom, or World2.
CREATE TABLE IF NOT EXISTS drafts (
    handle TEXT PRIMARY KEY,
    secret_hash TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('space', 'scene')),
    title TEXT NOT NULL DEFAULT '',
    data JSONB NOT NULL,
    layout JSONB,
    solution JSONB,
    validation JSONB,
    history JSONB NOT NULL DEFAULT '[]'::jsonb,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT now() + INTERVAL '24 hours'
);
CREATE INDEX IF NOT EXISTS drafts_expires_at_idx ON drafts (expires_at);
CREATE TABLE IF NOT EXISTS rate_limits (
    rate_key TEXT PRIMARY KEY,
    count INTEGER NOT NULL,
    reset_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS rate_limits_reset_at_idx ON rate_limits (reset_at);
