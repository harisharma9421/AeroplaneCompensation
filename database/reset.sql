-- ============================================================
-- SkyClaim · destructive reset
-- ------------------------------------------------------------
-- DANGER: drops the entire schema. Use only in dev.
-- Run as root:   mysql -u root -p < database/reset.sql
-- Then re-run init.sql + schema.sql + seed.sql in order.
-- ============================================================

DROP DATABASE IF EXISTS skyclaim;
DROP USER IF EXISTS 'skyclaim'@'%';
DROP USER IF EXISTS 'skyclaim'@'localhost';
