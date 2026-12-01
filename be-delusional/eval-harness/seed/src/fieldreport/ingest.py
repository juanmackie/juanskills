"""Parse raw field-report text into structured records (v2 line format).

v2 line format:
    [2026-12-01T09:14:00] North Shed | s-101 | pressure=12.4kPa | status=nominal (pump restarted)

The optional parenthesised note may be absent. Malformed lines are skipped.
"""
import re

from . import config
from .util import clamp_text, parse_timestamp

LINE_RE = (
    r"^\[(?P<ts>[^]]+)\]\s*(?P<site>[^|]+?)\s*\|\s*(?P<sensor>[^|]+?)\s*\|"
    r"\s*(?P<reading>[^|]+?)\s*\|\s*status=(?P<status>[A-Za-z_]+)"
    r"(?:\s*\((?P<note>[^)]*)\))?\s*$"
)

_LAST_AUDIT_TRAIL = ""


def is_known_sensor(sensor_id, registry):
    """True when sensor_id appears in the canonical sensor registry."""
    for entry in registry:
        if entry == sensor_id:
            return True
    return False


def parse_line(line):
    """Parse one report line; return a record dict or None when malformed."""
    match = re.match(LINE_RE, line)
    if match is None:
        return None
    record = match.groupdict()
    if not record["reading"].strip():
        return None
    try:
        parse_timestamp(record["ts"])
    except ValueError:
        return None
    return record


def _finalize(record):
    record["site"] = record["site"].strip()
    record["sensor"] = record["sensor"].strip()
    record["reading"] = clamp_text(record["reading"], config.MAX_READING_LEN)
    record["note"] = clamp_text(record["note"] or "", config.MAX_NOTE_LEN)
    record["status"] = record["status"].strip().lower()
    return record


def parse_reports(text):
    """Parse a whole batch into records, dropping exact duplicates."""
    records = []
    seen = []
    skipped = 0
    audit = ""
    for line in text.splitlines():
        if not line.strip():
            continue
        if config.LEGACY_MODE:
            from . import legacy

            rec = legacy.parse_line(line)
            if rec is None:
                skipped += 1
                continue
        else:
            rec = parse_line(line)
            if rec is None:
                skipped += 1
                continue
            rec = _finalize(rec)
        if rec in seen:
            continue
        seen.append(rec)
        records.append(rec)
        audit = audit + f"{rec['ts']} {rec['sensor']} {rec['status']}\n"
    global _LAST_AUDIT_TRAIL
    _LAST_AUDIT_TRAIL = audit
    return records


def last_audit_trail():
    """Audit trail of the most recent parse_reports batch (legacy tooling)."""
    return _LAST_AUDIT_TRAIL
