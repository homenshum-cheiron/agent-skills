#!/usr/bin/env python3
"""Show how far each stage of a file-based lane is. Read-only; starts and stops nothing.

    progress.py LANE_DIR [LANE_DIR ...] [--status-lines N] [--stale-after MINUTES]

States, taken from the files that run.sh writes:
    completed  the run record says so, and the result file has text
    failed     the run record shows a failure, or the result has no text
    running    started, and no run record yet; an empty partial file is normal here
    unknown    the files are missing, unreadable or contradict each other

Exit: 0 every stage completed, 1 a stage failed or is unknown, 2 bad usage,
3 nothing failed and a stage is still running, or no stage has started.
A failed stage stays failed after its retry, because the retry has a new name.
Prints event types, tool names and counts. Never prints commands, prompts, tool
inputs, results or error text. The last lines of STATUS.md are shown as written.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

SUFFIXES = (".started", ".run.json", ".partial", ".events.jsonl")
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
CHANGED_RESULT = "changed result"


def linked(path):
    """Evidence must not share a file with another stage, even through a hard link."""
    try:
        info = path.lstat()
        return info.st_nlink != 1 or not stat.S_ISREG(info.st_mode)
    except FileNotFoundError:
        return False
    except OSError:
        return True


def read(path):
    if linked(path):
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def stages(lane):
    """Stage names in start order; a stage with no start time goes last."""
    names = {p.name[: -len(s)] for p in lane.iterdir() for s in SUFFIXES if p.name.endswith(s)}
    return sorted(names, key=lambda n: (read(lane / (n + ".started")).strip() or "~", n))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def timestamp(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S%z")


def classify(lane, stage):
    """Return (state, reason, run record or {})."""
    record_path = lane / (stage + ".run.json")
    claim = lane / (stage + ".started")
    if linked(claim):
        return "unknown", "linked start record", {}
    if linked(record_path):
        return "unknown", "linked run record", {}
    if any(linked(lane / (stage + suffix)) for suffix in (".err", ".partial", ".events.jsonl")):
        return "unknown", "linked stage stream", {}
    if record_path.exists():
        try:
            record = json.loads(read(record_path), object_pairs_hook=unique)
        except ValueError:
            return "unknown", "run record is not valid JSON", {}
        if not isinstance(record, dict) or type(record.get("exit_code")) is not int:
            return "unknown", "run record has no exit code", {}
        if record.get("stage") != stage:
            return "unknown", "run record belongs to another stage", {}
        status, code = record.get("status"), record["exit_code"]
        if not 0 <= code <= 255 or status not in ("completed", "failed") or (status == "completed" and code != 0):
            return "unknown", "run record contradicts itself", {}
        # Older records can lack both timestamps and the result digest.
        if "started" in record or "finished" in record or "sha256" in record:
            try:
                if (claim.read_bytes() != (record["started"] + "\n").encode()
                        or timestamp(record["finished"]) < timestamp(record["started"])):
                    return "unknown", "inconsistent stage times", {}
            except (KeyError, OSError, TypeError, ValueError):
                return "unknown", "invalid stage times", {}
        if status == "failed":
            # A command can exit zero without publishing a result. Only a
            # completed run publishes a digest. Keep legacy omissions valid.
            if record.get("sha256", "") != "" or ("result" in record and (
                    not isinstance(record["result"], str) or not SAFE_NAME.fullmatch(record["result"]))):
                return "unknown", "inconsistent failed run", {}
            return "failed", str(record.get("reason") or "exit %d" % code), record
        result = record.get("result")
        if not isinstance(result, str) or not SAFE_NAME.fullmatch(result):
            return "unknown", "run record names no usable result file", record
        # A completed stdout stage renames its partial. A named result
        # uses the event stream instead. Neither can leave a partial.
        if (lane / (stage + ".partial")).exists() or (
                result == stage + ".md" and (lane / (stage + ".events.jsonl")).exists()):
            return "unknown", "conflicting stage streams", record
        path = lane / result
        if linked(path):
            return "unknown", "linked result", record
        if not read(path).strip():
            return "failed", "no result text", record
        if "sha256" in record:
            try:
                if record["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
                    return "unknown", CHANGED_RESULT, record
            except OSError:
                return "unknown", "unreadable result", record
        return "completed", "", record
    if claim.exists():
        return "running", "", {}
    return "unknown", "output exists, but no start was recorded", {}


def label(event):
    """A type and tool name for one event, without its content."""
    parts = [event.get("type")]
    message = event.get("message")
    blocks = message.get("content") if isinstance(message, dict) else None
    for block in blocks if isinstance(blocks, list) else []:
        if isinstance(block, dict) and block.get("type") == "tool_use":
            parts.append(block.get("name"))
    if isinstance(event.get("item"), dict):
        parts.append(event["item"].get("type"))
    safe = [p for p in parts if isinstance(p, str) and len(p) <= 60 and SAFE_NAME.fullmatch(p)]
    return " ".join(safe) or "event"


def events(path):
    """Return (count per label, last label). A cut-off last line is skipped."""
    counts, last = Counter(), None
    if linked(path):
        return counts, last
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if isinstance(event, dict):
                    last = label(event)
                    counts[last] += 1
    except OSError:
        pass
    return counts, last


def minutes_since(text):
    try:
        started = datetime.strptime(text.strip(), "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return None
    return (datetime.now(timezone.utc) - started).total_seconds() / 60


def report(lane, status_lines, stale_after):
    print("lane: " + lane.name)
    states = []
    for stage in stages(lane):
        state, reason, record = classify(lane, stage)
        states.append(state)
        started = read(lane / (stage + ".started")).strip()
        line = "  %-9s %s" % (state, stage)
        if started:
            line += "  started " + started
        if isinstance(record.get("finished"), str):
            line += "  finished " + record["finished"]
        if reason:
            line += "  (" + reason + ")"
        print(line)
        age = minutes_since(started) if state == "running" else None
        if stale_after is not None and age is not None and age > stale_after:
            print("            running for %d min; look at its terminal session before you act" % age)
        counts, last = events(lane / (stage + ".events.jsonl"))
        if counts:
            top = ", ".join("%s x%d" % item for item in counts.most_common(4))
            print("            %d events (%s); last: %s" % (sum(counts.values()), top, last))
    if not states:
        print("  no stage has started")
    tail = [line for line in read(lane / "STATUS.md").splitlines() if line.strip()]
    for line in tail[-status_lines:] if status_lines else []:
        print("  status> " + line)
    return states


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lanes", nargs="+", type=Path, metavar="LANE_DIR")
    parser.add_argument("--status-lines", type=int, default=3, help="lines of STATUS.md to show (default 3)")
    parser.add_argument("--stale-after", type=float, metavar="MINUTES",
                        help="mark a stage that has run longer than this; it stays 'running'")
    args = parser.parse_args(argv)
    if args.status_lines < 0:
        parser.error("--status-lines must be 0 or more")
    for lane in args.lanes:
        if not lane.is_dir():
            parser.error("lane folder not found: %s" % lane)
    states = [s for lane in args.lanes for s in (report(lane.resolve(), args.status_lines, args.stale_after) or ["running"])]
    if any(s in ("failed", "unknown") for s in states):
        return 1
    return 3 if "running" in states else 0


if __name__ == "__main__":
    sys.exit(main())
