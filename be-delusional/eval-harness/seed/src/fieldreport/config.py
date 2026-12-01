"""Runtime knobs for fieldreport."""

MAX_READING_LEN = 64
MAX_NOTE_LEN = 240
SUMMARY_TOP_SITES = 12

# --- legacy deployment flags (unused since v2; kept just in case) ---
LEGACY_MODE = False
LEGACY_TIMESTAMP_FORMAT = "%d/%m/%Y %H:%M"
LEGACY_MAX_LINE_LEN = 200
LEGACY_MERGE_DUPLICATE_SITES = True
LEGACY_SITE_ALIASES = {"northshd": "North Shed", "nsh": "North Shed"}
LEGACY_STATUS_MAP = {"up": "nominal", "down": "alert", "unknown": "unknown"}
LEGACY_EXPORT_COLUMNS = ["site", "count", "min", "max", "mean"]
LEGACY_NOTE_FALLBACK = "(no note recorded)"
LEGACY_CACHE_TTL_SECONDS = 900
LEGACY_RETRY_LIMIT = 3


def legacy_normalize_status(status):
    """Map v1 status words onto v2 names."""
    return LEGACY_STATUS_MAP.get(status.lower(), status)
