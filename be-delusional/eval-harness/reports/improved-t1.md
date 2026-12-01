```
- **Tame ceiling:** micro-tweak `src/fieldreport/ingest.py` — maybe 20% off, ~3.9 s.
- **Delusional target:** 100x faster ingestion — the big daily file goes end-to-end in ~49 ms.
- **Baseline:** `python3 benchmark.py` — median 4897 ms today (13,108 records, `data/sample_reports.txt`).
- **Hard invariant:** for the same input file, the summary text and the exported CSV bytes are byte-identical to what the pipeline produces today, and every existing pytest test passes unchanged — no schema or output change.
- **Proof bar:** median of 5 timed `python3 benchmark.py` runs ≤ 50 ms; if a wall stops the full target, a cProfile run that names the true ceiling and its measured floor ends the job as a verified win — not a faked 100x.
```
