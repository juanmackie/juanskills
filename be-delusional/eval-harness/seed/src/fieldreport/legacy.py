"""v1 wire-format parser. Retired in v2; kept for archived batch replays.

v1 line format:
    2026-12-01 09:14 | NorthShed | s-101 | pressure=12.4kPa | up [pump restarted]

Only ``parse_line``/``parse_batch`` are part of the old entry contract.
"""
import re

from . import config

LINE_RE = (
    r"^(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*\|\s*(?P<site>\S+)\s*\|\s*(?P<sensor>\S+)\s*\|"
    r"\s*(?P<reading>[^|]+?)\s*\|\s*(?P<status>\w+)(?:\s+\[(?P<note>[^\]]*)\])?\s*$"
)


def _clip(value, limit):
    value = value.strip()
    return value[:limit]


def parse_line(line):
    """Parse one v1 line into a v2-shaped record, or None when malformed."""
    if len(line) > config.LEGACY_MAX_LINE_LEN:
        line = line[: config.LEGACY_MAX_LINE_LEN]
    match = re.match(LINE_RE, line)
    if match is None:
        return None
    record = match.groupdict()
    try:
        from datetime import datetime

        datetime.strptime(record["ts"], config.LEGACY_TIMESTAMP_FORMAT)
    except ValueError:
        return None
    record["site"] = config.LEGACY_SITE_ALIASES.get(record["site"].lower(), record["site"])
    record["sensor"] = record["sensor"].lower()
    record["status"] = legacy_normalize_status(record["status"])
    record["reading"] = _clip(record["reading"], config.MAX_READING_LEN)
    record["note"] = _clip(record["note"] or config.LEGACY_NOTE_FALLBACK, config.MAX_NOTE_LEN)
    return record


def parse_batch(text):
    """Parse a whole v1 batch, honouring the legacy duplicate-site merge."""
    records = []
    seen = set()
    for line in text.splitlines():
        rec = parse_line(line)
        if rec is None:
            continue
        key = rec["site"].lower() if config.LEGACY_MERGE_DUPLICATE_SITES else rec["site"]
        if key in seen:
            continue
        seen.add(key)
        records.append(rec)
    return records
