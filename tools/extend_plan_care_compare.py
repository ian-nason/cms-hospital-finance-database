#!/usr/bin/env python3
"""Extend plan.json with the three Care Compare (provider-data) files
(run-20261226-fable).

The run-20261223 release shipped without them because data.cms.gov/provider-data
answered HTTP 403 to that build client's plain GETs (labeled access gap in
plan["access_gaps"]). On 2026-12-26 the same three official distribution URLs
served complete CSVs to this client's plain ordinary GETs (HTTP 200), the
provider-data metastore served dataset metadata, the catalog's current
distribution downloadURL for each dataset equals the pinned URL, and the fresh
bytes are identical to the independently recovered copies in
codex-audit-20261223/care-compare-checks.json. This tool:

* verifies each downloaded file against its pinned sha256/bytes/header/rows,
* profiles grain candidates and date parseability with two readers,
* appends the three file entries (roles pdc_snapshot / pdc_measure),
* clears plan["access_gaps"],
* freezes additional Care Compare controls (re-asserted by build_database.py).

The 26 existing file entries, the worksheet map and the existing controls are
left byte-identical.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
DOWNLOADS = Path("/home/inason/datapond-scratch/run-20261226-fable/hospital/downloads")
RETRIEVED_UTC = "2026-12-26T17:26:01Z"  # plain GETs, this client, HTTP 200

SUPPRESSION = {
    "pdc_snapshot": ("Current Care Compare snapshot; 'Not Available' and footnote codes are preserved "
                     "verbatim and are distinct from blanks and zeros."),
    "pdc_measure": ("Care Compare measure file: Score/Denominator carry 'Not Available' with footnote "
                    "codes where suppressed or not reported; preserved verbatim, never zero."),
}

# Pinned identities: from codex-audit-20261223/care-compare-checks.json, and
# independently re-downloaded + byte-compared on 2026-12-26 (identical).
FILES = [
    {
        "dataset_id": "xubh-q36u", "table": "hospital_general_snapshot", "role": "pdc_snapshot",
        "title": "Hospital General Information",
        "file": "Hospital_General_Information_2.csv",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/d3bf87c5505155f549d603688414f3c6_1793059553/Hospital_General_Information_2.csv",
        "sha256": "ff2a82a7149975fb86348e7f901aa3bcd9f3701e8b0ecd0ab34702df193ff559",
        "bytes": 1461350, "rows": 5435,
        "last_modified": "Tue, 27 Oct 2026 00:10:57 GMT",
        "catalog_modified": "2026-10-26", "catalog_released": "2026-11-12",
        "grain": ["Facility ID"],
        "grain_candidates": [["Facility ID"]],
    },
    {
        "dataset_id": "632h-zaca", "table": "unplanned_visits", "role": "pdc_measure",
        "title": "Unplanned Hospital Visits - Hospital",
        "file": "Unplanned_Hospital_Visits-Hospital.csv",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/30edc1d0417a34b58affcc2495a02b0a_1792599927/Unplanned_Hospital_Visits-Hospital.csv",
        "sha256": "c89470bb1fa175dbe4765c4f61609cc02d14bf321006eb2408886a8173b029d7",
        "bytes": 18761989, "rows": 67018,
        "last_modified": "Wed, 21 Oct 2026 16:43:21 GMT",
        "catalog_modified": "2026-10-20", "catalog_released": "2026-11-12",
        "grain": ["Facility ID", "Measure ID", "Start Date", "End Date"],
        "grain_candidates": [["Facility ID", "Measure ID", "Start Date", "End Date"],
                             ["Facility ID", "Measure ID"]],
        "derived_date_cols": {"start_date_parsed": "Start Date", "end_date_parsed": "End Date"},
    },
    {
        "dataset_id": "ynj2-r877", "table": "complications_deaths", "role": "pdc_measure",
        "title": "Complications and Deaths - Hospital",
        "file": "Complications_and_Deaths-Hospital.csv",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/6af7c44d77436e5a1caac3ce39a83fe9_1795241115/Complications_and_Deaths-Hospital.csv",
        "sha256": "bef8b0df0727a0760529fd3a0c4d5b32e6f1fe2b1e7953e36b322a33762f35e0",
        "bytes": 22645481, "rows": 95740,
        "last_modified": "Sat, 21 Nov 2026 06:05:23 GMT",
        "catalog_modified": "2026-11-20", "catalog_released": "2026-12-07",
        "grain": ["Facility ID", "Measure ID", "Start Date", "End Date"],
        "grain_candidates": [["Facility ID", "Measure ID", "Start Date", "End Date"],
                             ["Facility ID", "Measure ID"]],
        "derived_date_cols": {"start_date_parsed": "Start Date", "end_date_parsed": "End Date"},
    },
]


def profile(path: Path, spec: dict, con) -> dict:
    data = path.read_bytes()
    assert len(data) == spec["bytes"], (spec["table"], len(data))
    assert hashlib.sha256(data).hexdigest() == spec["sha256"], spec["table"]
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        n = 0
        for row in rd:
            assert len(row) == len(header), (spec["table"], n)
            n += 1
    assert n == spec["rows"], (spec["table"], n)
    scan = f"read_csv('{path}', header=true, all_varchar=true)"
    dk = con.execute(f"SELECT count(*) FROM {scan}").fetchone()[0]
    assert dk == n, (spec["table"], dk, "duckdb row count disagrees with python csv")
    grains = []
    for key in spec["grain_candidates"]:
        cols = ", ".join('"' + c.replace('"', '""') + '"' for c in key)
        n_keys, max_mult = con.execute(
            f"SELECT count(*), max(n) FROM (SELECT {cols}, count(*) n FROM {scan} GROUP BY {cols})").fetchone()
        grains.append({"key": key, "n_keys": n_keys, "dup_keys": n - n_keys if n_keys < n else 0,
                       "max_mult": max_mult})
    for g in grains:
        if g["key"] == spec["grain"]:
            assert g["dup_keys"] == 0, (spec["table"], g)
    unparseable = None
    if spec.get("derived_date_cols"):
        unparseable = con.execute(
            f"SELECT count(*) FROM {scan} WHERE try_strptime(\"Start Date\", '%m/%d/%Y') IS NULL "
            f"OR try_strptime(\"End Date\", '%m/%d/%Y') IS NULL").fetchone()[0]
    return {"header": header, "rows": n, "cols": len(header), "grains": grains,
            "unparseable_dates": unparseable}


def main() -> None:
    plan = json.loads((REPO / "plan.json").read_text(encoding="utf-8"))
    existing = {f["table"] for f in plan["files"]}
    assert len(plan["files"]) == 26, "expected the 26-file plan from run-20261223"
    con = duckdb.connect()
    new_entries = []
    controls = list(plan["controls"])
    for spec in FILES:
        assert spec["table"] not in existing, spec["table"]
        path = DOWNLOADS / spec["dataset_id"] / spec["file"]
        p = profile(path, spec, con)
        if spec.get("derived_date_cols") is not None:
            assert p["unparseable_dates"] == 0, (spec["table"], p["unparseable_dates"])
        new_entries.append({
            "role": spec["role"], "title": spec["title"],
            "edition": spec["catalog_modified"],  # catalog edition label, not a reporting window
            "data_year": None, "table": spec["table"],
            "dataset_uuid": spec["dataset_id"], "api_uuids": [],
            "url": spec["url"], "file": spec["file"], "bytes": spec["bytes"],
            "sha256": spec["sha256"], "last_modified": spec["last_modified"],
            "retrieved_utc": RETRIEVED_UTC,
            "catalog_modified": spec["catalog_modified"],
            "catalog_released": spec["catalog_released"],
            "period": None,
            "encoding": "utf-8", "rows": p["rows"], "cols": p["cols"],
            "header": p["header"], "grain": spec["grain"],
            "grain_stats": p["grains"], "report_status": None,
            "api_total_rows": None, "api_rows_match": None,
            "api_sample_row": None, "dictionary": None,
            "derived_date_cols": spec.get("derived_date_cols"),
            "derived_unparseable": p["unparseable_dates"],
            "landing_page": f"https://data.cms.gov/provider-data/dataset/{spec['dataset_id']}",
            "methodology_page": "https://qualitynet.cms.gov/",
            "suppression_note": SUPPRESSION[spec["role"]],
        })

    # ---- frozen Care Compare controls (computed from the pinned raws here,
    #      re-asserted by build_database.py against the loaded tables)
    def want(sql_raw: str) -> int:
        return con.execute(sql_raw).fetchone()[0]

    scan = {s["table"]: f"read_csv('{DOWNLOADS / s['dataset_id'] / s['file']}', header=true, all_varchar=true)"
            for s in FILES}
    cc_controls = [
        ("hospital_general_snapshot", "snapshot: one row per CCN (distinct Facility ID = rows)",
         'SELECT count(DISTINCT "Facility ID") FROM {t}'),
        ("unplanned_visits", "unplanned visits: one row per Facility ID x Measure ID this edition",
         'SELECT count(*) FROM (SELECT "Facility ID", "Measure ID" FROM {t} GROUP BY 1, 2)'),
        ("unplanned_visits", "unplanned visits: 14 distinct measures",
         'SELECT count(DISTINCT "Measure ID") FROM {t}'),
        ("unplanned_visits", "Hybrid_HWR rows (one per facility)",
         'SELECT count(*) FROM {t} WHERE "Measure ID" = \'Hybrid_HWR\''),
        ("unplanned_visits", "Hybrid_HWR numeric scores",
         'SELECT count(*) FROM {t} WHERE "Measure ID" = \'Hybrid_HWR\' AND TRY_CAST(Score AS DOUBLE) IS NOT NULL'),
        ("unplanned_visits", "Hybrid_HWR single reporting window this edition",
         'SELECT count(DISTINCT "Start Date" || \'..\' || "End Date") FROM {t} WHERE "Measure ID" = \'Hybrid_HWR\''),
        ("unplanned_visits", "all reporting-window dates parse as MM/DD/YYYY (0 failures)",
         "SELECT count(*) FROM {t} WHERE try_strptime(\"Start Date\", '%m/%d/%Y') IS NULL "
         "OR try_strptime(\"End Date\", '%m/%d/%Y') IS NULL"),
        ("complications_deaths", "complications/deaths: 20 distinct measures",
         'SELECT count(DISTINCT "Measure ID") FROM {t}'),
        ("complications_deaths", "complications/deaths: one row per Facility ID x Measure ID this edition",
         'SELECT count(*) FROM (SELECT "Facility ID", "Measure ID" FROM {t} GROUP BY 1, 2)'),
        ("complications_deaths", "Hybrid_HWM numeric scores",
         'SELECT count(*) FROM {t} WHERE "Measure ID" = \'Hybrid_HWM\' AND TRY_CAST(Score AS DOUBLE) IS NOT NULL'),
        ("complications_deaths", "all reporting-window dates parse as MM/DD/YYYY (0 failures)",
         "SELECT count(*) FROM {t} WHERE try_strptime(\"Start Date\", '%m/%d/%Y') IS NULL "
         "OR try_strptime(\"End Date\", '%m/%d/%Y') IS NULL"),
    ]
    for table, name, sql_tpl in cc_controls:
        controls.append({"table": table, "name": name,
                         "sql": sql_tpl.format(t=table),
                         "want": want(sql_tpl.format(t=scan[table]))})
    con.close()

    plan["files"] = plan["files"] + new_entries
    plan["files"].sort(key=lambda f: (f["role"], f["edition"]))
    plan["access_gaps"] = []
    plan["controls"] = controls
    plan["n_files"] = len(plan["files"])
    plan["total_rows"] = sum(f["rows"] for f in plan["files"])
    plan["frozen_utc"] = max(f["retrieved_utc"] for f in plan["files"])
    plan["catalog"] = (plan["catalog"] +
                       "; https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/"
                       "{xubh-q36u,632h-zaca,ynj2-r877} (this client, HTTP 200, 2026-12-26)")
    (REPO / "plan.json").write_text(json.dumps(plan, indent=1) + "\n", encoding="utf-8")
    print(f"plan.json extended: {plan['n_files']} files, {plan['total_rows']} rows, "
          f"{len(controls)} controls, access_gaps={plan['access_gaps']}")


if __name__ == "__main__":
    main()
