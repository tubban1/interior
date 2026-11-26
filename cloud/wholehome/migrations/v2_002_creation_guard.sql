-- Durable source-independent creation quota ledger. Safe and additive to V1/V2.
-- Events deliberately do NOT reference projects: deleting a project does not
-- reset the daily or rolling 30-day rate limits.
BEGIN;
CREATE TABLE IF NOT EXISTS wholehome_creation_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_hash TEXT NOT NULL CHECK (source_hash ~ '^[0-9a-f]{64}$'),
    network_hash TEXT NOT NULL CHECK (network_hash ~ '^[0-9a-f]{64}$'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS wholehome_creation_events_time_idx
    ON wholehome_creation_events(created_at DESC);
CREATE INDEX IF NOT EXISTS wholehome_creation_events_network_time_idx
    ON wholehome_creation_events(network_hash, created_at DESC);
CREATE INDEX IF NOT EXISTS wholehome_creation_events_source_time_idx
    ON wholehome_creation_events(source_hash, created_at DESC);
COMMIT;
