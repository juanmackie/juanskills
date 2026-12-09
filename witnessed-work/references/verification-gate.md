# Evidence-backed verification gate for agent-harness reviews

When reviewing an agent harness (e.g., Pi agent, coding agent, session environment), use this procedure before delivering any "verified" claim about state changes or recommendations.

## Evidence-class taxonomy (apply to every claim)

These labels are drawn from `last30days/references/evidence-class-taxonomy.md` and apply to any harness review that pairs web/community sources with user-provided filesystem/state evidence:

| Label | When to use | Example from Pi harness review |
|---|---|---|
| `official docs` / `official benchmark` | Vendor docs (NVlabs/SoL-Pi repo docs/configuration.md, compatibility.md, docs/security.md reference) verified via web_extract or github raw text. | SoL-Pi opt-in/disabled-by-default; reducer behavior; version compatibility notes. |
| `vendor claim` | Official docs/community announcement without independent verification. | SoL-Pi claims about efficiency; 0.85.0 ctx.cwd/compaction API interaction risk (docs reference). |
| `community measurement` | Developer/community report (Reddit r/LocalLLaMA, GitHub PR comment, HN). | Reddit thread confirming SoL-Pi is opt-in; PRs (navikt/cplt deny Pi trust store) confirming trust gate work. |
| `statistical / schedule-only` | Session log data, counts, sizes. | 990MB / 350 stale >30d; 411 subagent + 98 workflow calls; 609 goal updates. |
| `blocked / unverified` | Source unreachable, spec unpublished, direct fetch blocked. Must NOT be presented as positive evidence. | `pi.dev/docs/latest/security` direct web_extract returned inaccessible (2026-09-14); recommendation relies on user citation + web-search mirror. |
| `best-practice / no-contradiction` | Security best-practice recommendation where public social evidence is thin (expected), and user's direct file reads verify the exposure. No contradictory source exists. | .npmrc 644 (should be 600); auth.json keys present; rotation recommendation stands without contradiction. |
| `user-provided filesystem` | Direct file reads / find / du / ls from user's workspace (verified independently by agent, not invented). | sol-pi.json; models.json; session roots; auth.json; .npmrc; orphan edlsh/pi-ask-user 176MB. |

Rule: never blend classes. A claim supported by `official docs` + `user-provided filesystem` is a verified claim; a claim supported only by `best-practice / no-contradiction` must be labeled as such explicitly (not presented as a verified fix, only as a recommendation with the mechanism explained).

## Verification-gate procedure (before final message)

1. Define 2-3 binary, testable criteria before acting (e.g., "official docs confirm mechanism is opt-in", "user file evidence shows no contradiction", "direct page unreachable -> label blocked").
2. Execute verification commands (last30days, web_search + web_extract, search_files, direct file reads, verify-claim.py) and capture exit_code + output hash.
3. Build evidence JSON matching `verify-claim.py` schema: **a top-level JSON array** of `{command, started_at, finished_at, exit_code, output_sha256}` (exactly 64 lowercase hex chars for sha-256; future-finished_at must not exceed +5min from now; exit_code must be 0). A wrapper object such as `{"runs": [...]}` is parsed as record 0 and fails — flatten it to the list first.
4. Call `python3 .../verify-claim.py '<claim text>' --evidence <file>`; only declare the review verified if result is `Status: PASS` with `Risk: low`.
5. On FAIL: fix format (missing fields, non-hex sha, future timestamp) rather than inventing claims; never present a lower evidence class as a higher one.

## Pitfalls

- Pitfall: `blocked / unverified` is not the same as "absent". When a docs page is unreachable, label the gap explicitly (`direct fetch blocked — rely on user citation + mirror reference`) rather than silently adopting the user's claim as independently verified.
- Pitfall: `verify-claim.py` requires exit_code=0 and exact 64-char hex sha-256 of the captured stdout+stderr. Do not invent these; rerun the verification command if needed. A PASS requires at least one valid evidence record per claim class involved.
- Pitfall: **keep blocked findings out of the evidence array.** A legitimately failing probe (non-zero exit, e.g. a dead pinned route) makes the whole evidence file FAIL even when every completion record is valid. Record blocked findings in a separate note file and cite them in the message, not in the evidence JSON.
- Recipe: run the verification chain once as `bash -lc '<cmd>' > evidence/<id>.out 2>&1; echo $?`, then hash that file — the file, not the terminal echo, is what `output_sha256` covers, and re-running the chain for every artifact wastes a cycle.
- Pitfall: a session that runs smoothly with no contradictions and produces no new durable technique still warrants this evidence-back verification when the user's deliverable is a confirmation/review report (like this Pi harness review). Without it, the confirmation is an unverified claim.
