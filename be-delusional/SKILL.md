---
name: be-delusional
description: >
  Push a task or prompt an order of magnitude before starting: 10x–100x on a
  measured metric, delete half the code, turn every past bug into an
  automated check, or prove the invariants — always paired with a hard
  invariant and a measured proof bar. Rewrites the tame prompt into a
  grounded, falsifiable one; when handed the work, executes it with a
  before/after measurement and an honest floor. USE WHEN: /be-delusional,
  "be delusional", "10x this", "100x this", "delete half of it", "sweep every
  past bug", "push this way harder". NOT FOR: unrelated scope creep, or tasks
  where a minimal conservative patch is mandated.
OG Source: https://github.com/DannyMac180/skills/tree/main/move-37
---

# Be delusional

Lauren Tan: "your prompts should feel a little delusional." Incremental prompts
get incremental work: "make this a bit faster" invites a tweak; "make this
100x faster" forces profiling, redesign, and deleting whole layers. The target
only pays when it is locked to a hard invariant and a measured proof bar —
without them it is vandalism, with them it is a forcing function.

## Input

The task is whatever follows `/be-delusional`; else the user's most recent
request; else ask for it in one line and stop. Decide what was handed you:

- **A prompt to improve** (meant for another agent or run): stop after the
  rewrite.
- **A task to do**: rewrite it, then execute it — see Execution.
- If you cannot tell which, stop after the rewrite.

## Ground the target first

Escalation only counts when it is measured. Before any number enters the
rewrite, run or read the thing it names: the benchmark command, the test
count, the line count, the log. Done when the rewrite's baseline line names a
command that exists in the repo and the value it produces today. If the
baseline cannot be measured (no command, no access, needs credentials), say so
in one line and pick a lever that is measurable with what is here. Never
invent a number.

For the systematization and proof levers, grounding is an **enumeration**:
trace every live site the bug class can bite — every comparison, key, or
grouping that shares the defect's shape, across every field and module, not
only the field the user's example names — and list them file:line in the
rewrite. A check suite built over an unfixed class locks the bug in.

## Pick the lever

Escalate one axis the user already feels by an order of magnitude. Sharpest
fit first; combine two when they reinforce and the ask genuinely spans both
(10x plus delete half on a cleanup that also owns the slow path):

1. **10x–100x on a metric** — latency, throughput, memory, cost, build time,
   token spend. The metric the user feels, not one you can game.
2. **Radical subtraction** — delete half the code, config, dependencies, or
   steps while every required behaviour survives. Deleting is the point;
   relocating is not.
3. **Total systematization** — sweep the class, not the case: every past bug
   becomes an automated check, every endpoint a contract test, every flag
   exercised.
4. **Exhaustive proof** — extract the implicit invariants and verify them:
   property test, fuzz, counterexample hunt. Prove it or produce the
   counterexample.

Escalate the axis the user named; never add scope.

## The rewrite

One fenced block, in the user's voice, carrying exactly these five lines:

- **Tame ceiling:** what the current ask would land, with its number.
- **Delusional target:** the order-of-magnitude number and its axis.
- **Baseline:** the command that measures today, and today's value.
- **Hard invariant:** the one line that must stay true — named so narrowly
  that cheating cannot satisfy it.
- **Proof bar:** the measurement that proves the target, and the **honest
  floor**: if a wall stops the full target, the evidence that names the true
  ceiling ends the job as a verified win.

Then stop for a prompt, or continue for a task.

### Example

`/be-delusional the nightly import has gotten slow`

- Tame ceiling: an index or two, maybe 20% faster.
- Delusional target: 100x faster nightly import.
- Baseline: `time python -m tools.import_nightly --dry-run` — 41 min today.
- Hard invariant: same rows in, same rows out (staging row count and checksum
  equal); no schema change.
- Proof bar: median of 3 timed runs ≤ 25 s, or a profile that names the wall
  stopping it.

## Execution (a task, not a prompt)

One lever at a time. Run the baseline command first and record the number;
re-run the identical command after each change. Predict the delta before
editing; if the prediction fails, revert and record why. Falsify the win —
cold cache, second run, an edge case — before claiming it. Hitting the honest
floor is a verified win: report the wall and its evidence, not a faked 100x.
End with the three numbers: baseline → after, target → landed, invariant →
held.

## Pitfalls

- A target without an invariant invites corner-cutting; an invariant without
  a measured proof bar invites "done" claims. Both lines are load-bearing.
- A rewrite with no number, no command, or no floor is fluff, not delusion —
  "world-class" and "dramatically" are not numbers.
- A mutation check that reverts already-fixed code proves nothing about the
  live instances: the revert-proof counts only when the class is fixed
  everywhere the enumeration named.
- Delusion is for the target, not the scope: any feature the rewrite adds
  beyond the named axis is one the user never asked for.
