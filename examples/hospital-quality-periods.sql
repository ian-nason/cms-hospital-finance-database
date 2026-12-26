-- Reporting-period alignment example for cms-hospital-finance: edition labels
-- vs actual fiscal and measure windows.
-- Expected results: examples/expected-results/hospital-quality-periods.json
-- (replayed 2026-12-26 against the pinned revisions below, fresh DuckDB session).
ATTACH 'https://huggingface.co/datasets/Nason/cms-hospital-finance-database/resolve/f9aa0f0726e761eb32f213017a6d9b825a31a76c/cms-hospital-finance.duckdb' AS fin (READ_ONLY);
ATTACH 'https://huggingface.co/datasets/Nason/cms-hospital-payments-database/resolve/44bef6a855e84bde5dc603ffeaf5d3cda9a4423b/cms-hospital-payments.duckdb' AS pay (READ_ONLY);
create temp table svc as select rndrng_prvdr_ccn ccn,count(*) n,sum(tot_dschrgs::int) ds,sum(tot_dschrgs::int * avg_mdcr_pymt_amt::double) payment from pay.inpatient_2024 group by 1;

create temp table reports as select "Provider CCN" ccn, "Rural Versus Urban" ru,try_cast("Net Income from Service to Patients" as double) op_income,try_cast("Net Patient Revenue" as double) rev,try_cast("Total Costs" as double) as total_costs,try_cast("Cost of Uncompensated Care" as double) uncomp,try_strptime("Fiscal Year End Date",'%m/%d/%Y')::date en,try_strptime("Fiscal Year Begin Date",'%m/%d/%Y')::date st,count(*) over(partition by "Provider CCN") nr from fin.cost_report_2024;

create temp table eligible as select * from reports join svc using(ccn) where nr=1 and en-st>=360 and rev>0 and total_costs>0 and ru in ('R','U');

create temp table hwr as select "Facility ID" ccn,try_cast("Score" as double) score,try_cast("Denominator" as int) denom,start_date_parsed st2,end_date_parsed en2,"Measure Name" measure from fin.unplanned_visits where "Measure ID"='Hybrid_HWR';

select ru,count(*)n,count(score) scored,countif(st=st2 and en=en2 and score is not null) same_period,median(score)filter(where st=st2 and en=en2) median_aligned_score,median(op_income/rev)filter(where st=st2 and en=en2 and score is not null) median_aligned_margin from eligible left join hwr using(ccn)group by 1 order by 1;

select count(*) as total, countif(en>date '2024-12-31') as extends_into_2025, max(en),max(en-st) as longest_difference_days from reports;
