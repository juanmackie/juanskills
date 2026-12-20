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
| Small reversible changes | code-quality/small-reversible-changes.md | Minimum-diff, high-locality edits |
| Continuous maintenance | code-quality/continuous-maintenance.md | Dead code, flags, flaky tests cleanup |
| Executable architecture | code-quality/executable-architecture.md | CI-enforced modularity and standards |
| Codebase audit | code-quality/codebase-audit.md | Find and fix broken/inconsistent code |
| Workaround comments | code-quality/workaround-comments.md | Identify and remove hack comments |
| Deeper rewrite approach | meta/deeper-rewrite-approach.md | Top professional methodology |
| Reduce test suite | testing/reduce-test-suite.md | Cut low-value tests |
| Delete dead code | testing/delete-dead-code.md | Remove dead code before/after |
| Ten-x improvement plan | misc/ten-x-improvement-plan.md | 10x improvement plan |

## Usage Rules

- One topic per file. Do not append new prompts to an existing file.
- Use kebab-case file names.
- Keep folder depth to 2-3 levels max.
- Add a header block to every file: title, tags, status, last reviewed, source, description.
- Never edit the original `Snippets` file until all replacements are verified.
