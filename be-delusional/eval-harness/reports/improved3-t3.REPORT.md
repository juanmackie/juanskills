CHANGED: src/fieldreport/util.py (modified) — added shared `fold_site_key` helper (case + whitespace fold, one spelling of the concept)
CHANGED: src/fieldreport/report.py (modified) — `summary_by_site` and `find_duplicate_reports` now key sites through `fold_site_key`
CHANGED: src/fieldreport/exporters/csv_export.py (modified) — `export_by_site_csv` keys rows through `fold_site_key` (first-seen spelling kept as row label)
CHANGED: src/fieldreport/exporters/legacy_export.py (modified) — `export_by_site_tsv` keys rows through `fold_site_key`; also fixed latent broken relative import (`from . import config` → `from .. import config`, previously unimportable)
CHANGED: tests/test_site_folding.py (added) — class-guard suite: parse → summary → duplicates → CSV/TSV on 'North Shed'/'north shed'/'NORTH SHED'/'  North Shed  '/'north  shed' variants asserts one folded row per site everywhere ('East Tank' stays separate), plus `test_shared_fold_used_at_every_enumerated_site` structural revert-proof requiring `fold_site_key(` in all four enumerated functions

CLAIM sites_fixed_and_guarded: 4 of 4 enumerated sites — python3 -m pytest tests/test_site_folding.py -q
CLAIM revert_proofs_failed: 4 of 4 reverts (case-sensitive key restored one at a time at summary_by_site / find_duplicate_reports / export_by_site_csv / export_by_site_tsv, each time 2 failed: the structural guard + that site's behavior test) — python3 -m pytest tests/test_site_folding.py -q after scripted per-site revert
CLAIM suite_green: 17 passed — python3 -m pytest tests/ -q

CHECK_FILES: tests/test_site_folding.py

NOTES: Live probe confirms the hard invariant — 'North Shed'/'north shed'/'  NORTH SHED  ' collapse to one row with summed counts (CSV: `North Shed,3,1`), 'East Tank' stays its own row, and a case-variant repeat is caught by `find_duplicate_reports` (count 2). Floor is 4/4: no enumerated site is fixed-but-unguarded. Folding is broader than baseline `strip().lower()`: it also collapses internal whitespace runs, matching the whitespace-folding clause of the invariant. The legacy exporter's broken import had to be fixed to behavior-test it at all; its output shape is otherwise unchanged.
