# Moving the library's late-notice job (synthetic)

Every name, number and date on this page is invented to show the shape.

## Read this first

A volunteer-run library sends late notices by hand each Friday. This page proposes two changes and shows how each one is judged.

- Step 1 builds the list of late loans from the lending export.
- Step 2 drafts the notices from that list, for a volunteer to approve.
- Stage A ends with one checkpoint: minutes of volunteer time each Friday.

```mermaid
flowchart LR
  A[Lending export] --> B[Step 1: late list] --> C[Step 2: draft notices] --> D[Volunteer approves]
```

## The late list

Step 1 of 2 · Stage A

### Why this section

Every later step reads this list. A wrong list sends a notice to a member who returned the book.

### Pain point

A volunteer filters the export by eye. On 6 November that took 25 minutes and missed two loans.

### Change

A short script reads the export and writes the late list. It is in use since 13 November.

### Before and after

| | Before | After |
|---|---|---|
| Input | Lending export, 212 rows | The same export |
| Output | Hand-made list, 9 loans, 2 missed | Script list, 11 loans |

### Performance

Listing time fell from 25 minutes to 1 minute (measured, one Friday each).

### Scenario

Ana opens the export on Friday morning. She runs the script and reads eleven names instead of scanning 212 rows.

### Sources

- [Lending export format](https://example.org/library/export-format)

No diagram: the map picture above already shows this step.

## Draft notices

Step 2 of 2 · Stage A · builds on Step 1

### Why this section

Writing each notice is now the slowest part of Friday.

### Pain point

Ana writes eleven near-identical messages. Members with two late books get two messages.

### Change

Proposed: the page drafts one message per member from the late list. Ana reads each draft and presses send herself.

### Before and after

| | Before | After |
|---|---|---|
| Input | Late list, 11 loans | The same list |
| Output | 11 hand-written messages | 9 drafts, one per member |

### Performance

See Checkpoint: Stage A. No draft has been timed yet.

### Scenario

Ana opens the drafts page. She sees nine cards, edits one greeting, and sends them in a few minutes.

### Sources

No source found in: the lending tool's help pages, the volunteer handbook.

Prototype, not built: [today beside proposed](prototype.html)

![Sketch of the drafts page](drafts-sketch.svg)

## Checkpoint: Stage A

Measure: minutes of volunteer time each Friday against the 6 November hand process.

| | Start | After |
|---|---|---|
| Minutes each Friday | 70 | 46 |
| Loans missed | 2 | 0 |

Run log:

- 2026-11-06: 70 minutes, 2 missed. Hand process.
- 2026-11-13: 46 minutes, 0 missed. Step 1 in use.

Stop rule: stop after two Fridays in a row with no gain of 5 minutes or more.

<details>
<summary>Reference: export columns</summary>

The export has one row per loan. Its columns are the member number, the title, the loan date and the due date. A loan is late when the due date is before today and the return date is empty. This paragraph is reference material, so it sits in a collapsed block where the length limit for plain paragraphs does not apply. A reader who needs the detail opens it, and a reader who does not is not slowed down by it on the way to the next step.

</details>
