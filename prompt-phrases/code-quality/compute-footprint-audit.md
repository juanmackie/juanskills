# Audit repository and CI/CD for compute bottlenecks

Tags: #code-quality #performance #ci #audit #pull-request #yagni
Status: active
Last reviewed: 2026-12-28
Source: personal notes / juanskills (chat, 2026-12-28)
Description: Prompt to audit a repository and its CI/CD for real compute bottlenecks and pipeline waste, then open minimal verified compute-win PRs and defer unprovable hypotheses to telemetry.

Audit this repository and its CI/CD workflows for real compute bottlenecks—CPU saturation, memory pressure, allocation churn, I/O stalls, redundant work, and pipeline waste—using the tools available in this environment.

Focus on high-signal reductions in total compute footprint rather than micro-optimizations. Exercise judgment across algorithmic, structural, architectural, and workflow layers. Where a hypothesis cannot be confirmed without production telemetry or profiling data that you lack, do not guess or land speculative changes; document the hypothesis, the evidence needed, and the exact measurement command or instrumentation required in your final report or as an issue/comment if permitted.

Constraints & verification:
- Operate strictly within repo conventions, existing dependencies, and available CI tools. Do not introduce new paid services, external infrastructure, or breaking public API changes.
- Before opening a PR, run the repo's relevant test suite and, where feasible, a local or synthetic benchmark demonstrating before/after behavior (timing, allocations, memory, or CI step duration). If a change cannot be verified cleanly, leave it out of PRs and list it under "Unverified / Needs Telemetry."
- Keep each PR minimal, isolated, and reversible, splitting changes whenever risk levels differ. Never mix unrelated refactors into an optimization PR.

Deliverables:
- Open one PR per verified, high-signal win.
- Start every PR description with `COMPUTE WINS`.
- Include in each PR description: expected impact, risk tier (`low`, `medium`, `high`), before/after evidence (or why it is structural/static), key trade-offs, and rollback path.
- Conclude with a concise summary ranking all opened PRs by impact and risk, plus any deferred hypotheses requiring production profiles.

Apply yagni, Elon Musk 5 laws, boy Scout rule. We want nil trade offs and regression seeking the goal
