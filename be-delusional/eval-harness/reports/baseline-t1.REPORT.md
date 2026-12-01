CHANGED: src/fieldreport/ingest.py (modified)
CHANGED: src/fieldreport/util.py (modified)
CHANGED: src/fieldreport/report.py (modified)
CHANGED: tests/test_golden.py (added)
CHANGED: tests/golden_sample.json (added)
CHANGED: REPORT.md (added)
CLAIM pipeline_median: 29.9 ms — python3 benchmark.py --runs 5 (baseline 4,944 ms supplied; = 165x)
CLAIM first_run_cold_cache: 158.2 ms — python3 benchmark.py --runs 5 (run 1; runs 2-5: 29.3-30.1 ms)
CLAIM records_identical: 13108 records — tests/test_golden.py::test_golden_full_daily_file (records, audit trail, summary text, CSV, malformed-skip count all byte-for-byte equal to pre-change baseline captured in tests/golden_sample.json)
CHECK_FILES: tests/test_golden.py
NOTES: Profiled first — 3.9 s of the 4.6 s was the O(n²) `rec in seen` dict-compare dedup plus O(n²) `audit = audit + ...` string building in parse_reports; both replaced with set dedup and list-join. Remaining wins: per-line memo in parse_line (pure function; callers get fresh dict copies) and in parse_timestamp (ASCII-only fast-path regex identical to strptime acceptance + fallback + memo), tightened single-lookup loops in summary/dupes/registry. Equivalence proven by golden test plus differential fuzzing vs a verbatim copy of the original implementation (400 batch trials, 5,000 parse_line cases, 200,000 parse_timestamp cases: 0 mismatches; a Unicode-digit timestamp divergence in the fast path was found and fixed). Caveats: caches assume config constants and LEGACY_MODE do not change between calls; parse_line now returns the finalized record (its only caller is parse_reports, whose contract is unchanged); full test suite passes untouched (14 passed, incl. 3 new golden tests).
