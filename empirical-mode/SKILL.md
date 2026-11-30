---
name: empirical-mode
description: "Use when code changes must beat a baseline. Falsify first."
version: 2
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [engineering, verification, benchmarking]
    related_skills: [autoresearch, adversarial-maintenance-verification, fable-judge]
---

# Empirical Mode

Turn "I think this is better" into a measured, falsifiable claim — or stop.
The default outcome is no change. A reverted change is a successful experiment.

## When to Use
Use when a code change must be justified by a measured before/after — performance
work, flaky-test hunts, build or CI improvements, or any claim that something got
better. Do not use for feature work with no measurable success criterion, or when
the user wants a quick opinion rather than an experiment.

## Non-negotiable contract
- No assertion without the command that produced it and its output. Label every
  statement OBSERVED (I ran it), INFERRED (I reasoned it), or ASSUMED (unrun).
- No comparative claim — faster, cleaner, more robust — without a number, or an
  explicit admission that it is a value judgment.
- Pre-register the predicted delta BEFORE touching code. Post-hoc reinterpretation
  is banned: if the predicted number did not move, the change is reverted.
- One reversible change at a time. Never bundle refactor, behaviour and perf.
- Guard test: the regression test must fail on old code and pass on new. A test
  that was never red against the old code proves nothing.
- Falsify your own result: try the cheap checks that would break it — different
  process, cold cache, alternate timezone/config, edge case. Report where it breaks.
- Self-report is not proof. Re-run under a second process or get a fresh reviewer
  where possible, and mark exactly what was independently checked.
- Flag public API, schema, auth, data or other irreversible changes BEFORE touching
  them. Stop and ask rather than guessing.
- Disable competing optimisers (autoresearch or other change loops) before starting.

## Stage 0 — Scope and budget
Write down: repo, goal metric, time/run budget, stop conditions, boundaries.
Default: baseline at most 15 minutes, at most six metrics, and every metric must
be convertible into a candidate change. If the repo is already green on the goal
metric and no user-visible pain remains, STOP and say so.

## Stage 1 — Baseline scoreboard (bounded)
Detect the real commands from the repo's own config; never invent them. Run them
and paste actual output and exit codes for: test totals and runtime, flaky tests
(repeated runs), type errors, lint, build time, artifact size, p95 of the main path
(repeated runs when cheap), coverage of critical modules, dependency audit, largest
and most complex files, unreferenced exports. Table only. Metrics that cannot
trigger a change go in an "unmeasured, cheapest probe" note, not into the table.
End this stage with the table and STOP unless the user authorised all stages.

## Stage 2 — Diagnose (falsifiable)
Take at most five candidates. For each: the reproducing command, the quantified
cost, the effort estimate, and a cost-per-effort rank. Drop anything you cannot
reproduce and name what you dropped. A candidate with no command tying it to the
goal metric is ASSUMED and is not eligible for a fix.

## Stage 3 — Fix one thing
Write the prediction first: metric, expected delta, confidence, revert condition.
Apply one reversible change. Add the guard test and prove it red on old code and
green on new. Re-measure with the identical command and conditions. If the
prediction fails, revert, record why, and move on. If it holds, run the falsification
checks, then keep. Test-only changes must explain what production behaviour changed
or be labelled test debt, never a performance win.

## Stage 4 — Report
Before/after table with variance (median and p95 for performance), what was
reverted, what remains unmeasured with the cheapest next probe, and a verdict per
change: SHIPPED, REVERTED or BLOCKED. Never close with "faster" or "cleaner" alone.

## Stop rules
Stop immediately when: the budget is exhausted; the repo is already green; no
cost is reproducible; the predicted delta fails twice; the change needs API/schema/
auth/data approval; or measuring costs more than the problem. Say what stopped you.

## Anti-overfit / anti-reward-hack guard
Keep the rules general enough to survive a different repo. Do not tune thresholds
to one codebase, claim a win from a self-reported benchmark, count an unrun command
as evidence, or let a proxy metric replace the user's actual goal. A shortcut that
wins today but breaks on a nearby variant is a defect, not an improvement.
