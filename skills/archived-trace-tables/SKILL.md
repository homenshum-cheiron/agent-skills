---
name: archived-trace-tables
description: "Use when a recorded agent run must be explained from its saved trace without running it again: record what the archive covers, partition the time window so concurrent work is not double counted, and write source-linked tables that keep unknown values unknown."
---

# Archived trace tables

Someone asks "why did that run take so long?" or "what did the agent do at step 4?" about a run that already happened. The honest answer comes from the saved trace. It does not come from a rerun, and it does not come from an earlier summary.

Use this for a recorded run. For a live latency comparison, measure fresh runs with a measurement workflow such as the measure-the-path skill.

## Steps

1. **Fix the scope.** Write down the question, the run or trace identifier, the environment, and who may read the result. Do not start a new model call, search or replay. A real replay needs its own approval.
2. **Name time zero.** Tie relative milliseconds to one observed event and its source. Keep the absolute time and zone when the trace has them. A backend "completed" event is not the moment the user saw the answer. That moment stays unknown unless a dated browser or network record shows it.
3. **Record what the archive covers.** Pages fetched, rows reported, rows fetched, the filter, the cursor state, and any failed page. Count unique row ids. When the counts differ or truncation is unknown, the archive is a partial sample. Say so on every table.
4. **Join by identifier only.** Use trace, span and parent ids, or explicit correlation evidence. Two events that are close in time are not a join. List each parent that the archive does not hold. Child work may outlive its parent.
5. **Normalize the window.** Write the spans in [the trace format](references/trace-format.md): id, label, start, end, source, parent. A missing end is `null`, never zero. Keep prompts, user text and credentials out of the file unless the destination is cleared for them.
6. **Partition.** Run the script. It cuts the window at every span boundary and lists the spans that are active in each interval. An interval with no span is unattributed. The agent may have been waiting, or working without a recorded span. The trace cannot say which, so do not name a cause from it. An interval after a span with no recorded end has started is marked unknown, because that span may still have been running.
7. **Read the raw events.** For the intervals that matter, read the inputs, outputs, retries, errors and the final outcome that the user saw. Mark each statement observed, derived, inferred or missing. Note clock skew when two clocks are involved.
8. **Write the tables.** Render the partition. Add curated tables for the real questions: chronology, calls and outcomes, parent and child joins, errors and retries. Every table names its sources. A missing fact is `Unknown`.
9. **State the limits.** Give the full denominator and the pagination limits. Report cost and accuracy only when the trace records them. Say that this is a reading of a recording and not a fresh run.

## Commands

```sh
python3 skills/archived-trace-tables/scripts/trace_tables.py partition skills/archived-trace-tables/examples/trace.json partition.json
python3 skills/archived-trace-tables/scripts/trace_tables.py render partition.json report.md
python3 skills/archived-trace-tables/scripts/trace_tables.py report skills/archived-trace-tables/examples/report-data.json -
```

`partition` checks ids, times and that the intervals add up to the window. `render` builds the partition again from the spans, the window and the coverage in the file, and refuses a file whose stored intervals, totals or coverage status differ. `report` renders curated tables from JSON; each section needs a title, text, columns, rows of equal width and at least one source: an http(s) address or a relative pointer into the archive. A `null` cell prints as `Unknown`. Exit 2 means the input is malformed, or the output could not be written.

See the [worked example](examples/worked.md).

## What a clean exit does not show

- That the archive holds every relevant row. The script reports the coverage you recorded.
- That a statement in the prose is true, or that a source supports it. A person follows the source pointers.
- What caused a delay. The partition is arithmetic. The longest interval is a place to read, not a verdict.
- Anything about a different run. One recording is one case.

This skill reads files you already have. It does not fetch a trace, call a vendor, or grant permission to share trace content.
