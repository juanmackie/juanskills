#!/usr/bin/env python3
"""Validate every skill directory in the juanskills repo.

Runs in CI (GitHub Actions) with no dependencies: stdlib only, no network.

What it catches, and why each one has bitten before:
  * leaked host detail  - the repo is a sanitised mirror of a live harness; a bare
    `/opt/data` path, home path, private IP, personal email, chat id or token means
    an export skipped sanitisation.
  * duplicate skill name - two dirs carrying the same frontmatter `name` make
    skill_view(name=...) ambiguous and silently shadow one of them.
  * broken skill file   - missing/unparsable frontmatter, no name, no description.
  * dangling reference  - a body that points at references/foo.md that is not there.

Exit codes: 0 clean (warnings allowed), 1 errors found.
Usage: check_skills.py [--root .] [--strict]   (--strict promotes warnings to errors)
"""
from __future__ import annotations

import argparse
import os
import re
import sys

SKIP_DIRS = {".git", ".github", "node_modules", ".archive", "_archive", "scripts"}

SECRET_PATTERNS = [
    (r"\b(?:192\.168|10)\.\d{1,3}\.\d{1,3}(?:\.\d{1,3})?\b", "private IP"),
    (r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b", "private IP"),
    (r"\btruenas_admin@", "host login"),
    (r"\bgh[pousr]_[A-Za-z0-9]{20,}", "github token"),
    (r"\bgithub_pat_[A-Za-z0-9_]{20,}", "github token"),
    (r"\bx-access-token[:=]\s*\S+", "git credential"),
    (r"[\w.+-]+@(?:gmail|outlook|yahoo|proton|hotmail|icloud)\.[a-z]{2,}", "personal email"),
    (r"\b(?:sk-|xoxb-|xoxp-)[A-Za-z0-9\-_]{16,}", "api token"),
    (r"\bchat_id\s*[=:]\s*-?\d{6,}", "telegram chat id"),
    (r"\b\d{9,10}:AA[A-Za-z0-9_\-]{30,}", "telegram bot token"),
    (r"(?<![\w<])/opt/data\b", "unmapped local path"),
    (r"(?<![\w<])/home/[a-z_][\w.-]*/", "unmapped local path"),
    (r"[A-Za-z]:\\\\?Users\\\\?", "unmapped local path"),
]

NAME_RE = re.compile(r"^name:\s*['\"]?(.+?)['\"]?\s*$", re.M)
DESC_RE = re.compile(r"^description:\s*(.+?)(?=\n\w+:|\Z)", re.M | re.S)
REF_RE = re.compile(r"`((?:references|scripts|templates|assets)/[\w./-]+)`")


def read(p: str) -> str:
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def frontmatter(text: str) -> str | None:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    root = os.path.abspath(a.root)
    errors: list[str] = []
    warnings: list[str] = []
    owners: dict[str, str] = {}

    for entry in sorted(os.listdir(root)):
        d = os.path.join(root, entry)
        if not os.path.isdir(d) or entry in SKIP_DIRS or entry.startswith("."):
            continue
        files = {f.lower(): f for f in os.listdir(d)}
        if "skill.md" not in files:
            warnings.append(f"{entry}: no SKILL.md — not a skill, ignored")
            continue
        path = os.path.join(d, files["skill.md"])
        text = read(path)

        fm = frontmatter(text)
        if fm is None:
            errors.append(f"{entry}: missing or unclosed YAML frontmatter")
            fm = ""
        else:
            for line in fm.splitlines():
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                # a valid frontmatter line is a key, a list item, or a continuation
                if line[0] in " -" or re.match(r"^[\w.-]+:\s*", line):
                    continue
                warnings.append(f"{entry}: prose inside frontmatter -> {line.strip()[:60]!r} "
                                f"(breaks YAML parsing; move it into the body)")
            nm = NAME_RE.search(fm)
            if not nm:
                errors.append(f"{entry}: frontmatter has no `name:`")
            else:
                name = nm.group(1).strip().strip("\"'").lower().replace("_", "-")
                if name in owners:
                    errors.append(f"{entry}: duplicate skill name {name!r} (also {owners[name]}) "
                                  f"— duplicate names break skill_view")
                else:
                    owners[name] = entry
                if name != entry.lower().replace("_", "-"):
                    warnings.append(f"{entry}: dir name differs from skill name {name!r}")
            dm = DESC_RE.search(fm)
            if not dm or len(dm.group(1).strip()) < 20:
                errors.append(f"{entry}: missing or too-short `description:`")

        for pat, label in SECRET_PATTERNS:
            for m in re.finditer(pat, text):
                errors.append(f"{entry}/{files['skill.md']}: {label} -> {m.group(0)[:60]!r}")

        for m in REF_RE.finditer(text):
            if not os.path.exists(os.path.join(d, m.group(1))):
                warnings.append(f"{entry}: references missing file {m.group(1)}")

    for e in sorted(set(errors)):
        print(f"ERROR   {e}")
    for w in sorted(set(warnings)):
        print(f"warning {w}")
    print(f"\n{len(set(errors))} error(s), {len(set(warnings))} warning(s), "
          f"{len(owners)} skill(s) checked")

    if errors or (a.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
