# Worked example (synthetic)

Every name, link and count below is invented. The packet is [packet.json](packet.json).

## The request

A choir secretary forwards a message from a print shop: "Your 300 programmes will be ready to collect on Thursday." The concert is on Saturday. The secretary asks whether Thursday will hold, and what to do today.

## The weak answer

"Four in five. They have never let us down." No earlier order was counted. The reply names no time on Thursday and no place to look, so nobody can grade the "four in five" afterwards.

## The answer this skill asks for

1. **Past forecasts.** `score` on the ledger printed "No track record yet: 0 resolved forecasts." The answer opens with that line.
2. **The choice.** By Wednesday noon the secretary either places a rush order at a second shop or does not. A low number for Thursday makes the rush order worth its price.
3. **Facts.** Three confirmed claims, each with an address, quoted words and a date: the Thursday promise, the approved proof, and one press out for repair. One inferred claim (the order waits behind other jobs on a single press) names its two parents. The shop's job queue and the phone calls are listed as not checked.
4. **Question.** "Are the programmes ready to collect by 5 PM on Thursday 14 May?" The outcome will be visible in order thread 12.
5. **Count.** The choir's order history from January 2024 to April 2026 holds nine orders with a promised collection day. Six were ready on that day. Nine is a small count, and the brief says so.
6. **Sum.** Prior = (6 + 1) / (9 + 2) = 64%. The proof is approved: +8 points. One press of two is out: -15 points. Probability = 57%.
7. **Failure.** All nine earlier orders may have been printed with both presses running. If the shop sends a photo of printed sheets by Wednesday noon, the number becomes 85%. If it does not answer a status request by Wednesday evening, 35%.
8. **Action.** Ask the second shop today for a written rush quote. Place that order only if the first shop has shown no printed sheets by Wednesday noon. Cost: 15 minutes today.

The second question asks whether the second shop takes a rush order at all. No past case exists: the choir has never ordered there. The base rate says so, names the two places that were searched, and labels the 50% prior as an estimate.

## What the commands printed

```text
$ python3 skills/brief-and-forecast/scripts/forecast_packet.py check skills/brief-and-forecast/examples/packet.json
READY: 2 forecasts, 4 claims
```

With the first probability changed from 0.57 to 0.80, the same command exits 1:

```text
arithmetic: f1 states 0.80; prior plus adjustments gives 0.57
```

The programmes were ready on Friday morning, not on Thursday. The forecast was resolved "no" and scored:

```text
Track record: 1 resolved, Brier 0.325 (bare base rates 0.405; always 50% scores 0.250). Adjustments helped.
DUE: choir-programmes-example/f2 | Does a second shop accept a rush order placed on Wednesday for delivery on Friday? | deadline 2026-05-13T17:00:00+01:00
```

The `DUE` line is the second question. Its deadline has passed and nobody has recorded the outcome yet.

One resolved forecast says almost nothing. Here the point moves beat the bare count, and "always 50%" beat both. The line is shown so that the next answer can open with it, with its count.

A second `log` of the same packet after Thursday exits 1 with "already resolved". A changed number cannot replace the one that was graded.

## What this example does not show

No model produced these forecasts, and no real print shop exists. Exit 0 from the checker means that the packet has the required parts and that the sum is consistent. It does not mean that 57% was a good forecast.
