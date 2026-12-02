# Packet format

One JSON file holds the brief, the forecasts and the recommended move. A complete synthetic packet is [the example](../examples/packet.json).

## Fields

| Field | Meaning |
|---|---|
| `slug` | A short name for the packet. A forecast's ledger key is `slug/id`. |
| `asked` | The request, in the requester's words. |
| `as_of` | When the brief was written: an ISO time with a time zone. |
| `scenario` | Who decides what, by when. |
| `claims` | A list. `CONFIRMED` claims have `id`, `fact`, `source`, `quote` and `date`. `INFERRED` claims have `id`, `fact` and `from`, a list of claim ids. |
| `not_checked` | What you did not read. It is never empty: there is always something. |
| `forecasts` | A list; see below. |
| `action` | `do`, `cost` and `wrong_if`. |

Each forecast:

| Field | Meaning |
|---|---|
| `id`, `question` | The question ends with a question mark. |
| `resolves_by` | The deadline: an ISO time with a time zone, later than `as_of`. |
| `resolution` | What counts as yes, and where to look. |
| `group` | Optional. Forecasts with the same `group` are outcomes that exclude each other. |
| `base_rate` | Counted: `reference_class`, `hits`, `n`, `source`, `window`. Not counted: `none_found: true`, `checked` (two or more records), `prior`, `why`. |
| `adjustments` | A list of `evidence`, `claims` (ids) and `pp` (percentage points, from -30 to 30). It may be empty. |
| `probability` | A number from 0.01 to 0.99. |
| `wrong_if` | The most likely way this forecast is wrong. |
| `update` | A list of `if` and `then` pairs: new evidence, and the probability it would move to. |

## Arithmetic

- Counted prior = (hits + 1) / (n + k). `k` is 2 for a yes-or-no question, and the number of outcomes for a group. The added 1 keeps a small count away from 0% and 100%.
- Probability = prior + the sum of the points / 100, kept inside 1% to 99%. The checker allows a difference of one percentage point for rounding.
- The probabilities of one group sum to 100%, within two points.

## Rules

| Rule | The packet fails when |
|---|---|
| `packet` | `slug`, `asked`, `scenario` or a zoned `as_of` is missing |
| `claim` | There are no claims; a claim is not an object with its own id; a claim has no status; a confirmed claim lacks a source, a quote or a date; an inferred claim names no known parent |
| `not-checked` | `not_checked` is empty |
| `question` | A question has no question mark, no zoned deadline after `as_of`, or no resolution rule |
| `base-rate` | The base rate has no class, count, source and window, and is not a `none_found` entry with two checked records, a prior and a reason |
| `adjustment` | An adjustment lacks evidence, points within 30, or a known claim id |
| `arithmetic` | The probability is not the prior plus the adjustments |
| `premortem` | `wrong_if` is missing, or there is no `update` line with a probability |
| `group` | A group has one member, or its probabilities do not sum to 100% |
| `action` | The action lacks `do`, `cost` or `wrong_if` |

## Ledger and score

`log` appends one line per forecast with its key, question, deadline, prior and probability. It writes nothing when one forecast in the packet is already resolved, is already logged, or has a deadline that has passed. `resolve` appends the outcome and the place you looked. Nothing is rewritten.

`score` grades the first forecast logged under a key and the last resolution, so a correction counts and a later number does not. The ledger is a plain file: these rules catch a mistake, not a hand edit.

`score` prints a Brier score. For each graded forecast it takes the difference between the probability you gave and what happened (yes counts as 1, no as 0), squares it, and averages the squares. Zero is perfect, and a forecaster who answers 50% to everything gets 0.25. The same figure is computed for the priors alone. If that figure is the smaller one, the point moves made the forecasts worse.
