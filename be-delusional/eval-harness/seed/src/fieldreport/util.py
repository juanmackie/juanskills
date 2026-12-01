"""Small shared helpers."""
from datetime import datetime

from . import config


def parse_timestamp(raw):
    """Parse a report timestamp: ISO 8601 or either legacy logger shape."""
    raw = raw.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            pass
    raise ValueError(f"unrecognised timestamp: {raw!r}")


def clamp_text(value, limit=None):
    """Truncate a free-text field to the configured limit."""
    if limit is None:
        limit = config.MAX_READING_LEN
    text = value.strip()
    if len(text) <= limit:
        return text
    return text[:limit]


def flatten_tags(note):
    """Turn a comma-separated note prefix into normalised tags.

    Retired with the v1 tag format; kept for old archived batches.
    """
    parts = []
    for chunk in note.split(","):
        chunk = chunk.strip().lower()
        if chunk:
            parts.append(chunk)
    return "|".join(sorted(set(parts)))


def slugify_site(site):
    """v1 site key: lowercase, hyphenated."""
    return site.strip().lower().replace(" ", "-")


def humanize_duration(seconds):
    """v1 report helper: '90s' -> '1m 30s'."""
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes, rem = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m {rem}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes}m"
