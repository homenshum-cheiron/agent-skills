# Section card and checkpoint

Copy these two shapes. The gate reads the headings and labels exactly as written here.

## Card

```markdown
## <Short title of the step>

Step 2 of 5 · Stage A · builds on Step 1

### Why this section
One or two sentences: what a reader loses when this step is skipped.

### Pain point
What goes wrong today, for whom, with one counted example.

### Change
What changes. Start with "Proposed:" when it is not in effect.

### Before and after
| | Before | After |
|---|---|---|
| Input | the real input | the same input |
| Output | what came out | what comes out now, or "expected, not captured" |

### Performance
A number marked measured, derived or estimated. Or "No performance change". Or "See Checkpoint: Stage A".

### Scenario
One user moment: who, where they click, what they see.

### Sources
- [Title](https://example.org/source)
Or: No source found in: <places checked>.

![What the picture shows](../examples/drafts-sketch.svg)
Or: No diagram: <reason>
Prototype, not built: [today beside proposed](../examples/prototype.html)
Or: No prototype: <reason>
```

Rules for a card:

- Step 1 has no "builds on". Every later step names one earlier step.
- The seven parts keep this order. A part may be one line. It may not be missing.
- Before and after uses the same input on both sides. A value that was not captured from a real run says so.
- The prototype line is needed only when Change starts with "Proposed".
- A plain paragraph has 70 words or fewer. Longer reference material goes inside a `<details>` block.

## Checkpoint

One for each stage, after the last step of that stage.

```markdown
## Checkpoint: Stage A

Measure: <measure, with its unit> against <the comparator: the start, a baseline, a control>.

| | Start | After |
|---|---|---|
| <measure> | value | value |

Run log:

- 2026-01-09: value. What was in use.
- 2026-01-16: value. What changed.

Stop rule: <the condition that ends work on this stage, written before the runs>.
```

Rules for a checkpoint:

- The measure and the comparator are chosen before the first run.
- Each run adds one dated line. A worse run stays in the log.
- The stop rule says when to stop: a target reached, or no gain over a stated number of runs.
- A stage with no run yet shows the start value and "not run" under After, with one dated line that says so.

## The prototype

A prototype is one small page that a reader opens without a server.

- It shows today's screen beside the proposed one.
- It carries the label "Prototype, not built" where a reader sees it first.
- Each state of the proposal has its own address fragment, so a card can link to one state.
- Its data is invented and says so. It sends nothing and stores nothing.
