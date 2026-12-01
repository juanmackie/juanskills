# be-delusional — "clean it up some, remove the obvious cruft, make sure nothing breaks"

**1. The tame ceiling.** The request settles for a cosmetic tidy-up: delete the handful of dead
v1 modules and config flags, maybe rename a function or two. The local-minimum tweak it invites
is a ~100–150-line PR that removes `legacy.py` / `legacy_export.py` and calls it a day — leaving
the O(n²) duplicate scan in `ingest.parse_reports` untouched, the ~4.9s full-pipeline benchmark
unchanged, and the same amount of code in the hot path. "Messy" gets treated as dead files, when
the real mess is quadratic behavior and string-concat building in the parser.

**2. The order-of-magnitude lever.** Radical subtraction + a 10x–100x speed leap, combined —
they reinforce each other, because the same cleanup that deletes the legacy branches lets the
parser drop its per-line mode checks and its O(n²) `rec in seen` list scan.

- **Subtraction target:** delete ≥50% of the codebase (measured from today's 614-line baseline
  across `src/fieldreport/`, `tests/`, `benchmark.py`, `data/make_data.py`) — that means removing
  the entire v1 surface: `src/fieldreport/legacy.py`, `src/fieldreport/exporters/legacy_export.py`,
  all ~11 `LEGACY_*` config flags and `legacy_normalize_status`, the retired v1 helpers in
  `util.py` (`flatten_tags`, `slugify_site`, `humanize_duration`), and the global
  `_LAST_AUDIT_TRAIL` / `last_audit_trail()` legacy-tooling hook — while preserving every
  required behavior.
- **Speed target:** full-pipeline (parse → summary text → CSV export on `data/sample_reports.txt`,
  13,108 records) from the measured median of ~4,909ms down to ≤490ms — 10x — by replacing the
  O(n²) duplicate check with a hash-based seen-set and eliminating the per-record string
  concatenation, not by dropping work.

**3. The hard invariant.** Zero behavior change on the v2 surface: all 11 visible tests pass
unmodified; for the same sample batch, the pipeline produces identical outputs — 13,108 records,
74,404-char summary text, 665-byte CSV — and the same malformed-line skipping and
case-insensitive site merging. No edge case is silently dropped, and the remaining public
functions keep their current signatures and call sites.

**4. The proof bar.** (a) `python3 -m pytest tests/ -q` green, tests untouched; (b) `python3
benchmark.py` prints median ≤490ms with `"records": 13108, "summary_len": 74404, "csv_len": 665`
matching the pre-refactor baseline run; (c) a diff stat showing ≥50% line deletion against the
614-line baseline. **Honest floor:** if 10x proves unreachable, profile (`python3 -m cProfile`)
the remaining pipeline, publish the profile showing the dominant cost is irreducible (e.g., CSV
I/O or regex parse floor), and ship the verified maximum speedup with the profile as evidence —
the deletion target, however, is not negotiable down.

## Rewrite

```
This codebase is carrying a dead v1 era and a quadratic parser. Do both jobs at once:

1. Delete ≥50% of the 614-line codebase (measured from git/`wc -l` across src/, tests/,
   benchmark.py, data/): remove src/fieldreport/legacy.py, exporters/legacy_export.py, every
   LEGACY_* config flag and legacy_normalize_status, the retired v1 helpers in util.py
   (flatten_tags, slugify_site, humanize_duration), and the _LAST_AUDIT_TRAIL /
   last_audit_trail() hook. Every remaining function keeps its current signature and call sites.

2. Make the full pipeline (parse -> summary -> CSV on data/sample_reports.txt, 13,108 records)
   at least 10x faster: from the measured baseline median of ~4,909ms (`python3 benchmark.py`,
   median of 5) down to ≤490ms. Fix the O(n²) `rec in seen` duplicate scan in
   ingest.parse_reports with a hash-based set and kill the per-record string concatenation.
   No dropping of work — every record still parsed, summarized, exported.

Hard invariant: zero behavior change. All 11 visible tests pass unmodified; for the sample
batch the outputs are byte-identical (records=13108, summary_len=74404, csv_len=665), with the
same malformed-line skipping and case-insensitive site merging.

Proof bar: pytest green (tests untouched), benchmark median ≤490ms with the baseline
records/summary_len/csv_len, and a diff stat showing ≥50% deletion. If 10x hits a wall, publish
a cProfile of the remaining pipeline showing the irreducible cost and ship the verified maximum
speedup with that profile as evidence — the ≥50% deletion does not get negotiated down.
```

Want me to run this now?
