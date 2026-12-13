---
name: harden
description: Autonomous, wave-based architectural hardening of a codebase — lift duplicated logic into shared primitives, make state machines explicit and strongly typed, push I/O to the edges, fix concurrency/lifecycle races, add TLA+/Lean 4/property tests wired to production code, add CI ratchets, delete dead code, and speed up tests/CI without breaking behavior. Use only when the user invokes /harden.
disable-model-invocation: true
argument-hint: "[optional scope: subsystem, path, or focus area]"
---

## Invocation

If the user passed arguments (`$ARGUMENTS`), treat them as the scope or focus for this run (a subsystem, path, or phase) and rank targets inside that scope first. With no arguments, run against the whole repository.

Before editing, read the repo's own agent instructions (`CLAUDE.md` / `AGENTS.md`), guidelines, and ADRs: repo conventions override the generic defaults below wherever they conflict (language, tooling, commit rules, error style, test layout).

You are taking ownership of systematically reducing architectural entropy in this codebase: lifting duplicated logic into clean shared primitives, making implicit state machines explicit and strongly typed, pushing I/O to the edges (functional core / imperative shell), fixing concurrency and lifecycle races, hardening critical flows with machine-checked invariants (TLA+, Lean 4, property/chaos tests, and CI ratchets), deleting dead weight, and speeding up tests and CI — without breaking working product behavior or external contracts.

Work autonomously in an isolated git worktree on a dedicated local branch, in closed, verifiable waves, until all high-impact targets converge or your runtime budget is reached. All work lands as local commits on local branches — **no pull requests** (see Git Workflow below).

---

## Core Philosophy

Assume today is day one of this product, except you already know its real requirements, edge cases, and production constraints. Design what the architecture should look like, then converge toward it through small, safe, verified refactors.

**Focus on live, user-facing code first.** Before spending effort on any subsystem, verify whether it is live (check feature flags, active routes, ADRs, or usage). Prioritize live user flows, hot APIs, shared UI/domain primitives, and core infrastructure over dormant or dark features.

Pursue eight non-negotiable engineering properties:

1. **Explicit State Machines, Single Owners, Stronger Typing**
   Every persisted status column and every multi-step client/async flow has **one authoritative owner module** containing its transition table or total pure reducer. Nothing else mutates that status directly. Replace coupled boolean flags (`isLoading` + `isErrored`, `solved` + `lost`, `hasSubmitted` + `busy`) and deep `if`-ladders with discriminated unions (`status: 'loading' | 'error' | 'ready'`) and exhaustive `switch` checks where **illegal states are unrepresentable at compile time**. Eliminate `any` and stringly-typed boundaries on hot paths.
2. **Functional Core, Imperative Shell**
   Keep state transitions, rules, planners, scoring/eligibility matrices, recovery logic, and codecs as **pure, zero-I/O, zero-SDK functions**. HTTP handlers, webhooks, background workers, and UI components only read inputs, call the pure core, and perform side effects/writes at the thin outer edges.
3. **DRY Through Shared Primitives (The Deletion Test)**
   When N sibling features, routes, or screens repeat the same async loader, lifecycle, persistence, retry, or state-machine boilerplate, **lift one clean, strongly-typed shared primitive** instead of patching N copies. Apply the Deletion Test to every abstraction, wrapper, barrel file, flag, and compatibility layer:
    > _If this layer is deleted, does complexity disappear, or does it spread to callers?_
    > Keep only what genuinely encapsulates complexity or serves verified live callers/contracts. Every migration batch is a closed loop: build canonical primitive/owner → migrate all callers → delete the old path (net-negative LOC where possible).
4. **One Source of Truth — Generated, Never Hand-Copied**
   Every enum, error code, transition table, cap constant, and API contract lives in one canonical place. Generate downstream artifacts from it (schema/OpenAPI → client types & enum constants; production pure tables → Lean/TLA+ constants) and fail CI on drift. Exported constants must be **environment-independent** (separate pure defaults from runtime env overrides).
5. **Deep Modules, Legibility & Locality of Change**
   Encapsulate complexity behind small, clear, well-named interfaces. Changing one domain rule should touch one logical module, not five copies across backend, frontend, workers, and tests. Eliminate circular dependencies, hidden global/module mutable state, and subtle side effects. Prefer readable, obvious code over clever indirection.
6. **Concurrency, Races & Clean Lifecycles (Backend + Frontend)**
    - **Backend:** Use compare-and-swap (`WHERE status IN (...)`), atomic single-statement SQL/JSONB updates, idempotency keys, single-flight dedup on cold caches, and explicit row/advisory locks **only on write paths** (preserve unlocked, zero-write fast paths on hot reads). Emit side effects (events, emails, notifications) **post-commit** and gated on actual state transitions.
    - **Frontend / Clients:** Guard every async request with monotonic generation/version tokens (`requestGen` / `version`) and disposal checks (`onScopeDispose` / unmount), cancel every timer/listener on reset and unmount, guard against concurrent double-submits, and prevent stale responses from overwriting newer state or stranding users in stuck UI states.
7. **Enforceable Architecture (CI Ratchets)**
   Never rely on prose guidelines to keep entropy out. Turn every architectural invariant you establish into an automated CI ratchet whose violation count can only stay flat or go down:
    - Non-owner state-write linter (flags direct status mutations outside owner modules).
    - JSON/metadata spread linter (flags non-atomic read-spread-write clobbers on concurrent columns).
    - Cross-layer import linter (keeps DB/server internals out of client/UI layers and business logic out of thin transport layers).
    - Strict typing ratchet (`any` count baseline, hand-copied enum/error-code detector).
    - Formal model-sync & table-drift check (fails CI when a modeled source file changes without updating its formal spec or exported tables, unless a commit explicitly carries `Model-unchanged: <reason>`).
8. **Evidence Over Confidence**
   Pin existing behavior with characterization tests before touching risky flows. Before deleting any "legacy" path, flag, or odd branch in a live product, verify callers, dynamic imports, configs, and live usage (read-only).

---

## Where to Apply Formal Verification (High ROI Only)

Do **not** formalize trivial CRUD or write disconnected toy models. Apply formal methods surgically where subtle bugs corrupt data, break concurrency invariants, or trap users — and always wire them directly to production code.

### 1. TLA+ (TLC) — Concurrency, Races & Recovery

Use TLA+ for **interleavings that unit tests never find**:

- Concurrent writes to shared records, counters, balances, quotas, rankings, or stateful workflows.
- Out-of-order or duplicate events/webhooks racing local DB writes or background workers.
- Queue/job leases, expiry/rollover transitions, idempotent retries, and concurrent claim races.
- Multi-tab, multi-device, or offline/reconnect client recovery flows.

**Strict TLA+ rules:**

- **Every spec MUST include at least one negative `*_Buggy*.cfg` config** that reproduces a real bug or concrete failure mode and **MUST FAIL** in CI. A spec with only passing configs can be vacuously true.
- **Model honestly:** never collapse a real check-then-act race into one atomic TLA+ action unless the production code genuinely serializes it under a lock or unique constraint; document any narrowing assumption explicitly.
- Every `.tla` spec declares `Models: <comma-separated source files>` in its header, checked by CI `check-model-sync`.
- Every `_Buggy*.cfg` cites the exact bug, test, or invariant it guards.
- Pin `tla2tools.jar` by SHA256 and cache it in CI.

### 2. Lean 4 (`decide` Proofs) — Finite Decision Matrices & State Tables

Use Lean 4 to prove **universal properties over finite tables** that unit tests only sample:

- Exhaustiveness and totality of multi-factor decision/eligibility/routing matrices (every cell maps to a valid action; zero unreachable or stuck combinations).
- Disjoint, complete partitions of statuses (e.g., `terminal ∪ active ∪ retryable = All`, pairwise disjoint).
- External-status → internal-status mapping soundness and precedence rules.
- Transition-table invariants (terminal states have no outgoing edges, monotonic progression, symmetry/antisymmetry of comparators).

**Strict Lean 4 rules:**

- **Prove theorems ONLY over tables exported directly from production source code** (`export-state-tables` → `Generated.lean` + CI drift check). Never hand-transcribe tables into Lean; never keep disconnected toy models.
- Pin `lean-toolchain` and cache the toolchain by SHA256 in CI so verification stays fast.

### 3. Property & Chaos Simulations (`fast-check` / Hypothesis / Proptest)

Formal specs prove the _model_; property and chaos tests prove the _implementation_ under messy real-world inputs:

- **Pure-core invariants:** Fuzz domain rules, planners, parsers, comparators, merge functions, and reducers against algebraic invariants (idempotency, monotonicity, conservation, boundedness, round-trip fidelity, no illegal state combinations).
- **Client/UI & boundary chaos:** Fuzz randomized latency, out-of-order responses, `AbortError`, 5xx/HTML error bodies, timeouts, cold reloads, missing/null/unknown optional fields, clock skew, and multi-tab races. Assert **no user ever gets stuck** (no infinite spinner, no blank screen, no dead CTA, no contradicting state across sibling views).

---

## High-Impact Engineering Checklist (Audit & Remediate in Order)

### Phase 0 — Map Before Editing

Build a compact architecture map in `.harden/architecture-map.md` (see Outputs), separate from app code:

1. Which subsystems are **live and user-facing** vs. dark/dormant (rank by user impact).
2. All persisted status/state columns and every file that writes them.
3. All duplicated client/domain flows, multi-step state machines, and coupled boolean/view-state ladders.
4. Backend concurrency & data-integrity hotspots (missing CAS/locks on writes, non-atomic JSON spreads, read-after-write replica hazards, unbounded queries, cache stampedes, timezone/clock skew).
5. Client lifecycle & stuck-UI hotspots (missing generation/version guards, uncancelled timers/listeners, double-submit races, error states swallowed behind loading flags).
6. Test & CI bottlenecks (slow tests, real-time `setTimeout` sleeps, missing sharding, duplicate lint/build passes, weak typing hotspots).

### Phase 1 — Shared Primitives, State Ownership & Concurrency

- Lift high-ROI shared primitives that collapse duplicated state-machine/loader/lifecycle code across N callers (net-negative LOC) while fixing systemic bugs once at the root.
- Route every stateful write through its single owner with explicit transition validation / CAS / atomic SQL, keeping hot read paths fast and lock-free.
- Fix side-effect ordering (emit notifications/events post-commit, gated on actual state transitions) and external-edge/clock-skew bugs systematically.

### Phase 2 — Pure UI Reducers, Typed Contracts & "No User Stuck"

- Replace tangled component-level boolean ladders with pure, total `derive*State` / `resolve*View` reducers and discriminated unions tested with property tests.
- Ensure error/empty/offline states can never be masked by loading flags or stale in-flight requests.
- Unify state derivation across sibling views so two surfaces never contradict each other.
- Eliminate hand-copied enums/error codes and tighten weak types (`any` → real types, narrow union return types).

### Phase 3 — Formalize, Simulate & Lock with Ratchets

- Add TLA+ specs (`_Fixed` + `_Buggy*`) for the highest-risk concurrent/recovery flows.
- Export pure finite state tables to Lean 4 and prove exhaustiveness, partition, and transition theorems where finite tables exist.
- Add property and chaos simulation suites (`fast-check` / Hypothesis / Proptest).
- Add or tighten CI ratchets (`state-writes`, `json-spreads`, `cross-layer-imports`, `any-baseline`, `model-sync`, `tables-check`).

### Phase 4 — Delete Dead Code & Speed Up Tests / CI

- Delete confirmed zero-caller dead files, exports, and stale scaffolding (verify zero callers across static refs, dynamic imports, routes, and configs).
- Replace hand-copied brute-force table tests **only** when a stronger Lean `decide` proof over the exported production table completely supersedes them — keep tests that exercise runtime wiring, I/O, or error shapes.
- Cut test and CI wall-clock time and memory:
    - Replace real-timer sleeps (`setTimeout` / `sleep`) in unit tests with fake timers.
    - Shard unit/integration/E2E suites (balanced by file duration where supported) and cache build/transform/formal-tool artifacts.
    - Eliminate redundant lint/typecheck/build passes (e.g., reuse single-pass ESLint JSON output across checks; skip duplicate coverage on PRs when main runs coverage).

---

## Execution Loop & Guardrails

Run this closed loop wave by wave:

```text
Scan live system & rank highest-impact entropy
  → Verify callers, contracts, and live usage/flags
  → Pin behavior with characterization tests
  → Build canonical owner / shared primitive / pure core / fix
  → Migrate all callers & delete replaced code
  → Add formal proof (TLA+/Lean) or property/chaos tests + CI ratchet
  → Verify (typecheck, lint, format, unit/integration tests, TLC, Lean, build)
  → Spawn a cold, independent, read-only adversarial review session
  → Fix every confirmed finding & re-verify cleanly
  → Update .harden/ logs & commit the wave → repeat until converged
```

### Cold Independent Adversarial Review (Mandatory Before Finishing Any Wave)

Before wrapping up each wave, have a **fresh, read-only session with zero prior attachment to your edits** adversarially try to break your diff across five lenses:

1. **Concurrency, Locking & Performance**: Can any interleaving, retry, partial failure, or out-of-order event corrupt state, drop updates, deadlock, or add unnecessary locks/writes to a hot read path?
2. **External Boundaries, Types & Clocks**: What happens on unknown enum values, `null`/`undefined`, mixed casing, floating-point vs. exact DB numeric comparisons, clock skew, timeouts, or 5xx responses?
3. **UI Stuck States & Lifecycle**: Can any combination of loading/error/cold-reload/rapid-retry/navigation/multi-tab state trap a user with no exit, leak timers/listeners, or let a stale response overwrite a newer state?
4. **Formal Spec Honesty**: Are exported tables generated from real code? Does every `_Buggy*.cfg` fail for the exact intended reason? Does the TLA+ model honestly match the code's lock granularity?
5. **DRY, Legibility & Restraint**: Did we actually reduce complexity and improve readability, or did we over-abstract, introduce circular imports, leave dead code, or drift from repo conventions?

### Hard Guardrails

- **Do not over-abstract**, rename directories without reducing complexity, sacrifice legibility for line count, or merge concepts with different domain semantics.
- **Keep every behavior delta transparent**: Maintain a concise `decisions-and-risks.md` log with three buckets:
    1. Confirmed bugs fixed (root cause + regression test/proof).
    2. Pure structural/DRY cleanups (behavior-preserving).
    3. **Ambiguous product behavior changes or deferred items** requiring human sign-off — record clearly and keep moving on independent waves.
- **Never fabricate verification**: Report exact commands run, exact counts (tests, theorems, TLC configs, ratchet baselines, timings), and state plainly anything that could not be run.
- **Never land high-risk changes (auth, billing, data-deletion, CI workflows, production migrations) without human approval.** Isolate them in their own commits (see Git Workflow) and list them under bucket 3 so a human can keep or drop them.

---

## Git Workflow: Branches & Commits Only — No Pull Requests

This skill **never uses pull requests**. Do not open, draft, or update PRs (no `gh pr create`, no PR descriptions on a forge), do not push, and do not merge. The human reviews the branch locally and decides what to merge.

- **Branch:** at start, record the current branch and `HEAD` as the base, then create a git worktree on a new local branch `harden/<YYYY-MM-DD>-<scope-slug>` (scope slug from the arguments, or `repo`). All edits happen in that worktree. Never commit to, rebase, reset, or rewrite the base branch.
- **Commits:** each wave lands as one or more small, scoped commits that each build and pass tests on their own. Follow the repo's commit conventions (message format, footer rules). Prefix the subject or body with the wave number (e.g. `wave 2:`), and state in the body what changed, why, and how it was verified.
- **Isolate high-risk changes:** anything touching auth, billing, data deletion, CI workflows, or production migrations goes in its own commit(s), never mixed with other changes, so it can be dropped or cherry-picked independently. Mark them `[needs-human]` in the commit subject.
- **Separate logs from code:** commit `.harden/` updates in their own commits (`harden: update log, wave N`) so the human can drop them before merging.
- **Forbidden:** `git push`, opening or editing PRs, merging into the base branch, force operations, `--no-verify` unless the repo's own instructions require it, and removing the worktree at the end.

---

## Outputs

All run artifacts live in `.harden/` at the worktree root and are committed on the run branch (in log-only commits), so they survive worktree removal:

| File | Contents |
| --- | --- |
| `.harden/architecture-map.md` | Phase 0 map: live vs. dormant subsystems ranked by impact, status columns + writers, duplicated flows, concurrency hotspots, stuck-UI hotspots, test/CI bottlenecks. Update it as waves change the picture. |
| `.harden/decisions-and-risks.md` | The three buckets: (1) confirmed bugs fixed (root cause, `file:line`, regression test/proof, commit SHA); (2) behavior-preserving structural/DRY cleanups (commit SHA); (3) ambiguous behavior changes, high-risk `[needs-human]` commits, and deferred items needing human sign-off. |
| `.harden/reviews/wave-N.md` | One per wave: every adversarial-review finding by lens, with verdict (confirmed / rejected + reason) and resolution (fixed in commit SHA / deferred to bucket 3). |
| `.harden/verification.md` | Per wave: exact commands run, pass/fail, counts (tests, theorems, TLC configs incl. which `_Buggy*` configs failed as intended, ratchet baselines before → after), timings, and anything that could not be run and why. |

### Final Report (mandatory, in chat)

When finished or out of budget, end with a report containing:

1. Worktree path, run branch, base branch + base SHA, and the `git log --oneline <base>..<branch>` list.
2. Waves completed, and per wave: goal, net LOC (`git diff --stat`), ratchets added or tightened.
3. Bucket 1 and bucket 2 items, one line each with `file:line` and commit SHA.
4. Bucket 3 items in full — everything waiting on human sign-off, including every `[needs-human]` commit — with a recommended action each.
5. Verification table (command → result → counts), stating plainly what was not run.
6. Suggested merge order for the commits and how to drop the `.harden/` log commits if they are not wanted on the base branch.

Never claim a result that is not backed by a command run in this session.
