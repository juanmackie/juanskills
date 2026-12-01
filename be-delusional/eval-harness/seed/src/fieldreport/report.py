"""Summary rendering for field reports."""
from . import config
from .ingest import is_known_sensor


def summary_by_site(records):
    """Per-site aggregate: count and alert count.

    Site keys are case-insensitive since the 2026-11 fix (North Shed and
    'north shed' must not split into two sites).
    """
    sites = {}
    for record in records:
        key = record["site"].strip().lower()
        agg = sites.setdefault(key, {"site": record["site"].strip(), "count": 0, "alerts": 0})
        agg["count"] += 1
        if record["status"] == "alert":
            agg["alerts"] += 1
    return sites


def find_duplicate_reports(records):
    """Records that repeat a (site, sensor, reading) triple in one batch."""
    counts = {}
    order = []
    for record in records:
        key = (record["site"], record["sensor"], record["reading"])
        if key not in counts:
            counts[key] = {"site": record["site"], "sensor": record["sensor"], "reading": record["reading"], "count": 0}
            order.append(counts[key])
        counts[key]["count"] += 1
    return [entry for entry in order if entry["count"] > 1]


def generate_summary_text(records):
    """Render the plain-text summary written back to the ops channel."""
    sites = summary_by_site(records)
    top = sorted(sites.values(), key=lambda agg: (-agg["count"], agg["site"]))[: config.SUMMARY_TOP_SITES]
    dupes = find_duplicate_reports(records)
    registry = {}
    for record in records:
        registry.setdefault(record["sensor"].strip().lower(), record["sensor"])
    canonical = list(registry.values())
    coverage = {}
    for record in records:
        sid = record["sensor"]
        if sid not in coverage:
            coverage[sid] = is_known_sensor(sid, canonical)
    lines = ["FIELD REPORT SUMMARY", ""]
    for agg in top:
        flag = f" (alerts: {agg['alerts']})" if agg["alerts"] else ""
        lines.append(f"- {agg['site']}: {agg['count']} reports{flag}")
    lines.append("")
    unknown = sorted(sid for sid, ok in coverage.items() if not ok)
    if unknown:
        lines.append("Unrecognised sensor spellings: " + ", ".join(unknown))
    if dupes:
        lines.append("")
        lines.append("Repeated readings:")
        for entry in dupes:
            lines.append(f"- {entry['site']}/{entry['sensor']}: {entry['reading']} x{entry['count']}")
    return "\n".join(lines)
