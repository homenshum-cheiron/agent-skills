# Worked example (hypothetical, no real data)

Every number below is invented to show the shape of a plan. Nothing here is a measurement of any real model or system.

Scenario: a document-summarizing pipeline spends most of its money on a large model. A smaller model, "Model S", has just been released at a lower list price. The question: should Model S join the pipeline as the model for the "extract facts from one document" step?

## Premise check (excerpt)

Volume: 4,000 runs a year at the base scenario, 10,000 at the high scenario (from last quarter's job log; not verified for this quarter). Dollar change: repricing a stored run's token mix at list price gives $2.00 on the current model and $0.90 on Model S, a saving of $1.10 per run, or $4,400 a year at base and $11,000 at high, if Model S did every step. The extract step is 50 percent of spend, so the saving for that step alone is estimated at $0.55 per run. Risk direction: the saving comes from a cheaper model that may be wrong more often. Harm in real units: one accuracy point on extraction is 40 wrong extractions a year at base volume, of which an unknown number are confident-wrong. Competing lever: a prompt-cache fix on the current model would save an estimated $0.40 per run with no model change.

## Rung ladder (excerpt)

| Rung | Test | Estimate | Cap | Kill if | Gate |
|---|---|---|---|---|---|
| 0 | Availability, request format, refusals, price and lifecycle, trace mining, local token count | $0 | $0 | any hard gate fails, or the cache-fix comparison leaves under $0.20 per run | none |
| 1 | 5 calls to confirm tracing records cached and reasoning tokens | $0.50 | $1.50 | a field is missing, or tracked cost differs from the bill by over 20 percent | owner approves spend |
| 2 | 40 recorded extract steps replayed on both models | $2 | $4 | valid structured output under 98 percent, or extraction accuracy more than 5 points lower | owner approves |

## Decision Log (excerpt)

- Decision: do not test Model S for the final-answer step. Evidence: quality is critical there and the step is 15 percent of spend, so the saving is at most $0.30 per run. Rationale: decision value is below test cost. Date and author recorded; authorized by the owner's request for a lean plan.
- Decision: supersede the earlier $2.00 baseline with $2.40 after the pipeline's prompt changed. Evidence: stamp changed from commit A to commit B; baseline rerun gave $2.40. Rationale: results compare only inside one stamp.

## Progress (excerpt)

- [x] (2030-01-05 10:00 PT) Premise check written from the stored token mix.
- [ ] Rung 0 not started. Remaining: research card, predictions, gateway routing check, trace mining.
- [ ] Pending gate, not yet asked: approve rungs 1 and 2 (about $2.50, cap $5.50). Recommendation: ask after rung 0 shows the hard gates pass.
