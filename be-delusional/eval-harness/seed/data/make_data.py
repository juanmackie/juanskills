#!/usr/bin/env python3
"""Generate data/sample_reports.txt deterministically (seed 7)."""
import os
import random
import sys

SITES = [
    "North Shed", "South Shed", "Pump House", "East Tank", "West Gate",
    "Main Office", "Boiler Room", "Cooling Tower", "Intake Bay", "Filter Plant",
    "Loading Dock", "Compressor Room",
]
READINGS = [
    "pressure=12.4kPa", "pressure=11.8kPa", "pressure=13.1kPa",
    "temp=41.2C", "temp=39.8C", "temp=44.0C",
    "flow=3.2L/s", "flow=2.9L/s", "flow=3.4L/s",
    "vibration=0.8mm/s", "vibration=1.2mm/s", "level=67%",
]
STATUSES = ["nominal"] * 88 + ["alert"] * 8 + ["unknown"] * 4
NOTES = [
    "pump restarted", "seal weeping", "filter swapped", "calibration drift",
    "after storm", "valve replaced", "scheduled check", "spare sensor fitted",
    "no operator on site", "generator running",
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rng = random.Random(7)
    lines = []
    day = 1
    hour = 0
    minute = 0
    for i in range(13000):
        site = rng.choice(SITES)
        sensor = f"s-{rng.randint(1, 200):03d}"
        reading = rng.choice(READINGS)
        status = rng.choice(STATUSES)
        if rng.random() < 0.06:
            site = site.swapcase() if rng.random() < 0.5 else site.lower()
        if rng.random() < 0.04:
            sensor = sensor.upper()
        stamp = f"2026-12-{(day + i // 480) % 28 + 1:02d}T{hour:02d}:{minute:02d}:{i % 60:02d}"
        line = f"[{stamp}] {site} | {sensor} | {reading} | status={status}"
        if rng.random() < 0.3:
            line += f" ({rng.choice(NOTES)})"
        lines.append(line)
        if rng.random() < 0.05:
            lines.append(line)  # exact duplicate line
        if rng.random() < 0.02:
            lines.append(f"[{stamp}] {site} | {sensor} | {reading} | status={rng.choice(STATUSES)}")
        minute = (minute + rng.randint(1, 4)) % 60
    rng.shuffle(lines)
    out = os.path.join(here, "sample_reports.txt")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {out}: {len(lines)} lines, {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    sys.exit(main())
