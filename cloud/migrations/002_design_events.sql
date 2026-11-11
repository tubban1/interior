-- Private draft-scoped observations. Apply to Interior isolated staging only.
-- Enable INTERIOR_DESIGN_EVENTS_ENABLED=1 only AFTER this migration is verified.
-- No public MCP contract change and no cross-user/personal preference training.
BEGIN;
CREATE TABLE IF NOT EXISTS design_events (
    event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    design_id TEXT NOT NULL REFERENCES drafts(handle) ON DELETE CASCADE,
    revision INTEGER NOT NULL CHECK (revision >= 1),
    event_kind TEXT NOT NULL CHECK (event_kind IN (
        'design_created','furniture_added','furniture_refined',
        'furniture_removed','design_undone'
    )),
    metrics JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS design_events_by_design
    ON design_events (design_id, event_id);
COMMIT;
