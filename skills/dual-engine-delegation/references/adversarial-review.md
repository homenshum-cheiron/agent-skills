# Adversarial review before a push

This is a recommended quality practice before a push to a pull-request branch. The destination project's declared review gates decide what is required: follow them, and do not present this review as an extra rule of that project. A rejected lane that is saved to a `record/*` branch does not need it, because nobody will merge that branch.

The reviewer's job is to find the reason this should not be pushed. An agreeable review adds cost and no information.

## What the reviewer gets

1. The original goal and the acceptance checks.
2. The base and the exact candidate revision.
3. The diff, the raw results, and the commands.

Leave out the writer's conclusion. Ask for it only after the first findings are written.

**Report-only review.** The checking agent runs in report-only mode. Tell it: "Report any issues. Don't edit the files." It lists what it finds and changes nothing.

**Concrete yes/no checks.** The review brief asks concrete yes/no checks tied to the user outcome, instead of a general "review this". The reviewer still works through the checks below and reports any other problem it finds. For example: "Is the button above the photo on mobile? Does it open /book?" Each check names what the user should see or be able to do, so the answer can be checked against the running result.

## What to look for

| Trap | Question | Small example |
|---|---|---|
| Unverified assumption | Which sentence would sink this if it were false? Who checked it? | "The API returns sorted rows", from memory |
| Check, then act | Can the state change between the check and the action? | Test that a file is absent, then write it. Two workers both pass the test |
| Shallow freeze or copy | Is nested data still shared and mutable? | A frozen settings object whose inner list is edited by a caller |
| Unequal comparison | Did cache, order, load, or input favor one side? | The candidate always ran second, on a warm cache |
| Partial parity | Were errors and side effects compared, or only the happy output? | Same rows, but a failed row is now dropped in silence |
| Edge input | Empty, one, very large, duplicate, non-English text, wrong type? | An average of zero items |
| Interrupted run | What is left after a stop halfway? Is a retry safe? | Half the files moved, and the retry fails on the first |
| Blind loop | What changes between attempts, and which owner limit stops it? | The same attempt again after each failure, with no new evidence and no spend cap |
| Weak test | Would the test fail without the fix? | An assertion that is always true |

## Verdict

```markdown
Revision: <exact revision>. Verdict: accept | revise | cannot judge
Findings:
1. <file and line>: <input or state> leads to <wrong result>. Severity: <blocks | should fix | note>
Not checked: <list>
```

- The first line holds the revision and one verdict, and nothing else. No other line repeats a verdict, also not as a quotation. A script can then check that the verdict covers the current revision.
- "Cannot judge" is not a failed check. The coordinator repairs the evidence and starts new reviews. The change stays as it is.
- A finding needs a concrete failing case. "This feels risky" is a question, not a finding.
- "Accept" with an empty "Not checked" list is rarely true.
- On any `revise` verdict, finish both reviews before two sessions diagnose the finding separately. The writer makes one fix. Repeat every check and both reviews on the new revision. Repeat until all pass. The owner does not choose between findings.
- If a finding is wrong, both diagnoses must address it. Show the counterexample to two fresh reviewers.
- If both repeat the same positions for a second round, run the disputed case. If no case can settle it, a fresh third engine decides by the written rule. See [the closed loop](coordination-protocol.md#part-4-the-closed-loop).

## With two reviewers

- Start both on the same revision. Neither reads a verdict of the other on that revision, including through an earlier attempt, a shared engine log, a status file, a ticket comment or any summary of them. If one did, a fresh session replaces that review.
- A second review uses a different model from the first. When a required top-tier reviewer is capped, the next strongest eligible model may stand in, as a separate independent review in a fresh session. A cheaper model does not count. Keep the required review count and the independence rules.
- One accept and one revise is not a tie. Run the failing case that the finding names. The result decides.
- A reviewer who changes the work becomes a writer. Two other sessions review that revision.
- Before you publish, consider a cold review by sessions that took no part in planning or execution. See the [coordination protocol](coordination-protocol.md).

Review is not a replacement for tests, and an accepted review is not approval to merge.
