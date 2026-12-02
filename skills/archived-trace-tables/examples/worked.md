# Worked example (synthetic)

The run, the export and every number below are invented. The input is [trace.json](trace.json).

## The question

A user asked a handbook assistant one question. The answer took about a second. A teammate asks where the time went. Nobody may run the question again, because the handbook has changed since.

## What the archive covers

The export had two pages. It reported six rows and five were fetched. So the tables below are a partial sample, and the report says so in its header.

## The weak answer

"The two reader workers took 300 ms and 480 ms, so reading cost 780 ms of the 1000." The two workers ran at the same time for 280 ms. Adding them counts that time twice.

## The partition

```text
$ python3 skills/archived-trace-tables/scripts/trace_tables.py partition skills/archived-trace-tables/examples/trace.json partition.json
wrote partition.json
$ python3 skills/archived-trace-tables/scripts/trace_tables.py render partition.json -
```

The interval table from that output:

| Interval (ms) | Duration (ms) | Active spans | Started, no recorded end | Sources |
|---|---|---|---|---|
| 0 to 120 | 120 | plan | none | export/page-1.json#obs-plan |
| 120 to 150 | 30 | Unattributed | none | none recorded |
| 150 to 400 | 250 | search | none | export/page-1.json#obs-search |
| 400 to 420 | 20 | read-a | none | export/page-2.json#obs-read-a |
| 420 to 700 | 280 | read-a, read-b | none | export/page-2.json#obs-read-a; export/page-2.json#obs-read-b |
| 700 to 900 | 200 | read-b | none | export/page-2.json#obs-read-b |
| 900 to 930 | 30 | Unattributed | none | none recorded |
| 930 to 1000 | 70 | Unknown | write | export/page-2.json#obs-write |

The header of the same output reads: "Wall time 1000 ms = attributed 870 ms + open-ended 70 ms + unattributed 60 ms", then "Sum of span durations: 1150 ms", which is not wall time. It also reads "Archive coverage: partial: 5 of 6 rows fetched". A second table lists each span, and `write` has `Unknown` for its end.

## What can be said

- **Observed:** reading occupied the window from 400 to 900 ms, which is 500 ms of wall time, not 780.
- **Observed:** the `write` call started at 930 ms and has no recorded end. Its duration is unknown.
- **Unknown:** the last 70 ms. `write` had started and may have been running. The table says `Unknown` there and does not call that time unattributed.
- **Missing:** the parent of `write` is a row that the archive does not hold. That is probably the sixth, unfetched row; "probably" is an inference.
- **Not shown:** why 60 ms has no span at all. It may be queueing, or it may be work that was never instrumented.
- **Not shown:** when the user saw the answer. The trace has no browser record.

## Malformed input

With `read-b` given an end before its start, `partition` prints `malformed input: span 'read-b' end_ms must be a number at or after start_ms, or null`, exits 2 and writes nothing.

A curated table for the same run is in [report-data.json](report-data.json). Its `write` outcome is `null`, which renders as `Unknown`. Its sources are relative pointers into the export, so they print as text and not as links.
