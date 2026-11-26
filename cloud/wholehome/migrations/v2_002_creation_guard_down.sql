-- Rollback only the new quota ledger; preserves all V1 and V2 projects.
BEGIN;
DROP TABLE IF EXISTS wholehome_creation_events;
COMMIT;
