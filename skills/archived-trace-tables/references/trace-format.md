# Trace format

The partition command reads one JSON object. A complete synthetic file is [the example trace](../examples/trace.json).

| Field | Meaning |
|---|---|
| `anchor.event` | What time zero is, in words: one observed event. |
| `anchor.source` | Where that event was read: a file and a row id, or another pointer a reader can follow. |
| `anchor.utc` | Optional. The absolute time of the anchor, with its zone. |
| `window_ms` | Two numbers: the start and the end of the window, in milliseconds from the anchor. |
| `coverage` | `pages_fetched`, `rows_reported`, `rows_fetched` and `truncated`. Record what the export said, not what you expect. |
| `spans` | A list. Each span has `id`, `label`, `start_ms`, `end_ms`, `source` and an optional `parent`. |

Rules for spans:

- `id` is unique. `label` says what the span is in plain words.
- `end_ms` is a number at or after `start_ms`, or `null` when the trace has no end for it.
- `source` points at the recorded row. It is a pointer, not the payload.
- `parent` is another span's id, an id that the archive does not hold, or `null`.

## What the partition holds

| Field | Meaning |
|---|---|
| `segments` | Contiguous intervals from the window start to its end. Each has `start_ms`, `end_ms`, `duration_ms`, `active` (the ids of every span running through it) and `open` (the ids of spans that started earlier and have no recorded end). |
| `totals.window_ms` | Wall time of the window. |
| `totals.attributed_ms` | Time in intervals with one or more active spans. |
| `totals.open_ended_ms` | Time in intervals with no active span, after a span with no recorded end started. That span may still have been running. |
| `totals.unattributed_ms` | Time in intervals with no span at all. Instrumentation may be missing there. |
| `totals.summed_span_ms` | The sum of span durations inside the window. Concurrent and nested work is counted more than once, so this is not wall time. |
| `coverage_status` | "complete as reported" only when `truncated` is false and the two row counts are equal. Otherwise "partial" with the reason. |
| `unknown_end` | Spans with a `null` end. They add no measured time. |
| `zero_length` | Spans inside the window whose end equals their start. |
| `outside_window`, `clipped_to_window` | Spans that do not touch the window, and spans cut at its edge. |
| `unresolved_parents` | Spans whose parent id is not in the file. |

Attributed plus open-ended plus unattributed always equals the window.

The `render` command does not trust these fields. It builds the partition again from `anchor`, `window_ms`, `coverage` and `spans`, and it refuses a file in which a stored field differs.

## Curated report data

The `report` command reads an object with `title`, `intro` and `sections`. Each section has `title`, `text`, `columns`, `rows` and `sources`. A row has one cell for each column. A cell is text or `null`. A source has a `title` and a `url`. The `url` is an http(s) address, which prints as a link, or a relative pointer into the archive such as `export/page-1.json#row-7`, which prints as text. An absolute path, a home path, a pointer with a `..` step and any other scheme are refused. See [the example report data](../examples/report-data.json).

Build this file from the recorded case. The renderer checks its shape. It cannot check that a source supports a row.
