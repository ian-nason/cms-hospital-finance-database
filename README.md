# cms-hospital-finance-database

Reproducible builder for the **cms-hospital-finance** DuckDB database:
hospital finance and quality from three public CMS families, every published
edition an exact VARCHAR copy in its own table.

| Family (data.cms.gov) | Tables | Editions |
|---|---|---|
| Hospital Provider Cost Report (HCRIS worksheet extract) | `cost_report_2011` … `cost_report_2024` | 14 (FY2011-FY2024) |
| Medicare Inpatient Hospitals - by Provider (MUP_INP ..._Prv) | `inpatient_provider_2013` … `inpatient_provider_2024` | 12 (CY2013-CY2024) |
| Care Compare hospital quality (provider-data) | `hospital_general_snapshot`, `unplanned_visits`, `complications_deaths` | current editions (catalog-modified 2026-10-20 .. 2026-11-20, retrieved 2026-12-26) |

Plus the `sources` table (one row per pinned official file: URL, SHA-256,
bytes, Last-Modified, retrieval instant, grain, report status, data-api
row-count corroboration), the `methodology_fields` table (all 117 cost-report
columns mapped to their HCRIS worksheet/line/column references parsed from the
pinned CMS data dictionary PDF) and three name-normalizing UNION BY NAME views
(`cost_reports`, `inpatient_provider`, `quality_measures`).

Published release: https://huggingface.co/datasets/Nason/cms-hospital-finance-database

The 2026-12-23 release shipped without the three Care Compare files
(xubh-q36u, 632h-zaca, ynj2-r877): data.cms.gov/provider-data answered HTTP
403 to that build client's plain ordinary GETs while serving other plain
clients. On 2026-12-26 the same official distribution URLs and the metastore
API served this client's plain GETs (HTTP 200); the files were verified
byte-for-byte against an independent recovery and against the catalog's
current distribution identity, and `tools/extend_plan_care_compare.py`
appended their pinned entries to `plan.json` (`access_gaps` is now empty).
Edition labels are publication dates, not reporting periods: each measure row
carries its own `Start Date`/`End Date` window (plus derived
`start_date_parsed`/`end_date_parsed` DATE columns, the only derived columns
in the database).

## Build

```bash
# sources are frozen in plan.json; downloads verified by SHA-256 before load
uv run python build_database.py --workdir /path/to/work
uv run pytest tests/
```

`tools/download_sweep.py` performs the verified download sweep (one plain GET
per file, one retry, streamed sha256 + full profile); `tools/freeze_plan.py`
regenerates `plan.json` from that evidence and freezes the controls.

## Faithful-copy contract

- Every source column stays VARCHAR under its exact source name; blanks load
  as `''` (never NULL); CCNs keep leading zeros (TEXT, six characters);
  negative and zero filed values are preserved.
- Cost reports are keyed by `rpt_rec_num`: a hospital (CCN) can file several
  reports in one year (short fiscal years, replacement reports) and every
  report row is preserved - FY2024 has 6,109 reports from 6,026 distinct CCNs
  and the 83 extra reports are never collapsed. Report status is
  edition-level (the published `*_Final.csv` files; no per-row status column
  exists in the source).
- Row provenance: `source_edition`, `source_dataset_id` on every row.
- Editions are never merged: the views normalize column NAMES only (plus
  `data_year`, `source_table`) and never values. In `inpatient_provider`,
  chronic-condition columns are NULL for 2013-2016 (schema change in 2017:
  those editions do not carry the columns), not suppressed values.
- Gates per file: pinned SHA-256/bytes; frozen row count in BOTH readers
  (DuckDB CSV reader vs python csv); independent python-csv scan equals the
  loaded table cell-for-cell (order-free SHA-256 multiset digest); zero NULLs;
  declared grain uniqueness (`rpt_rec_num` / `Rndrng_Prvdr_CCN`); frozen
  data-api sample row found with representation-tolerant value equality;
  frozen data-api row-count corroboration; frozen semantic controls
  (distinct-CCN counts, negative net income, zero/blank denominators,
  short-year spans, discharge conservation).
