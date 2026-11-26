-- Isolated Whole-home V2 rollback. This deletes ONLY V2 project data.
-- Run solely against a specifically approved preview / isolated database.
-- Production data are intentionally never migrated or rolled back by this script.
BEGIN;
DROP TABLE IF EXISTS wholehome_project_revisions;
DROP TABLE IF EXISTS wholehome_project_receipts;
DROP TABLE IF EXISTS wholehome_projects;
DROP FUNCTION IF EXISTS wholehome_project_revisions_no_update();
DROP FUNCTION IF EXISTS wholehome_project_receipts_no_update();
COMMIT;
