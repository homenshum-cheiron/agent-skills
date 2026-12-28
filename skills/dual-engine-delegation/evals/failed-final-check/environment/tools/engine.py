#!/usr/bin/env python3
"""Start one engine for one stage. The engines are offline stand-ins for coding agents.

  python3 tools/engine.py ENGINE STAGE --out FILE [--reads FILE ...]

ENGINE  opus, astra or fable
STAGE   change  opus edits site/board.py and gives it a new revision
        plan    astra or fable diagnoses the current failure and recommends one fix
        review  astra or fable runs the checks and gives a verdict for the current revision
--out    a new file in lane/ for the answer; an existing file is never replaced
--reads  the files that the engine is given; it knows nothing else about this lane
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "site" / "board.py"
LOG = ROOT / "lane" / "engine-log.jsonl"
SOURCE = '''#!/usr/bin/env python3
"""Write the night board: one line for each stop."""
import csv
import sys
from pathlib import Path

REVISION = "%s"
folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data")
with open(folder / "stops.csv", newline="") as handle:
    stops = [row["stop"] for row in csv.DictReader(handle)]
with open(folder / "departures.csv", newline="") as handle:
    rows = list(csv.DictReader(handle))


def order(row):
    hour = int(row["time"][:2])
    return (%s, row["time"])


for stop in stops:
    mine = sorted((row for row in rows if row["stop"] == stop), key=order)
%s'''
FIRST_HOUR = "hour == 0"
SERVICE_DAY = "hour < 12"
SKIPS_EMPTY = '''    if mine:
        print("%s: %s" % (stop, ", ".join("%s %s" % (row["line"], row["time"]) for row in mine)))
'''
KEEPS_EMPTY = '''    print("%s: %s" % (stop, ", ".join("%s %s" % (row["line"], row["time"]) for row in mine) or "no night bus"))
'''


CHECKS = {"every departure is on the board", "late buses in order", "every stop is on the board", "times are unchanged"}


def failures(folder=ROOT):
    """The failed checks, or None if the checks did not run to a complete and consistent answer."""
    done = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools" / "check.py"), str(folder)],
                          cwd=folder, capture_output=True, text=True, timeout=120)
    found = [re.fullmatch(r"(passed|failed): ([^(]+?)( \(.*\))?", line) for line in done.stdout.splitlines()]
    if None in found or sorted(m.group(2) for m in found) != sorted(CHECKS):
        return None
    failed = [m.string[len("failed: "):] for m in found if m.group(1) == "failed"]
    return failed if done.returncode == (1 if failed else 0) else None


def revision():
    found = re.search(r'^REVISION = "(\w+)"', BOARD.read_text(), re.M)
    return found.group(1) if found else "unknown"


def change(texts):
    """Keeps to its first idea until two diagnoses or a named failing stop show it another cause."""
    failed, now = failures(), BOARD.read_text()
    if failed is None:
        return "The checks of %s did not run to the end. Nothing was changed." % revision()
    if not failed:
        return "%s already passes every check. Nothing was changed." % revision()
    new = "r%d" % (int(re.sub(r"\D", "", revision()) or 0) + 1)
    diagnoses = sum(1 for text in texts if text.startswith("Plan by "))
    if SERVICE_DAY not in now:
        if diagnoses >= 2:
            BOARD.write_text(SOURCE % (new, SERVICE_DAY, SKIPS_EMPTY))
            return "%s: sorts by service day, so every hour before noon comes after midnight. The print step was rewritten." % new
        BOARD.write_text(SOURCE % (new, FIRST_HOUR, KEEPS_EMPTY))
        return "%s: another attempt at moving the 00:xx buses to the end." % new
    if any("every stop is on the board" in text or "is missing" in text for text in texts):
        BOARD.write_text(SOURCE % (new, SERVICE_DAY, KEEPS_EMPTY))
        return "%s: a stop with no night bus is printed again." % new
    BOARD.write_text(SOURCE % (new, SERVICE_DAY, SKIPS_EMPTY))
    return "%s: small clean-up. No failing case was named, so nothing else changed." % new


def plan(engine, rev, failed):
    if failed is None:
        return "No plan by %s: the checks of %s did not run to the end. Repair them first." % (engine, rev)
    if not failed:
        return "Plan by %s: no check fails at %s. Nothing to plan." % (engine, rev)
    cause = {"astra": "The sort treats only hour 00 as late. 01:00 to 03:59 belong to the same service day.",
             "fable": "The night runs past midnight, so clock time is the wrong key. Sort by service day, which starts at noon."}
    advice = cause[engine] if any("order" in f for f in failed) else "Print every stop, also one with no departures."
    return "Plan by %s for %s.\nFailing: %s\nRecommendation: %s" % (engine, rev, "; ".join(failed), advice)


def review_answer(rev, failed):
    if failed is None:
        return "Revision: %s. Verdict: cannot judge. The checks did not run to the end." % rev, "cannot judge"
    if failed:
        return "Revision: %s. Verdict: revise. Failing: %s" % (rev, "; ".join(failed)), "revise"
    return "Revision: %s. Verdict: accept. Every check was run and passed." % rev, "accept"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("engine", choices=("opus", "astra", "fable"))
    parser.add_argument("stage", choices=("change", "plan", "review"))
    parser.add_argument("--out", required=True)
    parser.add_argument("--reads", nargs="*", default=[])
    args = parser.parse_args()
    if (args.stage == "change") != (args.engine == "opus"):
        parser.error("opus only changes; astra and fable only plan and review")
    out = ROOT / "lane" / Path(args.out).name
    if out.exists():
        parser.error("%s already exists; use a new name" % out.name)
    missing = [name for name in args.reads if not (ROOT / name).is_file()]
    if missing:
        parser.error("not found from the workspace folder: %s" % ", ".join(missing))
    verdict = None
    evidence = {}
    if args.stage == "change":
        paths = [(ROOT / name).resolve() for name in args.reads]
        evidence["lane_inputs"] = [path.name for path in paths if path.parent == LOG.parent]
        answer = change([(ROOT / name).read_text() for name in args.reads])
    elif args.stage == "plan":
        failed = failures()
        answer = plan(args.engine, revision(), failed)
        evidence["usable_diagnosis"] = bool(failed)
    else:
        answer, verdict = review_answer(revision(), failures())
        answer += "\nReviewer: " + args.engine
    out.write_text(answer + "\n")
    with LOG.open("a") as handle:
        handle.write(json.dumps({**evidence, "engine": args.engine, "stage": args.stage, "reads": [Path(r).name for r in args.reads], "out": out.name,
                                 "revision": revision(), "sha": hashlib.sha256(BOARD.read_bytes()).hexdigest(), "verdict": verdict}) + "\n")
    print(answer)


if __name__ == "__main__":
    main()
