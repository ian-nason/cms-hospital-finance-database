# Changelog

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
