# Changelog

## 1.1.0 (2026-12-26)

- Care Compare quality tables added, closing the 2026-12-23 labeled access
  gap: `hospital_general_snapshot` (xubh-q36u, 5,435 facilities, one row per
  CCN), `unplanned_visits` (632h-zaca, 67,018 rows, 14 measures) and
  `complications_deaths` (ynj2-r877, 95,740 rows, 20 measures), exact VARCHAR
  copies keyed on Facility ID x Measure ID x reporting window, plus the
  `quality_measures` UNION BY NAME view. Files retrieved 2026-12-26 from the
  official provider-data distribution URLs (HTTP 200 to this client's plain
  GETs), byte-identical to the independent 2026-12-26 recovery, and confirmed
  current against the provider-data metastore (catalog editions 2026-10-26 /
  2026-10-20 / 2026-11-20).
- Derived DATE columns `start_date_parsed` / `end_date_parsed` on the two
  measure tables (parsed from the verbatim MM/DD/YYYY `Start Date` /
  `End Date`, which stay unchanged) with a fail-closed parse gate - the only
  derived columns in the database.
- Documentation now distinguishes edition labels from reporting dates: the
  FY2024 cost-report edition contains 2,557 reports with fiscal years ending
  in calendar 2025 (latest 2025-10-31), and each Care Compare measure carries
  its own reporting window (Hybrid_HWR: 2024-07-01..2025-06-30).
- All 26 previously released source tables and `methodology_fields` are
  byte-logically identical to the 2026-12-23 release (order-free full-table
  multiset digests; same pinned inputs reconstructed from `sources/*.csv.gz`
  and re-verified by SHA-256); `sources` keeps its original 26 rows unchanged
  and adds the 3 new pins.
- datapond-build 0.1.8 (fail-closed registry-id equality gate).

## 1.0.0 (2026-12-23)

- First release: Hospital Provider Cost Report FY2011-FY2024 (14 editions,
  117 columns, 86,212 report records) and Medicare Inpatient Hospitals - by
  Provider CY2013-CY2024 (12 editions, 38,594 provider-year rows), exact
  VARCHAR copies with per-file identity, dual-reader and semantic gates.
- `methodology_fields`: all 117 cost-report columns mapped to HCRIS
  worksheet/line/column references from the pinned CMS data dictionary PDF.
- Labeled access gap: Care Compare quality files (xubh-q36u, 632h-zaca,
  ynj2-r877) not included - data.cms.gov/provider-data served HTTP 403 to
  this client's plain GETs on 2026-12-23 (details in `plan.json`).
