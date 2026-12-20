# prompt-phrases

Curated engineering prompts, directives, and quick-reference snippets for the juanskills project.

## Structure

Each prompt lives in its own file, grouped by topic:

| Topic | Path | Tags |
|---|---|---|
| Data-oriented design | `architecture/data-oriented-design.md` | `#architecture #performance` |
| Agent locality & small blast radius | `architecture/agent-locality-blast-radius.md` | `#architecture #ddd #ai-agents` |
| Small, reviewable, reversible changes | `architecture/small-reversible-changes.md` | `#process #code-review` |
| Continuous maintenance & cleanup | `code-quality/continuous-maintenance.md` | `#cleanup #technical-debt` |
| Executable architecture & standards via CI | `code-quality/executable-architecture.md` | `#ci #standards` |
| Codebase audit: broken, inconsistent, dead | `code-quality/codebase-audit.md` | `#audit #refactor` |
| Workaround & hack comment sweep | `code-quality/workaround-comments.md` | `#comments #hacks` |
| Deeper rewrite approach (meta) | `meta/deeper-rewrite-approach.md` | `#meta #methodology` |
| Reduce test suite | `testing/reduce-test-suite.md` | `#testing #ci` |
| Delete dead code before/after | `testing/delete-dead-code.md` | `#cleanup #testing` |
| 10x improvement plan | `misc/ten-x-improvement-plan.md` | `#consulting #strategy` |

## How to add a new prompt

1. Create a new markdown file in the most specific topic folder.
2. Use kebab-case for the file name (e.g., `billing/refund-payment.md`).
3. Add a header block at the top:

   ```
   # Title
   Tags: #tag1 #tag2
   Status: active
   Last reviewed: YYYY-MM-DD
   Source: personal notes / juanskills
   Description: One sentence about what this prompt does.
   ```

4. Commit with a descriptive message.

## Rules

- One topic per file. Do not append unrelated prompts to an existing file.
- Maximum two folder levels deep.
- Keep the original `Snippets` file untouched until every new file is verified.
