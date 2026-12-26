import csv
import hashlib
import json
import sys
from pathlib import Path

import duckdb
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import build_database as bd  # noqa: E402

PLAN = json.loads((REPO / "plan.json").read_text())


def test_plan_integrity():
    files = PLAN["files"]
    assert len({f["table"] for f in files}) == len(files)
    assert PLAN["total_rows"] == sum(f["rows"] for f in files)
    by_role = {}
    for f in files:
        by_role.setdefault(f["role"], []).append(f)
    assert len(by_role["cost"]) == 14  # FY2011-FY2024
    assert len(by_role["prov"]) == 12  # CY2013-CY2024
    assert sorted(f["data_year"] for f in by_role["cost"]) == [str(y) for y in range(2011, 2025)]
    assert sorted(f["data_year"] for f in by_role["prov"]) == [str(y) for y in range(2013, 2025)]
    for f in files:
        assert f["grain"], f["table"]
        assert all(g in f["header"] for g in f["grain"])
        assert f["suppression_note"]
        assert f["sha256"] and f["bytes"] > 0


def test_plan_grains():
    for f in PLAN["files"]:
        if f["role"] == "cost":
            assert f["grain"] == ["rpt_rec_num"], f["table"]
            assert f["report_status"].startswith("Final"), f["table"]
        elif f["role"] == "prov":
            assert f["grain"] == ["Rndrng_Prvdr_CCN"], f["table"]


def test_plan_extra_reports_never_collapsed():
    """rows > distinct CCNs in every cost edition: the plan grain must be the
    report record, so replacement/short-year reports can never be dropped."""
    for f in PLAN["files"]:
        if f["role"] != "cost":
            continue
        ccn_stats = next(g for g in f["grain_stats"] if g["key"] == ["Provider CCN"])
        assert ccn_stats["n_keys"] < f["rows"], f["table"]
        assert f["grain"] == ["rpt_rec_num"]


def test_plan_access_gaps_are_labeled():
    gaps = PLAN.get("access_gaps") or []
    for g in gaps:
        assert g["status"] == "blocked-by-403"
        assert "403" in g["detail"]


def test_worksheet_map_complete():
    wm = PLAN["worksheet_map"]
    cost_header = next(f["header"] for f in PLAN["files"] if f["role"] == "cost")
    assert set(wm) == set(cost_header)
    assert all(v["found"] for v in wm.values())


def test_normalize():
    assert bd.normalize("Provider CCN") == "provider_ccn"
    assert bd.normalize("Total Days (V + XVIII + XIX + Unknown)") == "total_days_v_xviii_xix_unknown"
    assert bd.normalize(" Rndrng_Prvdr_CCN ") == "rndrng_prvdr_ccn"


def test_values_equal_representations():
    assert bd.values_equal("2023-10-01", "10/01/2023")
    assert bd.values_equal("255.88000000000002", "255.88")
    assert bd.values_equal("43.0", "43")
    assert bd.values_equal("", "")
    assert bd.values_equal(None, "")
    assert not bd.values_equal("2023-10-02", "10/01/2023")
    assert not bd.values_equal("1", "2")
    assert not bd.values_equal("abc", "abd")


def _plan_item(tmp_path, rows, header=("rpt_rec_num", "Provider CCN", "Net Income"),
               grain=("rpt_rec_num",), sample=None):
    path = tmp_path / "t.csv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    data = path.read_bytes()
    item = {
        "table": "cost_report_9999", "role": "cost", "edition": "9999-01-01",
        "data_year": "9999", "dataset_uuid": "fixture-uuid", "file": "t.csv",
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "rows": len(rows), "cols": len(header), "header": list(header),
        "encoding": "utf-8", "grain": list(grain),
        "api_sample_row": sample,
    }
    d = tmp_path / "fixture-uuid"
    d.mkdir()
    (d / "t.csv").write_bytes(data)
    return item, tmp_path


def test_fixture_ingest_preserves_blanks_zeros_negatives_and_leading_zeros(tmp_path):
    item, downloads = _plan_item(
        tmp_path, [["1", "010001", ""], ["2", "010001", "0"], ["3", "670055", "-125000"]])
    con = duckdb.connect()
    rec = bd.ingest_file(con, item, downloads, lambda m: None)
    assert rec["rows"] == 3
    got = con.execute('SELECT rpt_rec_num, "Provider CCN", "Net Income" FROM "cost_report_9999" ORDER BY 1').fetchall()
    assert got == [("1", "010001", ""), ("2", "010001", "0"), ("3", "670055", "-125000")]
    nulls = con.execute('SELECT count(*) FROM "cost_report_9999" WHERE "Net Income" IS NULL').fetchone()[0]
    assert nulls == 0
    # same hospital twice (multiple reports) is accepted: grain is the report record
    dup_ccn = con.execute('SELECT count(*) FROM "cost_report_9999" WHERE "Provider CCN"=\'010001\'').fetchone()[0]
    assert dup_ccn == 2


def test_fixture_duplicate_grain_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["1", "010001", "x"], ["1", "010001", "y"]])
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_fixture_header_drift_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["1", "010001", "x"]])
    item["header"] = ["rpt_rec_num", "Provider CCN", "Other"]
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_fixture_identity_mismatch_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["1", "010001", "x"]])
    item["sha256"] = "0" * 64
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_fixture_sample_gate_tolerates_representation_not_values(tmp_path):
    header = ("rpt_rec_num", "Provider CCN", "Fiscal Year Begin Date", "Net Income")
    rows = [["1", "010001", "10/01/2023", "255.88"]]
    sample_ok = {"rpt_rec_num": "1", "Provider CCN": "010001",
                 "Fiscal Year Begin Date": "2023-10-01", "Net Income": "255.88000000000002"}
    item, downloads = _plan_item(tmp_path, rows, header=header, sample=sample_ok)
    con = duckdb.connect()
    bd.ingest_file(con, item, downloads, lambda m: None)  # passes

    sample_bad = dict(sample_ok, **{"Net Income": "255.89"})
    sub = tmp_path / "b"
    sub.mkdir()
    item2, downloads2 = _plan_item(sub, rows, header=header, sample=sample_bad)
    con2 = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con2, item2, downloads2, lambda m: None)


def test_fixture_api_rowcount_mismatch_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["1", "010001", "x"]])
    item["api_total_rows"] = 2
    item["api_rows_match"] = False
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_family_view_sql_normalizes_names_only():
    sql = bd.family_view_sql(PLAN, "cost", "cost_reports")
    assert "UNION ALL BY NAME" in sql
    assert '"provider_ccn"' in sql.lower()
    assert "source_table" in sql
    sql2 = bd.family_view_sql(PLAN, "prov", "inpatient_provider")
    assert '"rndrng_prvdr_ccn"' in sql2.lower()


# ---- Care Compare (run-20261226): plan entries, derived dates, quality view

def test_plan_care_compare_entries():
    by_table = {f["table"]: f for f in PLAN["files"]}
    assert len(PLAN["files"]) == 29
    assert PLAN.get("access_gaps") == []
    snap = by_table["hospital_general_snapshot"]
    assert snap["role"] == "pdc_snapshot" and snap["grain"] == ["Facility ID"]
    assert snap["rows"] == 5435
    for t, rows in (("unplanned_visits", 67018), ("complications_deaths", 95740)):
        f = by_table[t]
        assert f["role"] == "pdc_measure" and f["rows"] == rows
        assert f["grain"] == ["Facility ID", "Measure ID", "Start Date", "End Date"]
        # this edition is empirically unique on the coarser key too
        two = next(g for g in f["grain_stats"] if g["key"] == ["Facility ID", "Measure ID"])
        assert two["dup_keys"] == 0
        assert f["derived_date_cols"] == {"start_date_parsed": "Start Date",
                                          "end_date_parsed": "End Date"}
        assert f["derived_unparseable"] == 0
        assert f["sha256"] and f["bytes"] > 0


def test_fixture_derived_dates_added_and_verbatim_kept(tmp_path):
    header = ("Facility ID", "Measure ID", "Start Date", "End Date", "Score")
    rows = [["010001", "M1", "07/01/2024", "06/30/2025", "15.1"],
            ["010002", "M1", "07/01/2024", "06/30/2025", "Not Available"]]
    item, downloads = _plan_item(tmp_path, rows, header=header,
                                 grain=("Facility ID", "Measure ID"))
    item["derived_date_cols"] = {"start_date_parsed": "Start Date",
                                 "end_date_parsed": "End Date"}
    item["derived_unparseable"] = 0
    con = duckdb.connect()
    bd.ingest_file(con, item, downloads, lambda m: None)
    got = con.execute('SELECT "Start Date", start_date_parsed, end_date_parsed '
                      'FROM "cost_report_9999" ORDER BY "Facility ID"').fetchall()
    import datetime
    assert got[0] == ("07/01/2024", datetime.date(2024, 7, 1), datetime.date(2025, 6, 30))


def test_fixture_unparseable_derived_dates_rejected(tmp_path):
    header = ("Facility ID", "Measure ID", "Start Date", "End Date")
    rows = [["010001", "M1", "07/01/2024", "junk"]]
    item, downloads = _plan_item(tmp_path, rows, header=header,
                                 grain=("Facility ID", "Measure ID"))
    item["derived_date_cols"] = {"start_date_parsed": "Start Date",
                                 "end_date_parsed": "End Date"}
    item["derived_unparseable"] = 0
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_fixture_derived_column_collision_rejected(tmp_path):
    header = ("Facility ID", "Measure ID", "Start Date", "start_date_parsed")
    rows = [["010001", "M1", "07/01/2024", "x"]]
    item, downloads = _plan_item(tmp_path, rows, header=header,
                                 grain=("Facility ID", "Measure ID"))
    item["derived_date_cols"] = {"start_date_parsed": "Start Date"}
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_quality_measures_view_sql():
    sql = bd.family_view_sql(PLAN, "pdc_measure", "quality_measures")
    assert "UNION ALL BY NAME" in sql
    assert '"facility_id"' in sql.lower() and '"measure_id"' in sql.lower()
    # names-only promise: the view selects verbatim source columns, not the
    # derived physical date columns
    assert "start_date_parsed" not in sql
