---
name: be-delusional
description: >
  Escalate a handed task or prompt tenfold on one measured axis — speed/cost,
  deletion, bug-class sweep, or invariant proof — under a hard invariant and a
  pre-stated proof bar. Use for /be-delusional, "be delusional", "10x this",
  "100x this", "delete half of it", "sweep every past bug",
  "push this way harder". Not for mandated
  minimal or conservative patches.
---

OG Source: https://github.com/DannyMac180/skills/tree/main/be-delusional

# Be delusional
A tenfold target pays only locked to a measured baseline, a hard invariant,
and a proof bar stated before editing; otherwise it is vandalism.

## Input
- Task: text after `/be-delusional`, else the latest request; if none, ask in
  one line and stop. Prompt to improve: rewrite only. Task to do: rewrite,
  then execute. If unclear, rewrite only.

## Ground first — before any number
- Run/read the named benchmark, count, or log. Baseline is done only when the
  rewrite names an existing command and today's value, on the same input,
  machine, and cache state the proof will use. Never invent a number.
- If unmeasurable here (no command, access, or credentials), say so in one
  line and pick a measurable lever; if none exists, stop and name the gap.
- Sweep/proof: grounding is an enumeration. Derive searches from the defect's
  shape — patterns, types, callers — across every field and module, not only
  the field the example names. List live candidates `file:line`; mark dead
  ones with why. Stop only when a second sweep, derived differently (vary
  field, type, or caller), adds no live candidate. Name both searches.

## Pick one lever
Escalate only the axis the user named, by an order of magnitude. One lever per
rewrite and per diff; never add scope. Sequence a second lever only after
re-baselining.
1. **Metric 10x–100x** — latency, throughput, memory, cost, build, tokens:
   the felt metric, not one that can be gamed by narrowing the workload.
2. **Radical subtraction** — delete half the code, config, deps, or steps
   while required behaviour survives. Relocating is not deleting.
3. **Sweep the class** — fix every live enumerated site and add its check;
   fixing only the named case fails, and checks over already-fixed code
   prove nothing about live sites.
4. **Proof** — state the implicit invariants; property-test, fuzz sandboxed,
   or hunt a counterexample, within a stated budget. A bounded pass is
   evidence, not unbounded proof.

## Rewrite
One fenced block, in the user's voice, four fields (an enumeration list may
follow):
- **Target:** lever + axis + order-of-magnitude number.
- **Baseline:** `<existing command>` — today <value> (timed: n, cache state).
- **Hard invariant:** one line that must stay true, phrased so the obvious
  cheat cannot satisfy it (e.g. same rows in/out, by count and checksum).
- **Proof bar:** pass condition fixed before editing — for a metric, median
  of ≥3 timed runs of the identical command — plus the **honest floor**:
  named evidence of the true ceiling (profile, reachability count,
  exhausted enumeration, counterexample search) ends the job; a floor
  claim without it fails.

## Rules outranking the target
- Invariant outranks target: on conflict, cut the target, never the
  invariant. The user may restate the invariant explicitly; re-baseline first.
- Without explicit authorization for that exact change: never weaken or
  delete a test/check, narrow the workload or input, redefine the metric,
  or break a public contract, schema, or persisted data. Destructive or
  production runs: authorized, sandboxed, checkpointed first.
- Count whole cost — tokens, time, money, infra. Buying 10x latency for
  100x tokens is a floor, not a win, unless the user waived the budget.

## Execution
- Checkpoint first (local commit or file copy), then predict the delta for a
  metric lever. One lever's diff at a time; a missed prediction means stop
  and diagnose. Revert this lever's diff if the invariant or proof fails;
  keep the failing evidence.
- Re-run the identical command/input/env. Deterministic counts: one exact
  run, stated as such. Falsify the win: rerun, the other cache state, one
  edge case. Sweep: per-site check plus a mutation spot-check (revert one
  fix -> its check must fail).
- End with baseline -> after, target -> landed, invariant -> held/breached,
  budget used, and floor evidence if invoked.
