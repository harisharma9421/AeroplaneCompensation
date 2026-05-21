-- ============================================================
-- SkyClaim · MySQL initialisation
-- ------------------------------------------------------------
-- Creates the database, the application user with password
-- "Harry", and grants the minimum privileges Spring Boot
-- needs at runtime.
--
-- Run ONCE as root:
--     mysql -u root -p < database/init.sql
--
-- Then apply the schema:
--     mysql -u root -p skyclaim < database/schema.sql
--     mysql -u root -p skyclaim < database/seed.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS skyclaim
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Create the app user on any host. Password: Harry
CREATE USER IF NOT EXISTS 'skyclaim'@'%'         IDENTIFIED BY 'Harry';
CREATE USER IF NOT EXISTS 'skyclaim'@'localhost' IDENTIFIED BY 'Harry';

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES
  ON skyclaim.*
  TO 'skyclaim'@'%';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES
  ON skyclaim.*
  TO 'skyclaim'@'localhost';

FLUSH PRIVILEGES;
