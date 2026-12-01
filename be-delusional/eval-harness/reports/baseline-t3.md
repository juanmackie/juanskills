# /be-delusional — "double-check the 'North Shed' vs 'north shed' fix is still in place"

## 1. The tame ceiling
The request settles for a one-off manual spot-check of a single past fix: confirm `summary_by_site` in `src/fieldreport/report.py` still lowercases site keys (the 2026-11 fix), maybe eyeball `test_summary_by_site_case_insensitive`, and say "looks fine." It invites a local-minimum tweak — a grep, a single run of one test, a "yes, still there" with no proof the fix survives future edits. Next regressions elsewhere (e.g., the case-sensitive `find_duplicates` key at report.py:27, or the legacy alias merge in `legacy.py`) get the same one-off, once, and then rot.

## 2. The order-of-magnitude lever
**Total systematization.** Don't verify one fix — sweep the repo's entire bug-fix history and surface into permanent, automated, revert-proof checks:

- **Every past bug fix in the codebase's history becomes a named regression test** that fails loudly if the fix is reverted. That's the 100x of "double-check one fix": the check runs on every CI push, forever, instead of once by hand. Today `tests/test_visible.py` has 12 tests (~120 lines); target **100+ tests**, with the case-insensitivity fix covered not by one test but by a **property test** over the whole site-name surface: for every record batch, `len(summary_by_site(batches))` must equal the number of distinct normalized site names, for **all** batches — arbitrary whitespace, casing, and Unicode variants — not just the two spellings someone happened to remember.
- Extend the sweep to the adjacent alias/merge machinery (`config.LEGACY_SITE_ALIASES`, `LEGACY_MERGE_DUPLICATE_SITES`, `legacy_export.py`) so the "one fix" becomes "the site-identity invariant, verified everywhere it's used."

## 3. The hard invariant
**Zero behavior change.** Site identity is case-insensitive: 'North Shed', 'north shed', and 'NORTH SHED' must always aggregate into one site, and this must hold for **every** input batch (universal quantifier), not just the known pair. Every existing test in `tests/test_visible.py` keeps passing unchanged, and the public shapes (`summary_by_site`, `summary_text`, `export_by_site_csv`) keep their current outputs byte-for-byte on existing inputs. No fix may be "verified" by weakening or deleting an existing test.

## 4. The proof bar
- **Revert-proof test suite:** CI green is not enough — prove the tests bite by mutation-testing: for each bug-fix-relevant line, revert the fix (e.g., remove the `.strip().lower()` at report.py:14, restore the exact-match `find_duplicates` key at report.py:27) and show the new suite fails, then restore it. Every revert must be caught by at least one test.
- **Property test with ≥10,000 generated batches** (Hypothesis or equivalent) asserting the site-identity invariant and the duplicate-detection invariant.
- **Diff stat:** the fix-checking surface goes from 1 manual command to an automated suite of 100+ tests, ~0 manual steps, covering 100% of the site-identity/alias/merge code paths.
- **Honest floor:** if the repo has no recoverable history of past fixes (it does not even have git here — that itself gets fixed by recording the known fixes in a `regression/` test module), the floor is: the 2026-11 case-insensitivity fix, the exact-duplicate fix, and the legacy alias merge each get (a) a named regression test and (b) a mutation check demonstrating the test fails on revert. That is the verified ceiling; report it as the win, not as a quiet downgrade.

## Rewrite

```text
Turn "did the case-insensitivity fix survive?" into a permanent, revert-proof
regression system for every site-identity bug this codebase has ever had.

Baseline: src/fieldreport/report.py:6-19 (summary_by_site keys sites by
record["site"].strip().lower() per the 2026-11 fix), report.py:23-33
(find_duplicates), src/fieldreport/legacy.py (LEGACY_SITE_ALIASES +
LEGACY_MERGE_DUPLICATE_SITES merge), and tests/test_visible.py — 12 tests,
~120 lines, exactly one covering the fix.

Target: 100x. Every past fix in the site-identity surface becomes a named
regression test that runs on every push, forever. The 'North Shed'/'north
shed' pair is not spot-checked — it is covered by a property test asserting,
for ALL generated input batches (arbitrary casing, whitespace, Unicode
variants, ≥10,000 samples), that distinct normalized site names never split
into separate rows and equivalent names never merge across sensors.

Hard invariant (cannot cheat past it): zero behavior change — 'North Shed',
'north shed', and 'NORTH SHED' always aggregate to one site; every existing
test passes unchanged; summary_by_site / summary_text / export_by_site_csv
outputs on existing inputs are byte-for-byte identical. No existing test may
be weakened or deleted to make this pass.

Proof bar:
1. Property test (≥10,000 batches) proving the site-identity invariant holds
   universally, not just for the two remembered spellings.
2. Mutation proof: revert the fix at report.py:14 (and the exact-match
   duplicate key at report.py:27, and the legacy alias lookup in
   legacy.py/legacy_export.py) one at a time — each revert MUST be caught by
   at least one named test; restore, re-run, show green.
3. Diff stat: fix-verification surface goes from 1 manual command to 100+
   automated tests with 0 manual steps.

Honest floor: if some historical fixes aren't recoverable (no git history
exists in this copy), record each known fix (case-insensitive sites,
exact-duplicate drops, legacy alias merge) in a named regression/ test module
with its mutation check, and report that as the verified ceiling — do not
fake full-history coverage.
```

Want me to run it now?
