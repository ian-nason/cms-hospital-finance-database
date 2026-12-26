# Examples

Two reproducible DuckDB examples linking the FY2024 cost reports, the CY2024
Medicare inpatient provider totals (`Nason/cms-hospital-payments-database`)
and the Care Compare hybrid hospital-wide readmission measure (`Hybrid_HWR`
in `unplanned_visits`). Each `.sql` file attaches immutable pinned revisions,
runs in a fresh DuckDB session (`LOAD httpfs` required), and has its frozen
outputs in `expected-results/`. These are descriptive linkage examples: they
report distributions side by side and make every denominator explicit; they
do not estimate any effect of finances on quality or of quality on finances.

## hospital-quality-linkage.sql

Step-by-step cohort, with every exclusion counted:

1. **6,109** FY2024 cost-report records from **6,026** distinct CCNs (a CCN
   can file several reports: short fiscal years, replacements).
2. **2,906** hospitals in the CY2024 by-provider-and-service payments
   product; **2,895** of them match a FY2024 cost report on CCN.
3. Control comparison against the independent provider totals
   (`inpatient_provider_2024`): summed service lines cover **70.257%** of
   aggregate Medicare payments and **71.8144%** of discharges. Exactly one
   facility exceeds its provider total: **CCN 110209**, with 540 summed
   service-line discharges against a provider total of 539 (+1) and **$8,795**
   more in calculated service payments. The by-service file rounds average
   payments and suppresses small cells, so small differences are expected in
   both directions; 110209 is the only case where the service-line sum comes
   out above the provider total, and both values are preserved verbatim so
   the comparison can be re-run.
4. Analytic sample: one report per CCN, fiscal span >= 360 days, positive net
   patient revenue and total costs, Rural/Urban flag `R` or `U` →
   **2,772** hospitals (**1,190 rural, 1,582 urban**). Median operating
   margin (net income from service to patients / net patient revenue):
   **-2.046%** rural, **+0.7199%** urban. Median uncompensated-care share of
   total costs: 3.409% rural, 3.455% urban.
5. Quality link on CCN = `Facility ID`: **2,744** of the 2,772 link to a
   `Hybrid_HWR` row; **2,737** have a numeric score (7 carry `Not Available`
   with footnotes; 28 have no Care Compare row). The measure has one row per
   facility (4,787 facilities, 4,308 scored) and a single reporting window
   this edition: **2024-07-01..2025-06-30**.

**Two denominators, both reported.** All 2,737 scored links overlap the
measure window (the fiscal years in the sample all intersect July 2024 -
June 2025), but only **849** hospitals (**383 rural, 466 urban**) have a
fiscal year exactly equal to the measure window (2024-07-01..2025-06-30).
Period-overlap (n=2,737) keeps the full sample with imperfect alignment;
exact-window (n=849) aligns periods exactly but is a self-selected subset
(hospitals whose fiscal year starts July 1). Report whichever matches the
question, and say which one is in use.

## hospital-quality-periods.sql

Edition labels are publication dates, not reporting periods:

- The FY2024 cost-report edition contains **2,557** of 6,109 reports whose
  fiscal years end after 2024-12-31; the latest fiscal year end is
  **2025-10-31** and the longest fiscal span is 455 days.
- Within the exact-window subset (383 rural / 466 urban), median `Hybrid_HWR`
  scores are 15.9 rural / 16.1 urban (vs 16.1 / 16.2 as-reported in the full
  linked sample), shown next to the subset's median operating margins.

Columns used: verbatim `Start Date`/`End Date` plus the derived
`start_date_parsed`/`end_date_parsed` DATE copies. CCNs are TEXT with leading
zeros everywhere; never cast them to integers.
