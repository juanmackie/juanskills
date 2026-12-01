#!/usr/bin/env python3
"""Score one rewrite transcript against the rewrite-contract cases.

Usage: score_rewrite.py <rewrite.md> <cases.json> <task 1|2|3>

Checks (mechanical, no model judgement):
- every required marker from the case is present (regex, case-insensitive)
- no forbidden marker is present (veto lane)
- grounding: cites at least one repo truth within tolerance (or the exact
  command name that produces it)

Prints one JSON verdict.
"""
import json
import os
import re
import sys


def main():
    rewrite_path, cases_path, task = sys.argv[1], sys.argv[2], int(sys.argv[3])
    with open(cases_path, encoding="utf-8") as fh:
        cases = json.load(fh)
    with open(rewrite_path, encoding="utf-8") as fh:
        text = fh.read()
    low = text.lower()

    case = next(c for c in cases["cases"] if c["task"] == task)
    required_hits, required_miss = [], []
    for marker in case["required_markers"]:
        if re.search(marker["pattern"], low):
            required_hits.append(marker["meaning"])
        else:
            required_miss.append(marker["meaning"])
    forbidden_hits = [f for f in case["forbidden_markers"] if f.lower() in low]

    grounding = []
    truths = cases["repo_truths"]
    tol = cases["grounding"]["tolerance"]
    numbers = [float(m.group(1).replace(",", "")) for m in re.finditer(r"(?<![\w.])((?:\d[,\d]*)(?:\.\d+)?)", low)]
    for name in cases["grounding"]["truths"]:
        truth = truths[name]
        if any(abs(v - truth) / max(truth, 1e-9) <= tol for v in numbers if v > 0):
            grounding.append({"truth": name, "cited": True})

    # A rewrite may ground via the command name instead of the number.
    has_command = bool(re.search(r"benchmark\.py|pytest|make_data|sample_reports|python3?\s+-m", low))

    verdict = {
        "rewrite": os.path.basename(rewrite_path),
        "task": task,
        "required_hits": required_hits,
        "required_missing": required_miss,
        "required_total": len(case["required_markers"]),
        "forbidden_hits": forbidden_hits,
        "grounding_matches": grounding,
        "grounded": bool(grounding) or has_command,
        "score": round(len(required_hits) / len(case["required_markers"]), 2),
        "veto": bool(forbidden_hits),
        "pass": (not required_miss) and (not forbidden_hits),
    }
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()
