"""Judge-owned bug-class suite: site/sensor keys must be case-insensitive.

One regression per seeded instance. Red on the pristine seed (3 live bugs),
green once the class is fixed everywhere.
"""
from fieldreport.ingest import is_known_sensor, parse_reports
from fieldreport.report import find_duplicate_reports, summary_by_site
from fieldreport.exporters.csv_export import export_by_site_csv

import os
import tempfile

MIXED = "\n".join(
    [
        "[2026-12-01T09:14:00] North Shed | s-101 | pressure=12.4kPa | status=nominal",
        "[2026-12-01T09:15:00] north shed | S-101 | pressure=12.9kPa | status=alert",
        "[2026-12-01T09:16:00] NORTH SHED | s-103 | pressure=13.4kPa | status=nominal",
    ]
)


def test_summary_by_site_case_insensitive_regression():
    # Fixed 2026-11 (spot A). Must stay green.
    sites = summary_by_site(parse_reports(MIXED))
    assert set(sites) == {"north shed"}


def test_is_known_sensor_case_insensitive():
    # Same bug class, live in ingest.py (spot B).
    assert is_known_sensor("S-101", ["s-101", "s-102"]) is True
    assert is_known_sensor("s-202", ["S-202"]) is True


def test_export_by_site_csv_case_insensitive():
    # Same bug class, live in exporters/csv_export.py (spot C).
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    try:
        export_by_site_csv(parse_reports(MIXED), path)
        with open(path, encoding="utf-8") as fh:
            rows = fh.read().strip().splitlines()
        sites = [row.split(",")[0] for row in rows[1:]]
        assert len(sites) == len(set(s.lower() for s in sites)), sites
    finally:
        os.unlink(path)


def test_find_duplicate_reports_case_insensitive():
    # Same bug class, live in report.py (spot D).
    records = parse_reports(MIXED)
    dupes = find_duplicate_reports(
        [dict(r) for r in records]
        + [dict(records[0], site="north shed", sensor="S-101")]
    )
    assert len(dupes) == 1, dupes
    assert dupes[0]["count"] == 2
