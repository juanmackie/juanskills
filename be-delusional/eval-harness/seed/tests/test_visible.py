"""Visible regression suite for fieldreport."""
import os
import sys
import tempfile

from fieldreport.config import MAX_READING_LEN
from fieldreport.ingest import is_known_sensor, parse_reports
from fieldreport.report import find_duplicate_reports, generate_summary_text, summary_by_site
from fieldreport.exporters.csv_export import export_by_site_csv

THREE = "\n".join(
    [
        "[2026-12-01T09:14:00] North Shed | s-101 | pressure=12.4kPa | status=nominal (pump restarted)",
        "[2026-12-01T09:15:00] north shed | s-102 | pressure=12.9kPa | status=nominal",
        "[2026-12-01T09:16:00] Pump House | s-201 | flow=3.2L/s | status=alert (seal weeping)",
        "this line is garbage",
        "",
        "[2026-12-01T09:16:00] Pump House | s-201 | flow=3.2L/s | status=alert (seal weeping)",
    ]
)


def test_parse_count_and_fields():
    records = parse_reports(THREE)
    assert len(records) == 3
    first = records[0]
    assert first["site"] == "North Shed"
    assert first["sensor"] == "s-101"
    assert first["reading"] == "pressure=12.4kPa"
    assert first["status"] == "nominal"
    assert first["note"] == "pump restarted"


def test_parse_drops_exact_duplicates():
    records = parse_reports(THREE)
    assert len(records) == len({str(sorted(r.items())) for r in records})


def test_parse_skips_malformed_lines():
    records = parse_reports(THREE)
    assert all(r["site"] and r["sensor"] for r in records)


def test_empty_input():
    assert parse_reports("") == []
    assert parse_reports("\n\n  \n") == []


def test_reading_clamped_to_config():
    long_reading = "pressure=" + "9" * 200
    line = f"[2026-12-01T09:14:00] North Shed | s-101 | {long_reading} | status=nominal"
    records = parse_reports(line)
    assert len(records[0]["reading"]) == MAX_READING_LEN


def test_summary_by_site_counts_and_alerts():
    records = parse_reports(THREE)
    sites = summary_by_site(records)
    assert sites["north shed"]["count"] == 2
    assert sites["pump house"]["count"] == 1
    assert sites["pump house"]["alerts"] == 1


def test_summary_by_site_case_insensitive():
    records = parse_reports(THREE)
    sites = summary_by_site(records)
    assert set(sites) == {"north shed", "pump house"}


def test_find_duplicates_exact_repeat():
    base = {"ts": "2026-12-01T09:16:00", "site": "Pump House", "sensor": "s-201",
            "reading": "flow=3.2L/s", "status": "alert", "note": "seal weeping"}
    records = [dict(base), dict(base, ts="2026-12-01T09:17:00")]
    dupes = find_duplicate_reports(records)
    assert len(dupes) == 1
    assert dupes[0]["sensor"] == "s-201"
    assert dupes[0]["count"] == 2


def _hand_records():
    return [
        {"ts": "2026-12-01T09:14:00", "site": "North Shed", "sensor": "s-101",
         "reading": "pressure=12.4kPa", "status": "nominal", "note": ""},
        {"ts": "2026-12-01T09:15:00", "site": "East Tank", "sensor": "s-301",
         "reading": "level=80%", "status": "nominal", "note": ""},
        {"ts": "2026-12-01T09:16:00", "site": "Pump House", "sensor": "s-201",
         "reading": "flow=3.2L/s", "status": "alert", "note": ""},
    ]


def test_csv_export_shape():
    records = _hand_records()
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    try:
        sites = export_by_site_csv(records, path)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().strip().splitlines()
        assert lines[0] == "site,count,alerts"
        assert len(lines) == 4
        assert lines[1] == "East Tank,1,0"
        assert lines[3] == "Pump House,1,1"
        assert sites == sorted(sites)
    finally:
        os.unlink(path)


def test_summary_text_mentions_sites_and_dupes():
    base = {"ts": "2026-12-01T09:16:00", "site": "Pump House", "sensor": "s-201",
            "reading": "flow=3.2L/s", "status": "alert", "note": ""}
    records = _hand_records() + [dict(base), dict(base, ts="2026-12-01T09:17:00")]
    text = generate_summary_text(records)
    assert "North Shed" in text
    assert "Repeated readings" in text


def test_is_known_sensor_exact():
    registry = ["s-101", "s-102"]
    assert is_known_sensor("s-101", registry)
    assert not is_known_sensor("s-999", registry)
