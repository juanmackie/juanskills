# Prompt phrases

Curated engineering prompts, directives, and quick-reference snippets. One prompt per file,
grouped by topic and generated from each file's header block.

- [Interactive index](../index.html) — searchable, filterable across all 37 prompts and the skills
- [Repository index](../README.md) — all skills and prompt phrases
- Rebuild every index page: `python3 scripts/build_index.py`

## Topics

- [Architecture](#architecture) (7)
- [Code quality](#code-quality) (14)
- [Meta](#meta) (11)
- [Misc](#misc) (1)
- [Testing](#testing) (4)

## Architecture

| Prompt | File | Tags | Description |
|--------|------|------|-------------|
| [Agent locality & small blast radius](architecture/agent-locality-blast-radius.md) | `architecture/agent-locality-blast-radius.md` | #architecture #ddd #ai-agents | Prompt to organize code by domain/business capability with strict boundaries and small blast radius. |
| [Data-oriented design rewrite](architecture/data-oriented-design.md) | `architecture/data-oriented-design.md` | #architecture #performance | Prompt to redesign code using data-oriented design principles without relying on caching. |
| [Diagnose and fix the highest-leverage latent reliability flaw as Principal Systems Lead](architecture/principal-systems-lead-latent-flaw.md) | `architecture/principal-systems-lead-latent-flaw.md` | #architecture #reliability #systems-thinking #delegation #verification | Prompt to act as Principal Systems Lead: diagnose and fix the single highest-leverage latent flaw threatening production reliability and operator trust, with verified remediation and no rubber-stamping of delegated work. |
| [Optimise for 100x from first principles](architecture/optimise-100x-first-principles.md) | `architecture/optimise-100x-first-principles.md` | #architecture #performance #first-principles #proposal | Prompt to find a 100x optimisation without new resources by re-examining architecture from first principles against real files and data, then delivering an evidence-backed proposal with a minimal validation path before any change. |
| [Reduce to irreducible constraints and rebuild from zero](architecture/irreducible-constraints.md) | `architecture/irreducible-constraints.md` | #architecture #first-principles #design | Prompt to strip a problem to its irreducible constraints and rebuild the design from zero. |
| [What a principal architect would rewrite first](architecture/principal-architect-rewrite.md) | `architecture/principal-architect-rewrite.md` | #architecture #design-review #prioritization | Prompt to surface what a principal architect would immediately rewrite before starting. |
| [What higher-level abstraction would make this problem disappear](architecture/higher-level-abstraction.md) | `architecture/higher-level-abstraction.md` | #architecture #abstraction #design | Prompt to look for a higher-level abstraction that dissolves the problem entirely. |

## Code quality

| Prompt | File | Tags | Description |
|--------|------|------|-------------|
| [Audit codebase for ontological workarounds](code-quality/ontological-workarounds-audit.md) | `code-quality/ontological-workarounds-audit.md` | #code-quality #audit #domain-modeling | Prompt to enumerate every place code works around an underlying ontological (model/domain) mismatch. |
| [Audit repository and CI/CD for compute bottlenecks](code-quality/compute-footprint-audit.md) | `code-quality/compute-footprint-audit.md` | #code-quality #performance #ci #audit #pull-request #yagni | Prompt to audit a repository and its CI/CD for real compute bottlenecks and pipeline waste, then open minimal verified compute-win PRs and defer unprovable hypotheses to telemetry. |
| [Continuous maintenance and cleanup loops](code-quality/continuous-maintenance.md) | `code-quality/continuous-maintenance.md` | #code-quality #cleanup #technical-debt | Prompt to address dead code, stale feature flags, flaky tests, CI cost reduction, and documentation drift as they occur. |
| [Do the hard, right thing](code-quality/do-the-hard-right-thing.md) | `code-quality/do-the-hard-right-thing.md` | #code-quality #root-cause #workarounds #first-principles #performance | Prompt to reject workarounds, embrace the pain, and fix root causes instead of leaning on caching, timeouts, limits, or caps until the code is actually fast. |
| [Make architecture and standards executable and discoverable](code-quality/executable-architecture.md) | `code-quality/executable-architecture.md` | #code-quality #ci #standards | Prompt to enforce modularity, dependency direction, complexity budgets, and standards via CI and keep navigability high. |
| [Push to the limits of physics](code-quality/physics-limits-hot-paths.md) | `code-quality/physics-limits-hot-paths.md` | #code-quality #performance #hot-paths #first-principles #measurement | Prompt to drive hot paths to measured hardware limits — bandwidth, cycles, cores, or frame time — and keep only proven gains while leaving cold fixes simple. |
| [Radical simplification: cut LOC, break up god files, then do the work via checked sub-threads](code-quality/radical-simplification.md) | `code-quality/radical-simplification.md` | #code-quality #refactor #simplification #loc #legibility #delegation #boyscout-rule | Prompt to force a full-codebase simplification pass: at least 30% fewer lines overall, god files split up, helpers and methods unified for reuse, branching flattened, legibility and interpretability raised, bloat deleted, executed end to end by the agent through sub-threads it checks itself. |
| [Read all code comments and identify workarounds](code-quality/workaround-comments.md) | `code-quality/workaround-comments.md` | #code-quality #comments #hacks | Prompt to find workaround/special-case/hack comments, fix them in place, then remove the comments that justified inconsistent design. |
| [Read this entire project and find everything broken](code-quality/codebase-audit.md) | `code-quality/codebase-audit.md` | #code-quality #audit #refactor | Prompt to audit a codebase for broken, inconsistent, inefficient, or unneeded items. |
| [Replace custom code with open, maintained libraries](code-quality/replace-custom-with-libraries.md) | `code-quality/replace-custom-with-libraries.md` | #code-quality #libraries #build-vs-buy | Prompt to list custom solutions that could be replaced by open, maintained libraries for performance and simplification. |
| [Review for duplication, over-engineering, and Musk's 5 laws](code-quality/musk-five-laws-review.md) | `code-quality/musk-five-laws-review.md` | #code-quality #review #plan #musk-five-laws | Prompt to review a project for duplication and over-engineering, apply Musk's 5 laws, and produce a plan to hand to the Dev team. |
| [Shift left: prevent errors upstream](code-quality/shift-left-error-prevention.md) | `code-quality/shift-left-error-prevention.md` | #code-quality #error-prevention #shift-left #yagni #musk-five-laws #boyscout-rule | Prompt to respond to any correction or discovered problem by fixing the root cause and moving prevention upstream: architecture, data structures and types first, then tests, static checks and upfront validation, all under YAGNI and Musk's 5 laws. |
| [Slop audit: find and remove LLM-added code](code-quality/slop-audit.md) | `code-quality/slop-audit.md` | #code-quality #audit #slop #agents #yagni #musk-five-laws #boy-scout-rule #subagents | Prompt to audit a codebase for LLM slop, adversarially prove each finding is unnecessary, and remove it through verified subagent work. |
| [Small, reviewable, reversible changes and isolation](code-quality/small-reversible-changes.md) | `code-quality/small-reversible-changes.md` | #code-quality #process #code-review | Prompt to default to minimum-diff, high-locality edits and avoid premature abstractions. |

## Meta

| Prompt | File | Tags | Description |
|--------|------|------|-------------|
| [Audit session history for tool-call wall-clock time](meta/tool-call-latency-audit.md) | `meta/tool-call-latency-audit.md` | #meta #agents #performance #latency #audit #pull-request #yagni | Prompt to audit session and execution history for tool-call wall-clock time, quantify wait versus active work, and ship verified PRs for the highest-leverage latency fixes. |
| [Be thorough in analysis and bold in recommendations](meta/be-thorough-and-bold.md) | `meta/be-thorough-and-bold.md` | #meta #analysis #recommendations | Directive to analyze thoroughly and make bold, opinionated recommendations. |
| [Deeper rewrite approach and top professional methodology](meta/deeper-rewrite-approach.md) | `meta/deeper-rewrite-approach.md` | #meta #methodology #architecture | Prompt to define a deeper (not bigger) rewrite: what a top professional would do, raw materials, methods and tools, and independent verification. |
| [Exercise abstract thinking](meta/abstract-thinking.md) | `meta/abstract-thinking.md` | #meta #abstraction #problem-solving | Directive to reason at a higher level of abstraction before solving. |
| [Find where agents were slow or blocked for silly reasons over the last 30 days](meta/agent-inefficiency-forensics.md) | `meta/agent-inefficiency-forensics.md` | #meta #agents #retrospective #efficiency #blockers #postmortem | Prompt to mine the last 30 days of agent history on this machine for work that ran slower than expected or was blocked for silly reasons, and highlight those cases for a step-by-step fix pass. |
| [Identify ten things I most need you to do, and get them done](meta/ten-things-overnight.md) | `meta/ten-things-overnight.md` | #meta #autonomy #judgment #delegation | Prompt to hand the agent free judgment for an autonomous work session: pick the ten highest-need tasks, do them, avoid irreversible or destructive changes, and report back. |
| [Minimal human attention, maximal value](meta/minimal-human-attention.md) | `meta/minimal-human-attention.md` | #meta #autonomy #delegation | Directive to minimize human attention while maximizing delivered value. |
| [Most unreasonably ambitious task](meta/unreasonably-ambitious-task.md) | `meta/unreasonably-ambitious-task.md` | #meta #ambition #ideation | Prompt to identify the most unreasonably ambitious, potentially impossible task worth attempting. |
| [Perspective modeling for communication](meta/perspective-modeling-communication.md) | `meta/perspective-modeling-communication.md` | #meta #communication #writing #agents | Prompt to model the reader's perspective, separate private context from message content, and compress for clarity until a fresh agent understands without clarification. |
| [Rewrite a prompt in field-practitioner language without constraining the model](meta/practitioner-language-rewrite.md) | `meta/practitioner-language-rewrite.md` | #meta #prompting #rewrite #language | Prompt to rewrite a prompt in terms that use a field practitioner's language, and to ensure the instructions will not constrain a future model's intelligence. |
| [Turn past 7 days of choices into standing rules](meta/past-week-choices-to-rules.md) | `meta/past-week-choices-to-rules.md` | #meta #patterns #decision-rules | Prompt to find patterns in the last 7 days of choices and propose precise deterministic rules or standing directions to stop repeating the same decisions. |

## Misc

| Prompt | File | Tags | Description |
|--------|------|------|-------------|
| [10x improvement plan](misc/ten-x-improvement-plan.md) | `misc/ten-x-improvement-plan.md` | #consulting #strategy #plan | Prompt to find high-leverage 10x improvements and produce a plan to execute them. |

## Testing

| Prompt | File | Tags | Description |
|--------|------|------|-------------|
| [Delete dead code and unused dependencies](testing/delete-dead-code.md) | `testing/delete-dead-code.md` | #cleanup #dead-code #testing | Prompt to delete dead code, unused dependencies, finished feature flags, and duplicate helpers without changing behavior, then show before/after. |
| [Design the single test that breaks this design](testing/test-that-breaks-design.md) | `testing/test-that-breaks-design.md` | #testing #design #tdd | Prompt to find the one test that invalidates a design on day one. |
| [Reduce the test suite](testing/reduce-test-suite.md) | `testing/reduce-test-suite.md` | #testing #ci #cleanup | Prompt to cut low-value, duplicative, and flaky tests so the suite is fast, trustworthy, and protective without changing behavior. |
| [Sweep low-value and duplicative tests](testing/test-sweep.md) | `testing/test-sweep.md` | #testing #cleanup #test-suite | Prompt to remove tests that merely re-assert the source, then simplify code no longer constrained by them. |

## Usage rules

- One topic per file. Do not append new prompts to an existing file.
- Use kebab-case file names.
- Keep folder depth to 2-3 levels max.
- Add a header block to every file: title, tags, status, last reviewed, source, description.
- Never edit the original `Snippets` file until all replacements are verified.
