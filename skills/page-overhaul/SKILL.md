---
name: page-overhaul
description: "Use when a long technical or product page must be rebuilt so a newcomer can follow it in order: numbered step cards with a fixed seven-part shape, a measured checkpoint after each stage, a prototype beside today's screen for each proposed visible change, and a gate script for the shape."
---

# Page overhaul

A teammate opens a long design page. Each section may be correct, but nothing says which section to read first, what problem it solves, or whether the change helped. A lighter layout pass does not fix that. Rebuild the page as numbered steps, and measure each stage.

For a short answer or a status report, a scannable layout is enough. Use this when the page explains several changes that build on each other.

## Words

| Word | Meaning |
|---|---|
| Start | The state before any step, with its measured value. |
| Step | One change, in one card. Steps are numbered in reading order. |
| Stage | A group of steps that is judged together. |
| Measure | One number that says whether the stage helped. |
| Checkpoint | The place after a stage where the measure is compared with the start. |
| Run log | Dated entries of the measure, one per run. |
| Stop rule | The condition, written before the runs, that ends work on the stage. |

## Order of work

1. **Read first.** Read the page and the pages it links to. List what is in effect and what is only proposed. Do not change a fact, a number or a decision while you change the shape.
2. **Write the build order.** Name the start, the steps and the stages. Each step after the first says which earlier step it builds on. Choose one measure and its comparator for each stage.
3. **First version of the whole page.** Give every step a card with all seven parts, even when a part is one line. Then deepen the weakest cards. A painter blocks in the whole canvas before the detail; a page with three polished sections and four missing ones cannot be reviewed.
4. **Fill each card** in the [fixed order](references/section-card.md): Why this section, Pain point, Change, Before and after, Performance, Scenario, Sources. Before and after is a table with real input and output side by side. Mark an invented value as invented.
5. **Draw.** The first screen has one map of all steps. Each card has a picture, or a line `No diagram: <reason>`. A box in a picture must be true of the system as built, or carry the word proposed.
6. **Prototype a proposed visible change.** When Change starts with "Proposed" and a user would see the result, add a small page that shows today beside the proposal, labelled "Prototype, not built". Otherwise write `No prototype: <reason>`.
7. **Add a checkpoint after each stage.** Measure against comparator, a Start and After table, the dated run log, and the stop rule. Keep failed runs in the log.
8. **Run the gate, then have a person read it.** Fix every finding. Ask a reader who did not write the page to follow the steps in order and say where they stopped.

## The first screen

`## Read this first` answers three questions in 200 words or fewer: what is this page for, which steps exist and in what order, and how will a reader know that a stage worked. It names every step by number.

## Command

```sh
python3 skills/page-overhaul/scripts/check_page.py skills/page-overhaul/examples/page.md
```

Exit 0 means the shape passed. Exit 1 prints one finding on each line, with a rule name: `first-screen`, `step-line`, `parts`, `before-after`, `performance`, `sources`, `picture`, `prototype`, `checkpoint`, `paragraph`. Exit 2 means the file could not be read. The gate reads Markdown. For a page in another tool, export it to Markdown or apply the same rules by hand.

See the [example page](examples/page.md), its [prototype](examples/prototype.html) and the [worked example](examples/worked.md).

## What the gate cannot check

- Whether a number is right, or whether "measured" was measured.
- Whether a source says what the card claims. Open it.
- Whether a picture matches the system.
- Whether the scenario is a real user moment or a restated feature.
- Whether the steps are in the best order, or whether the measure is the right one.
- Whether a fact was lost in the rebuild. Compare the old page with the new one.

A clean exit is a shape check. It is not a review, and it does not approve a proposal.
