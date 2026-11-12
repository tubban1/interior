-- Additive, nullable extension for anonymous Interior design keys.
-- Run on an isolated test database first. Existing OAuth documents are preserved.
BEGIN;
ALTER TABLE drafts ADD COLUMN IF NOT EXISTS anonymous_key_digest TEXT;
DO $anon_migration$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'drafts_anonymous_key_digest_shape'
          AND conrelid = 'drafts'::regclass
    ) THEN
        ALTER TABLE drafts ADD CONSTRAINT drafts_anonymous_key_digest_shape
            CHECK (anonymous_key_digest IS NULL OR
                   anonymous_key_digest ~ '^[0-9a-f]{64}$');
    END IF;
END
$anon_migration$;
CREATE UNIQUE INDEX IF NOT EXISTS drafts_anonymous_key_digest_unique
    ON drafts(anonymous_key_digest) WHERE anonymous_key_digest IS NOT NULL;
COMMIT;
