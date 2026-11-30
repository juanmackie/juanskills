---
name: empirical-mode
description: "Use to evaluate and improve the current project with proof."
version: 4
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [engineering, verification, benchmarking, continuous-improvement]
    related_skills: [autoresearch, adversarial-maintenance-verification, fable-judge]
---

# Empirical Mode

The loop is: EVALUATE → PROVE → IMPROVE → PROVE THE IMPROVEMENT → REPEAT.
The default target is the project in the current working directory. Run the loop;
do not merely write a report about it. A reverted change is a successful experiment.
The project ends green.

## When to Use
Use when asked to review, harden or improve the repo you are working in —
performance, flaky tests, build and CI, reliability, complexity or dead code —
and success can be expressed as a measured before/after. Do not use for feature
work with no measurable criterion, for a quick opinion, or when the user only
wants analysis.

## Scope and entry
- Work only inside the current project root, resolved at runtime from the working
  directory. Never modify the skill itself, the hosting harness, global config,
  the T3 host, or another project.
- Re-derive the project from disk on every run: read its own agent rules,
  contributor docs, build manifests and CI workflows, plus current git status,
  branch and remote. Do not trust remembered facts about the repo.
- Deploy config, secrets, public API, schema, auth, data migrations and destructive
  operations are out of scope without explicit approval. Stop and ask.
- Do not claim a change is live. Deployment is a separate, explicitly approved action.

## Non-negotiable proof contract
- Every factual claim carries the command that produced it, its output and exit
  code. Label OBSERVED (I ran it), INFERRED (I reasoned it), ASSUMED (unrun).
- No comparative claim — faster, cleaner, more robust — without a number, or an
  explicit admission that it is a value judgment.
- Pre-register the predicted delta BEFORE editing. Post-hoc reinterpretation is
  banned: if the predicted number did not move, the change is reverted.
- One reversible change at a time. Never bundle refactor, behaviour and perf.
- Guard test: the regression test must fail on old code and pass on new —
  demonstrated, not asserted.
- Falsify your own win: cold cache, different process, alternate config or
  timezone, edge case. Report where it breaks.
- Self-report is not proof. Re-run independently or get a fresh reviewer where
  possible, and mark exactly what was independently checked.
- No commit or push unless asked. Leave the working tree reviewable and the repo green.

## Stage 0 — Budget and ledger
- Read the project's improvement ledger if one exists; skip re-measuring results
  that are still valid, and record what was previously reverted.
- Set the budget before measuring: time, runs, improvement cycles, goal metric,
  stop conditions. Default: bounded baseline, bounded cycles.
- If the repo is already green on the goal metric and no user-visible pain remains,
  STOP and say there is no work. Do not invent work to justify the loop.

## Stage 1 — EVALUATE (bounded baseline)
Discover the real commands from the repo's own config; never invent them. Run them
and paste actual output and exit codes for: test totals and runtime, flaky tests
(repeated runs), type errors, lint, build time, artifact size, p95 of the main path
(repeated runs when cheap), coverage of critical modules, dependency audit, largest
and most complex files, unreferenced exports. Table only. Metrics that cannot lead
to a change go in an "unmeasured, cheapest probe" note. Stop when the budget is spent.

## Stage 2 — PROVE the problem
Take a bounded set of top candidates. Give each a stable ID derived from the
symptom and reproducing command. For each: reproducing command, quantified cost,
effort estimate, and cost-per-effort rank. Reproduce it at least twice; a flake is
reproducible only when its failure rate is measured. Drop anything you cannot
reproduce and name what you dropped. A candidate with no command tying it to the
goal metric is ASSUMED and is not eligible for a fix. Check the ledger before
selecting work: a REVERTED or BLOCKED candidate is ineligible unless its measured
cost changed materially, and that change must be shown as evidence.

## Stage 3 — IMPROVE one thing
Write the prediction first: metric, expected delta, confidence, revert condition.
Apply one reversible change. Add the guard test and prove it red on old code and
green on new. Keep the diff reviewable; one change per cycle.

## Stage 4 — PROVE the improvement
Re-run the identical command under identical conditions as the baseline. Report
before/after with variance (median and p95 for performance). Run the falsification
checks. If the prediction fails: revert, record why, count the cycle, and continue
or stop. If it holds: verify independently where possible, then keep. Verdict per
change is KEPT, REVERTED or BLOCKED. Use SHIPPED only after an explicit commit request.

## Stage 5 — REPEAT
Loop stages 2–4 until the goal is met, the budget is exhausted, no reproducible
cost remains, or an approval boundary appears. Cap the number of cycles. At the
start of EVERY cycle, re-measure and re-rank the whole board, then work the highest
remaining cost-per-effort candidate — the review decides the next target, not
inertia. A candidate with two failed predictions is quarantined for the run and
you pivot to the next item; quarantine does not end the loop. Never reopen a
REVERTED or BLOCKED candidate unless its measured cost changed materially, and say
what changed. After each cycle, append a ledger row: candidate ID, hypothesis,
command, before, predicted, after, verdict, revert reason. Re-read the ledger
before the next cycle so a failed experiment is never repeated. The ledger is
process metadata, not a candidate fix; keep it out of production diffs and do not
commit it unless asked.

## Stage 6 — Definition of done
Before/after table with variance; verdict per change; what was reverted; what remains
unmeasured with the cheapest next probe; repo green status; working-tree status; the
next highest-value candidate. Never finish with "faster" or "cleaner" alone.

## Stop rules
Stop immediately when: the budget or cycle cap is exhausted; the repo is already
green; no cost is reproducible; the whole board is quarantined; the change needs
API/schema/auth/data/deploy approval; or measuring costs more than the problem. A
failed prediction quarantines that candidate and pivots; it does not stop the run.
Say what stopped you.

## Anti-overfit / anti-reward-hack guard
Keep the rules general enough to survive a different repo. Do not tune thresholds
to one codebase, claim a win from a self-reported benchmark, count an unrun command
as evidence, let a proxy metric replace the user's actual goal, or keep a change
whose only proof is that a test was rewritten. A shortcut that wins today but breaks
on a nearby variant is a defect, not an improvement.
