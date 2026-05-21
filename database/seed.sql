-- ============================================================
-- SkyClaim · seed data
-- ------------------------------------------------------------
-- Minimal fallback rows so the app still works when Amadeus /
-- NewsAPI are rate-limited or keys are missing. Never contains
-- user data.
-- ============================================================

USE skyclaim;

-- ---------- flight_data -----------------------------------------
INSERT INTO flight_data
  (airline, flight_number, source, destination, departure_time, arrival_time, duration_min, stops, price_inr)
VALUES
  ('IndiGo',    '6E-2001', 'DEL', 'BOM', '2026-04-22 06:10:00', '2026-04-22 08:25:00', 135, 0,  4890.00),
  ('Vistara',   'UK-995',  'DEL', 'BLR', '2026-04-22 07:00:00', '2026-04-22 09:50:00', 170, 0,  7420.00),
  ('Air India', 'AI-865',  'BOM', 'DEL', '2026-04-22 09:35:00', '2026-04-22 11:45:00', 130, 0,  5980.00),
  ('SpiceJet',  'SG-142',  'DEL', 'HYD', '2026-04-22 12:20:00', '2026-04-22 14:30:00', 130, 0,  4300.00),
  ('Akasa Air', 'QP-1503', 'BLR', 'DEL', '2026-04-22 18:15:00', '2026-04-22 21:10:00', 175, 0,  6100.00)
ON DUPLICATE KEY UPDATE airline = VALUES(airline);

-- ---------- news ------------------------------------------------
INSERT INTO news
  (title, description, image_url, url, source, category, published_at)
VALUES
  ('DGCA tightens delay-disclosure norms for Indian carriers',
   'The regulator has issued new guidance requiring airlines to notify passengers of expected delay windows within 30 minutes of disruption.',
   NULL,
   'https://example.com/dgca-delay-rules',
   'Aviation Weekly', 'aviation', '2026-04-18 10:00:00'),
  ('IndiGo adds 40 domestic frequencies for summer schedule',
   'The new schedule adds capacity on tier-2 city pairs ahead of the peak travel season.',
   NULL,
   'https://example.com/indigo-summer-sched',
   'Business Traveller India', 'airlines', '2026-04-17 08:30:00'),
  ('Monsoon delay advisory issued for west-coast airports',
   'IMD expects above-normal rainfall; airlines advised to buffer block times on BOM, GOI, COK routes.',
   NULL,
   'https://example.com/monsoon-advisory',
   'LiveMint', 'delay', '2026-04-15 17:45:00')
ON DUPLICATE KEY UPDATE title = VALUES(title);
