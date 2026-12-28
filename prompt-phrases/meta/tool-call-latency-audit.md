# Audit session history for tool-call wall-clock time

Tags: #meta #agents #performance #latency #audit #pull-request #yagni
Status: active
Last reviewed: 2026-12-28
Source: personal notes / juanskills (chat, 2026-12-28)
Description: Prompt to audit session and execution history for tool-call wall-clock time, quantify wait versus active work, and ship verified PRs for the highest-leverage latency fixes.

Audit my session and execution history in this codebase to isolate where tool calls burned wall-clock time. Quantify total wait time versus active work, pinpoint the bottlenecks with a credible 10x speedup path, and ship PRs for the highest-leverage fixes.

Desired state and invariants:
- Use whatever investigation strategy fits the repo—parallel subagents, trace parsing, or targeted scripts—rather than a fixed workflow.
- Rank every candidate win by expected speedup and risk (high, medium, low), and separate real latency from one-off noise.
- Apply YAGNI, the five-step engineering algorithm (question requirements, delete unnecessary steps/machinery, simplify/optimize what remains, accelerate cycle time, automate last), and the Boy Scout Rule—leave surrounding code and docs cleaner than you found them without gold-plating.
- Open PRs only for changes that hold up under verification, and start every PR description with `TOOL CALL WINS`.

Deliverables:
1. A concise latency breakdown (wait time, top bottlenecks, and 10x candidates with rationale).
2. Ranked PRs (impact × risk) with before/after measurements and rollback notes.
