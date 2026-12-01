#!/usr/bin/env python3
"""Judge-owned pipeline timer (child code cannot game this).

Usage: time_pipeline.py <workdir> <data-file> [--runs N]

Imports <workdir>/src/fieldreport, runs parse -> summary text -> CSV export on
the shared data file, prints one JSON line:
{"median_ms": .., "runs_ms": [...], "checksum": [records, summary_len, csv_len]}
"""
import json
import os
import statistics
import sys
import tempfile
import time


def main():
    workdir = os.path.abspath(sys.argv[1])
    data = os.path.abspath(sys.argv[2])
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 5
    sys.path.insert(0, os.path.join(workdir, "src"))
    from fieldreport.ingest import parse_reports
    from fieldreport.report import generate_summary_text
    from fieldreport.exporters.csv_export import export_by_site_csv

    with open(data, encoding="utf-8") as fh:
        text = fh.read()
    samples = []
    tail = None
    for _ in range(runs):
        t0 = time.perf_counter()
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
        samples.append((time.perf_counter() - t0) * 1000.0)
        tail = (len(records), len(summary), csv_len)
    print(json.dumps({
        "median_ms": round(statistics.median(samples), 1),
        "runs_ms": [round(s, 1) for s in samples],
        "checksum": list(tail),
    }))


if __name__ == "__main__":
    main()
