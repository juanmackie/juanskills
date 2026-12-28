# prompt-phrases
































Curated engineering prompts, directives, and quick-reference snippets.
































## Structure
































Each prompt lives in its own file:




























# Prompt Phrases

This directory contains engineering prompts and directives, organized by topic.

## Topics

| Topic | Path | Description |
|-------|------|-------------|
| Data-oriented design | architecture/data-oriented-design.md | Redesign without caching |
| Agent locality and blast radius | architecture/agent-locality-blast-radius.md | Organize by domain, not layers |
| Irreducible constraints | architecture/irreducible-constraints.md | Strip to constraints, rebuild from zero |
| Principal architect rewrite | architecture/principal-architect-rewrite.md | What an architect rewrites first |
| Principal systems lead latent flaw | architecture/principal-systems-lead-latent-flaw.md | Highest-leverage latent reliability flaw, verified fix |
| Higher-level abstraction | architecture/higher-level-abstraction.md | Make the problem disappear |
| Optimise 100x from first principles | architecture/optimise-100x-first-principles.md | 100x without new resources, evidence first |
| Small reversible changes | code-quality/small-reversible-changes.md | Minimum-diff, high-locality edits |
| Continuous maintenance | code-quality/continuous-maintenance.md | Dead code, flags, flaky tests cleanup |
| Executable architecture | code-quality/executable-architecture.md | CI-enforced modularity and standards |
| Codebase audit | code-quality/codebase-audit.md | Find and fix broken/inconsistent code |
| Workaround comments | code-quality/workaround-comments.md | Identify and remove hack comments |
| Replace custom with libraries | code-quality/replace-custom-with-libraries.md | Swap custom code for maintained OSS |
| Ontological workarounds audit | code-quality/ontological-workarounds-audit.md | Enumerate workarounds for model mismatch |
| Musk five-laws review | code-quality/musk-five-laws-review.md | Duplication, over-engineering, 5 laws plan |
| Compute footprint audit | code-quality/compute-footprint-audit.md | Audit repo and CI/CD for compute bottlenecks, open verified compute-win PRs |
| Slop audit | code-quality/slop-audit.md | Find LLM-added slop, adversarially prove it unnecessary, remove it |
| Radical simplification | code-quality/radical-simplification.md | Cut LOC 30%+, split god files, unify helpers, via checked sub-threads |
| Shift left error prevention | code-quality/shift-left-error-prevention.md | Fix root causes, prevent upstream |
| Deeper rewrite approach | meta/deeper-rewrite-approach.md | Top professional methodology |
| Be thorough and bold | meta/be-thorough-and-bold.md | Thorough analysis, bold recommendations |
| Abstract thinking | meta/abstract-thinking.md | Reason at a higher abstraction |
| Minimal human attention | meta/minimal-human-attention.md | Max value per unit of attention |
| Ten things overnight | meta/ten-things-overnight.md | Pick the top ten needs, get them done |
| Unreasonably ambitious task | meta/unreasonably-ambitious-task.md | The most ambitious task worth attempting |
| Past-week choices to rules | meta/past-week-choices-to-rules.md | Turn repeated choices into standing rules |
| Perspective modeling for communication | meta/perspective-modeling-communication.md | Reader model + fresh-agent clarity loop |
| Agent inefficiency forensics | meta/agent-inefficiency-forensics.md | Mine 30 days of agent history for silly slowdowns and blockers |
| Tool-call latency audit | meta/tool-call-latency-audit.md | Audit session history for tool-call wall-clock time, ship verified latency PRs |
| Rewrite in practitioner language | meta/practitioner-language-rewrite.md | Field-practitioner terms without constraining model intelligence |
| Reduce test suite | testing/reduce-test-suite.md | Cut low-value tests |
| Test sweep | testing/test-sweep.md | Remove tests that re-assert source |
| Test that breaks design | testing/test-that-breaks-design.md | Invalidate the design on day one |
| Delete dead code | testing/delete-dead-code.md | Remove dead code before/after |
| Ten-x improvement plan | misc/ten-x-improvement-plan.md | 10x improvement plan |

## Usage Rules

- One topic per file. Do not append new prompts to an existing file.
- Use kebab-case file names.
- Keep folder depth to 2-3 levels max.
- Add a header block to every file: title, tags, status, last reviewed, source, description.
- Never edit the original `Snippets` file until all replacements are verified.
