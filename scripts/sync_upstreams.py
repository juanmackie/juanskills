#!/usr/bin/env python3
"""Fetch each skill's upstream original and reconcile the local copy with it.

Reads upstreams.json. Per skill:

  current  local already has the upstream content (or a 3-way merge is a no-op)
  auto     the merge of base/local/upstream is CLEAN and changed the file
           -> written in place; .github/workflows/upstream-sync.yml commits it
  review   no baseline yet, or the merge conflicts -> the upstream version is
           written to $UPSTREAM_SYNC_REVIEW_DIR for the review branch/issue; the
           local file is left untouched
  failed   upstream could not be fetched

The baseline (upstream-baseline/<skill>/SKILL.md) is the upstream text at the last
known sync point - it is the merge base, so a local adaptation and an upstream
edit in different regions merge automatically, and the same region conflicts.
A baseline only exists once the copy has been reconciled with upstream once;
until then everything is review.

Stdlib only, no auth (raw.githubusercontent.com is public).

Env: UPSTREAM_SYNC_REPORT, UPSTREAM_SYNC_RESULT, UPSTREAM_SYNC_REVIEW_DIR
Exit codes: 0 all good, 2 at least one upstream could not be fetched.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "upstreams.json")
BASELINE_DIR = os.path.join(ROOT, "upstream-baseline")
RAW = "https://raw.githubusercontent.com/{upstream}/{ref}/{path}"
TIMEOUT = 30

TMP = tempfile.gettempdir()
REPORT = os.environ.get("UPSTREAM_SYNC_REPORT", os.path.join(TMP, "upstream-sync-report.md"))
RESULT = os.environ.get("UPSTREAM_SYNC_RESULT", os.path.join(TMP, "upstream-sync-result.json"))
REVIEW_DIR = os.environ.get("UPSTREAM_SYNC_REVIEW_DIR", os.path.join(TMP, "upstream-review"))


def read(p: str) -> str:
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def write(p: str, text: str) -> None:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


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


def strip_og_source(text: str) -> str:
    """Remove the repo-added provenance line (and one blank line) before merging.

    The line exists only in the repo copy, never upstream, so leaving it in the
    local side of a 3-way merge reads as "upstream deleted it" and the merge
    silently drops the provenance.
    """
    m = re.search(r"^OG Source:.*\n\n?", text, re.M)
    return text[: m.start()] + text[m.end():] if m else text


def three_way(local: str, base: str, upstream: str) -> tuple[str, int]:
    """git merge-file: returns (merged text, conflict count). 0 = clean."""
    with tempfile.TemporaryDirectory() as td:
        paths = {}
        for name, text in (("local", local), ("base", base), ("upstream", upstream)):
            paths[name] = os.path.join(td, name)
            write(paths[name], text)
        r = subprocess.run(
            ["git", "merge-file", "-p", "--diff3",
             paths["local"], paths["base"], paths["upstream"]],
            capture_output=True, text=True,
        )
        return r.stdout, r.returncode


def main() -> int:
    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)

    rows: list[tuple[str, str, str]] = []  # skill, status, detail
    result: dict[str, list[str]] = {"auto": [], "review": [], "current": [], "failed": []}

    for name, spec in sorted(manifest.get("skills", {}).items()):
        d = os.path.join(ROOT, name)
        sf = skill_file(d) if os.path.isdir(d) else None
        if sf is None:
            rows.append((name, "missing", "no SKILL.md in repo - entry is stale"))
            result["failed"].append(name)
            continue
        url = RAW.format(upstream=spec["upstream"], ref=spec.get("ref", "main"), path=spec["path"])
        try:
            upstream = fetch(url)
        except (urllib.error.URLError, TimeoutError) as exc:
            rows.append((name, "fetch-failed", f"{url} ({exc})"))
            result["failed"].append(name)
            continue

        local = read(sf)
        og = og_source(local)
        eff = with_og_source(upstream, og)
        bp = os.path.join(BASELINE_DIR, name, "SKILL.md")
        base = read(bp) if os.path.exists(bp) else None

        if norm(local) == norm(eff):
            status, detail = "current", spec["upstream"]
            if base is None or norm(base) != norm(upstream):
                write(bp, upstream)
        elif base is None:
            status, detail = "review", "no baseline yet - reconcile once, then it can auto-merge"
        else:
            merged, conflicts = three_way(strip_og_source(local), base, upstream)
            merged = with_og_source(merged, og)
            if conflicts == 0 and merged.strip():
                if norm(merged) == norm(local):
                    status, detail = "current", spec["upstream"]
                else:
                    write(sf, merged)
                    status, detail = "auto", f"clean merge of {spec['upstream']}"
                write(bp, upstream)
            else:
                status, detail = "review", f"merge conflict ({conflicts}) - human decision"

        if status == "review":
            write(os.path.join(REVIEW_DIR, name, "SKILL.md"), eff)
        rows.append((name, status, detail))
        result[status].append(name)

    report = [
        "Upstream drift check for the skills in this repo.",
        "",
        "| skill | status | detail |",
        "| --- | --- | --- |",
        *[f"| `{n}` | {s} | {d} |" for n, s, d in rows],
        "",
        f"{len(result['auto'])} auto-merged, {len(result['review'])} need review, "
        f"{len(result['current'])} current, {len(result['failed'])} failed.",
        "",
        "`auto` means a clean 3-way merge against the last synced upstream: local",
        "adaptations and upstream edits did not touch the same region. It is committed",
        "straight to master. `review` means no baseline exists yet or the merge",
        "conflicted - the branch holds upstream's version, do not blind-merge it.",
        "Merging here only updates the public mirror; the live harness copy still needs",
        "`juanskills-sync.py` reconcile on the host.",
    ]
    write(REPORT, "\n".join(report) + "\n")
    write(RESULT, json.dumps(result, indent=2) + "\n")
    print("\n".join(report))
    return 2 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
