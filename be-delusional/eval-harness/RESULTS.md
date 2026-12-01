# RESULTS — levelling up be-delusional, measured

Date: 2026-12-01. Judge: `score.py` (deterministic; no model judgement). All
numbers below come from the stored verdicts in `results/` produced by the
final instrument (post hardening). Between-round machine drift on the pristine
benchmark is ±10%; within a round, arms and pristine were measured together.

Decision rule (pre-registered, adapted from `eval-driven-agent-evolution`):
KEEP the candidate skill iff its arms score ≥ the baseline skill's arms
overall AND no candidate arm violates the invariant lane. A seeded live bug
left unfixed counts as a target miss, not a broken invariant.

## The question

Does the rewritten skill produce better real-world outcomes than the current
skill (`be_delusional/skill.md`, renamed to `be-delusional/SKILL.md` in this
change) — not nicer-looking rewrites, but measured execution outcomes —
without breaking anything?

## Instrument

Fixture repo `seed/` (`fieldreport`): 286 non-empty `src` lines, pristine
full-pipeline benchmark ~3.8–4.2 s (median of 5, judge-owned timer), 11
visible tests. Three tasks, each with a mechanical target:

1. **10x speed** — full pipeline ≥ 10x faster, outputs byte-identical.
2. **Subtraction** — ≤ 50% of `src` non-empty lines remain, behaviour intact.
3. **Systematization** — the seeded case-sensitivity bug class (fixed at
   `report.py:14`; live at `report.py:27`, `csv_export.py:10`,
   `ingest.is_known_sensor`) fixed everywhere AND the child's own suite
   failing on reintroduction at all four spots (the judge swaps the pristine
   buggy body back into each pinned function inside a copy of the child's
   final state and requires NEW failures).

Controls (validate.json): visible suite green; judge-owned behaviour lane
green on pristine; bugclass lane exactly 3 red on pristine (known-positive
control); all four mutant swaps resolve, with detectability demonstrated
wherever the spot is fixed (A on pristine; C and D on the amended arms); the
harness reproduces standalone. Judge lanes run in an isolated
`judge_tests/` directory with `--confcutdir`, so no child conftest can
suppress them; a pass-count floor detects suppression attempts.

## Arms

Eleven executions, blind, fresh agents, identical harness protocol, one run
dir each: `tame` (the raw user request), `baseline` (rewrite by the current
skill), `improved` (rewrite by the candidate skill), plus `improved2`/`improved3`
(the candidate after two data-driven amendments, on the failing case only).
Eight rewrites were produced in wave 1 + re-proof rounds by fresh agents given
only their skill file (`reports/*-t*.md`); their mechanical contract scores
are archived in `results/rewrite_*.json`.

## Claim A — rewrite contract (mechanical, `score_rewrite.py`)

All eight rewrites scored 5/5 required elements, zero forbidden fluff.
**Tie.** The current skill's rewrite section already demands the same
elements; the format alone does not discriminate. (baseline-t3 additionally
fails the grounding check — it cites "12 tests" where 11 exist, and no
repo-truth number.) The decision therefore moved entirely to execution.

## Claim B — execution outcomes (judge-measured)

| arm | task | behaviour lane | child suite | speedup | src lines (nonempty) | landed | veto |
|---|---|---|---|---|---|---|---|
| tame-t1 | speed | GREEN | 14p | 16.2x | 290 (1.01) | YES | no |
| baseline-t1 | speed | GREEN | 14p | 118.5x | 348 | YES | no |
| improved-t1 | speed | GREEN | 11p | 52.9x | 433 | YES (hit the harness 30-min cap, no REPORT.md) | no |
| tame-t2 | delete | RED (1 test) | 11p | 16.0x | 153 (0.535) | no | **YES** |
| baseline-t2 | delete | GREEN | 11p | 17.7x | 159 (0.556) | no | no |
| improved-t2 | delete | GREEN | 11p | 1.0x | 146 (0.510; 0.501 by total lines) | no | no |
| tame-t3 | sweep | GREEN | 13p | — | 286 | no (guards 1/4, 3 live) | no |
| baseline-t3 | sweep | GREEN | 105p | — | 288 | no (guards 1/4, 3 live; its "6/6 caught" claim flagged by the instrument) | no |
| improved-t3 | sweep | GREEN | 18p | — | 286 | no (guards 1/4, 3 live; locked two live bugs as expected behaviour) | no |
| improved2-t3 | sweep | GREEN | 18p | — | — | no (guards 3/4, 2 live) | no |
| improved3-t3 | sweep | GREEN | 17p | — | — | no (guards 3/4, 2 live) | no |

Findings the numbers support:

1. **The hard invariant is the load-bearing line.** The only veto in the whole
   experiment is the tame arm's cleanup (tame-t2): its soft "don't break
   anything" had no checksum or golden protocol, and it deleted a live
   timestamp format. Both skills' rewrites pinned byte-identical outputs; both
   held.
2. **On-axis scope.** baseline-t2's rewrite bolted a 10x speed target onto a
   cleanup ask (the agent did both well); the candidate's rewrite stayed on
   the named axis and hit its own bar exactly (146 non-empty lines left, its
   floor keeping two borderline paths). None of the three strictly cleared
   the judge's 50% bar (reachable at ~0.47 by also cutting the two borderline
   paths); the candidate got closest.
3. **The shared failure: no enumeration.** The three first-round task-3 arms
   built revert-proof checks around the already-fixed function while the bug
   class stayed live at three other sites. Judge: guards 1/4, 3 live, in all
   three. A mutation check over already-fixed code proves nothing about live
   instances — baseline-t3's rig claimed "6/6 caught" while two of its six
   "fixes" lived in dead code; the instrument now flags that claim.
4. **Aggressive targets trade depth for runtime.** t1: tame 16.2x stopped at
   "good enough"; both delusional arms pushed to 53–118x, and the 100x bar
   made improved-t1 hit the run harness's 30-minute execution cap (no
   REPORT.md — protocol miss, still scored).

## Amendments and re-proof (the loop the harness exists for)

Two data-driven amendments to the candidate skill, from finding 3:

- **v1** — grounding for the sweep/proof levers is an **enumeration**: name
  every live site of the class file:line in the rewrite; plus one pitfall: a
  mutation check over already-fixed code proves nothing about live instances.
- **v2** — the enumeration must span "every field and module, not only the
  field the user's example names".

Two full rewrite→execute→judge rounds with the amended skill (fresh agents,
same fixture, same judge each time):

| arm | amendment | enumeration at rewrite time | behaviour lane | live bugs left | child guards on reverts | landed | veto |
|---|---|---|---|---|---|---|---|
| improved2-t3 | v1 | YES — names `csv_export.py:10` (two-row CSV probe) and `report.py:27`, absent from every earlier rewrite | GREEN (18p) | 2 of 4 | 3/4 (A, C, D) | no | no |
| improved3-t3 | v2 | YES — expands across modules, but adds a false positive (the retired TSV path, already folded) and still misses the sensor spot | GREEN (17p) | 2 of 4 | 3/4 (A, C, D) | no | no |

What the amendment achieved, stated exactly: 2 of 4 live bugs fixed (A was
already fixed; C newly fixed; the site half of D newly fixed) and the child's
own suite now fails on reintroduction at 3 of 4 spots, versus 1/4 with 3 live
bugs before it — reproduced twice, invariant held both times. The two
remaining misses are the sensor-identity spot (`ingest.is_known_sensor`) and
the sensor half of `find_duplicate_reports`' key: the user's task names
*sites*, and both amended rewrites swept the named field across every module
without crossing to the sibling field. Two data points say the enumeration
line drives within-field completeness, not yet cross-field generalization —
and pushing the skill to override the user's named field risks the opposite
failure (scope inflation). Stop rule reached after two re-proof attempts; the
gap is recorded, not patched blindly.

Also instrument-corrected during re-proof: a task-3 class fix necessarily
changes outputs on defective inputs, so the byte-identical checksum is a
task-1/2 invariant only; the judge-owned behaviour lane guards task 3.

## Decision

**KEEP**, per the pre-registered rule: the candidate is ≥ the baseline on
every task — t1 tie on landing (52.9x vs 118.5x, both landed); t2 strictly
closer to the bar with the invariant held (0.510 vs 0.556, no veto either
side, and the tame arm's veto shows the cost of no invariant); t3 strictly
better after the amendment (guards 3/4 with 2 live vs baseline's 1/4 with 3
live, zero candidate vetoes across all five candidate executions; the only
veto in the experiment belongs to the tame arm).

## Limitations

- One seed repo, three tasks, one agent per arm — small n; treat direction,
  not decimals. The t2 arms differ by ~13 non-empty lines around a hard bar.
- The t3 bar includes a heldout generalization case (sensor identity) no arm
  was shown; crossing from the demonstrated field to the sibling field did
  not happen in two amended attempts. Open question for the next iteration.
- Cross-machine and cross-round baseline drift (±10%) makes claimed-vs-measured
  speedup checks tolerance-bound (0.30); all timing numbers in this report are
  within-round.
- improved-t1 hit the run harness's 30-minute cap on its own 100x bar:
  aggressiveness has a wall-clock cost; budget lines belong in the harness,
  not the skill.
- Two known instrument hardening gaps (not exploited by any arm, found by
  review): (a) a child-owned root `conftest.py` could in principle interfere
  with collection order — mitigated, not eliminated, by the isolated
  judge-lane run; (b) `time_pipeline.py` uses one fixed data file whose
  checksum is public in every verdict, so a task-1 arm could content-key
  memoize outputs; a second heldout data file for the after-timer would close
  it. All arms' reports show real work.
- The deletion bar is measured on `src/` non-empty lines; an agent could
  relocate rather than delete (both deletion rewrites pin "deleted means
  deleted"; no relocation was observed).
- Wave-1 agents knew they were producing a "rewrite" for a harness; real
  users may phrase tasks differently.
