---
name: brief-and-forecast
description: "Use when someone wants background on a person, plan or decision, or asks what the chance of an event is: gather quoted facts, count how often the same kind of event happened before, show the sum that leads to the probability, record it, and grade it after the deadline."
---

# Brief and forecast

A probability is useful when someone who was not in the room can find out later whether the event happened, and when that result feeds the next estimate. A reply such as "four in five, they have never let us down" has neither property. No past case was counted, and no date says when to look.

A single fact that one lookup answers does not need this skill.

## Steps

1. **Read the record of past forecasts.** Run `score` on the ledger before any new work. It lists each forecast whose deadline has passed; look up the outcome and `resolve` it. The first line of your answer is the track-record line that `score` prints, also when it reports no record yet.
2. **Tie the request to a choice.** In one sentence, state the person, their choice, the day they must choose, and how the number would change that choice.
3. **Collect facts before you write.** Go to the original item: the message itself, the commit, the filed document. A digest of it is not enough. Each claim holds a single fact. A `CONFIRMED` claim carries the address of the source, the words quoted from it, and its date. An `INFERRED` claim lists the claims that lead to it. Under `not_checked`, write the sources that you did not open.
4. **Make each question checkable.** State the event, the deadline with its time zone, and the place where the outcome will be visible. A person with no context must be able to answer yes or no from that place. When several outcomes cannot happen together, give them one `group` that leaves no case out; add a "something else" outcome if needed.
5. **Count past cases.** Look for earlier events of the same kind from the same person, team or process. Write how many there were (`n`), how many went the way the question asks (`hits`), the period searched, and a link that lets a reader repeat the count. Words such as "normally" do not replace the two numbers. A small count is acceptable; say that it is small. When the search returns nothing, record `none_found`, name two or more places you searched, and state a prior that you label as an estimate, with its reasoning.
6. **Move the number for this case, and show each move.** List what makes this case differ from the counted ones. For each item, give the claims that support it and a signed number of percentage points, no larger than 30. The checker computes the prior again as (hits + 1) / (n + number of outcomes), applies your points, and rejects the packet when the result is not the probability you wrote.
7. **Describe the failure.** For every question, write the likeliest reason the estimate will prove wrong. Then add one or more lines of the form "if we see this, the number becomes that".
8. **Give one action.** Choose a step that is still sensible whichever likely outcome occurs. State what it costs in time or money, and the condition under which it would be a mistake.
9. **Check, record, deliver.** Run `check`, `log` and `render`, in that order. Link the packet file in the answer. Only a logged forecast can be graded later.
10. **Grade it.** After a deadline, `resolve` the forecast and say where you read the outcome. Run `score` again. If your point moves did worse than the plain counted priors, use smaller moves next time, and say so.

When much depends on the answer, add a second estimate from a reader who is shown the facts and not your probabilities. The skill does not launch that reader.

## Commands

```sh
python3 skills/brief-and-forecast/scripts/forecast_packet.py check skills/brief-and-forecast/examples/packet.json
python3 skills/brief-and-forecast/scripts/forecast_packet.py render skills/brief-and-forecast/examples/packet.json
python3 skills/brief-and-forecast/scripts/forecast_packet.py log PACKET.json --ledger LEDGER.jsonl
python3 skills/brief-and-forecast/scripts/forecast_packet.py resolve SLUG/ID yes --source "where you looked" --ledger LEDGER.jsonl
python3 skills/brief-and-forecast/scripts/forecast_packet.py score --ledger LEDGER.jsonl
```

`check` exits 1 with one line for each failed rule, and `render` runs it first. Exit 2 means an unreadable file or a field of the wrong type.

The ledger has no default location: pass `--ledger` or set `FORECAST_LEDGER`. It is a local, append-only JSON-lines file; a correction is a new line (`resolve --correct`). `log` refuses a forecast whose deadline has passed and a key that is already logged, so a revised forecast needs a new id.

Fields and rules: [the packet reference](references/packet.md). See the [worked example](examples/worked.md) and its [packet](examples/packet.json).

## Limits

- Point moves are plain addition on the percentage scale. That is crude at both ends, so results are held between 1% and 99%.
- The checker verifies the packet's form and the sum. Whether "six of nine" is the true count is for a person to verify by opening the link.
- The ledger is a plain file. The refusals in `log` stop an honest mistake, not a hand edit.
- With only a handful of graded forecasts, the Brier figure is mostly noise. State how many forecasts it covers.
- The scripts make no network call. This skill gives no permission to contact the brief's subject.
