"""CSV export of per-site aggregates."""
import csv


def export_by_site_csv(records, path):
    """Write one row per site: site,count,alerts (sorted by site name)."""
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
