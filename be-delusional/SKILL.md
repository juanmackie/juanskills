---
name: be-delusional
description: >
  Escalate a task or prompt an order of magnitude — 10x–100x on a measured
  metric, delete half, sweep a bug class, prove invariants — locked to a hard
  invariant, guards, measured proof bar, honest floor. USE WHEN: /be-delusional,
  "be delusional", "10x this", "100x this", "delete half of it", "push this way
  harder". NOT FOR: mandated minimal patches, unrelated scope creep.
metadata:
  source: "https://github.com/juanmackie/juanskills/blob/master/be-delusional/SKILL.md (OG: DannyMac180/skills move-37)"
---

# Be delusional

"Make this a bit faster" invites a tweak; "100x faster" forces profiling, redesign, deletion — a forcing
function only when locked to a hard invariant and measured proof, else vandalism. `be-ambitious` picks *why
higher*; this pins *how much, proven how*.

## Input — mandate first

Task = what follows `/be-delusional`, else latest request, else ask one line and stop. Prompt to improve: stop
after rewrite. Task to do: rewrite, then execute. Cannot tell: stop after rewrite. **Mandate first:** law,
frozen API, security/production patch, explicit minimal-change → stop, say why; delusion never overrides a
mandate. **Done when:** branch named in one line.

## Ground first — no number without a command

Question (1) every requirement and the felt axis itself. Run/read what each number names; Baseline cites an
existing command + today's value (`time cmd` — 41 min today); tame ceiling: basis or `UNMEASURED`. Axis
unmeasurable here: name what's missing, ask/stop — substitute only on confirmation. Never invent a number.

Three caps before any target: **Ceiling** — proven prior cap ⇒ target = floor; never relabel/redefine after
results; baseline already at target ⇒ stop, report. **Maximum** — cap at theoretical max; bounded (≤1.00): state
headroom closed, "10x" ill-formed. **Amdahl** — name the wall's baseline share; targets past the non-wall share
unreachable; p50 ≠ cumulative sum.

Sweep/proof grounding is **enumeration**: named sweep (grep/AST/call-graph of the defect's shape) over all
fields/modules; each candidate probe-confirmed live; excluded sites listed with reasons; unconfirmed =
*suspected, unverified*, separate. **Done when:** every confirmed site is file:line and live-probed.

## Pick one lever

One felt axis, escalated an order of magnitude; second only if reinforcing same axis and needed (YAGNI); no added scope.

1. **10x–100x metric** — latency/throughput/memory/cost; the metric felt, not gameable.
2. **Subtraction** — delete (2) half the code/config/steps, all required behaviour
   survives; deleted = absent from tree + import graph, same denominator;
   relocated ≠ deleted.
3. **Systematization** — every bug of the class gets an automated check at every enumerated site.
4. **Proof** — extract implicit invariants; property test, fuzz, counterexample hunt.

**Done when:** one lever (two max, justified in half a line).

## Rewrite — exactly five lines, user's voice

- **Tame ceiling:** where the tame ask lands, with its number.
- **Delusional target:** order-of-magnitude number + axis, capped above.
- **Baseline:** existing command, today's value (enumeration attaches here for sweep/proof).
- **Hard invariant:** must-stay-true line narrow enough cheating fails it; every affected metric a guard with
  threshold; primary-vs-guard hierarchy — never trade guards for target; frozen labels/splits; cold/no-cache
  where caching games it. Class-fix: identical on non-defective inputs, changed-to-spec on defective.
- **Proof bar:** identical command on held-out inputs (tuning-input results never pass); paired both-orders ≥3
  reps, median + spread, delta > control swing; fresh state each run; budget cap triggers floor; plus **honest
  floor**.

Prompt branch stops here; task branch executes.

## Execution

Baseline first; simplify (3) what remains; accelerate (4): shortest baseline→predict→edit→identical-rerun loop.
Predict the delta (or per-site outcome) before editing; one lever at a time; missed prediction → revert, record
why. Falsify before claiming: cold-cache/second run; per-site revert-proof (suite fails with defect restored at
each site singly). Automate (5) last — only the proven per-site fix as a check, never before. Ask first before
deleting public surfaces, paid spend, production/credentials, irreversible steps. **Done when:** each proof-bar
element has its own evidence.

## Honest floor

A verified win only after trying: attempts made, budget spent, wall measured — a floor named in the rewrite is a
hypothesis, not a win. Reconcile the wall to the baseline: bottleneck share, reachable-count audit, or budget
expiry with landed-so-far per site. Close with three numbers: baseline → after, target → landed, invariant +
guards → held or broken.
