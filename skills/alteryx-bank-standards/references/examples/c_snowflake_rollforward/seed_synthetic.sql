-- Synthetic seed data for example (c). Run in a sandbox schema only.
CREATE OR REPLACE TABLE "ACCT_BAL_DAILY" ("AS_OF_DATE" DATE, "ACCT_ID" VARCHAR(20), "SEGMENT" VARCHAR(30), "BAL_USD" NUMBER(19,2));
CREATE OR REPLACE TABLE "ACCT_FLOW_DAILY" ("FLOW_DATE" DATE, "ACCT_ID" VARCHAR(20), "SEGMENT" VARCHAR(30), "FLOW_USD" NUMBER(19,2));
INSERT INTO "ACCT_BAL_DAILY" VALUES
  ('2026-09-30', 'D001', 'Retail', 125000.00),
  ('2026-09-30', 'D002', 'Retail', 48000.50),
  ('2026-09-30', 'D003', 'Commercial', 2500000.00),
  ('2026-09-30', 'D005', 'Private', 780000.25),
  ('2026-10-31', 'D001', 'Retail', 131500.00),
  ('2026-10-31', 'D002', 'Retail', 45200.50),
  ('2026-10-31', 'D003', 'Commercial', 2350000.00),
  ('2026-10-31', 'D005', 'Private', 780000.25),
  ('2026-10-31', 'D009', 'Commercial', 400000.00);
INSERT INTO "ACCT_FLOW_DAILY" VALUES
  ('2026-10-03', 'D001', 'Retail', 6500.00),
  ('2026-10-10', 'D002', 'Retail', -2800.00),
  ('2026-10-15', 'D003', 'Commercial', -150000.00),
  ('2026-10-20', 'D009', 'Commercial', 400000.00),
  ('2026-09-30', 'D001', 'Retail', 999.00);
