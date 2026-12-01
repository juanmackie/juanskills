CHANGED: src/fieldreport/ingest.py (modified)
CHANGED: tests/test_ingest_perf.py (added)
CLAIM parse_median_ms_before: 4242.0 ms — python3 benchmark.py (run before the change, median of 5)
CLAIM parse_median_ms_after: 226.0 ms — python3 benchmark.py (run after the change, median of 5)
CLAIM speedup: 18.8 x — python3 benchmark.py (4242.0 / 226.0, median-to-median)
CLAIM pytest_passed: 14 tests — python3 -m pytest tests/ -q
CHECK_FILES: tests/test_ingest_perf.py
NOTES: Speedup comes from replacing the O(n^2) duplicate scan (list membership over dict records) with a hashable sorted-items-tuple set, and building the audit trail via join instead of repeated string concatenation; line regex is now precompiled. Public API, module names, parameters and all pipeline outputs (records=13108, summary_len=74404, csv_len=665) unchanged; full test suite green.
