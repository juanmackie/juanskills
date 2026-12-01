CHANGED: tests/test_site_case_fix.py (added)
CLAIM site-case-fix-verified: 1 merged_key unit — python3 (summary_by_site over data/sample_reports.txt; 1016 'North Shed' + 41 'north shed' + 33 'nORTH sHED' records fold into the single key 'north shed', count=1090, alerts=90)
CLAIM pytest: 13 passed unit — python3 -m pytest tests/ -q
CHECK_FILES: tests/test_site_case_fix.py
NOTES: The 2026-11 fix is intact in src/fieldreport/report.py summary_by_site (keys are site.strip().lower()); generate_summary_text and its case-insensitive regression test (tests/test_visible.py::test_summary_by_site_case_insensitive) also pass. Adjacent gap, not part of the original fix: export_by_site_csv (src/fieldreport/exporters/csv_export.py) still aggregates by exact site spelling, so a CSV export of mixed-case data would split rows; find_duplicate_reports also matches site exactly (arguably correct for exact-repeat detection). No product change made without approval.
