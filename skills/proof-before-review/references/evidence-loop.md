# Visual evidence loop

Use this when a pull request (PR) needs visual proof of its claims. Define the proof before building, reuse existing walkthroughs, capture from the best reachable source, publish on the current head, and keep the gaps owned until they close.

Waiting for merge before any capture is not the rule. Capture the best pre-merge proof now. If the change cannot reach the live development site until it merges, record the exact post-merge live check and capture that check once it deploys. A pre-merge capture is not live proof of a surface that is still unreachable. A merged pull request is not live proof. Green CI is not live proof. Keep candidate, reviewed, landed, deployed and live-verified as separate facts. Only the lead publishes evidence.

## 1. Define it up front

Every worker brief includes an evidence plan before building starts. For each claim the PR makes, list:

| Field | What to write |
|---|---|
| Claim | The user-visible result the PR says is true |
| Visual | The screenshot, clip, request and response, trace, table or diagram that proves it |
| Where | The source that will be captured, from the order in step 3 |
| Steps | The exact steps or command |
| Expected result | What a reviewer should see if the claim is true |

A brief with no evidence plan is not ready to dispatch.

## 2. Pick the visual by change type

- **Screen or user flow:** before and after screenshots, and a full end-to-end clip from a fresh signed-in session, with one success case and one failure case.
- **API or backend:** before and after request and response, plus a screenshot of the screen that shows the result if one exists.
- **Agent or model behavior:** a trace link for a real run, a pass/fail table or chart, and one concrete example.
- **Data or pipeline:** a before and after table, and a flow diagram of the real path.
- **Every PR:** a flow diagram where it helps, the ticket link, the stack position, source citations, traces, and the issues-caught list.

## 3. Capture from the best reachable source

Before capturing, do step 9: find the existing walkthrough, previews and evidence for this project and reuse them.

This order applies per change type. Stop at the first source that can show that claim.

For a screen or user-flow claim:

1. Live signed-in app on the development site
2. A deployed preview of the branch
3. Local app with real services
4. Test screen with fake data

For an API claim, put the live API or data check first:

1. Live API or data check
2. Live signed-in app, if a screen shows the result
3. A deployed preview of the branch
4. Local app with real services
5. Test screen with fake data

For an API claim, a live API or data check is live proof. For a screen claim, a live signed-in app is live proof. Do not stop at a preview when a live check for that claim is reachable. Label the source and the commit on every item. Use one of these source labels: **live signed-in app**, **live API or data check**, **local run**, **test screen with fake data**, **staged preview**, or **diagram**. Never call a lower source live. A staged preview, a local run, a test screen with fake data, or a diagram is not a live signed-in app.

## 4. Before merge is not a dead end

If the change cannot reach the development site until it merges:

1. Capture the best pre-merge proof now, from the highest reachable source in step 3.
2. Record the exact post-merge live check: the surface, the steps, and the expected result.
3. Capture that live check once the change deploys.

Do not wait for merge to start capture. Do not mark the pre-merge capture as the post-merge live check.

## 5. Use an allowed capture path

Use a dedicated signed-in browser profile or the project's approved capture tool. Never use a forbidden debug port. If sign-in is missing, report the exact sign-in needed once and keep capturing what is reachable.

## 6. Publish and verify

Only the lead publishes evidence. Put the proof in the PR body, stamped to the head commit. Then reopen the PR and confirm that each image, clip and link loads. When the head moves, revalidate or recapture the proof before stamping the new head. Do not copy an old stamp onto a new head. Keep a per-PR evidence gap list of every claim whose proof is missing, stale or blocked. A merged pull request or a green CI run does not replace this proof.

## 7. Own it every run

Each drive run assigns an owner to missing or stale evidence and starts capture workers within capacity. A reviewer answers yes or no:

- Does each claim have matching proof?
- Is the source labeled?
- Is the proof on the current head?

Do not mark a PR ready while required proof that can be captured now is missing. Required proof that can be captured before merge is captured before merge. Required live proof that cannot exist until deploy stays on the gap list as blocked or outstanding, with the recorded post-merge check. Never count that live check as passed before it is executed. A change that cannot reach the live site until merge may be marked ready with the live check listed as blocked or outstanding, subject to the destination project's declared gate.

## 8. Delegate it

The orchestrator reads the gap list each run. The lead model writes the evidence plan into each brief. A worker captures the proof and returns it to the lead. Only the lead publishes evidence. Workers do not edit the PR body. The orchestrator is the lead for publishing: it writes every evidence edit in the PR body, and reports what was captured and what is still blocked. A different model reviews the published proof.

**Split by cost.** Capturing evidence is execution work, so keep it fast and token-efficient. One strong lead model oversees: it hands capture tasks to cheaper, faster workers, reviews what they return, records and updates the results, and keeps coordinating and re-delegating until the work is done or blocked, then reports back. This is a temporary split for capture, not a permanent cheap lane. A smaller listed model fits because the evidence plan and the verifier are already clear.

## 9. Organize and build on past work

Before capturing, find the existing walkthrough, previews and evidence for this project and reuse them. Store new files in one folder per PR and commit, with an index row per item: claim, file or link, source label, commit, date, ticket, and which older item it replaces. Keep older items and mark them replaced. Lay out each walkthrough in user-journey order: result first, then for each step the input, action, result with its visual, and missing evidence, then one failure case, issues caught, and links. Update the project's existing shared walkthrough page instead of starting a new one.

If this repository's `explain-a-code-change` or `narrated-story-clip` skill is loaded, use that skill for the walkthrough shape. Do not start a second walkthrough when a shared page already exists.

**Gather, sort, clean, put back.** Use this when existing material is scattered.

1. **Gather** existing material into one private index with one overview. Reuse verified evidence before recording more.
2. **Sort** by user journey, feature and task. Tag each item with its owner, source, revision, environment, date, dependencies and claim.
3. **Clean** the active view by archiving duplicates, stale items, broken references and unsuitable captures. Keep every original. Log the reason and replacement. Have a reviewer check the decisions.
4. **Put back** verified items in the existing authorized locations. Keep the overview short and open details on demand. Preserve versions and access settings. Check that the intended audience can open each item. Never publish private material through public services or upload it to external renderers. Only the lead publishes.

**Interactive walkthroughs.** Show the goal and one case, one connected stage map, and one stage at a time. Put the real screen beside a compact trace. Include human review and handoff, then return to the map. Support keyboard use, visible focus, reduced motion, and return to the prior place.

## 10. Narrate what the evidence shows

Use this step when a narrated clip is authorized. Keep the original recording and every earlier evidence, review and approval requirement. An edited clip explains a result. It cannot replace a required live recording or a missing check.

1. **Choose one user problem.** Find the latest relevant recording. Preserve every version. Match each scene to its source, date, exact revision, environment and observed result. Compare the same task and inputs before and after. Keep a continuous recording of the final verified run, including success and failure evidence.
2. **Show the payoff within two or three seconds.** Give enough background for a newcomer. Explain the problem, show the actions, then the result and the decision a person still makes. Start quickly, slow down for proof and finish briefly. Let the evidence determine the length.
3. **Orient the viewer.** Keep useful explanatory slides separate from genuine, unframed product footage. Show the whole screen first, then enlarge one marked detail. Keep the source and relevant conditions visible. Label the input, action, outcome and missing evidence. Mark previews, local tests, simulated examples, proposals, older recordings, time jumps and changes of case. Never present separate examples as one live run.
4. **Make speech easy to follow.** Use short conversational sentences and define unfamiliar words once. Use only an authorized voice. Generate narration locally and keep recordings and reference material private. Match the final speech with white captions on consistent dark bars. Use up to two short lines clear of the evidence. End with a brief dated card for progress, checks and remaining limits. If the `narrated-story-clip` skill is loaded, also follow its story-file, timing and natural-voice rules.
5. **Check the finished clip.** Before export, confirm permissions, factual scope, privacy, readability, caption timing, pronunciation and audio levels. Open the exported file and watch it with sound from beginning to end. Check the duration, picture, speech, pauses, synchronization and final card. Record the reviewer, receipts and any gaps. Separate direct observations, reports, skipped checks, failures and untested work. Never count a skipped check as passed. Only the lead publishes the finished clip.

## Synthetic example

PR 18 claims that two exports keep their time zones. The brief lists that claim, a before and after screenshot of the two files, the development site, the export steps, and the expected local dates. Before capture, the worker finds the project's existing export walkthrough and reuses its preview. The change is on a branch preview, so the worker captures the preview, labels it **staged preview** on commit `a1b2c3d`, stores it in the PR 18 folder with an index row, and records the post-merge live check on the development site. The older preview stays in the folder, marked replaced. The reviewer answers no to "is this live proof?" One strong lead hands the capture to a cheaper worker, reviews the returned preview, publishes the evidence, and re-delegates until the gap is blocked on deploy. Green CI on `a1b2c3d` is recorded as a check, not as live proof. The lead puts the staged proof and the gap in the PR body, reports the capture, and leaves the live check blocked until deploy. The PR may be marked ready with that live check listed as blocked, subject to the destination project's declared gate. The live check is not counted as passed.
