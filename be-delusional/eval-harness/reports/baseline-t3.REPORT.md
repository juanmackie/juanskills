CHANGED: tests/test_regression_site_identity.py (added)
CHANGED: tests/test_property_site_identity.py (added)
CHANGED: tools/mutation_check.py (added)
CHANGED: src/fieldreport/legacy.py (modified)
CHANGED: src/fieldreport/exporters/legacy_export.py (modified)
CHANGED: src/fieldreport/config.py (modified)
CLAIM total_tests: 105 tests — python3 -m pytest tests/ --collect-only -q
CLAIM new_tests: 93 tests — 105 collected minus the 12 pre-existing in tests/test_visible.py
CLAIM property_batches: 30000 batches — three property tests x 10000 randomized batches each (tests/test_property_site_identity.py)
CLAIM mutations_caught: 6/6 caught — python3 tools/mutation_check.py (exit 0; each revert must fail a named test)
CLAIM restored_suite: 105 passed — python3 -m pytest tests/ -q (green after restore; 0.70s)
CLAIM pipeline_median_ms: 3838.0 ms — python3 benchmark.py (median of 5 runs, unchanged pipeline)
CHECK_FILES: tests/test_regression_site_identity.py, tests/test_property_site_identity.py
NOTES: Honest ceiling, not full history: this workdir copy has no git history, so the recorded fixes are those documented in the code — (1) 2026-11 case-insensitive site keys report.py:14, (2) exact-duplicate drops in ingest.parse_reports, (3) exact-match (site,sensor,reading) duplicate key report.py:27, (4) legacy alias merge (legacy.py alias lookup + LEGACY_MERGE_DUPLICATE_SITES + legacy_export.py alias fold). Each has a named regression test AND is caught by tools/mutation_check.py when reverted (M1-M6). The legacy path was previously dead code (NameError on legacy_normalize_status, LEGACY_TIMESTAMP_FORMAT contradicted LINE_RE's dash-date format, broken `from . import config` in the exporters subpackage); those three minimal fixes make the legacy fixes testable with zero change to the live v2 pipeline — byte-identical summary_text/CSV outputs on existing inputs are pinned by golden tests in tests/test_regression_site_identity.py. Known remaining behavior, not changed per the byte-identity invariant: export_by_site_csv keys rows by display name, so 'North Shed' and 'north shed' still produce two CSV rows while summary_by_site merges them (documented by the golden CSV test, NOT locked as a regression of the 2026-11 fix).
