-- Finance x quality linkage example for cms-hospital-finance (FY2024 cost
-- reports, CY2024 inpatient provider totals, Care Compare Hybrid_HWR).
-- Expected results: examples/expected-results/hospital-quality-linkage.json
-- (replayed 2026-12-26 against the pinned revisions below, fresh DuckDB session).
LOAD httpfs;
ATTACH 'https://huggingface.co/datasets/Nason/cms-hospital-finance-database/resolve/5621751503006f1497f8e091f194eb671520c776/cms-hospital-finance.duckdb' AS fin (READ_ONLY);
ATTACH 'https://huggingface.co/datasets/Nason/cms-hospital-payments-database/resolve/44bef6a855e84bde5dc603ffeaf5d3cda9a4423b/cms-hospital-payments.duckdb' AS pay (READ_ONLY);
create temp table svc as select rndrng_prvdr_ccn ccn,count(*) n,sum(tot_dschrgs::int) ds,sum(tot_dschrgs::int * avg_mdcr_pymt_amt::double) payment from pay.inpatient_2024 group by 1;

create temp table reports as select "Provider CCN" ccn, "Rural Versus Urban" ru,try_cast("Net Income from Service to Patients" as double) op_income,try_cast("Net Patient Revenue" as double) rev,try_cast("Total Costs" as double) as total_costs,try_cast("Cost of Uncompensated Care" as double) uncomp,try_strptime("Fiscal Year End Date",'%m/%d/%Y')::date en,try_strptime("Fiscal Year Begin Date",'%m/%d/%Y')::date st,count(*) over(partition by "Provider CCN") nr from fin.cost_report_2024;

select count(*),count(distinct ccn),count(distinct ccn)filter(where ccn in (select ccn from svc))from reports;

create temp table control as select a.*,b.Tot_Dschrgs::int prov_ds,b.Tot_Mdcr_Pymt_Amt::double prov_pay from svc a left join fin.inpatient_provider_2024 b on a.ccn=b.rndrng_prvdr_ccn;

select count(*),count(prov_ds),round(sum(ds)/sum(prov_ds),6),round(sum(payment)/sum(prov_pay),6) from control;

select ccn,ds,prov_ds,round(payment-prov_pay,2) excess from control where payment>prov_pay+n or ds>prov_ds;

create temp table eligible as select * from reports join svc using(ccn) where nr=1 and en-st>=360 and rev>0 and total_costs>0 and ru in ('R','U');

select ru,count(*),count(op_income),round(100*median(op_income/rev),4),round(100*median(uncomp/total_costs),4),min(st),max(en) from eligible group by ru order by 1;

create temp table hwr as select "Facility ID" ccn,try_cast("Score" as double) score,try_cast("Denominator" as int) denom,start_date_parsed st2,end_date_parsed en2,"Measure Name" measure from fin.unplanned_visits where "Measure ID"='Hybrid_HWR';

select measure,st2,en2,count(*),count(distinct ccn),count(score) from hwr group by 1,2,3;

select ru,count(*) hospitals,count(h.ccn) linked,count(score) scored,countif(least(en,en2)>=greatest(st,st2) and score is not null) overlap_scored,countif(st=st2 and en=en2 and score is not null) exact_dates,median(score) median_as_reported from eligible left join hwr h using(ccn) group by 1 order by 1;

select count(*) as service_cohort,count(h.ccn),count(h.score) from svc left join hwr h using(ccn);
