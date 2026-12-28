# Decision lineage in a workflow map

When someone clicks Export and sees yesterday's total, a diagram of file transfers alone cannot explain why the skill reused an old result. Put the reasons on the same map as the steps they affect.

## What to draw

1. Give each source its own node. Use F for user feedback, P for a preference and X for an external fact. Distinguish an explicit request from an inferred preference. Cite the dated source. If it is missing, mark the origin unknown and verify it before relying on it.
2. Connect the sources to a design decision (D). State the choice, the alternative and the observable reason for choosing it. Label coordinator judgment separately from owner instructions. A preference grants no permission and cannot override a hard limit.
3. Connect D to the rule (R) in the skill, brief or checklist. Link R to the affected workflow step (S), the check and the visible outcome. Label proposed steps until verified. Trace each result back to its source. Then follow each active choice forward to the step it changes.

Keep this view beside the [decision card](roles-and-files.md#decision_cardsmd-template) or [lane decision](lane-templates.md#decisionmd). Reuse the dated records from `encode-corrections` when available. Keep private quotations, transcripts and internal reasoning out of public maps. Use safe paraphrases, local node labels and sanitized evidence.

## Record template

Use one row per node that affects the choice. Arrows from sources and rules show influence. The numbered workflow steps show execution order.

| ID and type | Statement and scope | Origin, dated source and evidence | Reason or uncertainty | Driven by | Drives | State and supersedes |
|---|---|---|---|---|---|---|
| D2 decision | Refresh totals on export | Coordinator, synthetic card D2, 2030-03-04 | Cached totals can predate an edit | F1, P1 | R2 | Active, supersedes D1 |

Append a replacement with a `supersedes` link. Keep the old node as inactive history. Remove its influence from the current map and recheck all downstream rules, steps and tests. A confirmed [policy change](capacity-and-resets.md) can likewise supply an X node for a new routing decision.

## Synthetic diagram

A user edits a value from 8 to 9, then clicks Export. The saved file still shows 8.

```text
F1 Feedback: export shows 8 after the edit ---+
                                              +--> D2 Refresh totals when exporting
P1 Stated preference: match the saved edit ---+       | sets
                                                      v
D1 Reuse the last total (inactive)            R2 Export skill: read the saved revision
   superseded by D2                                  | applies at
                                                      v
S1 Click Export ---> S2 Build the file from that revision ---> S3 Compare file to saved value
                                                                  |
                                                                  v
                                                         User sees 9 in the file
```

The synthetic check compares the file with the saved edit. A diagram alone cannot prove that the live export passed.
