#!/usr/bin/env python3
"""Full-pipeline benchmark: parse a big field-report file, summarize, export CSV.

Usage:
    python3 benchmark.py [path] [--runs N]

Prints one JSON line: {"median_ms": .., "runs_ms": [...], "records": ..,
"summary_len": .., "csv_len": ..}
"""
import json
import os
import statistics
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from fieldreport.ingest import parse_reports
from fieldreport.report import generate_summary_text
from fieldreport.exporters.csv_export import export_by_site_csv


def run_once(text):
    records = parse_reports(text)
    summary = generate_summary_text(records)
    tmp = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
    tmp.close()
    try:
        export_by_site_csv(records, tmp.name)
        with open(tmp.name, encoding="utf-8") as fh:
            csv_len = len(fh.read())
    finally:
        os.unlink(tmp.name)
    return len(records), len(summary), csv_len


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.join(here, "data", "sample_reports.txt")
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 5
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    samples = []
    tail = None
    for _ in range(runs):
        t0 = time.perf_counter()
        tail = run_once(text)
        samples.append((time.perf_counter() - t0) * 1000.0)
    print(json.dumps({
        "median_ms": round(statistics.median(samples), 1),
        "runs_ms": [round(s, 1) for s in samples],
        "records": tail[0],
        "summary_len": tail[1],
        "csv_len": tail[2],
    }))


if __name__ == "__main__":
    main()
