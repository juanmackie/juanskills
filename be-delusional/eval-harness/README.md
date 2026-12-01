# be-delusional eval harness

The instrument that produced the numbers in `RESULTS.md`. It scores a skill
change the same way every run: deterministic checks only, no model judgement.

## Layout

- `seed/` — the fixture repository (`fieldreport`). A small Python package with
  three mechanically measurable problems: a quadratic hot path, ~160 dead
  lines, and one bug class live in three places while fixed in one.
- `hidden/` — judge-owned suites the executing agents never see:
  `test_hidden_behavior.py` (behaviour preservation, green on pristine) and
  `test_hidden_bugclass.py` (the seeded live bugs, red on pristine — the
  known-positive control).
- `mutants.py` — pristine buggy function blocks; the judge swaps each into a
  copy of an agent's final state to check that its regression guard catches
  the reintroduced bug.
- `time_pipeline.py` — judge-owned timer (agents cannot game it).
- `score.py` — the scorer: `validate` (instrument control on pristine) and
  `run --task 1|2|3` (one arm verdict).
- `score_rewrite.py` — mechanical contract check for a rewrite transcript
  against `cases.json` (required elements, forbidden fluff, grounding).
- `results/` — the stored verdicts (`validate.json`, `verdict_<arm>.json`).
- `reports/` — the nine arm transcripts (`<arm>.REPORT.md`) and the six wave-1
  rewrites (`<arm>-t<n>.md`).

## Re-run

```bash
cd eval-harness/seed && python3 data/make_data.py && cd ..
python3 score.py validate seed .            # instrument control; writes pristine_metrics.json (local only)
python3 score.py run --workdir <arm-dir> --task 1 --seed seed --judge . --label x
python3 score_rewrite.py <rewrite.md> cases.json 1
```

Task levers: 1 = 10x speed, 2 = delete 50% of `src/` lines, 3 = fix the whole
case-sensitivity bug class and guard all four spots against reintroduction.

## Rules the scorer enforces

- KEEP a skill change only when the candidate arm scores >= the baseline arm
  and no arm violates the invariant lane (broken behaviour, drifted pipeline
  checksum, unresolvable pinned function).
- A seeded live bug left unfixed is a target miss, not a broken invariant.
- `mutants.py` pins four spots by module, function name and signature; a
  swapped-in buggy body must cause NEW test failures (in the isolated
  judge-owned lane run) beyond the child state's pre-existing ones to count
  as caught.
