# Cost runway

A cumulative spend chart borrows the shape of a startup burn-rate chart. The x-axis is elapsed time. The y-axis is cumulative cost in USD. A steeper rise means faster spending. Display cost by category below the line to show what the selected intervention removes or adds.

## Build

Run the renderer with Python 3 and the standard library. From the skill directory:

```sh
python3 scripts/render_cost_runway.py examples/cost-runway.json cost-runway.html
python3 scripts/render_cost_runway.py examples/cost-runway.json chart-section.html --fragment
```

The first command writes a standalone page. The second writes a chart section and scoped CSS for embedding. The renderer returns exit 2 on invalid input and preserves any existing output when validation fails.

## Input contract

| Field | Required form |
|---|---|
| `schema_version` | `1`. |
| `title`, `scope` | Name the cohort and state the cost basis, observation window and exclusions. |
| `time_unit` | `minutes`, `hours` or `days`. |
| `points` | At least two objects with `time`, `observed` and `modeled`. The `modeled` object contains a numeric value for each declared scenario ID. Start at time zero with zero cost. Times increase and cumulative costs never decrease. |
| `scenarios` | One or two objects with `id`, `label`, `start`, `catalyst` and `assumption`. An optional `parent` names an earlier scenario with an earlier start. |
| `bars` | `scenario` selects the modeled line. `categories` lists unique `label` values plus exact `before` and `after` costs. Column sums must match the observed and selected modeled endpoints. |
| `notes` | Nested objects with `text` and optional `children`. Each line uses seven words or fewer. |
| `sources` | Nonempty list of `label` and `url` objects. Use HTTPS URLs or paths relative to the output page. |

Use JSON numbers or decimal strings. The renderer uses decimal arithmetic and preserves subcent values in the legend, bars and data table. Every catalyst must occur at a recorded checkpoint before the horizon. Through that checkpoint, a scenario matches its parent or the observed line. A child scenario represents the combined path when the later change builds on the earlier one.

## Read the evidence

- Use one cohort and one clock. Sum charges through each checkpoint. Explain the bucket size when you group timestamps, and align bars with the same window.
- Treat the observed line as measured only where the ledger supports it. Show proposed or conditional after paths as modeled. Make the date or replay cutoff explicit.
- Give each scenario a named catalyst and an assumption the reader can check. Moving a start later limits savings to eligible costs after the move.
- Count overlapping savings once. If a second change adds a cost, show that amount in the relevant after bar.
- Say which cost sources are missing. State whether quality and end-to-end timing were measured. A validated sum establishes arithmetic, while the source establishes what happened.
- Use a shared zero origin. Draw spending as steps at known checkpoints. Use a solid observed line and different dash patterns for modeled lines. Include the exact values and sources in the page.
