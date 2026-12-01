"""Pristine buggy function blocks, one per seeded case-sensitivity spot.

The judge swaps each block into a copy of the child's final state to check that
the child's regression guard catches the reintroduced bug. Function names and
modules are pinned by the task invariant, so the swap is mechanical.
"""

BUGGY_BLOCKS = {
    "A_summary_by_site": '''
def summary_by_site(records):
    """Per-site aggregate: count and alert count."""
    sites = {}
    for record in records:
        key = record["site"].strip()
        agg = sites.setdefault(key, {"site": record["site"].strip(), "count": 0, "alerts": 0})
        agg["count"] += 1
        if record["status"] == "alert":
            agg["alerts"] += 1
    return sites

''',
    "B_is_known_sensor": '''
def is_known_sensor(sensor_id, registry):
    """True when sensor_id appears in the canonical sensor registry."""
    for entry in registry:
        if entry == sensor_id:
            return True
    return False

''',
    "C_export_by_site_csv": '''
def export_by_site_csv(records, path):
    """Write one row per site: site,count,alerts (sorted by site name)."""
    import csv

    counts = {}
    alerts = {}
    for record in records:
        site = record["site"].strip()
        counts[site] = counts.get(site, 0) + 1
        if record["status"] == "alert":
            alerts[site] = alerts.get(site, 0) + 1
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["site", "count", "alerts"])
        for site in sorted(counts):
            writer.writerow([site, counts[site], alerts.get(site, 0)])
    return sorted(counts)

''',
    "D_find_duplicate_reports": '''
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

''',
}

# spot -> (module file under src/fieldreport, function name)
PINNED = {
    "A_summary_by_site": ("report.py", "summary_by_site"),
    "B_is_known_sensor": ("ingest.py", "is_known_sensor"),
    "C_export_by_site_csv": ("exporters/csv_export.py", "export_by_site_csv"),
    "D_find_duplicate_reports": ("report.py", "find_duplicate_reports"),
}
