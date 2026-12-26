# cms-hospital-finance data dictionary

Sources: [Hospital Provider Cost Report](https://data.cms.gov/provider-compliance/cost-reports/hospital-provider-cost-report) (FY2011-FY2024), [Medicare Inpatient Hospitals - by Provider](https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-provider) (CY2013-CY2024), Care Compare provider-data files (Hospital General Information xubh-q36u, Unplanned Hospital Visits 632h-zaca, Complications and Deaths ynj2-r877).
Methodology: https://data.cms.gov/resources/hospital-provider-cost-report-methodology ; every cost-report column's HCRIS worksheet/line/column derivation is in the `methodology_fields` table (parsed from the pinned CMS data dictionary PDF).
All source columns are exact VARCHAR copies (CCNs keep leading zeros; blanks '' are empty worksheet cells / CMS suppression, never zero; negative filed values preserved). Cost reports are keyed by rpt_rec_num: a hospital can file several reports per year (short years, replacements) and all are preserved - never collapse them by picking a row. The per-row key is (rpt_rec_num) and the analytic identity is (rpt_rec_num, "Provider CCN", "Fiscal Year Begin Date", "Fiscal Year End Date", source_edition); report status is edition-level (Final). The family views normalize column NAMES only and add data_year/source_table; values are never changed. In the `inpatient_provider` view, chronic-condition columns are NULL for 2013-2016 because those editions do not carry them (schema change in 2017), not because values were suppressed.
Edition labels are publication dates, not reporting periods. Cost-report edition FY labels group reports by the federal fiscal year of the filing, but each report carries its own fiscal period: the FY2024 file contains reports whose fiscal years end in calendar 2025 (latest 2025-10-31). Care Compare editions are dated catalog publications and every measure row carries its OWN reporting window in 'Start Date'/'End Date' (verbatim) and start_date_parsed/end_date_parsed (derived DATE copies, the only derived columns in this database): for example the hybrid hospital-wide readmission measure (Hybrid_HWR) in this edition covers 2024-07-01..2025-06-30. Align periods explicitly when joining quality measures to cost reports.

## complications_deaths

Care Compare measure file (edition as published 2026-11-20, retrieved 2026-12-26), exact VARCHAR copy. One row per Facility ID x Measure ID x reporting window (Start/End Date): compared-to-national status, denominator, score, interval estimates and footnotes, all verbatim ('Not Available' and footnote codes are distinct from blanks and zeros). Multiple reporting windows per measure are preserved. Each measure carries its OWN reporting window - the edition label is a publication date, not the period measured. Derived convenience columns start_date_parsed/end_date_parsed (DATE) are parsed from the verbatim 'Start Date'/'End Date' columns (MM/DD/YYYY), which are kept unchanged.

Rows: 95,740

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Facility ID | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost reports and provider totals on CCN |
| Facility Name | VARCHAR | 0.0% | 60th Medical Group (Travis AFB) |  |
| Address | VARCHAR | 0.0% | #3 EAST BENJAMIN DRIVE |  |
| City/Town | VARCHAR | 0.0% | ABBEVILLE |  |
| State | VARCHAR | 0.0% | AK |  |
| ZIP Code | VARCHAR | 0.0% | 00603 |  |
| County/Parish | VARCHAR | 0.0% | ABBEVILLE |  |
| Telephone Number | VARCHAR | 0.0% | (201) 392-3200 |  |
| Measure ID | VARCHAR | 0.0% | COMP_HIP_KNEE | Care Compare measure code; one hospital x measure can carry multiple reporting windows - key on (Facility ID, Measure ID, Start Date, End Date) |
| Measure Name | VARCHAR | 0.0% | Abdominopelvic accidental puncture or laceration rate |  |
| Compared to National | VARCHAR | 0.0% | Better Than the National Rate |  |
| Denominator | VARCHAR | 0.0% | 100 |  |
| Score | VARCHAR | 0.0% | 0.04 |  |
| Lower Estimate | VARCHAR | 0.0% | 0 |  |
| Higher Estimate | VARCHAR | 0.0% | 0.2 |  |
| Footnote | VARCHAR | 0.0% |  |  |
| Start Date | VARCHAR | 0.0% | 04/01/2023 |  |
| End Date | VARCHAR | 0.0% | 03/31/2025 |  |
| source_edition | VARCHAR | 0.0% | 2026-11-20 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | ynj2-r877 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |
| start_date_parsed | DATE | 0.0% | 2022-07-01 | derived DATE copy of the verbatim 'Start Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date |
| end_date_parsed | DATE | 0.0% | 2025-03-31 | derived DATE copy of the verbatim 'End Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date |

## cost_report_2011

CMS Hospital Provider Cost Report, FY2011 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,152

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 10069 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | A.G. HOLLEY STATE HOSPITAL |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2011 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/08/2012 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2011-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 0a31449d-f83f-4873-ba85-22accb8092ec | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2012

CMS Hospital Provider Cost Report, FY2012 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,227

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 12253 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1 |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2012 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2013 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2012-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 03e9562b-7424-430b-87d8-1901959b84d0 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2013

CMS Hospital Provider Cost Report, FY2013 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,248

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 518766 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | ABBEVILLE AREA MEDICAL CENTER |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2013 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2014 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2013-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | e4d392f3-f91d-4e04-8308-33adc098cae1 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2014

CMS Hospital Provider Cost Report, FY2014 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,250

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 549185 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | ABBEVILLE AREA MEDICAL CENTER |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2014 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/15/2015 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2014-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | fa5caf84-7fef-453b-845f-d4e28e80d98e | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2015

CMS Hospital Provider Cost Report, FY2015 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,258

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 556684 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | -0007 |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2015 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/03/2016 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2015-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 56c94ab5-aafe-41d8-adc3-1c02269970c6 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2016

CMS Hospital Provider Cost Report, FY2016 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,211

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 581059 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1 |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2016 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2017 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2016-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | b2af4307-65aa-40fb-a6ff-88d05a919fd2 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2017

CMS Hospital Provider Cost Report, FY2017 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,175

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 611885 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2017 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2018 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2017-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 62b6b160-3f7f-4a31-898e-996a410fc9a1 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2018

CMS Hospital Provider Cost Report, FY2018 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,161

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 639197 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2018 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2019 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2018-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 2caad1a6-e674-47ce-84e7-d14a945e38c9 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2019

CMS Hospital Provider Cost Report, FY2019 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,125

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 655727 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2019 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/03/2020 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2019-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 90a10951-7457-4dc8-849d-4b344840f9c8 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2020

CMS Hospital Provider Cost Report, FY2020 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,060

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 667603 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2020 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/04/2021 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2020-12-04 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 4ebc26db-f8f2-4f7e-89cd-a5bc84dcbfbd | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2021

CMS Hospital Provider Cost Report, FY2021 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,058

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 699530 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2021 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/29/2021 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2021-12-05 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 98b7383e-ad67-44d5-a7d8-0a80a92a72c1 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2022

CMS Hospital Provider Cost Report, FY2022 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,069

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 717629 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 1125 SIR FRANCIS DRAKE OPERATING CO |  |
| Street Address | VARCHAR | 0.0% |  |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2022 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/06/2023 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2022-12-06 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 8457c184-a531-40db-8597-2497fec80c7a | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2023

CMS Hospital Provider Cost Report, FY2023 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,109

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 748262 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 10220 STOCKTON REGIONAL REHABILITATI |  |
| Street Address | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2023 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/09/2023 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2023-12-06 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | f08d4c46-c0e4-4bcb-a54a-c62c87d59251 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## cost_report_2024

CMS Hospital Provider Cost Report, FY2024 annual worksheet extract (HCRIS), exact VARCHAR copy. One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization (days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment components and income statement, each column a methodology-defined worksheet cell (see methodology_fields). A hospital (CCN) can file multiple reports per year - short years and replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; negative values are real filed values. Edition status: the published *_Final.csv file.

Rows: 6,109

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| rpt_rec_num | VARCHAR | 0.0% | 773939 | HCRIS cost report record number; unique per edition; a hospital can have several per year |
| Provider CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID' |
| Hospital Name | VARCHAR | 0.0% | 10220 STOCKTON REGIONAL REHABILITATI |  |
| Street Address | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| City | VARCHAR | 0.0% | 219 SOUTH WASHINGTON STREET |  |
| State Code | VARCHAR | 0.0% | AK |  |
| Zip Code | VARCHAR | 0.0% | 00605-4055 |  |
| County | VARCHAR | 0.0% |  |  |
| Medicare CBSA Number | VARCHAR | 0.0% |  |  |
| Rural Versus Urban | VARCHAR | 0.0% | NA |  |
| CCN Facility Type | VARCHAR | 0.0% | CAH |  |
| Provider Type | VARCHAR | 0.0% | 1 |  |
| Type of Control | VARCHAR | 0.0% | 1 |  |
| Fiscal Year Begin Date | VARCHAR | 0.0% | 01/01/2024 |  |
| Fiscal Year End Date | VARCHAR | 0.0% | 01/01/2025 |  |
| FTE - Employees on Payroll | VARCHAR | 0.0% |  |  |
| Number of Interns and Residents (FTE) | VARCHAR | 0.0% |  |  |
| Total Days Title V | VARCHAR | 0.0% |  |  |
| Total Days Title XVIII | VARCHAR | 0.0% |  |  |
| Total Days Title XIX | VARCHAR | 0.0% |  |  |
| Total Days (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds | VARCHAR | 0.0% |  |  |
| Total Bed Days Available | VARCHAR | 0.0% |  |  |
| Total Discharges Title V | VARCHAR | 0.0% |  |  |
| Total Discharges Title XVIII | VARCHAR | 0.0% |  |  |
| Total Discharges Title XIX | VARCHAR | 0.0% |  |  |
| Total Discharges (V + XVIII + XIX + Unknown) | VARCHAR | 0.0% |  |  |
| Number of Beds + Total for all Subproviders | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Days (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Number of Beds For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Bed Days Available For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title V For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XVIII For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges Title XIX For Adults & Peds | VARCHAR | 0.0% |  |  |
| Hospital Total Discharges (V + XVIII + XIX + Unknown) For Adults & Peds | VARCHAR | 0.0% |  |  |
| Cost of Charity Care | VARCHAR | 0.0% |  |  |
| Total Bad Debt Expense | VARCHAR | 0.0% |  |  |
| Cost of Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Unreimbursed and Uncompensated Care | VARCHAR | 0.0% |  |  |
| Total Salaries From Worksheet A | VARCHAR | 0.0% |  |  |
| Overhead Non-Salary Costs | VARCHAR | 0.0% |  |  |
| Depreciation Cost | VARCHAR | 0.0% |  |  |
| Total Costs | VARCHAR | 0.0% |  |  |
| Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Outpatient Total Charges | VARCHAR | 0.0% |  |  |
| Combined Outpatient + Inpatient Total Charges | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (Core) | VARCHAR | 0.0% |  |  |
| Wage-Related Costs (RHC/FQHC) | VARCHAR | 0.0% |  |  |
| Total Salaries (adjusted) | VARCHAR | 0.0% |  |  |
| Contract Labor: Direct Patient Care | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Part - A Teaching Physicians | VARCHAR | 0.0% |  |  |
| Wage Related Costs for Interns and Residents | VARCHAR | 0.0% |  |  |
| Cash on Hand and in Banks | VARCHAR | 0.0% |  |  |
| Temporary Investments | VARCHAR | 0.0% |  |  |
| Notes Receivable | VARCHAR | 0.0% |  |  |
| Accounts Receivable | VARCHAR | 0.0% |  |  |
| Less: Allowances for Uncollectible Notes and Accounts Receivable | VARCHAR | 0.0% |  |  |
| Inventory | VARCHAR | 0.0% |  |  |
| Prepaid Expenses | VARCHAR | 0.0% |  |  |
| Other Current Assets | VARCHAR | 0.0% |  |  |
| Total Current Assets | VARCHAR | 0.0% |  |  |
| Land | VARCHAR | 0.0% |  |  |
| Land Improvements | VARCHAR | 0.0% |  |  |
| Buildings | VARCHAR | 0.0% |  |  |
| Leasehold Improvements | VARCHAR | 0.0% |  |  |
| Fixed Equipment | VARCHAR | 0.0% |  |  |
| Major Movable Equipment | VARCHAR | 0.0% |  |  |
| Minor Equipment Depreciable | VARCHAR | 0.0% |  |  |
| Health Information Technology Designated Assets | VARCHAR | 0.0% |  |  |
| Total Fixed Assets | VARCHAR | 0.0% |  |  |
| Investments | VARCHAR | 0.0% |  |  |
| Other Assets | VARCHAR | 0.0% |  |  |
| Total Other Assets | VARCHAR | 0.0% |  |  |
| Total Assets | VARCHAR | 0.0% |  |  |
| Accounts Payable | VARCHAR | 0.0% |  |  |
| Salaries, Wages, and Fees Payable | VARCHAR | 0.0% |  |  |
| Payroll Taxes Payable | VARCHAR | 0.0% |  |  |
| Notes and Loans Payable (Short Term) | VARCHAR | 0.0% |  |  |
| Deferred Income | VARCHAR | 0.0% |  |  |
| Other Current Liabilities | VARCHAR | 0.0% |  |  |
| Total Current Liabilities | VARCHAR | 0.0% |  |  |
| Mortgage Payable | VARCHAR | 0.0% |  |  |
| Notes Payable | VARCHAR | 0.0% |  |  |
| Unsecured Loans | VARCHAR | 0.0% |  |  |
| Other Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Long Term Liabilities | VARCHAR | 0.0% |  |  |
| Total Liabilities | VARCHAR | 0.0% |  |  |
| General Fund Balance | VARCHAR | 0.0% |  |  |
| Total Fund Balances | VARCHAR | 0.0% |  |  |
| Total Liabilities and Fund Balances | VARCHAR | 0.0% |  |  |
| DRG Amounts Other Than Outlier Payments | VARCHAR | 0.0% |  |  |
| DRG Amounts Before October 1 | VARCHAR | 0.0% |  |  |
| DRG Amounts After October 1 | VARCHAR | 0.0% |  |  |
| Outlier Payments For Discharges | VARCHAR | 0.0% |  |  |
| Disproportionate Share Adjustment | VARCHAR | 0.0% |  |  |
| Allowable DSH Percentage | VARCHAR | 0.0% |  |  |
| Managed Care Simulated Payments | VARCHAR | 0.0% |  |  |
| Total IME Payment | VARCHAR | 0.0% |  |  |
| Inpatient Revenue | VARCHAR | 0.0% |  |  |
| Outpatient Revenue | VARCHAR | 0.0% |  |  |
| Total Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Contractual Allowance and Discounts on Patients' Accounts | VARCHAR | 0.0% |  |  |
| Net Patient Revenue | VARCHAR | 0.0% |  |  |
| Less Total Operating Expense | VARCHAR | 0.0% |  |  |
| Net Income from Service to Patients | VARCHAR | 0.0% |  |  |
| Total Other Income | VARCHAR | 0.0% |  |  |
| Total Income | VARCHAR | 0.0% |  |  |
| Total Other Expenses | VARCHAR | 0.0% |  |  |
| Net Income | VARCHAR | 0.0% |  |  |
| Cost To Charge Ratio | VARCHAR | 0.0% |  |  |
| Net Revenue from Medicaid | VARCHAR | 0.0% |  |  |
| Medicaid Charges | VARCHAR | 0.0% |  |  |
| Net Revenue from Stand-Alone CHIP | VARCHAR | 0.0% |  |  |
| Stand-Alone CHIP Charges | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2024-01-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 44060663-47d8-4ced-a115-b53b4c270acb | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## hospital_general_snapshot

Care Compare Hospital General Information, dated SNAPSHOT (edition as published 2026-10-26, retrieved 2026-12-26): current facility identity - name, address, county, hospital type, ownership, emergency services, overall star rating with footnotes. Kept separate from history tables because historical ownership/CCN changes cannot be resolved from a current snapshot.

Rows: 5,435

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Facility ID | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost reports and provider totals on CCN |
| Facility Name | VARCHAR | 0.0% | 60th Medical Group (Travis AFB) |  |
| Address | VARCHAR | 0.0% | #3 EAST BENJAMIN DRIVE |  |
| City/Town | VARCHAR | 0.0% | ABBEVILLE |  |
| State | VARCHAR | 0.0% | AK |  |
| ZIP Code | VARCHAR | 0.0% | 00603 |  |
| County/Parish | VARCHAR | 0.0% | ABBEVILLE |  |
| Telephone Number | VARCHAR | 0.0% | (201) 369-5252 |  |
| Hospital Type | VARCHAR | 0.0% | Acute Care - Department of Defense |  |
| Hospital Ownership | VARCHAR | 0.0% | Department of Defense |  |
| Emergency Services | VARCHAR | 0.0% | No |  |
| Meets criteria for birthing friendly designation | VARCHAR | 0.0% |  |  |
| Hospital overall rating | VARCHAR | 0.0% | 1 |  |
| Hospital overall rating footnote | VARCHAR | 0.0% |  |  |
| MORT Group Measure Count | VARCHAR | 0.0% | 8 |  |
| Count of Facility MORT Measures | VARCHAR | 0.0% | 1 |  |
| Count of MORT Measures Better | VARCHAR | 0.0% | 0 |  |
| Count of MORT Measures No Different | VARCHAR | 0.0% | 0 |  |
| Count of MORT Measures Worse | VARCHAR | 0.0% | 0 |  |
| MORT Group Footnote | VARCHAR | 0.0% |  |  |
| Safety Group Measure Count | VARCHAR | 0.0% | 8 |  |
| Count of Facility Safety Measures | VARCHAR | 0.0% | 1 |  |
| Count of Safety Measures Better | VARCHAR | 0.0% | 0 |  |
| Count of Safety Measures No Different | VARCHAR | 0.0% | 0 |  |
| Count of Safety Measures Worse | VARCHAR | 0.0% | 0 |  |
| Safety Group Footnote | VARCHAR | 0.0% |  |  |
| READM Group Measure Count | VARCHAR | 0.0% | 11 |  |
| Count of Facility READM Measures | VARCHAR | 0.0% | 1 |  |
| Count of READM Measures Better | VARCHAR | 0.0% | 0 |  |
| Count of READM Measures No Different | VARCHAR | 0.0% | 0 |  |
| Count of READM Measures Worse | VARCHAR | 0.0% | 0 |  |
| READM Group Footnote | VARCHAR | 0.0% |  |  |
| Pt Exp Group Measure Count | VARCHAR | 0.0% | 15 |  |
| Count of Facility Pt Exp Measures | VARCHAR | 0.0% | 10 |  |
| Pt Exp Group Footnote | VARCHAR | 0.0% |  |  |
| TE Group Measure Count | VARCHAR | 0.0% | 10 |  |
| Count of Facility TE Measures | VARCHAR | 0.0% | 1 |  |
| TE Group Footnote | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2026-10-26 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | xubh-q36u | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2013

Medicare Inpatient Hospitals - by Provider PUF, CY2013 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,381

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2013-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | c5a33eaf-a076-4513-b057-4d10803deca8 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2014

Medicare Inpatient Hospitals - by Provider PUF, CY2014 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,359

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2014-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | b685142b-cc56-4ff1-98f1-06bddf2787f1 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2015

Medicare Inpatient Hospitals - by Provider PUF, CY2015 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,316

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2015-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 5cae9291-4be8-4e3c-94f6-27aaf20c9ded | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2016

Medicare Inpatient Hospitals - by Provider PUF, CY2016 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,287

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2016-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | f0fb93a4-3475-42de-b264-9a1e785f1ea4 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2017

Medicare Inpatient Hospitals - by Provider PUF, CY2017 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,257

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2017-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | be4e1a28-8afe-40c3-8d8f-6dba7c539b64 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2018

Medicare Inpatient Hospitals - by Provider PUF, CY2018 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,249

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% | 1 |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% | Metropolitan area core: primary flow within an urbanized area of 50,000 and g... |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2018-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | f8f65555-1540-44ef-9808-a64f29b15570 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2019

Medicare Inpatient Hospitals - by Provider PUF, CY2019 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,198

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% | 1 |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% | Metropolitan area core: primary flow within an urbanized area of 50,000 and g... |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2019-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | c349419e-3c6a-419e-8c74-0641b64cca12 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2020

Medicare Inpatient Hospitals - by Provider PUF, CY2020 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,156

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% | 1 |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% | Metropolitan area core: primary flow within an urbanized area of 50,000 and g... |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2020-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | d7b2810d-ac10-498f-8794-1c3d9f72ee96 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2021

Medicare Inpatient Hospitals - by Provider PUF, CY2021 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,134

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | ABBEVILLE GENERAL HOSPITAL |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 MEDICAL PARK DRIVE |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | ABBEVILLE |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% | 1 |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% | Metropolitan area core: primary flow within an urbanized area of 50,000 and g... |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2021-12-02 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | c7e1501c-a770-4e2a-beb6-32b3525491a7 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2022

Medicare Inpatient Hospitals - by Provider PUF, CY2022 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,120

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | Abbeville General Hospital |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 Medical Park Drive |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | Abbeville |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% |  |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% |  |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% |  |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% |  |  |
| Tot_Days | VARCHAR | 0.0% |  |  |
| Bene_Avg_Age | VARCHAR | 0.0% |  |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% |  |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% |  |  |
| source_edition | VARCHAR | 0.0% | 2022-12-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | cc73e77b-7367-48c9-b766-fafefe3f8ffa | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2023

Medicare Inpatient Hospitals - by Provider PUF, CY2023 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,093

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | Abbeville General Hospital |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 Medical Park Drive |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | Abbeville |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% |  |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% |  |  |
| Tot_Benes | VARCHAR | 0.0% | 100 |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% | 100017799 |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% | 10000290 |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% | 1000528 |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 100 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% | 10006 |  |
| Tot_Days | VARCHAR | 0.0% | 10001 |  |
| Bene_Avg_Age | VARCHAR | 0.0% | 28.583333333 |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% | 0.1176470588 |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% | 0.1666666667 |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% | 0.4545454545 |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% | 0.6262091503 |  |
| source_edition | VARCHAR | 0.0% | 2023-12-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | ad17abc4-0e93-4828-bba5-e8f39ddafbdb | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## inpatient_provider_2024

Medicare Inpatient Hospitals - by Provider PUF, CY2024 edition, exact VARCHAR copy. One row per hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). Independent provider-level control grain for the by-provider-and-service product. CMS small-cell suppression: blank '' is suppressed or not applicable, never zero.

Rows: 3,044

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Rndrng_Prvdr_CCN | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*."Provider CCN", cms-hospital-payments and Care Compare 'Facility ID' |
| Rndrng_Prvdr_Org_Name | VARCHAR | 0.0% | Abbeville General Hospital |  |
| Rndrng_Prvdr_St | VARCHAR | 0.0% | #1 Medical Park Drive |  |
| Rndrng_Prvdr_City | VARCHAR | 0.0% | Abbeville |  |
| Rndrng_Prvdr_Zip5 | VARCHAR | 0.0% | 01040 |  |
| Rndrng_Prvdr_State_Abrvtn | VARCHAR | 0.0% | AK |  |
| Rndrng_Prvdr_State_FIPS | VARCHAR | 0.0% | 01 |  |
| Rndrng_Prvdr_RUCA | VARCHAR | 0.0% | 1 |  |
| Rndrng_Prvdr_RUCA_Desc | VARCHAR | 0.0% | Metropolitan area core: primary flow within an urbanized area of 50,000 and g... |  |
| Tot_Benes | VARCHAR | 0.0% | 100 |  |
| Tot_Submtd_Cvrd_Chrg | VARCHAR | 0.0% | 100009780 |  |
| Tot_Pymt_Amt | VARCHAR | 0.0% | 10006173 |  |
| Tot_Mdcr_Pymt_Amt | VARCHAR | 0.0% | 10007118 |  |
| Tot_Dschrgs | VARCHAR | 0.0% | 1000 |  |
| Tot_Cvrd_Days | VARCHAR | 0.0% | 100 |  |
| Tot_Days | VARCHAR | 0.0% | 100 |  |
| Bene_Avg_Age | VARCHAR | 0.0% | 34.25 |  |
| Bene_Age_LT_65_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_65_74_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_75_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Age_GT_84_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Feml_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Male_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Wht_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Black_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_API_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Hspnc_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_NatInd_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Race_Othr_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Dual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_Ndual_Cnt | VARCHAR | 0.0% |  |  |
| Bene_CC_BH_ADHD_OthCD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Alcohol_Drug_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Tobacco_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Alz_NonAlzdem_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Anxiety_V1_Pct | VARCHAR | 0.0% | 0.05 |  |
| Bene_CC_BH_Bipolar_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Mood_V2_Pct | VARCHAR | 0.0% | 0.08 |  |
| Bene_CC_BH_Depress_V1_Pct | VARCHAR | 0.0% | 0.04 |  |
| Bene_CC_BH_PD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_PTSD_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_BH_Schizo_OthPsy_V1_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Asthma_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Afib_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Cancer6_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_CKD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_COPD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Diabetes_V2_Pct | VARCHAR | 0.0% | 0.0714285714 |  |
| Bene_CC_PH_HF_NonIHD_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Hyperlipidemia_V2_Pct | VARCHAR | 0.0% | 0.25 |  |
| Bene_CC_PH_Hypertension_V2_Pct | VARCHAR | 0.0% | 0.5454545455 |  |
| Bene_CC_PH_IschemicHeart_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Osteoporosis_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Parkinson_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Arthritis_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_CC_PH_Stroke_TIA_V2_Pct | VARCHAR | 0.0% | 0 |  |
| Bene_Avg_Risk_Scre | VARCHAR | 0.0% | 0.649962963 |  |
| source_edition | VARCHAR | 0.0% | 2024-01-01 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | ee6fb1a5-39b9-46b3-a980-a7284551a732 | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |

## methodology_fields

Every Hospital Provider Cost Report column mapped to its HCRIS worksheet/line/column reference, parsed from the pinned CMS 'Cost Report Data Dictionary Update' PDF: all cost-report fields are methodology-derived worksheet extracts (revenue, expense, beds, uncompensated care and margin inputs included); 'manual' marks entries transcribed by hand where the PDF wording differs from the CSV header.

Rows: 117

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| column_name | VARCHAR | 0.0% | Accounts Payable |  |
| worksheet_ref | VARCHAR | 0.0% | A-Line-200-Column-1 |  |
| mapped | BOOLEAN | 0.0% | true |  |
| manual | BOOLEAN | 0.0% | false |  |
| dictionary_pdf | VARCHAR | 0.0% | https://data.cms.gov/sites/default/files/2024-03/9756088d-5280-4090-80b9-449d... |  |
| methodology_page | VARCHAR | 0.0% | https://data.cms.gov/resources/hospital-provider-cost-report-methodology |  |

## sources

One row per pinned official CMS source file: catalog identity, download URL, SHA-256, bytes, HTTP Last-Modified, retrieval instant, catalog modified date, temporal coverage, row/column counts, declared grain, report status, data-dictionary and methodology links, API row-count corroboration and suppression note.

Rows: 29

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| table_name | VARCHAR | 0.0% | complications_deaths |  |
| role | VARCHAR | 0.0% | cost |  |
| title | VARCHAR | 0.0% | Complications and Deaths - Hospital |  |
| edition | VARCHAR | 0.0% | 2011-12-04 |  |
| data_year | VARCHAR | 10.3% | 2011 |  |
| dataset_uuid | VARCHAR | 0.0% | 03e9562b-7424-430b-87d8-1901959b84d0 |  |
| url | VARCHAR | 0.0% | https://data.cms.gov/provider-data/sites/default/files/resources/30edc1d0417a... |  |
| source_file | VARCHAR | 0.0% | Complications_and_Deaths-Hospital.csv |  |
| bytes | BIGINT | 0.0% | 1461350 |  |
| sha256 | VARCHAR | 0.0% | 0412fb0050b58260b1c94d4d7cbe43e249d30f37deed9e6727df705fd648b878 |  |
| last_modified | VARCHAR | 0.0% | Fri, 02 Oct 2026 13:22:05 GMT |  |
| retrieved_utc | VARCHAR | 0.0% | 2026-12-23T19:52:11Z |  |
| catalog_modified | VARCHAR | 0.0% | 2024-06-04 |  |
| temporal_start | VARCHAR | 10.3% | 2011-01-01 |  |
| temporal_end | VARCHAR | 10.3% | 2011-12-31 |  |
| encoding | VARCHAR | 0.0% | latin-1 |  |
| rows | BIGINT | 0.0% | 3044 |  |
| cols | INTEGER | 0.0% | 117 |  |
| grain | VARCHAR | 0.0% | Facility ID |  |
| report_status | VARCHAR | 51.7% | Final (edition-level: the published extract is the *_Final.csv annual file; t... |  |
| api_total_rows | BIGINT | 10.3% | 3044 |  |
| api_rows_match | BOOLEAN | 10.3% | true |  |
| dictionary_url | VARCHAR | 10.3% | https://data.cms.gov/resources/medicare-inpatient-hospitals-by-provider-data-... |  |
| methodology_page | VARCHAR | 0.0% | https://data.cms.gov/resources/hospital-provider-cost-report-methodology |  |
| landing_page | VARCHAR | 0.0% | https://data.cms.gov/provider-compliance/cost-reports/hospital-provider-cost-... |  |
| suppression_note | VARCHAR | 0.0% | CMS PUF small-cell suppression: beneficiary-count-derived cells are blanked/o... |  |

## unplanned_visits

Care Compare measure file (edition as published 2026-10-20, retrieved 2026-12-26), exact VARCHAR copy. One row per Facility ID x Measure ID x reporting window (Start/End Date): compared-to-national status, denominator, score, interval estimates and footnotes, all verbatim ('Not Available' and footnote codes are distinct from blanks and zeros). Multiple reporting windows per measure are preserved. Each measure carries its OWN reporting window - the edition label is a publication date, not the period measured. Derived convenience columns start_date_parsed/end_date_parsed (DATE) are parsed from the verbatim 'Start Date'/'End Date' columns (MM/DD/YYYY), which are kept unchanged.

Rows: 67,018

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| Facility ID | VARCHAR | 0.0% | 010001 | six-character CMS Certification Number (TEXT, leading zeros); joins cost reports and provider totals on CCN |
| Facility Name | VARCHAR | 0.0% | 60th Medical Group (Travis AFB) |  |
| Address | VARCHAR | 0.0% | #3 EAST BENJAMIN DRIVE |  |
| City/Town | VARCHAR | 0.0% | ABBEVILLE |  |
| State | VARCHAR | 0.0% | AK |  |
| ZIP Code | VARCHAR | 0.0% | 00603 |  |
| County/Parish | VARCHAR | 0.0% | ABBEVILLE |  |
| Telephone Number | VARCHAR | 0.0% | (201) 392-3200 |  |
| Measure ID | VARCHAR | 0.0% | EDAC_30_AMI | Care Compare measure code; one hospital x measure can carry multiple reporting windows - key on (Facility ID, Measure ID, Start Date, End Date) |
| Measure Name | VARCHAR | 0.0% | Acute Myocardial Infarction (AMI) 30-Day Readmission Rate |  |
| Compared to National | VARCHAR | 0.0% | Better Than the National Rate |  |
| Denominator | VARCHAR | 0.0% | 100 |  |
| Score | VARCHAR | 0.0% | -0.1 |  |
| Lower Estimate | VARCHAR | 0.0% | 0.5 |  |
| Higher Estimate | VARCHAR | 0.0% | 0.7 |  |
| Number of Patients | VARCHAR | 0.0% | 100 |  |
| Number of Patients Returned | VARCHAR | 0.0% | 1 |  |
| Footnote | VARCHAR | 0.0% |  |  |
| Start Date | VARCHAR | 0.0% | 01/01/2022 |  |
| End Date | VARCHAR | 0.0% | 06/30/2025 |  |
| source_edition | VARCHAR | 0.0% | 2026-10-20 | edition label; joins sources.edition |
| source_dataset_id | VARCHAR | 0.0% | 632h-zaca | data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid |
| start_date_parsed | DATE | 0.0% | 2022-01-01 | derived DATE copy of the verbatim 'Start Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date |
| end_date_parsed | DATE | 0.0% | 2024-12-31 | derived DATE copy of the verbatim 'End Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date |
