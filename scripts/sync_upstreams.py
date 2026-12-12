#!/usr/bin/env python3
"""Fetch each skill's upstream original and update the local copy when it drifted.

Reads upstreams.json, compares every listed skill against its upstream raw file
(whitespace-insensitive at line ends, CRLF-normalised) and rewrites the local
SKILL.md with the upstream text when they differ, re-inserting the repo's
`OG Source:` provenance line after the frontmatter if the local file had one.

The repo copies are *adapted*, not verbatim: this script only prepares a review
diff. .github/workflows/upstream-sync.yml commits the result to a branch and
opens a PR - nothing here auto-merges.

Stdlib only, no auth (raw.githubusercontent.com is public).

Exit codes: 0 all good, 2 at least one upstream could not be fetched.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "upstreams.json")
# never inside the repo - the workflow commits the working tree with `git add -A`
REPORT = os.environ.get("UPSTREAM_SYNC_REPORT",
                       os.path.join(tempfile.gettempdir(), "upstream-sync-report.md"))
RAW = "https://raw.githubusercontent.com/{upstream}/{ref}/{path}"
TIMEOUT = 30


def skill_file(d: str) -> str | None:
    for f in sorted(os.listdir(d)):
        if f.lower() == "skill.md":
            return os.path.join(d, f)
    return None


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "juanskills-upstream-sync"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read().decode("utf-8", errors="replace")


def norm(text: str) -> list[str]:
    return [l.rstrip() for l in text.replace("\r\n", "\n").split("\n")]


def og_source(text: str) -> str | None:
    m = re.search(r"^OG Source:.*$", text, re.M)
    return m.group(0) if m else None


def with_og_source(new_text: str, og: str | None) -> str:
    """Keep the provenance line the repo added, right after the frontmatter."""
    if not og or og_source(new_text):
        return new_text
    m = re.match(r"^(---\n.*?\n---\n)", new_text, re.S)
    if m:
        return f"{m.group(1)}\n{og}\n{new_text[m.end():]}"
    return f"{og}\n\n{new_text}"


def main() -> int:
    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)

    rows: list[tuple[str, str, str]] = []  # skill, status, detail
    failures = 0
    changed = 0

    for name, spec in sorted(manifest.get("skills", {}).items()):
        d = os.path.join(ROOT, name)
        sf = skill_file(d) if os.path.isdir(d) else None
        if sf is None:
            rows.append((name, "missing", "no SKILL.md in repo - entry is stale"))
            continue
        url = RAW.format(upstream=spec["upstream"], ref=spec.get("ref", "main"), path=spec["path"])
        try:
            upstream = fetch(url)
        except (urllib.error.URLError, TimeoutError) as exc:
            failures += 1
            rows.append((name, "fetch-failed", f"{url} ({exc})"))
            continue
        with open(sf, encoding="utf-8", errors="replace") as fh:
            local = fh.read()
        if norm(upstream) == norm(local):
            rows.append((name, "identical", spec["upstream"]))
            continue
        new_text = with_og_source(upstream, og_source(local))
        with open(sf, "w", encoding="utf-8") as fh:
            fh.write(new_text)
        changed += 1
        rows.append((name, "updated", f"{spec['upstream']}/{spec['path']}"))

    lines = [
        "Upstream drift check for the skills in this repo.",
        "",
        "| skill | status | upstream |",
        "| --- | --- | --- |",
        *[f"| `{n}` | {s} | {d} |" for n, s, d in rows],
        "",
        f"{changed} updated, {failures} fetch failure(s).",
        "",
        "> These repo copies are **adapted** (harness paths, condensed prompts, extra sections).",
        "> Review each diff and fold in only what is genuinely upstream improvement -",
        "> do not blind-merge, or local adaptations are lost.",
        "> Merging here only updates the public mirror; the live harness copy still needs",
        "> `juanskills-sync.py` reconcile on the host.",
    ]
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    return 2 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
