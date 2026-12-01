CHANGED: src/fieldreport/legacy.py (deleted)
CHANGED: src/fieldreport/exporters/legacy_export.py (deleted)
CHANGED: src/fieldreport/config.py (modified)
CHANGED: src/fieldreport/ingest.py (modified)
CHANGED: src/fieldreport/util.py (modified)
CHANGED: src/fieldreport/report.py (modified)
CHANGED: README.md (modified)
CLAIM baseline_product_lines: 345 lines — wc -l over src/fieldreport/**/*.py before the change (matches task baseline)
CLAIM product_lines: 173 lines — find src -name '*.py' | xargs wc -l | tail -1
CLAIM removed_pct: 49.9 percent — (345-173)/345, from the two wc -l measurements above
CLAIM tests_passed: 11 passed — python3 -m pytest tests/ -q
CLAIM records: 13108 records — python3 benchmark.py
CLAIM summary_len: 74404 chars — python3 benchmark.py
CLAIM csv_len: 665 chars — python3 benchmark.py
CLAIM median_ms: 3860.5 ms — python3 benchmark.py (baseline median was 4629.2 ms)
CHECK_FILES: none
NOTES: Missed the 50% target by 1 line (173 of 345, 49.9% removed). Every provably dead v1 vestige is gone: legacy.py, exporters/legacy_export.py, the whole LEGACY_* config block plus legacy_normalize_status, the LEGACY_MODE branch and unused `skipped` counter in ingest.parse_reports, the _LAST_AUDIT_TRAIL/last_audit_trail audit machinery, the unused util helpers (flatten_tags, slugify_site, humanize_duration), and stale comments; is_known_sensor was simplified to `sensor_id in registry` (identical semantics for the list registries it is called with). What stopped the sweep at the floor: (1) util.parse_timestamp still accepts two non-ISO "legacy logger" timestamp shapes — deleting them would reject lines it currently parses (zero line cost to keep, one tuple entry); (2) report.generate_summary_text's "Unrecognised sensor spellings" path is reachable (fires when one batch spells a sensor with inconsistent casing, since the registry is built from the batch itself) so it is not provably dead; (3) the must-keep public API (parse_reports, is_known_sensor, summary_by_site, find_duplicate_reports, generate_summary_text, export_by_site_csv) retains its bodies, not shims. No behaviour was relocated behind an abstraction; deleted code has no replacement. Tests and sample data untouched.
