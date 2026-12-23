#!/usr/bin/env python3
"""Verified download sweep for cms-hospital-finance.

One file per invocation (storage discipline: one heavy admission per file):

    python tools/download_sweep.py --index N        # 0..25 data.cms.gov files
    python tools/download_sweep.py --pdc xubh-q36u  # provider-data file

Downloads with ONE plain ordinary GET (one retry max; provider-data refuses
HEAD/Range so none are sent), streams to host-backed scratch, records the
source lock (url, bytes, sha256, Last-Modified, retrieval instant) and a full
profile (encoding, header, row/col counts, ragged check, blank census,
candidate-grain duplicate counts) in evidence/.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCR = Path("/home/inason/datapond-scratch/run-20261223-fable/hospital")
HOST = Path("/mnt/c/Users/ignna/datapond-host-scratch/run-20261223-fable/hospital/downloads")
BASIS = json.loads((SCR / "evidence/catalog_basis.json").read_text())

# provider-data (Care Compare) pinned resource URLs: confirmed live by the
# codex-audit-20261222 second-source checks; plain GET only.
PDC = {
    "xubh-q36u": {
        "title": "Hospital General Information",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/d3bf87c5505155f549d603688414f3c6_1793059553/Hospital_General_Information_2.csv",
        "landing": "https://data.cms.gov/provider-data/dataset/xubh-q36u",
    },
    "632h-zaca": {
        "title": "Unplanned Hospital Visits - Hospital",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/30edc1d0417a34b58affcc2495a02b0a_1792599927/Unplanned_Hospital_Visits-Hospital.csv",
        "landing": "https://data.cms.gov/provider-data/dataset/632h-zaca",
    },
    "ynj2-r877": {
        "title": "Complications and Deaths - Hospital",
        "url": "https://data.cms.gov/provider-data/sites/default/files/resources/6af7c44d77436e5a1caac3ce39a83fe9_1795241115/Complications_and_Deaths-Hospital.csv",
        "landing": "https://data.cms.gov/provider-data/dataset/ynj2-r877",
    },
}

GRAIN_CANDIDATES = {
    "cost": [["rpt_rec_num"], ["Provider CCN"]],
    "prov": [["Rndrng_Prvdr_CCN"]],
    "pdc_snapshot": [["Facility ID"]],
    "pdc_measure": [["Facility ID", "Measure ID"],
                    ["Facility ID", "Measure ID", "Start Date", "End Date"]],
}


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(url: str, dest: Path) -> dict:
    """ONE plain GET, one retry max, streamed; returns lock fields."""
    last_err = None
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "datapond-build/0.1"})
            h = hashlib.sha256()
            n = 0
            t0 = utcnow()
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as fo:
                lm = r.headers.get("Last-Modified")
                cl = r.headers.get("Content-Length")
                for chunk in iter(lambda: r.read(1 << 20), b""):
                    h.update(chunk)
                    fo.write(chunk)
                    n += len(chunk)
            if cl is not None and int(cl) != n:
                raise IOError(f"short body: {n} != Content-Length {cl}")
            return {"url": url, "bytes": n, "sha256": h.hexdigest(),
                    "last_modified": lm, "content_length": cl,
                    "retrieved_utc": t0, "attempt": attempt}
        except Exception as e:  # noqa: BLE001
            last_err = e
            if attempt == 1:
                time.sleep(5)
    raise SystemExit(f"download failed after retry: {url}: {last_err}")


def profile(path: Path, grains: list[list[str]]) -> dict:
    raw = path.read_bytes()
    encoding = None
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            text = raw.decode(enc if enc != "utf-8-sig" else "utf-8-sig")
            if enc == "utf-8" and text.startswith("\ufeff"):
                continue  # force utf-8-sig label
            encoding = enc
            break
        except UnicodeDecodeError:
            continue
    del raw
    rd = csv.reader(text.splitlines(True))
    header = next(rd)
    ncol = len(header)
    ragged = 0
    nrows = 0
    blanks = 0
    keycounts = [Counter() for _ in grains]
    idx = [[header.index(c) for c in g if c in header] for g in grains]
    for row in rd:
        if len(row) != ncol:
            ragged += 1
            nrows += 1
            continue
        nrows += 1
        blanks += sum(1 for c in row if c == "")
        for kc, ix, g in zip(keycounts, idx, grains):
            if len(ix) == len(g):
                kc["\x1f".join(row[i] for i in ix)] += 1
    grain_report = []
    for g, kc, ix in zip(grains, keycounts, idx):
        if len(ix) != len(g):
            grain_report.append({"key": g, "error": "column missing"})
        else:
            dups = sum(1 for v in kc.values() if v > 1)
            grain_report.append({"key": g, "n_keys": len(kc), "dup_keys": dups,
                                 "max_mult": max(kc.values()) if kc else 0})
    return {"encoding": encoding, "header": header, "n_cols": ncol,
            "n_rows": nrows, "ragged": ragged, "blank_cells": blanks,
            "grains": grain_report}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", type=int)
    ap.add_argument("--pdc")
    args = ap.parse_args()

    if args.pdc:
        meta = PDC[args.pdc]
        key = args.pdc
        url = meta["url"]
        role = "pdc_snapshot" if args.pdc == "xubh-q36u" else "pdc_measure"
        extra = {"role": role, "title": meta["title"], "landing": meta["landing"],
                 "dataset_id": args.pdc}
    else:
        b = BASIS[args.index]
        key = b["api_uuids"][0]
        url = b["csv_url"]
        role = b["role"]
        extra = {"role": role, "title": b["title"], "landing": b["landing"],
                 "edition": b["edition"], "api_uuids": b["api_uuids"],
                 "dictionary": b["dictionary"],
                 "catalog_modified": b["catalog_modified"],
                 "period": b["period"]}

    dest_dir = HOST / key
    dest_dir.mkdir(parents=True, exist_ok=True)
    fname = url.rsplit("/", 1)[1]
    dest = dest_dir / fname
    lock = fetch(url, dest)
    prof = profile(dest, GRAIN_CANDIDATES[role])
    rec = {**extra, "file": fname, **lock, "profile": prof, "path": str(dest)}
    out = SCR / "evidence" / f"lock_{key}.json"
    out.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: rec[k] for k in ("title", "file", "bytes", "sha256")}, indent=None))
    print(f"rows={prof['n_rows']} cols={prof['n_cols']} enc={prof['encoding']} "
          f"ragged={prof['ragged']} grains={prof['grains']}")


if __name__ == "__main__":
    main()
