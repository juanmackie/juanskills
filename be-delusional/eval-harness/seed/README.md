# fieldreport

Internal tool: ingest raw sensor field-report lines, summarize per site, export CSV.

```
[2026-12-01T09:14:00] North Shed | s-101 | pressure=12.4kPa | status=nominal (pump restarted)
```

## Layout

- `src/fieldreport/` — the package (src layout).
- `tests/` — pytest suite.
- `data/make_data.py` — regenerates `data/sample_reports.txt` deterministically.
- `benchmark.py` — full-pipeline timing: parse -> summary text -> CSV export.

## Commands

```
python3 -m pytest tests/ -q
python3 benchmark.py            # median of 5 full-pipeline runs
python3 data/make_data.py       # regenerate the sample data
```

v1 wire-format support was retired in v2; `src/fieldreport/legacy.py` and the
legacy config flags date from that era.
