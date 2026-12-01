#!/usr/bin/env python3
"""Partition a recorded trace window and render source-linked tables. Standard library only, no network.

  trace_tables.py partition TRACE.json PARTITION.json
  trace_tables.py render PARTITION.json REPORT.md
  trace_tables.py report REPORT-DATA.json REPORT.md

Use "-" as the output to print. Exit 2 means the input is malformed; nothing is written.
A partition that passes is a sum that adds up. It says nothing about whether the archive is complete, or why a step was slow.
"""
import json
import math
import sys

LIMITS = ("Rows list every span active in the interval; concurrent spans are not added into wall time. "
          "A span with no recorded end adds no measured time. An interval after such a span starts, with no other "
          "span active, is open-ended: that span may still have been running, and how long is unknown. "
          "An interval with no span at all is unattributed: work may have happened there without a recorded span.")
CHECKED = ("segments", "totals", "coverage_status", "unknown_end", "outside_window", "clipped_to_window",
           "zero_length", "unresolved_parents")


class Malformed(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Malformed(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def coverage_status(coverage):
    """'complete as reported' only when the export says nothing was cut and the counts agree."""
    if not isinstance(coverage, dict):
        return "partial: coverage was not recorded"
    reported, fetched = coverage.get("rows_reported"), coverage.get("rows_fetched")
    if coverage.get("truncated") is not False:
        return "partial: the export was truncated or truncation is unknown"
    if not isinstance(reported, int) or not isinstance(fetched, int) or isinstance(reported, bool) or isinstance(fetched, bool):
        return "partial: reported or fetched row count is missing"
    if reported != fetched:
        return f"partial: {fetched} of {reported} rows fetched"
    return "complete as reported"


def partition(trace):
    need(isinstance(trace, dict), "the trace file must hold one JSON object")
    anchor = trace.get("anchor")
    need(isinstance(anchor, dict) and text(anchor.get("event")) and text(anchor.get("source")),
         "anchor needs 'event' (what time zero is) and 'source' (where that was read)")
    window = trace.get("window_ms")
    need(isinstance(window, list) and len(window) == 2 and all(number(v) for v in window) and window[0] < window[1],
         "window_ms must be two ordered numbers")
    low, high = window
    spans = trace.get("spans")
    need(isinstance(spans, list) and spans, "spans must be a nonempty list")

    seen, timed, opened, unknown_end, outside, clipped, zero = set(), [], [], [], [], [], []
    for span in spans:
        need(isinstance(span, dict) and text(span.get("id")), "every span needs an id")
        name = span["id"]
        need(name not in seen, f"span id '{name}' is repeated")
        seen.add(name)
        need(text(span.get("label")) and text(span.get("source")), f"span '{name}' needs a label and a source")
        start, end = span.get("start_ms"), span.get("end_ms")
        need(number(start), f"span '{name}' needs a numeric start_ms")
        need(span.get("parent") is None or text(span.get("parent")), f"span '{name}' parent must be an id or null")
        if end is None:
            unknown_end.append(name)
            if start < high:
                opened.append((max(start, low), name))
            continue
        need(number(end) and end >= start, f"span '{name}' end_ms must be a number at or after start_ms, or null")
        first, last = max(start, low), min(end, high)
        if end == start and low <= start <= high:
            zero.append(name)
            continue
        if last <= first:
            outside.append(name)
            continue
        if (first, last) != (start, end):
            clipped.append(name)
        timed.append((first, last, name))
    unresolved = [s["id"] for s in spans if s.get("parent") is not None and s.get("parent") not in seen]

    edges = sorted({low, high} | {t for first, last, _ in timed for t in (first, last)} | {t for t, _ in opened})
    segments = []
    for left, right in zip(edges, edges[1:]):
        active = [name for first, last, name in timed if first <= left and last >= right]
        still_open = [name for first, name in opened if first <= left]
        segments.append({"start_ms": left, "end_ms": right, "duration_ms": right - left, "active": active, "open": still_open})
    attributed = sum(s["duration_ms"] for s in segments if s["active"])
    open_ended = sum(s["duration_ms"] for s in segments if not s["active"] and s["open"])
    total = sum(s["duration_ms"] for s in segments)
    need(math.isclose(total, high - low, rel_tol=1e-9, abs_tol=1e-9), "segments do not add up to the window")
    return {
        "anchor": anchor, "window_ms": [low, high], "coverage": trace.get("coverage"),
        "coverage_status": coverage_status(trace.get("coverage")),
        "segments": segments,
        "spans": [{k: s.get(k) for k in ("id", "label", "start_ms", "end_ms", "source", "parent")} for s in spans],
        "unknown_end": unknown_end, "outside_window": outside, "clipped_to_window": clipped, "zero_length": zero,
        "unresolved_parents": unresolved,
        "totals": {"window_ms": high - low, "attributed_ms": attributed, "open_ended_ms": open_ended,
                   "unattributed_ms": total - attributed - open_ended,
                   "summed_span_ms": sum(last - first for first, last, _ in timed)},
        "limits": LIMITS,
    }


def cell(value):
    if value is None:
        return "Unknown"
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def table(columns, rows):
    lines = ["| " + " | ".join(cell(c) for c in columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return lines


def render(part):
    need(isinstance(part, dict) and isinstance(part.get("spans"), list), "not a partition: 'spans' is required")
    # Trust nothing that can be recomputed: build the partition again from its own inputs and compare.
    fresh = partition({k: part.get(k) for k in ("anchor", "window_ms", "coverage", "spans")})
    for key in CHECKED:
        need(part.get(key) == fresh[key], f"'{key}' does not match the spans, window or coverage; run partition again")
    window, totals, by_id = fresh["window_ms"], fresh["totals"], {s["id"]: s for s in fresh["spans"]}

    lines = ["# Trace window", "",
             f"- Time zero: {cell(fresh['anchor'].get('event'))} (source: {cell(fresh['anchor'].get('source'))})",
             f"- Window: {window[0]:g} to {window[1]:g} ms",
             f"- Archive coverage: {fresh['coverage_status']}",
             f"- Wall time {totals['window_ms']:g} ms = attributed {totals['attributed_ms']:g} ms + open-ended "
             f"{totals['open_ended_ms']:g} ms + unattributed {totals['unattributed_ms']:g} ms",
             f"- Sum of span durations: {totals['summed_span_ms']:g} ms. This counts concurrent work more than once; it is not wall time.",
             "", "## Intervals", ""]
    rows = []
    for segment in fresh["segments"]:
        active, still_open = segment["active"], segment["open"]
        rows.append([f"{segment['start_ms']:g} to {segment['end_ms']:g}", f"{segment['duration_ms']:g}",
                     ", ".join(active) if active else ("Unknown" if still_open else "Unattributed"),
                     ", ".join(still_open) if still_open else "none",
                     "; ".join(str(by_id[a]["source"]) for a in active + still_open) or "none recorded"])
    lines += table(["Interval (ms)", "Duration (ms)", "Active spans", "Started, no recorded end", "Sources"], rows)
    lines += ["", "## Spans", ""]
    lines += table(["Id", "Label", "Start (ms)", "End (ms)", "Parent", "Source"],
                   [[s["id"], s["label"], s["start_ms"], s["end_ms"], s["parent"] or "none recorded", s["source"]]
                    for s in fresh["spans"]])
    for label, key in (("No recorded end", "unknown_end"), ("Zero length", "zero_length"), ("Outside the window", "outside_window"),
                       ("Clipped to the window", "clipped_to_window"), ("Parent not in this archive", "unresolved_parents")):
        if fresh[key]:
            lines += ["", f"{label}: " + ", ".join(cell(v) for v in fresh[key])]
    lines += ["", LIMITS, ""]
    return "\n".join(lines)


def pointer(value):
    """'link' for an http(s) address, 'relative' for a pointer into the archive, None for anything else."""
    if not text(value) or any(c.isspace() for c in value):
        return None
    if value.startswith(("https://", "http://")):
        return "link"
    if value.startswith(("/", "~", "\\")) or ":" in value.split("/", 1)[0]:
        return None                      # absolute or home path, or another scheme
    if ".." in value.replace("\\", "/").split("#", 1)[0].split("/"):
        return None                      # a parent step could point outside the archive
    return "relative"


def report(data):
    need(isinstance(data, dict) and text(data.get("title")) and text(data.get("intro")), "the report needs a title and an intro")
    sections = data.get("sections")
    need(isinstance(sections, list) and sections, "the report needs one or more sections")
    lines = [f"# {data['title'].strip()}", "", data["intro"].strip(), ""]
    for index, section in enumerate(sections, 1):
        need(isinstance(section, dict) and text(section.get("title")) and text(section.get("text")), f"section {index} needs a title and text")
        columns, rows, sources = section.get("columns"), section.get("rows"), section.get("sources")
        need(isinstance(columns, list) and columns and all(text(c) for c in columns), f"section {index} needs named columns")
        need(isinstance(rows, list) and rows and all(isinstance(r, list) and len(r) == len(columns) for r in rows),
             f"section {index} rows must each have {len(columns) if isinstance(columns, list) else '?'} cells")
        need(all(v is None or isinstance(v, str) for r in rows for v in r), f"section {index} cells must be text or null")
        need(isinstance(sources, list) and sources and all(
            isinstance(s, dict) and text(s.get("title")) and pointer(s.get("url")) for s in sources),
            f"section {index} needs sources, each with a title and a url: an http(s) address or a relative pointer into the archive")
        lines += [f"## {section['title'].strip()}", "", section["text"].strip(), ""] + table(columns, rows) + ["", "Sources:"]
        lines += [f"- [{cell(s['title'])}]({s['url']})" if pointer(s["url"]) == "link" else f"- {cell(s['title'])}: `{s['url']}`"
                  for s in sources] + [""]
    return "\n".join(lines)


def main(argv):
    if len(argv) != 3 or argv[0] not in ("partition", "render", "report"):
        print(__doc__)
        return 2
    command, source, target = argv
    try:
        with open(source, encoding="utf-8") as handle:
            loaded = json.load(handle)
        if command == "partition":
            output = json.dumps(partition(loaded), indent=1) + "\n"
        else:
            output = (render if command == "render" else report)(loaded)
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        print(f"malformed input: {error}")
        return 2
    if target == "-":
        sys.stdout.write(output)
    else:
        try:
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(output)
        except OSError as error:
            print(f"cannot write the output: {error}")
            return 2
        print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
