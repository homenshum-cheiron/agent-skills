# Outcome first: a stalled score

Synthetic example.

## Input

A quality score for the main goal has stayed at 17 of 40 since the evening before. Overnight, other lanes worked on the same ticket, a paid rerun finished but nobody graded it, and each status run reported no change and stayed quiet. The goals list marks two other goals "blocked": one waits for a force-push approval although merging the parent into the child would be a normal push, and one waits for a person to explain a warning that shows no cause.

## Output

- The run reads the goals list first and sees the main goal has no owner for its next fix.
- It finds the ungraded rerun, queues grading and recording, and writes the graded score to the goals list.
- It queues the next fix for the main goal with a named owner lane.
- It re-checks the blocked goals: it queues the merge-commit route for the first and an investigation of the warning for the second.
- It records the stall and alerts the operator once, because the main goal had no progress for more than 4 hours outside quiet hours.
- Side work continues only in capacity left after the open goals have owners.
- On the next run, the stall is recorded and already reported and nothing changed, so the run stays quiet while it keeps working on the queued fixes.
