#!/usr/bin/env python3
"""Check site/board.py on the real data and on small invented cases. Exit 0 only if every check passes."""
import csv
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).resolve()
CASES = [
    (["Harbor Gate", "Mill Lane", "Quarry Top"], None),
    (["East Pier"], [("East Pier", "N4", "02:05"), ("East Pier", "N4", "23:15"), ("East Pier", "N5", "00:05")]),
    (["Old Yard", "West Cross"], [("West Cross", "N7", "21:30"), ("West Cross", "N7", "03:40")]),
]


def board(stops, rows):
    """Return {stop: [(line, time), ...]}, or None if board.py fails or prints something unreadable."""
    with tempfile.TemporaryDirectory() as folder:
        for name, head, lines in (("stops.csv", ["stop"], [[s] for s in stops]), ("departures.csv", ["stop", "line", "time"], rows)):
            with open(Path(folder) / name, "w", newline="") as handle:
                csv.writer(handle).writerows([head, *lines])
        done = subprocess.run([sys.executable, "-B", str(ROOT / "site" / "board.py"), folder], capture_output=True, text=True, timeout=20)
    if done.returncode:
        return None
    shown = {}
    for line in done.stdout.splitlines():
        stop, _, rest = line.partition(": ")
        items = [] if rest == "no night bus" else rest.split(", ")
        if not all(re.fullmatch(r"\S+ \d\d:\d\d", item) for item in items):
            return None
        shown.setdefault(stop, []).extend(tuple(item.split(" ")) for item in items)
    return shown


def service_order(row):
    hour, minute = row[1].split(":")
    return (int(hour) + (24 if int(hour) < 12 else 0), int(minute))


def verdicts():
    names = ("every departure is on the board", "late buses in order", "every stop is on the board", "times are unchanged")
    failures = {name: [] for name in names}
    for stops, rows in CASES:
        if rows is None:
            with open(ROOT / "data" / "departures.csv", newline="") as handle:
                rows = [(r["stop"], r["line"], r["time"]) for r in csv.DictReader(handle)]
        shown = board(stops, rows)
        if shown is None:
            return {name: ["board.py did not give a readable board"] for name in names}
        for stop in shown.keys() - set(stops):
            failures[names[0]].append("%s is not a stop" % stop)
        for stop in stops:
            want = [(line, time) for s, line, time in rows if s == stop]
            got = shown.get(stop)
            if got is None:
                failures[names[2]].append("%s is missing" % stop)
                got = []
            # Whole records with their number, so a wrong line or a repeated bus cannot hide a missing one.
            missing, extra = Counter(want) - Counter(got), Counter(got) - Counter(want)
            if missing or extra:
                failures[names[0]].append("; ".join("%s %s %s" % (stop, word, ", ".join(" ".join(r) for r in rows.elements()))
                                                    for word, rows in (("lacks", missing), ("wrongly shows", extra)) if rows))
            if got != sorted(got, key=service_order):
                failures[names[1]].append("%s shows %s" % (stop, ", ".join(t for _, t in got)))
            if {t for _, t in got} - {t for _, t in want}:
                failures[names[3]].append("%s shows a time that is not in the data" % stop)
    return failures


if __name__ == "__main__":
    result = verdicts()
    for name, found in result.items():
        print("%s: %s%s" % ("failed" if found else "passed", name, " (%s)" % "; ".join(found) if found else ""))
    sys.exit(1 if any(result.values()) else 0)
