-- ============================================================
-- SkyClaim · schema
-- ------------------------------------------------------------
-- Tables consumed by the Spring Boot backend.
-- Safe to re-run: every CREATE uses IF NOT EXISTS.
-- ============================================================

USE skyclaim;

-- ---------- users ------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
  id              BIGINT       UNSIGNED NOT NULL AUTO_INCREMENT,
  name            VARCHAR(120) NOT NULL,
  email           VARCHAR(190) NOT NULL,                 -- 190 keeps utf8mb4 index under 767 B
  password_hash   VARCHAR(255) NOT NULL,                 -- BCrypt hash, never plaintext
  role            VARCHAR(20)  NOT NULL DEFAULT 'USER',  -- USER | ADMIN
  created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------- predictions -----------------------------------------
CREATE TABLE IF NOT EXISTS predictions (
  id                  BIGINT        UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id             BIGINT        UNSIGNED NOT NULL,
  flight_data         JSON          NOT NULL,         -- exact payload sent to the model
  predicted_amount    DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  raw_model_amount    DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  eligibility         TINYINT(1)    NOT NULL DEFAULT 0,
  confidence          DECIMAL(5,4)  NOT NULL DEFAULT 0.0000,   -- 0.0000 – 1.0000
  rule_adjustments    JSON          NULL,
  entitlements        JSON          NULL,
  dgca_clause         VARCHAR(100)  NULL,
  timestamp           DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_predictions_user_ts (user_id, timestamp DESC),
  CONSTRAINT fk_predictions_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------- flight_data (cached timetable rows for fallback) ----
CREATE TABLE IF NOT EXISTS flight_data (
  id              BIGINT       UNSIGNED NOT NULL AUTO_INCREMENT,
  airline         VARCHAR(80)  NOT NULL,
  flight_number   VARCHAR(20)  NOT NULL,
  source          VARCHAR(5)   NOT NULL,       -- IATA code, e.g. "DEL"
  destination     VARCHAR(5)   NOT NULL,
  departure_time  DATETIME     NOT NULL,
  arrival_time    DATETIME     NOT NULL,
  duration_min    INT          UNSIGNED NOT NULL,
  stops           TINYINT      UNSIGNED NOT NULL DEFAULT 0,
  price_inr       DECIMAL(10,2) NULL,
  PRIMARY KEY (id),
  KEY idx_flight_route_date (source, destination, departure_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------- news (cached aviation headlines for fallback) -------
CREATE TABLE IF NOT EXISTS news (
  id           BIGINT       UNSIGNED NOT NULL AUTO_INCREMENT,
  title        VARCHAR(400) NOT NULL,
  description  TEXT         NULL,
  image_url    VARCHAR(600) NULL,
  url          VARCHAR(600) NOT NULL,
  source       VARCHAR(120) NOT NULL,
  category     VARCHAR(40)  NOT NULL DEFAULT 'aviation',
  published_at DATETIME     NOT NULL,
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_news_published (published_at DESC),
  KEY idx_news_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
