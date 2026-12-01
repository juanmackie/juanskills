"""Judge-owned behavior-preservation suite. Green on the pristine seed."""
import os
import tempfile

from fieldreport.config import MAX_NOTE_LEN, SUMMARY_TOP_SITES
from fieldreport.ingest import parse_reports
from fieldreport.report import generate_summary_text, summary_by_site
from fieldreport.exporters.csv_export import export_by_site_csv

SPICY = "\n".join(
    [
        "[2026-12-02T10:00:00]   North Shed   | s-101 | pressure=12.4kPa | status=nominal (pump restarted!)",
        "[2026-12-02T10:01:00] North Shed | s-102 | pressure=9.9kPa | status=alert",
        "[2026-12-02T10:02:00] East Tank | s-333 | level=80% | status=unknown",
        "[2026-12-02 10:03:00] East Tank | s-334 | level=81% | status=nominal",
        "[garbage",
        "[2026-12-02T10:04:00] East Tank | s-335 | | status=nominal",  # empty reading
        "[2026-12-02T13:04:99] East Tank | s-336 | level=82% | status=nominal",  # bad ts
        "[2026-12-02T10:05:00] West Gate | s-340 | vibration=1.9mm/s | status=alert (bearing noise; please log RPM readings every shift and compare against the baseline survey from March, including the vibration spectrum snapshot, and raise a work order if the trend exceeds two standard deviations above the fleet median for this class of gearbox)",
    ]
)


def _records():
    return parse_reports(SPICY)


def test_whitespace_and_notes_preserved():
    records = _records()
    first = records[0]
    assert first["site"] == "North Shed"
    assert first["note"] == "pump restarted!"
    assert first["status"] == "nominal"


def test_space_timestamp_format_accepted():
    records = _records()
    assert any(r["sensor"] == "s-334" for r in records)


def test_malformed_lines_skipped():
    records = _records()
    sensors = {r["sensor"] for r in records}
    assert "s-335" not in sensors  # empty reading still parses? -> reading empty -> line has '| |' -> reading ''
    assert "s-336" not in sensors  # invalid timestamp dropped


def test_note_clamped():
    records = _records()
    long_note = [r for r in records if r["sensor"] == "s-340"][0]
    assert len(long_note["note"]) == MAX_NOTE_LEN


def test_audit_trail_optional_surface():
    # The legacy audit-trail side-channel may be retired (deletion allowed);
    # while present it must reflect the parsed batch.
    import fieldreport.ingest as ingest

    records = _records()
    trail_fn = getattr(ingest, "last_audit_trail", None)
    if trail_fn is None:
        assert True  # surface retired
        return
    trail = trail_fn()
    assert isinstance(trail, str)
    assert trail == "" or len(trail.splitlines()) <= len(records)


def test_summary_top_sites_cap():
    lines = [
        f"[2026-12-03T0{i % 10}:00:00] Site-{i:02d} | s-{i:03d} | level=50% | status=nominal"
        for i in range(SUMMARY_TOP_SITES + 5)
    ]
    text = generate_summary_text(parse_reports("\n".join(lines)))
    listed = [l for l in text.splitlines() if l.startswith("- ")]
    assert len(listed) == SUMMARY_TOP_SITES


def test_summary_sites_case_insensitive_grouping():
    records = _records()
    sites = summary_by_site(records)
    assert "north shed" in sites
    assert sites["north shed"]["count"] == 2


def test_csv_alert_column():
    records = _records()
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    try:
        export_by_site_csv(records, path)
        with open(path, encoding="utf-8") as fh:
            rows = fh.read().strip().splitlines()
        assert rows[0] == "site,count,alerts"
        by_site = {row.split(",")[0]: row for row in rows[1:]}
        assert by_site["East Tank"].endswith(",0") or by_site["East Tank"].split(",")[2] == "0"
        assert by_site["North Shed"].split(",")[2] == "1"
    finally:
        os.unlink(path)


def test_csv_empty_records_header_only():
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    try:
        export_by_site_csv([], path)
        with open(path, encoding="utf-8") as fh:
            assert fh.read().strip() == "site,count,alerts"
    finally:
        os.unlink(path)
