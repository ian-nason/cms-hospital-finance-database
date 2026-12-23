#!/usr/bin/env python3
"""Freeze plan.json for cms-hospital-finance from the run-20261223-fable
hospital lane's verified download evidence (source locks + profiles + data-api
stats + frozen data-api sample rows + the parsed HCRIS worksheet map).

Controls are computed here from the pinned raw files (duckdb scan) and frozen;
build_database.py re-asserts every one against the loaded tables.

The three Care Compare (provider-data) files are included when their locks
exist; while data.cms.gov/provider-data keeps refusing this client (403), the
plan carries the access gap explicitly in plan["access_gaps"].
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
SCR = Path("/home/inason/datapond-scratch/run-20261223-fable/hospital")
EV = SCR / "evidence"

LANDING_COST = "https://data.cms.gov/provider-compliance/cost-reports/hospital-provider-cost-report"
LANDING_PROV = "https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-provider"
METHODOLOGY_COST = "https://data.cms.gov/resources/hospital-provider-cost-report-methodology"
METHODOLOGY_PROV = "https://data.cms.gov/resources/medicare-inpatient-hospitals-by-provider-methodology"

SUPPRESSION = {
    "cost": ("No small-cell suppression: the file is a worksheet extract of each filed cost report. "
             "Blank '' means the worksheet cell was empty/not applicable, never zero. Negative and zero "
             "financial values are real filed values and are preserved."),
    "prov": ("CMS PUF small-cell suppression: beneficiary-count-derived cells are blanked/omitted below "
             "publication thresholds; blank '' is suppressed or not applicable, never zero."),
    "pdc_snapshot": ("Current Care Compare snapshot; 'Not Available' and footnote codes are preserved "
                     "verbatim and are distinct from blanks and zeros."),
    "pdc_measure": ("Care Compare measure file: Score/Denominator carry 'Not Available' with footnote "
                    "codes where suppressed or not reported; preserved verbatim, never zero."),
}

ROLE_TABLE = {"cost": "cost_report", "prov": "inpatient_provider"}
PDC_TABLE = {"xubh-q36u": "hospital_general_snapshot",
             "632h-zaca": "unplanned_visits",
             "ynj2-r877": "complications_deaths"}


def load_locks() -> list[dict]:
    locks = []
    for f in sorted(EV.glob("lock_*.json")):
        locks.append(json.loads(f.read_text()))
    return locks


def main() -> None:
    locks = load_locks()
    stats = {s["uuid"]: s["stats"] for s in json.loads((EV / "api_stats.json").read_text())}
    samples = json.loads((EV / "api_samples.json").read_text())
    wsmap = json.loads((EV / "methodology_worksheet_map.json").read_text())

    files = []
    access_gaps = []
    for lk in locks:
        role = lk["role"]
        p = lk["profile"]
        assert p["ragged"] == 0, lk["file"]
        if role in ("cost", "prov"):
            uuid = lk["api_uuids"][0]
            year = lk["edition"][:4]
            table = f"{ROLE_TABLE[role]}_{year}"
            api_stat = stats.get(uuid)
            sample = samples.get(uuid, {}).get("sample")
            # API stats as independent second source of the row count. The
            # catalog 'latest' alias can shadow an edition (cost 2023 and 2024
            # both answer 6109): accept, but record the comparison outcome.
            api_rows_match = bool(api_stat) and api_stat.get("total_rows") == p["n_rows"]
            grain = p["grains"][0]
            assert grain["dup_keys"] == 0, (table, grain)
            files.append({
                "role": role, "title": lk["title"], "edition": lk["edition"],
                "data_year": year, "table": table,
                "dataset_uuid": uuid, "api_uuids": lk["api_uuids"],
                "url": lk["url"], "file": lk["file"], "bytes": lk["bytes"],
                "sha256": lk["sha256"], "last_modified": lk["last_modified"],
                "retrieved_utc": lk["retrieved_utc"],
                "catalog_modified": lk.get("catalog_modified"),
                "period": lk.get("period"),
                "encoding": p["encoding"], "rows": p["n_rows"], "cols": p["n_cols"],
                "header": p["header"], "grain": grain["key"],
                "grain_stats": p["grains"],
                "report_status": ("Final (edition-level: the published extract is the *_Final.csv "
                                  "annual file; the CSV has no per-row status column)") if role == "cost" else None,
                "api_total_rows": api_stat.get("total_rows") if api_stat else None,
                "api_rows_match": api_rows_match,
                "api_sample_row": sample,
                "dictionary": lk.get("dictionary"),
                "landing_page": lk.get("landing"),
                "methodology_page": METHODOLOGY_COST if role == "cost" else METHODOLOGY_PROV,
                "suppression_note": SUPPRESSION[role],
            })
        else:  # pdc
            table = PDC_TABLE[lk["dataset_id"]]
            grain = next(g for g in p["grains"] if g.get("dup_keys") == 0)
            files.append({
                "role": role, "title": lk["title"], "edition": lk["retrieved_utc"][:10],
                "data_year": None, "table": table,
                "dataset_uuid": lk["dataset_id"], "api_uuids": [],
                "url": lk["url"], "file": lk["file"], "bytes": lk["bytes"],
                "sha256": lk["sha256"], "last_modified": lk["last_modified"],
                "retrieved_utc": lk["retrieved_utc"],
                "catalog_modified": None, "period": None,
                "encoding": p["encoding"], "rows": p["n_rows"], "cols": p["n_cols"],
                "header": p["header"], "grain": grain["key"],
                "grain_stats": p["grains"], "report_status": None,
                "api_total_rows": None, "api_rows_match": None,
                "api_sample_row": None, "dictionary": None,
                "landing_page": lk.get("landing"),
                "methodology_page": "https://qualitynet.cms.gov/",
                "suppression_note": SUPPRESSION[role],
            })

    have_pdc = {f["dataset_uuid"] for f in files if f["role"].startswith("pdc")}
    for ds, tbl in PDC_TABLE.items():
        if ds not in have_pdc:
            access_gaps.append({
                "dataset_id": ds, "table": tbl,
                "status": "blocked-by-403",
                "detail": ("data.cms.gov/provider-data refused this client's plain ordinary GET "
                           "(HTTP 403, Akamai) on 2026-12-23 for the pinned resource URL, the data.json "
                           "index and the metastore API; the same URLs served HTTP 200 to a different "
                           "plain client the same day, so the files remain public and current. "
                           "One plain GET + one retry + one cooldown retry performed."),
            })

    # ---- computed controls over the pinned raws (frozen, re-asserted at build)
    con = duckdb.connect()
    controls = []

    def dl(f):
        return str(Path(f"/mnt/c/Users/ignna/datapond-host-scratch/run-20261223-fable/hospital/downloads") /
                   f["dataset_uuid"] / f["file"])

    cost24 = next(f for f in files if f["table"] == "cost_report_2024")
    q = lambda sql: con.execute(sql).fetchone()[0]
    src24 = f"read_csv('{dl(cost24)}', header=true, all_varchar=true)"
    controls.append({"table": "cost_report_2024", "name": "2024 distinct CCNs = 6026 (audit)",
                     "sql": 'SELECT count(DISTINCT "Provider CCN") FROM cost_report_2024',
                     "want": q(f'SELECT count(DISTINCT "Provider CCN") FROM {src24}')})
    controls.append({"table": "cost_report_2024", "name": "2024 extra reports preserved (rows - distinct CCNs = 83)",
                     "sql": 'SELECT count(*) - count(DISTINCT "Provider CCN") FROM cost_report_2024',
                     "want": q(f'SELECT count(*) - count(DISTINCT "Provider CCN") FROM {src24}')})
    controls.append({"table": "cost_report_2024", "name": "2024 negative Net Income rows preserved",
                     "sql": 'SELECT count(*) FROM cost_report_2024 WHERE TRY_CAST("Net Income" AS DOUBLE) < 0',
                     "want": q(f'SELECT count(*) FROM {src24} WHERE TRY_CAST("Net Income" AS DOUBLE) < 0')})
    beds_sql = "WHERE COALESCE(\"Number of Beds\", '') IN ('', '0')"
    controls.append({"table": "cost_report_2024", "name": "2024 zero/blank Number of Beds rows preserved (zero denominators)",
                     "sql": f"SELECT count(*) FROM cost_report_2024 {beds_sql}",
                     "want": q(f"SELECT count(*) FROM {src24} {beds_sql}")})
    controls.append({"table": "cost_report_2024", "name": "2024 zero/blank Net Patient Revenue rows (zero denominators)",
                     "sql": "SELECT count(*) FROM cost_report_2024 WHERE COALESCE(TRY_CAST(\"Net Patient Revenue\" AS DOUBLE), 0) = 0",
                     "want": q(f"SELECT count(*) FROM {src24} WHERE COALESCE(TRY_CAST(\"Net Patient Revenue\" AS DOUBLE), 0) = 0")})
    span_sql = ("WHERE date_diff('day', try_strptime(\"Fiscal Year Begin Date\", '%m/%d/%Y'), "
                "try_strptime(\"Fiscal Year End Date\", '%m/%d/%Y')) < 360")
    want_span = q(f"SELECT count(*) FROM {src24} {span_sql}")
    assert want_span > 0, "short-year control is vacuous: no spans parsed below 360 days"
    controls.append({"table": "cost_report_2024", "name": "2024 short-year reports (fiscal span < 360 days) preserved",
                     "sql": f"SELECT count(*) FROM cost_report_2024 {span_sql}",
                     "want": want_span})
    prov24 = next(f for f in files if f["table"] == "inpatient_provider_2024")
    srcp = f"read_csv('{dl(prov24)}', header=true, all_varchar=true)"
    controls.append({"table": "inpatient_provider_2024", "name": "2024 provider totals: total discharges conserved",
                     "sql": 'SELECT CAST(sum(TRY_CAST(Tot_Dschrgs AS BIGINT)) AS BIGINT) FROM inpatient_provider_2024',
                     "want": q(f'SELECT CAST(sum(TRY_CAST(Tot_Dschrgs AS BIGINT)) AS BIGINT) FROM {srcp}')})
    con.close()

    files.sort(key=lambda f: (f["role"], f["edition"]))
    out = {
        "dataset_id": "cms-hospital-finance",
        "frozen_utc": max(f["retrieved_utc"] for f in files),
        "catalog": "https://data.cms.gov/data.json via run-20261222-fable CMS coverage ledger; "
                   "https://data.cms.gov/provider-data/data.json (via harness fetcher, 2026-12-23)",
        "landing_cost": LANDING_COST, "landing_prov": LANDING_PROV,
        "methodology_cost": METHODOLOGY_COST, "methodology_prov": METHODOLOGY_PROV,
        "costreport_dictionary_pdf": next((f["dictionary"] for f in files if f["role"] == "cost"), None),
        "worksheet_map": wsmap,
        "n_files": len(files),
        "total_rows": sum(f["rows"] for f in files),
        "access_gaps": access_gaps,
        "controls": controls,
        "files": files,
    }
    (REPO / "plan.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"plan.json frozen: {len(files)} files, {out['total_rows']} rows, "
          f"{len(controls)} controls, gaps={[g['dataset_id'] for g in access_gaps]}")


if __name__ == "__main__":
    main()
