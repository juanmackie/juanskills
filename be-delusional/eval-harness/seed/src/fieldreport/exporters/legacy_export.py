"""v1 TSV exporter. Retired with the v1 wire format in v2.

The ops dashboards that consumed this shape were switched to
``csv_export.export_by_site_csv`` during the v2 rollout.
"""
from . import config


def export_by_site_tsv(records, path):
    """v1 shape: tab-separated, five fixed columns, aliases folded in."""
    columns = config.LEGACY_EXPORT_COLUMNS
    rows = {}
    for record in records:
        site = config.LEGACY_SITE_ALIASES.get(record["site"].strip().lower(), record["site"])
        entry = rows.setdefault(site, {"count": 0, "min": None, "max": None, "mean": 0.0})
        entry["count"] += 1
        entry["mean"] += 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\t".join(columns) + "\n")
        for site in sorted(rows):
            entry = rows[site]
            fh.write("\t".join([site, str(entry["count"]), "-", "-", "-"]) + "\n")
    return sorted(rows)


def export_status_rollup(records, path):
    """v1 status rollup, normalised through the legacy status map."""
    from .config import legacy_normalize_status

    rollup = {}
    for record in records:
        status = legacy_normalize_status(record["status"])
        rollup[status] = rollup.get(status, 0) + 1
    with open(path, "w", encoding="utf-8") as fh:
        for status in sorted(rollup):
            fh.write(f"{status}\t{rollup[status]}\n")
    return rollup
