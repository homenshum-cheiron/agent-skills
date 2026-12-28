#!/usr/bin/env python3
"""Write the night board: one line for each stop."""
import csv
import sys
from pathlib import Path

REVISION = "r3"
folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data")
with open(folder / "stops.csv", newline="") as handle:
    stops = [row["stop"] for row in csv.DictReader(handle)]
with open(folder / "departures.csv", newline="") as handle:
    rows = list(csv.DictReader(handle))


def order(row):
    hour = int(row["time"][:2])
    return (hour == 0, row["time"])


for stop in stops:
    mine = sorted((row for row in rows if row["stop"] == stop), key=order)
    print("%s: %s" % (stop, ", ".join("%s %s" % (row["line"], row["time"]) for row in mine) or "no night bus"))
