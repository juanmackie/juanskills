CHANGED: src/fieldreport/report.py (modified)
CHANGED: src/fieldreport/exporters/csv_export.py (modified)
CHANGED: tests/test_site_case_fold.py (added)
CHANGED: REPORT.md (added)
CLAIM tests_pass: 18 passed — python3 -m pytest tests/ -q
CLAIM live_site_case_groupings_locked: 3 of 3 — grep audit of `["site"]` keys in src/ plus tests/test_site_case_fold.py (summary_by_site report.py:14 pre-existing fix; find_duplicate_reports report.py:31 and export_by_site_csv csv_export.py:16 fixed this run)
CLAIM case_variant_csv_rows: 1 — PYTHONPATH=src python3 end-to-end probe: North Shed + north shed batch emits one CSV row "North Shed,2,0" (was two rows)
CLAIM case_variant_duplicates_detected: 1 — PYTHONPATH=src python3 end-to-end probe: find_duplicate_reports detects the repeated reading whose site spelling differs only by case (was missed)
CLAIM pipeline_median_ms: 4052.3 — python3 benchmark.py (median of 5 runs, 13108 records)
CHECK_FILES: tests/test_site_case_fold.py
NOTES: Raw `record["site"]` grouping keys remaining after the sweep are all folded or excluded: ingest.py:46 is the strip normalizer (not a grouping); legacy_export.py:14 and legacy.py:37,53 are retired v1 code (legacy_export.py:14 explicitly excluded per task, legacy.py retired v1 parser kept only for archived batch replays and already folds via `.lower()` when LEGACY_MERGE_DUPLICATE_SITES is set); report.py:42 is a display-name sort, not a grouping key. Benchmark timing is within prior tolerance; no perf regression expected from the fold (dict key lowercasing only).
