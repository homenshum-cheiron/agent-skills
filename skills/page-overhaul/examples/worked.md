# Worked example (synthetic)

The library, the people and every number are invented. The finished page is [page.md](page.md) and its prototype is [prototype.html](prototype.html).

## The request

A volunteer asks for the page about late notices to be "made clear". The old page has six headed sections: background, the export format, an idea for drafts, a script, open questions and a long note about Fridays.

## The weak result

A layout pass adds a summary and a table of contents. The facts are easier to find. A newcomer still cannot tell that the script is in use and the drafts are only an idea, or whether the script saved any time.

## The build order

| Term | In this page |
|---|---|
| Start | The hand process on 6 November: 70 minutes, 2 loans missed |
| Step 1 | The late list, made by a script (in use) |
| Step 2 | Draft notices, one per member (proposed), builds on Step 1 |
| Stage A | Steps 1 and 2 |
| Measure | Minutes of volunteer time each Friday, against the 6 November hand process |
| Stop rule | Two Fridays in a row with no gain of 5 minutes or more |

## First version, then depth

The first version gave both steps all seven parts in one sitting. Step 2 had no source and no timing. Those gaps were written down in the card: "No source found in: ..." and "See Checkpoint: Stage A. No draft has been timed yet." Only then was the prototype drawn.

## The gate

```text
$ python3 skills/page-overhaul/scripts/check_page.py skills/page-overhaul/examples/page.md
ok: shape checks passed; truth of the content was not checked
```

Three damaged copies of the same page, and what the gate said:

| Damage | Finding |
|---|---|
| The prototype line removed from Step 2 | `prototype: step 2 proposes a change, so it needs 'Prototype, not built: [..](..)' or 'No prototype: <reason>'` |
| "(measured, one Friday each)" removed from Step 1 | `performance: step 1 needs a number marked measured, derived or estimated, 'No performance change', or a named checkpoint` |
| The stop rule removed | `checkpoint: Stage A needs 'Stop rule: <when to stop>'` |

Each exits 1.

## What a person still checked

- The 25 minutes and the 1 minute came from one Friday each. The page says so.
- The export-format source was opened. It describes the columns, not the timing.
- The sketch and the prototype both say that the drafts page is not built.
- The old page's note about Fridays had one fact that the new page lost. It was put back in Step 1.
