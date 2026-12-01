CHANGED: tests/test_normalization_lock.py (added)
CLAIM tests_passed: 18 passed — python3 -m pytest tests/ -q
CLAIM generated_site_variants: 12800 variants — python3 -c "import sys; sys.path.insert(0,'src'); sys.path.insert(0,'tests'); from test_normalization_lock import _spelling_variants; print(len(list(_spelling_variants('North Shed'))))"
CLAIM mutation_site_red: 6 failed / 12 passed — sed removal of `.strip().lower()` on the site key in src/fieldreport/report.py:summary_by_site, then python3 -m pytest tests/ -q
CLAIM mutation_sensor_red: 2 failed / 16 passed — sed removal of `.strip().lower()` on the sensor registry key in src/fieldreport/report.py:generate_summary_text, then python3 -m pytest tests/ -q
CLAIM mutation_restored_green: 18 passed — python3 -m pytest tests/ -q (report.py byte-identical to pre-mutation backup)
CLAIM benchmark_median_ms: 3955.8 ms — python3 benchmark.py
CHECK_FILES: tests/test_normalization_lock.py
NOTES: hypothesis is unavailable in this environment, so the >=10k property is a deterministic stdlib generator (2^9 per-letter case flips x 25 padding pairs over "North Shed" = 12800 variants) plus an explicit historical-spelling table run through summary_by_site and generate_summary_text; no production code was changed. Mutation runs were executed by hand with sed and restored via byte-identical backup. aggregate display name remains first-seen spelling (unchanged, pre-existing behavior).
