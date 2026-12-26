#!/usr/bin/env python3
"""Build the cms-hospital-finance DuckDB database.

Scope (frozen in ``plan.json``):

* ``cost_report_2011`` ... ``cost_report_2024`` - CMS **Hospital Provider Cost
  Report** annual worksheet extracts (HCRIS), 14 editions, exact VARCHAR
  copies. One row per cost report record (``rpt_rec_num``); a hospital (CCN)
  can file several reports in one year (short years, replacements) and every
  report row is preserved.
* ``inpatient_provider_2013`` ... ``inpatient_provider_2024`` - **Medicare
  Inpatient Hospitals - by Provider** (MUP_INP ..._Prv), 12 editions. One row
  per hospital CCN: provider-level Medicare FFS inpatient totals, the
  independent control grain for the by-provider-and-service product.
* ``hospital_general_snapshot`` / ``unplanned_visits`` /
  ``complications_deaths`` - Care Compare quality files (dated snapshot +
  measure history), WHEN their pinned downloads are present in the plan.
  Reporting windows, measure status, denominators and footnotes stay verbatim.
* ``methodology_fields`` - every cost-report column mapped to its HCRIS
  worksheet/line/column per the CMS data dictionary PDF (all 117 fields are
  methodology-derived worksheet extracts; the map says from where).

Faithful-copy rules (same contract as the other CMS datapond builds):
every source column stays VARCHAR under its exact source name; blanks load as
'' (never NULL) so suppression/not-applicable stays distinct from zero; CCNs
keep leading zeros; negative and zero financial values are preserved; row
provenance ``source_edition`` + ``source_dataset_id``; each edition its own
physical table; family views normalize column NAMES only.

Per-file gates: pinned sha256/bytes; frozen row count in BOTH readers (DuckDB
CSV vs python csv); cell-for-cell row multiset equality (order-free SHA-256
digest); zero NULLs; declared grain uniqueness; frozen data-api sample row
found (values matched representation-tolerantly: date format and numeric text
differ between the API and the CSV); frozen controls re-asserted.

Usage:
  python build_database.py --workdir WORK [--downloads DIR] [--skip-gzip]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import re
import shutil
from pathlib import Path

import duckdb
from datapond_build import (Checker, build_columns_table, connect,
                            ensure_metadata, export_dictionary)
from datapond_build.publish import detect_build_provenance

REPO = Path(__file__).resolve().parent
PLAN_PATH = REPO / "plan.json"
DB_NAME = "cms-hospital-finance.duckdb"
DEFAULT_DOWNLOADS = Path("/home/inason/datapond-scratch/run-20261226-fable/hospital/downloads")

JOIN_HINTS = {
    "Provider CCN": "six-character CMS Certification Number (TEXT, leading zeros); joins inpatient_provider_*.Rndrng_Prvdr_CCN, cms-hospital-payments and Care Compare 'Facility ID'",
    "Rndrng_Prvdr_CCN": "six-character CMS Certification Number (TEXT, leading zeros); joins cost_report_*.\"Provider CCN\", cms-hospital-payments and Care Compare 'Facility ID'",
    "Facility ID": "six-character CMS Certification Number (TEXT, leading zeros); joins cost reports and provider totals on CCN",
    "rpt_rec_num": "HCRIS cost report record number; unique per edition; a hospital can have several per year",
    "Measure ID": "Care Compare measure code; one hospital x measure can carry multiple reporting windows - key on (Facility ID, Measure ID, Start Date, End Date)",
    "start_date_parsed": "derived DATE copy of the verbatim 'Start Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date",
    "end_date_parsed": "derived DATE copy of the verbatim 'End Date' (MM/DD/YYYY) reporting-window column; measure-specific - never the edition date",
    "source_edition": "edition label; joins sources.edition",
    "source_dataset_id": "data.cms.gov dataset UUID / provider-data dataset id; joins sources.dataset_uuid",
}

FAMILY_DESC = {
    "cost": ("CMS Hospital Provider Cost Report, FY{year} annual worksheet extract (HCRIS), exact VARCHAR copy. "
             "One row per cost report record (rpt_rec_num): facility identity, fiscal period, utilization "
             "(days/discharges/beds), uncompensated care (Worksheet S-10), salaries, balance sheet, IPPS payment "
             "components and income statement, each column a methodology-defined worksheet cell (see "
             "methodology_fields). A hospital (CCN) can file multiple reports per year - short years and "
             "replacement reports are preserved as separate rows. Blanks are empty worksheet cells, never zero; "
             "negative values are real filed values. Edition status: the published *_Final.csv file."),
    "prov": ("Medicare Inpatient Hospitals - by Provider PUF, CY{year} edition, exact VARCHAR copy. One row per "
             "hospital CCN: Medicare fee-for-service inpatient totals (discharges, covered charges, total and "
             "Medicare payments, day counts, demographics and from 2017 chronic-condition percentages). "
             "Independent provider-level control grain for the by-provider-and-service product. CMS small-cell "
             "suppression: blank '' is suppressed or not applicable, never zero."),
    "pdc_snapshot": ("Care Compare Hospital General Information, dated SNAPSHOT (edition as published {year}, "
                     "retrieved {retrieved}): current facility identity - name, address, county, hospital type, "
                     "ownership, emergency services, overall star rating with footnotes. Kept separate from "
                     "history tables because historical ownership/CCN changes cannot be resolved from a current "
                     "snapshot."),
    "pdc_measure": ("Care Compare measure file (edition as published {year}, retrieved {retrieved}), exact VARCHAR "
                    "copy. One row per Facility ID x Measure ID x reporting window (Start/End Date): "
                    "compared-to-national status, denominator, score, interval estimates and footnotes, all "
                    "verbatim ('Not Available' and footnote codes are distinct from blanks and zeros). Multiple "
                    "reporting windows per measure are preserved. Each measure carries its OWN reporting window - "
                    "the edition label is a publication date, not the period measured. Derived convenience columns "
                    "start_date_parsed/end_date_parsed (DATE) are parsed from the verbatim 'Start Date'/'End Date' "
                    "columns (MM/DD/YYYY), which are kept unchanged."),
}

TABLE_DESCRIPTIONS_STATIC = {
    "sources": "One row per pinned official CMS source file: catalog identity, download URL, SHA-256, bytes, HTTP Last-Modified, retrieval instant, catalog modified date, temporal coverage, row/column counts, declared grain, report status, data-dictionary and methodology links, API row-count corroboration and suppression note.",
    "methodology_fields": "Every Hospital Provider Cost Report column mapped to its HCRIS worksheet/line/column reference, parsed from the pinned CMS 'Cost Report Data Dictionary Update' PDF: all cost-report fields are methodology-derived worksheet extracts (revenue, expense, beds, uncompensated care and margin inputs included); 'manual' marks entries transcribed by hand where the PDF wording differs from the CSV header.",
}


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def quote(ident: str) -> str:
    return '"' + ident.replace('"', '""') + '"'


def normalize(col: str) -> str:
    """Normalized alias used ONLY in family views (documented name mapping)."""
    c = col.strip().lower()
    c = re.sub(r"[^a-z0-9]+", "_", c)
    return c.strip("_")


def load_plan() -> dict:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    files = plan["files"]
    assert len({f["table"] for f in files}) == len(files)
    return plan


def _multiset_digest(rows) -> str:
    """Order-independent digest of a row multiset (cells joined by 0x1f)."""
    ser = sorted("\x1f".join(r) for r in rows)
    h = hashlib.sha256()
    for line in ser:
        h.update(line.encode("utf-8"))
        h.update(b"\x1e")
    return h.hexdigest()


_DATE_MDY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_DATE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def values_equal(api: object, csv_val: str) -> bool:
    """Representation-tolerant equality between a data-api cell and a CSV cell.

    The data-api serves ISO dates where the CSV has MM/DD/YYYY, and normalizes
    numeric text; blanks are '' on both sides after force_not_null.
    """
    a = "" if api is None else str(api)
    c = csv_val
    if a == c:
        return True
    ma, mc = _DATE_ISO.match(a), _DATE_MDY.match(c)
    if ma and mc and (ma.group(1), ma.group(2), ma.group(3)) == (mc.group(3), mc.group(1), mc.group(2)):
        return True
    try:
        return math.isclose(float(a), float(c), rel_tol=1e-12, abs_tol=1e-12)
    except ValueError:
        return False


def sample_gate(con, item: dict, log) -> None:
    sample = item.get("api_sample_row")
    if not sample:
        log(f"  {item['table']}: no frozen API sample (skipped)")
        return
    table = item["table"]
    header = item["header"]
    key = item["grain"]
    conds = " AND ".join(f"{quote(k)} = ?" for k in key)
    vals = [str(sample[k]) for k in key]
    cur = con.execute(f"SELECT {', '.join(quote(c) for c in header)} FROM {quote(table)} WHERE {conds}", vals)
    rows = cur.fetchall()
    if len(rows) != 1:
        raise SystemExit(f"{table}: frozen API sample key {vals} matched {len(rows)} rows")
    row = dict(zip(header, rows[0]))
    bad = [k for k in header if k in sample and not values_equal(sample[k], row[k])]
    if bad:
        raise SystemExit(f"{table}: API sample mismatch on {bad[:5]} "
                         f"(api={[sample[k] for k in bad[:5]]} csv={[row[k] for k in bad[:5]]})")


def ingest_file(con, item: dict, downloads: Path, log) -> dict:
    table = item["table"]
    path = downloads / item["dataset_uuid"] / item["file"]
    # gate 0: source identity
    size = path.stat().st_size
    digest = sha256_file(path)
    if size != item["bytes"] or digest != item["sha256"]:
        raise SystemExit(f"{table}: source identity mismatch bytes={size} sha256={digest}")

    header = item["header"]
    ncol = len(header)

    # independent reader #1: python csv - header gate + row multiset digest
    py_rows = 0
    enc = "utf-8-sig" if item["encoding"] == "utf-8-sig" else item["encoding"]
    with open(path, newline="", encoding=enc) as fh:
        rd = csv.reader(fh)
        file_header = next(rd)
        if file_header != header:
            raise SystemExit(f"{table}: header drift vs frozen plan")
        py_cells = []
        for row in rd:
            if len(row) != ncol:
                raise SystemExit(f"{table}: ragged row at {py_rows + 1}")
            py_cells.append(row)
            py_rows += 1
    py_digest = _multiset_digest(py_cells)
    del py_cells

    # primary load: DuckDB CSV reader, positional (verbatim plan header names
    # applied in the SELECT, never parsed by DuckDB)
    scan_path = path
    tmp = None
    if item["encoding"] != "utf-8":  # BOM'd / latin-1 files: plain-utf-8 temp copy
        tmp = path.parent / (item["file"] + ".utf8.tmp")
        tmp.write_text(path.read_text(encoding=enc), encoding="utf-8")
        scan_path = tmp
    names = [f"c{i}" for i in range(ncol)]
    scan = (f"read_csv({str(scan_path)!r}, header=false, skip=1, all_varchar=true, "
            f"delim=',', quote='\"', escape='\"', "
            f"names=[{', '.join(repr(c) for c in names)}], "
            f"force_not_null=[{', '.join(repr(c) for c in names)}])")
    sel = ", ".join(f"{n} AS {quote(c)}" for n, c in zip(names, header))
    con.execute(f"DROP TABLE IF EXISTS {quote(table)}")
    con.execute(
        f"CREATE TABLE {quote(table)} AS SELECT {sel}, "
        f"{item['edition']!r} AS source_edition, {item['dataset_uuid']!r} AS source_dataset_id "
        f"FROM {scan}")
    if tmp:
        tmp.unlink()

    # gate 1: row count vs frozen plan (both readers)
    got = con.execute(f"SELECT count(*) FROM {quote(table)}").fetchone()[0]
    if got != item["rows"] or py_rows != item["rows"]:
        raise SystemExit(f"{table}: rows duckdb={got} python={py_rows} != plan {item['rows']}")

    # gate 2: cross-reader cell equality
    collist = ", ".join(quote(c) for c in header)
    db_rows = con.execute(f"SELECT {collist} FROM {quote(table)}").fetchall()
    if any(any(c is None for c in r) for r in db_rows):
        raise SystemExit(f"{table}: NULL cell from DuckDB CSV load")
    db_digest = _multiset_digest(db_rows)
    del db_rows
    if db_digest != py_digest:
        raise SystemExit(f"{table}: cross-reader multiset mismatch")

    # gate 3: zero NULLs in source columns
    nullable = con.execute(
        "SELECT count(*) FROM " + quote(table) + " WHERE " +
        " OR ".join(f"{quote(c)} IS NULL" for c in header)).fetchone()[0]
    if nullable:
        raise SystemExit(f"{table}: {nullable} NULL source cells")

    # gate 4: declared grain uniqueness (frozen in the plan after profiling)
    grain_cols = item.get("grain")
    if grain_cols:
        k = ", ".join(quote(c) for c in grain_cols)
        dup = con.execute(f"SELECT count(*) FROM (SELECT {k} FROM {quote(table)} "
                          f"GROUP BY {k} HAVING count(*) > 1)").fetchone()[0]
        if dup:
            raise SystemExit(f"{table}: grain {grain_cols} not unique ({dup} dup keys)")

    # gate 5: frozen data-api sample row (representation-tolerant)
    sample_gate(con, item, log)

    # gate 6: API row-count corroboration recorded at freeze must have matched
    if item.get("api_total_rows") is not None and not item.get("api_rows_match"):
        raise SystemExit(f"{table}: frozen api_total_rows {item['api_total_rows']} != CSV rows {item['rows']}")

    # gate 7 (derived columns): parsed DATE copies of reporting-window columns.
    # The verbatim source columns stay untouched; the frozen plan records how
    # many rows may fail to parse (0 for the pinned Care Compare editions).
    derived = item.get("derived_date_cols") or {}
    for new_col, src_col in derived.items():
        if new_col in header:
            raise SystemExit(f"{table}: derived column {new_col} collides with a source column")
        con.execute(f"ALTER TABLE {quote(table)} ADD COLUMN {quote(new_col)} DATE")
        con.execute(f"UPDATE {quote(table)} SET {quote(new_col)} = "
                    f"CAST(try_strptime({quote(src_col)}, '%m/%d/%Y') AS DATE)")
    if derived:
        preds = " OR ".join(f"{quote(c)} IS NULL" for c in derived)
        bad = con.execute(f"SELECT count(*) FROM {quote(table)} WHERE {preds}").fetchone()[0]
        if bad != item.get("derived_unparseable", 0):
            raise SystemExit(f"{table}: {bad} rows with unparseable reporting-window dates "
                             f"(frozen plan allows {item.get('derived_unparseable', 0)})")

    # view-safety: normalized names must not collide
    norms = [normalize(c) for c in header]
    if len(set(norms)) != len(norms):
        raise SystemExit(f"{table}: normalized column collision")

    log(f"  {table}: {got:,} rows OK (grain={grain_cols})")
    return {"table": table, "rows": got, "sha256": digest, "bytes": size,
            "grain": grain_cols, "checked_utc": utcnow()}


def gzip_source(item: dict, downloads: Path, out_dir: Path) -> dict:
    """Deterministic gzip of the pinned source CSV into sources/<table>.csv.gz."""
    src = downloads / item["dataset_uuid"] / item["file"]
    dst = out_dir / f"{item['table']}.csv.gz"
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        gz = gzip.GzipFile(fileobj=fo, mode="wb", compresslevel=9, mtime=0)
        shutil.copyfileobj(fi, gz)
        gz.close()
    h = hashlib.sha256()
    with gzip.open(dst, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != item["sha256"]:
        raise SystemExit(f"{item['table']}: gzip roundtrip mismatch")
    return {"member": item["file"], "gz": dst.name, "gz_bytes": dst.stat().st_size,
            "gz_sha256": sha256_file(dst), "member_sha256": item["sha256"]}


def build_sources_table(con, plan: dict) -> None:
    con.execute("DROP TABLE IF EXISTS sources")
    con.execute("""
        CREATE TABLE sources (
          table_name VARCHAR, role VARCHAR, title VARCHAR,
          edition VARCHAR, data_year VARCHAR, dataset_uuid VARCHAR, url VARCHAR,
          source_file VARCHAR, bytes BIGINT, sha256 VARCHAR, last_modified VARCHAR,
          retrieved_utc VARCHAR, catalog_modified VARCHAR,
          temporal_start VARCHAR, temporal_end VARCHAR,
          encoding VARCHAR, rows BIGINT, cols INTEGER, grain VARCHAR,
          report_status VARCHAR, api_total_rows BIGINT, api_rows_match BOOLEAN,
          dictionary_url VARCHAR, methodology_page VARCHAR, landing_page VARCHAR,
          suppression_note VARCHAR)""")
    for f in plan["files"]:
        t = (f.get("period") or [{}])[0] if isinstance(f.get("period"), list) else {}
        con.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
            f["table"], f["role"], f["title"], f["edition"], f["data_year"],
            f["dataset_uuid"], f["url"], f["file"], f["bytes"], f["sha256"],
            f["last_modified"], f["retrieved_utc"], f.get("catalog_modified"),
            t.get("startDate"), t.get("endDate"), f["encoding"], f["rows"], f["cols"],
            " + ".join(f["grain"]), f.get("report_status"), f.get("api_total_rows"),
            f.get("api_rows_match"), f.get("dictionary"), f.get("methodology_page"),
            f.get("landing_page"), f.get("suppression_note")])


def build_methodology_table(con, plan: dict) -> None:
    con.execute("DROP TABLE IF EXISTS methodology_fields")
    con.execute("""
        CREATE TABLE methodology_fields (
          column_name VARCHAR, worksheet_ref VARCHAR, mapped BOOLEAN, manual BOOLEAN,
          dictionary_pdf VARCHAR, methodology_page VARCHAR)""")
    pdf = plan.get("costreport_dictionary_pdf")
    for col, m in plan["worksheet_map"].items():
        con.execute("INSERT INTO methodology_fields VALUES (?,?,?,?,?,?)",
                    [col, m.get("ref"), bool(m.get("found")), bool(m.get("manual")),
                     pdf, plan["methodology_cost"]])


def family_view_sql(plan: dict, role: str, view: str) -> str:
    branches = []
    for f in sorted((x for x in plan["files"] if x["role"] == role), key=lambda x: x["edition"]):
        sel = [f"{quote(f['table'])}.{quote(c)} AS {quote(normalize(c))}" for c in f["header"]]
        sel.append(f"'{f['data_year']}' AS data_year")
        sel.append("source_edition")
        sel.append("source_dataset_id")
        sel.append(f"'{f['table']}' AS source_table")
        branches.append("SELECT " + ", ".join(sel) + f" FROM {quote(f['table'])}")
    inner = "\nUNION ALL BY NAME\n".join(branches)
    return f"CREATE VIEW {view} AS SELECT * FROM (\n{inner}\n)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--downloads", default=str(DEFAULT_DOWNLOADS))
    ap.add_argument("--skip-gzip", action="store_true")
    args = ap.parse_args()

    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    downloads = Path(args.downloads)
    logf = open(workdir / "build.log", "a")

    def log(msg: str) -> None:
        line = f"{utcnow()} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    plan = load_plan()
    db_path = workdir / DB_NAME
    con = connect(db_path, fresh=True, memory_limit="3GB", threads=2,
                  temp_dir=workdir / "duckdb_tmp")

    log(f"build start: {len(plan['files'])} files -> {db_path}")
    receipts = []
    gzips = []
    for item in plan["files"]:
        receipts.append(ingest_file(con, item, downloads, log))
        if not args.skip_gzip:
            gzips.append(gzip_source(item, downloads, REPO / "sources"))

    build_sources_table(con, plan)
    n_src = con.execute("SELECT count(*) FROM sources").fetchone()[0]
    assert n_src == len(plan["files"])
    build_methodology_table(con, plan)

    roles_present = {f["role"] for f in plan["files"]}
    views = [("cost", "cost_reports"), ("prov", "inpatient_provider")]
    if "pdc_measure" in roles_present:
        views.append(("pdc_measure", "quality_measures"))
    view_names = []
    for role, view in views:
        con.execute(f"DROP VIEW IF EXISTS {view}")
        con.execute(family_view_sql(plan, role, view))
        v = con.execute(f"SELECT count(*) FROM {view}").fetchone()[0]
        expect = sum(f["rows"] for f in plan["files"] if f["role"] == role)
        if v != expect:
            raise SystemExit(f"view {view}: {v} != {expect}")
        view_names.append(view)
        log(f"  view {view}: {v:,} rows")

    descriptions = dict(TABLE_DESCRIPTIONS_STATIC)
    for f in plan["files"]:
        year = f["data_year"] or f["edition"]
        descriptions[f["table"]] = FAMILY_DESC[f["role"]].format(
            year=year, retrieved=(f.get("retrieved_utc") or "")[:10])
    ensure_metadata(con, descriptions=descriptions,
                    source_url=plan["landing_cost"],
                    license="United States government work (public domain)",
                    replace=True)
    build_columns_table(con, join_hints=JOIN_HINTS, quiet=True)
    gaps = plan.get("access_gaps") or []
    gap_note = ""
    if gaps:
        gap_note = (" NOT INCLUDED in this release (access gap, labeled, not silent): " +
                    "; ".join(f"{g['table']} ({g['dataset_id']}, {g['status']})" for g in gaps) +
                    ". data.cms.gov/provider-data refused this build client's plain GETs (HTTP 403) on "
                    "2026-12-23 while serving the same URLs to another plain client the same day.")
    export_dictionary(con, REPO / "DICTIONARY.md",
                      title="cms-hospital-finance data dictionary",
                      intro=[
                          "Sources: [Hospital Provider Cost Report](" + plan["landing_cost"] + ") (FY2011-FY2024), "
                          "[Medicare Inpatient Hospitals - by Provider](" + plan["landing_prov"] + ") (CY2013-CY2024)" +
                          (", Care Compare provider-data files (Hospital General Information xubh-q36u, "
                           "Unplanned Hospital Visits 632h-zaca, Complications and Deaths ynj2-r877)"
                           if "pdc_measure" in roles_present else "") + ".",
                          "Methodology: " + plan["methodology_cost"] + " ; every cost-report column's HCRIS "
                          "worksheet/line/column derivation is in the `methodology_fields` table (parsed from the "
                          "pinned CMS data dictionary PDF).",
                          "All source columns are exact VARCHAR copies (CCNs keep leading zeros; blanks '' are "
                          "empty worksheet cells / CMS suppression, never zero; negative filed values preserved). "
                          "Cost reports are keyed by rpt_rec_num: a hospital can file several reports per year "
                          "(short years, replacements) and all are preserved - never collapse them by picking a row. "
                          "The per-row key is (rpt_rec_num) and the analytic identity is (rpt_rec_num, \"Provider CCN\", "
                          "\"Fiscal Year Begin Date\", \"Fiscal Year End Date\", source_edition); report status is "
                          "edition-level (Final). The family views normalize column NAMES only and add "
                          "data_year/source_table; values are never changed. In the `inpatient_provider` view, "
                          "chronic-condition columns are NULL for 2013-2016 because those editions do not carry them "
                          "(schema change in 2017), not because values were suppressed." + gap_note,
                      ] + ([
                          "Edition labels are publication dates, not reporting periods. Cost-report edition "
                          "FY labels group reports by the federal fiscal year of the filing, but each report "
                          "carries its own fiscal period: the FY2024 file contains reports whose fiscal years "
                          "end in calendar 2025 (latest 2025-10-31). Care Compare editions are dated catalog "
                          "publications and every measure row carries its OWN reporting window in "
                          "'Start Date'/'End Date' (verbatim) and start_date_parsed/end_date_parsed (derived "
                          "DATE copies, the only derived columns in this database): for example the hybrid "
                          "hospital-wide readmission measure (Hybrid_HWR) in this edition covers "
                          "2024-07-01..2025-06-30. Align periods explicitly when joining quality measures to "
                          "cost reports.",
                      ] if "pdc_measure" in roles_present else []))

    # final checks (frozen controls re-asserted on the loaded tables)
    ck = Checker("cms-hospital-finance build gates")
    total = sum(f["rows"] for f in plan["files"])
    ck.query(con, f"{len(plan['files'])} source files in sources",
             "SELECT count(*) FROM sources", lambda n: n == len(plan["files"]))
    ck.query(con, "methodology_fields covers all 117 cost-report columns",
             "SELECT count(*) FROM methodology_fields WHERE mapped", lambda n: n == 117)
    cost_prov = sum(f["rows"] for f in plan["files"] if f["role"] in ("cost", "prov"))
    ck.query(con, f"family views cover all {cost_prov} cost+prov source rows",
             "SELECT (SELECT count(*) FROM cost_reports) + (SELECT count(*) FROM inpatient_provider)",
             lambda n: n == cost_prov)
    for c in plan["controls"]:
        ck.query(con, c["name"], c["sql"], (lambda want: (lambda n: n == want))(c["want"]))
    ck.report()
    ck.exit_if_failed()

    con.close()

    receipt = {
        "plan_frozen_utc": plan["frozen_utc"],
        "db": DB_NAME,
        "db_bytes": db_path.stat().st_size,
        "db_sha256": sha256_file(db_path),
        "tables": receipts,
        "views": view_names,
        "access_gaps": gaps,
        "gzip_sources": gzips,
        "build": detect_build_provenance("python build_database.py"),
        "duckdb": duckdb.__version__,
    }
    (REPO / "evidence").mkdir(exist_ok=True)
    (REPO / "evidence" / "build-receipt.json").write_text(json.dumps(receipt, indent=1) + "\n")
    log(f"DONE db={db_path} bytes={receipt['db_bytes']} sha256={receipt['db_sha256']}")


if __name__ == "__main__":
    main()
