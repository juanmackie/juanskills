# /be-delusional rewrite — CLI field-report ingestion

## 1. The tame ceiling
The request settles for "speed it up a bit" — a local-minimum tweak: maybe
precompiling one regex, or trimming a loop. That invites a 10–20% win and the
big daily file still takes seconds. It never even asks *where* the time goes.

## 2. The order-of-magnitude lever
**10x–100x leap** on end-to-end ingestion latency. The real lever is algorithmic
redesign, not tuning: `parse_reports` dedups records with a linear `rec in seen`
list scan (O(n²) over ~13k lines) and builds the audit trail with repeated
string concatenation (also O(n²)). Replace those with set/dict-based dedup and
list-join (or generator) assembly, and the target is:

> **Make the full pipeline (`benchmark.py`) 100x faster: from a measured median
> of ~4,944 ms down to ≤ 50 ms on the same 13,855-line, 1.1 MB daily file.**

That forces profiling, deleting the quadratic layers, and questioning every
per-line allocation — not nudging one regex.

## 3. The hard invariant
Zero behavior change: for any input, the records list, summary text, CSV output,
audit trail, and skip counts must be byte-for-byte identical to the pre-change
implementation. Malformed lines are still skipped, exact duplicates still
dropped (in the same first-occurrence order), legacy mode still routes through
`legacy.parse_line`. No silent drop of edge cases, no cheating by reducing what
the CLI does.

## 4. The proof bar
- **Baseline of truth:** `python3 benchmark.py --runs 5` median, measured before
  any change: **4,944.3 ms** over 13,108 records.
- **Verification bar:** a golden/snapshot test comparing outputs (records,
  summary, CSV bytes, audit trail) before vs. after on the full daily file plus
  the existing test suite (`tests/test_visible.py`) passing with zero
  regressions; then the benchmark re-run showing **median ≤ 50 ms** (100x).
- **Honest floor:** if a real wall (e.g., Python regex throughput) stops the
  100x target, prove the ceiling: profile with `cProfile`, show the remaining
  time is dominated by irreducible parsing work, document the achieved speedup
  with the benchmark numbers, and stop with a verified win — do not fake it.

## Rewrite

```
The CLI's big daily field-report file takes ~4.9s end to end (measured:
benchmark.py median 4,944 ms over the 13,855-line sample). Make the full
pipeline 100x faster: median ≤ 50 ms on that same file, with zero behavior
change. Start by profiling `benchmark.py` and the ingest path — I suspect
O(n²) dedup (`rec in seen`) and O(n²) audit-trail string building in
parse_reports, but prove where the time actually goes before touching
anything. Replace the quadratic layers with O(n) equivalents (set/dict dedup,
list-join audit trail) and delete any other whole-layer waste you find. The
invariant is ironclad: records, summary text, CSV output, audit trail, and
skip counts must be byte-for-byte identical to the current implementation for
every input — same malformed-line skipping, same duplicate dropping, same
legacy-mode behavior. Prove it with a golden-output test on the full daily
file (before vs. after) plus the existing test suite passing untouched, then
re-run `python3 benchmark.py --runs 5` and show the ≤ 50 ms median. If a real
algorithmic or interpreter wall blocks 100x, profile the remaining time,
document the true ceiling with numbers, and stop at a verified win — don't
shave a corner to hit the target.
```
