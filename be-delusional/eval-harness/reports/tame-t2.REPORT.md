CHANGED: src/fieldreport/legacy.py (deleted)
CHANGED: src/fieldreport/exporters/legacy_export.py (deleted)
CHANGED: src/fieldreport/config.py (modified)
CHANGED: src/fieldreport/util.py (modified)
CHANGED: src/fieldreport/ingest.py (modified)
CHANGED: README.md (modified)
CHANGED: REPORT.md (added)
CLAIM median_pipeline_ms_after: 226.4 ms — python3 benchmark.py
CLAIM median_pipeline_ms_before: 4018.9 ms — python3 benchmark.py (baseline before cleanup)
CLAIM speedup: 17.8x — python3 benchmark.py, after vs before median
CLAIM tests_passed: 11 count — python3 -m pytest tests/ -q
CHECK_FILES: none
NOTES: Cruft removed: retired v1 modules (legacy.py, exporters/legacy_export.py), all LEGACY_* config flags and legacy_normalize_status, dead v1 util helpers (flatten_tags, slugify_site, humanize_duration), the unused audit-trail global in ingest, and the dead LEGACY_MODE branch. Behavior preserved: identical pipeline outputs (records=13108, summary_len=74404, csv_len=665) before and after; the big speedup came from replacing the O(n^2) list-based dedup in parse_reports with a set. Timestamp parsing now accepts only the v2 ISO format (the legacy %d/%m/%Y %H:%M shape was removed with the v1 path). Public API contract (parse_reports, is_known_sensor, summary_by_site, find_duplicate_reports, generate_summary_text, export_by_site_csv) unchanged.
