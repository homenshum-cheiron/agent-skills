# Coordination protocol: a coordinator and several engines

An engine here is a coding agent that runs from a command line. A coordinator is the session or person that plans the work, starts the engines and answers to the owner. The owner is the person who asked for the result.

Engines do not talk to each other. Each one reads files, writes files and stops. The files let another session resume even if it cannot reach the issue tracker.

```text
                          OWNER
              request |           ^ milestones, verified result, true gates
                      v           |
                       COORDINATOR
     Part 1: brief,   |           ^   Part 2: status, run record,
     role, limits     v           |   question, result
        +-------------+-----------+-------------+
        |                  LANE FOLDER          |
        |   BRIEF.md  CONTEXT.md  plan-*.md     |
        |   DECISION.md  RESULT-*.md            |
        |   final-*.md   HANDOFF.md             |
        +----^--------------^--------------^----+
             |              |              |
          Planner        Executor       Reviewer
             Part 3: engines meet only in these files
```

Contents:

1. [Coordinator to engines](#part-1-coordinator-to-engines)
2. [Engines and the coordinator, back and forth](#part-2-engines-and-the-coordinator-back-and-forth)
3. [Engines with each other](#part-3-engines-with-each-other)
4. [The closed loop](#part-4-the-closed-loop)
5. [Recovery table](#recovery-table)
6. [What was observed, and what was not](#what-was-observed-and-what-was-not)

This protocol covers one lane from its brief to a verified result. To watch several lanes and restart one that stalls, use the `l0-autonomy-driver` skill, if you have it.

Fill-in files and launch commands are in [lane templates](lane-templates.md). A full synthetic run is in the [three-engine example](../examples/three-engine-lane.md).

## Part 1: coordinator to engines

### 1.1 Check for overlap before you start anything

Look at the running terminal sessions, the Git worktrees and the open branches. If another job already owns the branch or the files, join that job or wait. Write the overlap you found in the brief, so the engine does not rediscover it.

### 1.2 Give each workstream its own lane

| Item | Rule | Why |
|---|---|---|
| Lane folder | One folder for each workstream, outside every worktree | All evidence for one result is in one place, and none of it gets into the diff |
| Terminal session | One `tmux` session for each lane, named after it | You can find it, read it and stop it without touching another lane |
| Git worktree | One for each engine that writes | Two writers in one checkout overwrite each other |
| Readers | May share a lane | They change nothing |
| Inputs from outside the worktree | If a worker's file-read guard blocks paths outside its worktree, copy the needed inputs into an inputs folder inside the worktree, and exclude that folder from Git, for example in the repository's local exclude file. Copy only the files that role may read, never another reviewer's verdict, and remove the folder afterwards. Copy the results back out when the worker finishes. | The worker can read its brief and evidence without widening the guard, and the copied files never enter the diff |

`tmux` keeps a terminal running after you close the window. Any tool that does this is fine.

### 1.3 Assign a role, then an engine

Before dispatch, [check provider policies and reset times](capacity-and-resets.md). The engines below illustrate one split. They are not an availability claim or a default. Check what each host offers today.

| Role | Illustrative engine | Command-line tool | Access |
|---|---|---|---|
| Executor: gathers facts, makes the change, reports | Opus 5.6 | Claude Code | Writes, in its own worktree |
| Planner and adversarial reviewer | Astra 6.3 | Codex CLI | Reads only |
| Second planner and independent reviewer | Fable 5.2 | Claude Code | Reads only |

Keep this table in the lane. A model name sent to the wrong command-line tool fails in seconds and returns nothing, which is easy to misread as an engine with no opinion.

Say how "reads only" is enforced. A sandbox or a tool list enforces it. A sentence in the prompt only asks for it.

### 1.4 Write a brief that stands alone

The engine has not seen the chat. `BRIEF.md` holds:

1. **Job:** the outcome, the owner's own words in quotation marks and all existing tracking ticket IDs. Name the coordinator or routine responsible for updates.
2. **Why:** what the result is for.
3. **Guardrails:** each limit with its reason, and which limits came from the owner.
4. **Done means:** checks that pass or fail, the output files, the owner's round limit, spend cap and deadline with its time zone, and your own checkpoints.

Mark each limit that the coordinator added. An engine cannot tell your caution from the owner's rule unless you say so. Part 2.4 shows what goes wrong.

### 1.5 Start engines on their own login

A command-line engine can pick up an API key or a cloud account from the shell that starts it. The work is then billed to that key, with no warning.

- Remove API keys, endpoint overrides, cloud credentials and cloud-routing flags from the environment of each stage.
- Keep a variable that selects a login folder, such as `CLAUDE_CONFIG_DIR` or `CODEX_HOME`. It is a choice of account, not a key. Without it, the engine silently uses another account.
- Check the login in the same cleaned environment that starts the engine, for example with `codex login status` or `claude auth status`. The [launch commands](lane-templates.md#launch-commands) show how.
- If the check does not show the login that the owner allowed, do not start the engine.
- Log the names of what you removed. Never log a value.

[`run.sh`](../scripts/run.sh) removes a listed set for the one command it starts, and it says which login variables it kept. It does not change your shell, and it does not know every provider. Read the list and add yours. Removing a key does not prove which account is billed: a settings file can also hold a key. Compare with the usage page of the provider.

### 1.6 Say what may happen without asking

| Action | Rule |
|---|---|
| Reversible or draft work inside an already authorized task | For a private Tier 0 choice, or a choice inside a task the owner already authorized, pick the option that pushes progress, record the pick and the reason in a decisions file, and tell the owner. Every owner-only item goes to the owner; see the rows below and [section 4.2](#42-what-returns-to-the-owner). |
| A failed check, a `revise` verdict, or engines that disagree | Do not ask the owner. Start [the closed loop](#part-4-the-closed-loop) at once, from the first failure. |
| Merge, publish, delete, force-push, spend above the cap, write to production, an unapproved shared-database write, or take any other irreversible step | Always wait for the owner's explicit approval of that exact action. Silence, refusal or a missing reply gives no permission. This list is an example, not a complete list. |
| Send something outside or start a paid run | Wait for explicit approval of that exact action. The owner's recorded standing authorization can cover only [automatic chat replies](bounded-routines.md#automatic-replies-in-a-work-chat-cluster) within its scope and [paid test runs](bounded-routines.md#paid-test-runs) within their caps. Silence, refusal or a missing reply gives no permission. |
| An action the brief forbids | Do not do it. No number of engines can vote it in. |

## Part 2: engines and the coordinator, back and forth

### 2.1 Two kinds of signal

- **`STATUS.md`** is written by the engine for a person. It adds one line for each milestone, with a time and a zone. It never rewrites an old line.
- **The run record**, `<stage>.run.json`, is written by the launcher when the process ends. It holds the status, the exit code, a reason, the times and the result file.

Trust the run record for "has it ended?". Trust the result file for "what did it find?". A line in `STATUS.md` that says "done" proves neither.

### 2.2 Read the state from evidence

| State | Evidence | Do this |
|---|---|---|
| `running` | Started, no run record. The output may be empty. | Wait. Do not start a second copy. |
| `completed` | Run record with `status: completed`, exit code 0 and a result with text. The start time and result digest must match the files when recorded. | Read the result |
| `failed` | Run record with `status: failed` with any exit code, also 0, or a result with no text | Read the reason in the record, then start a new stage name such as `plan-fable-b` |
| `unknown` | Files are missing, unreadable or contradict each other, for example a record that names another stage, or `status: completed` with another exit code | Look at the terminal session before you act |

A shell exit code must be between 0 and 255. A failed run cannot publish a result digest. Restore conflicting records before recovery.

Exit code 0 only says that the command ended without an error. If an executor exits without writing its new report, the runner records `status: failed`. A report from a previous round cannot supply the missing evidence.

An empty output file is normal while an engine works, because many tools write the answer only at the end. This matters most when two advisors run at once: one of them can see the other's empty file. It is not a failure and not an abstention.

A process that was killed outright leaves no run record, so it also looks `running`. When a stage takes much longer than you planned, look at its terminal session.

### 2.3 Poll without reading everything

```sh
python3 scripts/progress.py work/page-build work/search-index
```

[`progress.py`](../scripts/progress.py) prints one line for each stage, the last lines of `STATUS.md`, and event counts from a JSON Lines stream (one JSON object on each line). The event summary shows tool names and omits commands, prompts and results. The status lines appear verbatim. Keep sensitive details out of `STATUS.md`. It exits 1 if any stage failed or is unknown. Otherwise it exits 3 while a stage is running or before the first start, and 0 when every stage completed. A failed stage stays in the list after its retry, because the retry has a new name. The exit code is then still 1, so read the lines.

Poll on a timer that fits the work. Tell the owner about milestones as plain facts. Ask the owner for something only at a [true gate](#42-what-returns-to-the-owner). A failed check is not a gate, unless the round rule has reached the human.

#### Ticket updates

Choose one writer per ticket in the issue tracker (for example, Jira). At each cluster milestone and on every recurring run, the coordinator or its designated routine checks each linked ticket against the lane files.

1. **Check what changed.** A drive comments on a linked ticket on every run that brought real progress on it, not only at milestones. Real progress is a push, a pull request change, a review verdict, a test or measurement result, a worker that started, finished or crashed, a fix round opened or closed, a blocker found or cleared, or a decision. Check the last comment first, so you never post a duplicate. A retry or poll with no new facts gets no comment.
2. **With permission, update each affected ticket once.** Use the project's status for the actual state. Correct a stale status even if the comment already exists. For a shared ticket, check all linked lanes before marking it done. Passing review alone proves neither merge nor release.
3. **Keep the comment short.** `<date and zone> | Antecedent: <prior state> -> Action: <what changed> -> Advancement: <verified result or blocker and next step>`. Link the exact pull request and commit when available, or the run, check or review evidence. Share only material the ticket audience may see.

**Tracker often, chat selective.** Ticket comments follow the rule above: often, on every run with real progress. Chat messages to teammates, in Slack or a similar tool, are selective:

- Answer a direct question promptly.
- Send anything proactive only when the writer's top-ranked timing option says now. The writer lists two or three options, such as now, a named later time, or skip, each with its reason.
- Good moments are a real result the reader cares about, a blocker the reader can act on, or a time that was promised.
- Do not send routine progress chatter, anything late at night in the reader's time zone, or anything hours after the last message when nothing new happened.
- Never promise work on pull requests the agents are barred from touching.

Every send still follows the send rules above.

Never invent a ticket, revision, result or transition. If no ticket is linked, keep the local record only. A ticket ID alone grants no permission to write. Check permission to comment and permission to change status separately. Neither grants the other. If access or permission is missing, save a dated draft and the intended status as pending. After a partial update, record what succeeded and retry only the missing step. The launch scripts never contact a tracker.

### 2.4 When the engine is blocked: escalate, then reassess

An engine that cannot continue writes this in `STATUS.md` and stops that step. It continues any other step that is still allowed.

```text
BLOCKED <time, zone>: <the action>
Limit: <the sentence that stops it> Source: <owner | coordinator | project rule>
Evidence: <file>
Recommendation: <one action>
```

Then the coordinator compares the limit with what the owner asked for.

```text
Is the limit in the owner's words, or in a project or safety rule?
  |
  +-- yes --> It stays. Ask the owner if it must change.
  |
  +-- no, the coordinator added it, and it is stricter than the owner's words
        |
        v
      Open a small reassessment lane. Its brief has:
        1. the owner's words, quoted exactly, and the affected ticket IDs
           with one update owner and separate permissions for comments and status changes
        2. the stricter sentence, and who wrote it
        3. the facts already found, by link
        4. every hard guardrail, unchanged
        5. the decision rule, written before anyone votes
        |
        v
      Check the original decision rule and live state --> act once, or keep the hold
```

Keep the original decision on file. Record exactly which restriction changed and why. If two of three engines voted to hold, removing a restriction leaves that hold in force. Only a new vote with two votes to proceed can change it. Record the replacement vote and dissent before acting.

A reassessment can remove a limit that the coordinator added by mistake. It cannot widen what the owner allowed. Before the action, write down which part can be undone and which part cannot, such as a notification.

### 2.5 Finish with a verified handoff

Each execution has its own report, such as `RESULT-1.md` or `RESULT-1-b.md` for a retry. The run record binds the file name and its digest. Keep the report unchanged. It has three parts.

1. **Antecedent:** what was true before, with revisions.
2. **Action:** what was done, and by whom.
3. **Advancement:** what is different now, with the check that shows it, and anything outside the agreed checks that nobody tested. A required check that failed, was blocked or did not run means that the work is not finished.

After both reviews, the coordinator checks the live revision and records the verdicts in `HANDOFF.md`. Link the exact check evidence and both reviews. Link the completed executor report if available. If the executor stopped after a failed check, record any missing report. Reviewers must never read this handoff, even on a retry.

For each ticket, hand off its ID, last confirmed status and comment link, plus any pending change and who owns it. The next coordinator checks these before posting.

The coordinator reads the live state once more before it repeats a claim to the owner. A pipeline that ran to its end is not an accepted result.

#### Ready for review

For engineering lanes, the coordinator applies this rule on every run, including after a restart. A pull request (PR) head is its latest remote commit. For a stack of dependent PRs, record each PR and its head together. The local launcher verifies a diff. Its exit code alone cannot establish remote readiness.

1. Check the repository rules, owner limits and permission to mark the draft ready. Never push to an already-approved PR. Leave human-only reviewer designations untouched, including any reserved sign-off line in the PR body.
2. Match the live heads to the revisions that passed delegated multi-engine pre-review, including both independent acceptances. Verify that all required checks passed. Run live quality assurance (QA) against those revisions in the authorized environment. Exercise the affected user path and compare the observed result with the expected result. If the change cannot reach that environment until merge, capture the best pre-merge proof, list the live check as blocked or outstanding, and do not count that live check as passed.
3. Capture the live evidence in both the PR body and linked artifacts. Name the exact heads, environment, steps, outcome and links to the run, checks and reviews. Keep private material out. Before each transition, recheck the remote heads, draft state, permissions, reviews, live evidence and required checks. When the head moves, revalidate or recapture the proof before stamping the new head. A changed stack member invalidates the stack evidence.
4. When all prerequisites hold, authorized routines and workflows automatically mark each eligible draft ready for review. Confirm the resulting state and head before recording it. Skip an already-ready PR. Readiness grants no approval or merge authority. All existing gates still apply.

If any prerequisite is missing, stale or failing, keep the PR in draft. Follow the [closed loop](#part-4-the-closed-loop). Restore missing evidence, repeat stale verification and repair failures before retrying. Respect owner stops and record any permission or access only the owner can supply. A change that cannot reach the live site until merge may be marked ready with the live check listed as blocked or outstanding, subject to the destination project's declared gate. Required live QA is never counted as passed before it is executed.

**Feature clip.** A feature PR is ready for review only when it also has a full end-to-end clip walkthrough, recorded from a fresh signed-in session, of the user path on the latest head. A clip from an earlier commit, a clip that starts mid-flow, or a set of still screenshots does not meet this rule. Put the clip, or a link to it, in the PR body with the head it was recorded on. If the destination project declares its own readiness gate, follow that gate. Capture the clip as soon as a signed-in session can show the change. If that surface cannot show the change until merge, capture the best pre-merge proof now, list the live clip as blocked or outstanding, and do not count that clip as recorded. The PR may be marked ready with that clip listed as blocked or outstanding, subject to the destination project's declared gate. After deploy, capture the live clip.

**Label every visual.** Label the source of every screenshot, clip or mock-up: a **live signed-in app**, a **live API or data check**, a **local run**, a **test screen with fake data**, a **staged preview**, or a **diagram**. Only a live signed-in app or a live API or data check on the named head counts as live proof. Never call a lower source live. A merged pull request or green CI is not live proof. Only the lead publishes evidence. Sanitize every visual before it is attached, as described under [evidence in the PR body](#evidence-in-the-pr-body). Define, capture, publish and verify the proof with the evidence loop in the `proof-before-review` skill, if you have it. Do not wait for merge before any capture.

#### Evidence in the PR body

Show what changed for the user. Include visual evidence wherever it helps a reviewer verify the claim. Caption each artifact with the tested head, the action and the observed result. Link the underlying run.

- Capture screenshots or short clips of the affected steps. Chart measured changes against the baseline with units.
- Draw a node-based workflow map for branches, retries and handoffs. For an end-to-end change, trace the user action through the frontend, backend and agents to the visible result.
- Add [decision lineage](decision-lineage.md) to the map. Show which feedback and preferences led to each design choice, which skill rule changed and where the user sees the result.
- For agent behavior, show which prompts select skills, which tools they call and what each agent receives. Trace major decisions in a decision tree. Label each branch with its condition, evidence and outcome.

Before attaching or linking anything to a public PR, sanitize the text, images, video frames, audio, metadata and link targets. Remove credentials, identifiers, private paths, sensitive inputs and hidden details. Inspect the exported copy. Keep originals private. If safe evidence cannot demonstrate the result, keep the gate open. Label illustrations and synthetic examples separately from live proof.

#### Automatic merge

After readiness, the default next action is automatic merge through the repository’s merge queue or stack tool. First confirm explicit owner authorization for that merge and compliance with repository rules. Approval of the code alone grants no merge permission.

1. Recheck each current head and its dependencies. Require all applicable approvals, green required checks, current evidence and no holds. A live check listed as blocked until merge does not by itself block the merge, subject to the destination project's gate. Honor human-only sign-offs and owner stops.
2. If any condition is missing, stale or unknown, do not enqueue. Record the blocker. If the owner reserved merging, leave it to the owner.
3. Otherwise enable automatic merge through the authorized tool once. Never bypass a gate or push to an approved branch. Recheck after a head change. Record “queued” until the repository confirms the merge.

#### Engineering lane summaries

Explain **each PR** in plain English, even when several share a ticket. Use **Antecedent -> Action -> Advancement** for the original problem, the specific change and the verified effect or remaining blocker. Explain how the change shifts detection or prevention earlier. Name the earlier check and the later failure it catches. If nothing moved earlier, say so. A status such as “open draft” alone tells the reader none of this.

**Synthetic example, PR 18.** Antecedent: Two simultaneous exports could mix time zones. -> Action: Give each export its own date formatter. -> Advancement: Both files now show the right dates. A new test runs both exports together and catches a mix-up before users download the files.

#### Compounding skill loop

When a task or failure repeats, compare the cases. Identify what stays the same, what varies and where the method should refuse to act. Use expensive frontier reasoning to discover that structure once. Give routine cases to an efficient executor. Keep the existing permission, review and verification gates.

```text
1. Frontier advisor identifies the rule and its limits
   -> 2. Efficient executor implements and runs the method
   -> 3. Independent checker tries to break it
         | Fails  -> Save the counterexample and return to 1
         | Passes -> 4. Save the executable skill and its tests
                        -> Next matching task starts at 2
```

Save the trigger, inputs, command, expected result and regression cases together. Require the independent checker to try a new case and a case outside the rule. Promote a change only after the original and new tests pass and reviewers accept it. Reuse the tested method on later tasks. Compare time or cost on similar cases before claiming savings.

**Synthetic example.** Two exports mix dates across time zones. The advisor identifies shared formatter state. The executor builds a check that runs two exports together and compares each date with its expected local date. The checker tries a pair across midnight. Keep that failing pair as a regression. Once the corrected method passes independent review and all checks, run the same test for each new export format.

## Part 3: engines with each other

### 3.1 The canonical chain

```text
Stage 1   BRIEF.md                         coordinator writes the assignment
              |
Stage 2   CONTEXT.md                       executor or coordinator writes the facts, then freezes them
              |
          +---+-----------------+
          |                     |
Stage 3   plan-astra.md     plan-fable.md  two plans in parallel; neither reads the other
          |                     |
          +---+-----------------+
              |
Stage 4   DECISION.md                      one choice, the rule used, and the dissent
              |
Stage 5   change + RESULT-<round>.md       one executor writes  <------------------+
              |                                                                    |
          review-checks.json               all attempts on the frozen revision     |
              |                                                                    |
          +---+-----------------+                                                  |
          |                     |                                                  |
Stage 6   final-astra.md    final-fable.md fresh sessions check one exact revision |
          |                     |                                                  |
          +---+-----------------+                                                  |
              |                                                                    |
          does every check pass, and does every reviewer accept?                   |
              |                                                                    |
              +-- no --> two new plans, one chosen fix (part 4) -------------------+
              |
              yes
              |
Stage 7   coordinator checks the live state and writes HANDOFF.md
```

In a long execution, the executor can keep a separate command log for each attempt and link it from the short executor report.

The same round as messages between the parties:

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant L as Lane folder
    participant A as Planner (Astra)
    participant F as Planner (Fable)
    participant E as Executor (Opus)
    C->>L: BRIEF.md
    E->>L: CONTEXT.md, then frozen
    par Independent plans
        L->>A: brief and context
        A->>L: plan-astra.md
    and
        L->>F: brief and context
        F->>L: plan-fable.md
    end
    L->>E: both plans, after both succeed
    E->>L: DECISION.md
    E->>L: change and RESULT-1.md
    C->>L: repeat checks and collect all attempts on this revision
    par Final verification in fresh sessions
        L->>A: diff and all check attempts, permitted report last
        A->>L: final-astra.md
    and
        L->>F: diff and all check attempts, permitted report last
        F->>L: final-fable.md
    end
    loop Until every check passes and both reviewers accept
        L->>A: failing case, new session
        L->>F: failing case, new session
        A->>L: diagnosis and one fix
        F->>L: diagnosis and one fix
        L->>E: failing case and both diagnoses
        E->>L: DECISION.md entry, new revision and new report
        L->>A: every check again, fresh session
        L->>F: every check again, fresh session
        A->>L: verdict
        F->>L: verdict
    end
    L->>C: unchanged report, checks and both verdicts
    C->>C: check the live state
    C->>L: HANDOFF.md with verdicts and ticket updates
```

### 3.2 Who starts the next stage

| Shape | How it runs | Use it when |
|---|---|---|
| Lane lead | The executor starts both planners, decides, executes, then starts both reviewers | Several lanes run at once and the coordinator watches them all |
| Coordinator-sequenced | The coordinator starts every stage | One lane, or steps that are hard to undo |

```text
Lane lead:              coordinator --> executor --> { planner A, planner B }
Coordinator-sequenced:  coordinator --> { planner A, planner B } --> executor --> reviewers
```

In both shapes a stage that fails to run stops the launch. A recorded check failure still requires both reviews, even before the first edit. The coordinator fixes any launch problem and retries under a new name. The documented launcher requires both completed initial plans, even on resume. Use only lowercase letters in a new `TRY` value. After a failed planner, restart the pair with `START=plan`. Recover finished rejections from the same round and revision before retrying, including older files with hyphenated retry names. A later acceptance cannot erase them. If an executor recorded a new failure, the next stage is review of the frozen revision, even if the executor stopped before writing its report. Check each exit code. A check that exists in the script and is never called protects nothing.

In the lane-lead shape the executor decides between the plans and also carries out the choice. That is why the final reviewers must be other sessions.

### 3.3 Plan apart

- Give each planner the same brief and the same frozen `CONTEXT.md`.
- Ask for one top recommendation, its evidence, the strongest argument against it, and what would change it.
- Tell each planner not to read the other plan. In a sequenced lane the second planner may read the first, but call that a review, not a second independent opinion.
- If a fact in `CONTEXT.md` turns out to be wrong, correct it and run both plans again.

### 3.4 Decide by a rule that was written first

1. Write the decision rule in the brief or at the top of `DECISION.md`, before any plan is read.
2. The documented launcher uses a nonvoting executor. For a majority rule, the coordinator gets a third vote in a separate session with no access to either plan or vote. Save it before the executor starts. Outside this launcher, a voting executor must save its vote before reading the others.
3. Wait until every planner has completed or failed. If one fails, the other still finishes.
4. Compare the evidence. One measurement beats two opinions.
5. If the plans agree, carry out the shared recommendation.
6. If they disagree, run the cheapest check that would settle it. If no check can settle it, use the rule.
7. Record the dissent as an open gap, with what would prove it right.

If one planner failed, repair the cause and use a new name. The documented launcher restarts both planners. If its engine is not available, start a new session of another engine in its place.

Outside the launcher, you may continue with one initial plan if no second session can run. Say so in `DECISION.md`: one plan is not a consensus. After a failed check there is no such exception. [The closed loop](#part-4-the-closed-loop) needs two separate diagnoses before every fix.

### 3.5 Verify, then revise until it passes

- Reviewers get the goal, the exact revision, the diff and the raw evidence. They read the executor's explanation last, only when the report is current and contains no review verdicts. See [adversarial review](adversarial-review.md).
- No reviewer reads another verdict on the same revision: not in a review file or its error stream, an engine log, status line, failure log, summary, ticket comment or plan. This includes earlier attempts and files derived from those records. The simplest rule is a list of the lane files that a reviewer may read. If a reviewer saw a verdict, discard that review. Start a fresh session for that reviewer with clean inputs.
- Each verdict names one revision. A later edit cancels the verdict for whatever it touched. Compare the revision in the verdict with the live one before you report. A hash of the diff works as a name when nothing is committed.
- "Cannot judge", a missing verdict, two verdicts in one answer or a verdict for another revision is not a failed check, and it is not a review either. Repair the evidence and start new reviews. Leave the change as it is.
- A blocking gap goes to the engine cluster in part 4 as a named case, not to the executor as a rewrite request. If a reviewer makes the fix itself, it becomes the writer, and another session reviews that fix.
- Keep going until every check passes. Part 4 says how, and what a round limit or an expiry means.
- For work that will be published or is hard to undo, add a cold review: fresh sessions that neither planned nor executed, and that get the goal and the final files only.

## Part 4: the closed loop

A failed check is work for the engines. It is not a question for the owner. The owner asked for a result, and a list such as "A: ship it anyway, B: drop the feature, C: try again" hands the work back.

**Every failure goes to an engine cluster, from the first one.** Do not wait for a second failure, and do not send a "simple" one straight to the executor. The cluster has the same roles as part 3:

| Role in the cluster | Illustrative engine | Reads | Writes |
|---|---|---|---|
| Two planners, apart | Astra and Fable, new sessions | The brief, the failing case, the raw check output, and the earlier rounds | `plan-<engine>-<round>.md`: the cause and one recommended fix |
| One executor | Opus | Both diagnoses | A new entry in `DECISION.md`, one fix and a new executor report |
| Two reviewers | Astra and Fable, new sessions again | The frozen revision, its diff and the raw results of every check | `final-<engine>-<round>.md`: one verdict |

The executor runs every check after the fix. The coordinator repeats the checks on the frozen revision. Both reviewers get the same [check evidence](lane-templates.md), including every earlier attempt on that revision. They judge it independently. For example, if an executor check exits 5 and a coordinator retry exits 0, both reviewers see both results. Neither can accept that failed round. A real failing exit rules out those exact bytes throughout the lane, even if the recorder stopped before saving the diagnostic key.

A confirmed launch error gives no result. If the command ran, any nonzero exit counts as a failure, including 126 and 127. The same applies to an incomplete recording with no exit or only exit 0. Restore the environment and keep the evidence. In the launcher, complete both reviews of the frozen round. Both planners must verify the repair for every missing result and disprove any review findings before the executor can keep that edit unchanged. Require a fresh executor report, both full passing batches and two new acceptances. See [recovery instructions](lane-templates.md).

The cluster starts without a new instruction from the owner, and it talks only through these files. With two engines, or if one planner's engine is not available, keep the roles and use a new session for each. Two diagnoses are always needed, and one is never enough for a fix.

### 4.1 One lap

```text
   a check fails, or a reviewer says "revise"
   finish both reviews of that revision before starting the diagnoses
        |
        v
   1. Name it: revision, input, wrong result, evidence file  <-----------------+
        |                                                                      |
        v                                                                      |
   2. Two planners diagnose it apart, in new sessions, on EVERY failure        |
      Each one writes the cause and recommends one fix                         |
        |                                                                      |
        v                                                                      |
   3. The executor reads both, chooses one fix by the written rule,            |
      and records it in DECISION.md                                            |
        |                                                                      |
        v                                                                      |
   4. The executor makes the fix: a new revision                               |
        |                                                                      |
        v                                                                      |
   5. Every check runs again, and fresh reviewers read the new revision        |
        |                                                                      |
        +-- anything fails ----------------------------------------------------+
        |
        v
   every check passes --> "This is what we're shipping"
```

- **Run every check, not only the one that failed.** A fix can break something else.
- **One place records every check.** A failure counts no matter which engine ran the check, and also if the next run passes. Give the executor the same recorder that the launcher uses, not the bare command. Run each required command separately. Keep its name, output and exit code even when a later command passes. In round 1 every failure counts. After both diagnoses, only the executor can reproduce a known failure before editing. Match the previous round by starting revision, check name, command with arguments, exit code and stable test and assertion details when available. Preserve raw output separately. Compare changed output for new cases before editing. Timing differences alone permit the fix. Run every check again afterwards. The coordinator checks that both plans explain the case.
- **Loop as many times as it takes.** A new failure in lap 5 gets two new diagnoses, exactly like the first one. The one exception is the round rule: if the same finding is still open after three fix rounds, escalate it once to a different engine, and if it is still open after that engine's attempt, it is a [true gate](#42-what-returns-to-the-owner) for the human.
- **Review every revision,** also one that already failed a check. The two verdicts can name a second fault that the check did not see.
- **Change something in each repair lap.** A new failure during reproduction freezes the input before the edit. Review it and diagnose it first. If the same case fails again, each new diagnosis says why the last fix did not hold. Bring new evidence, another approach or another engine. The same attempt again is not a lap. A new regression test changes the revision. If it fails, freeze that revision for both reviews and two diagnoses before editing again. The [launcher](lane-templates.md) permits a fresh review of an unchanged edit only if both diagnoses disprove every review finding, confirm any environment repair and no real check failed on those bytes.
- **Keep the check independent.** The session that made the fix never accepts it, and neither does a session that recommended it.
- **Do not lower the bar.** Never delete, skip, relax or relabel a check to pass. If a check itself is wrong, prove it with a case, let another engine confirm it, and record the correction. If the owner set that check, only the owner changes it.
- **Settle disagreement with evidence.** Run the disputed case. If no case can settle it, use the written rule or a third engine.
- **Keep each lap.** New stage names, new review files, and one new line in `STATUS.md`. The owner can read them and does not have to.

### 4.2 What returns to the owner

| Return | What the message says |
|---|---|
| **A verified deliverable** | "This is what we're shipping": the revision, the checks that passed, who accepted it, and the one approval that is left, if any |
| **A true gate** | The one action that only the owner can take, why, your recommendation, and what is already verified |

A true gate is one of these:

- the owner's round limit, spend cap or deadline is reached;
- the next step merges, publishes, deletes, force-pushes, writes to a shared database without approval, or cannot be undone. Always wait for the owner's explicit approval of that exact action.
- the next step sends something outside or starts a paid run. The only exceptions are automatic chat replies and paid test runs that the owner's recorded standing authorization covers. Stay within all limits and caps.
- the next step needs an approval, a login or access that only the owner can give;
- a case proves that the owner's own requirements cannot all be true, and a second engine confirms it;
- the same finding is still open after three fix rounds and one attempt by a different engine. This is the end of the round rule in the [autonomous lane loop](autonomous-lane-loop.md). Ask the human (the owner) for a decision on that finding only, and keep other findings moving.

Before you stop at a gate, finish every step that is not behind it. If a check still fails there, start with "Not ready". Name the cap or the missing access, and ask for that one thing. Do not add a menu of ways to live with the failure.

"This is hard", "the engines disagree" and "my own round limit is reached" are not gates. The round rule is different: after three fix rounds on the same finding and one attempt by a different engine, a finding that is still open is a gate.

### 4.3 Round limits and expiry

Ask who set the limit.

| Limit | Set by | When it is reached |
|---|---|---|
| Number of rounds | Coordinator | A checkpoint. Save the state, change the approach, write the reason and the next checkpoint, and continue. Nobody has to approve this. The round rule still applies: a finding still open after three fix rounds goes once to a different engine, then to the human if still open. |
| Expiry of a lane or a timer | Coordinator | A checkpoint. The timer ends. The coordinator reads the state and starts the next period with a written reason. A timer never renews itself. |
| Deadline, spend cap or number of rounds | Owner | A true gate. Start nothing new, save the state, and ask. A stage that already runs may end. To stop it at once, end its terminal session. |

**Never turn your own date into the owner's limit.** If the owner gave no deadline, write "none given", and mark your date as a checkpoint that you set and may move. A sentence such as "only a person may extend this" is true only for a limit that the person gave.

A brief's author line counts as a written source for limits the author introduced. If the source of a limit is not written down, look for it in the owner's words. If it is a limit on rounds, time or money and you cannot find the source, treat it as the owner's.

## Recovery table

| What you see | Likely cause | Do this |
|---|---|---|
| Subscription capacity runs low | Multiple lanes may share a cap | [Check remaining units and reset times](capacity-and-resets.md). Save state before the reserve runs out. No paid fallback or overflow without the owner's explicit approval. |
| An advisor's file is empty and it has no run record | It is still working | Wait |
| Initial login failed before the launcher saved `start.commit` | Setup did not finish | Fix the login. Restart round 1 at plan with `TRY=`. If a previously saved commit is missing, restore it first. |
| A stage ended in a few seconds with no result | Wrong command-line tool, wrong model name or no login | Fix the cause, then start a new stage name |
| Exit code 0, and an empty or unchanged result | The tool ended without a new answer | It failed, and the run record says so. Do not read the old text as the answer. |
| The executor stops after a new failed check | The failed revision still needs both reviews | Keep the recorded diff. Restore those exact bytes if needed. Resume with `START=review`. Finish both reviews and obtain both diagnoses before another edit. Ignore any stale executor report. |
| A check fails or a reviewer says "revise" | The work is not finished | Start any missing reviews. Finish both before diagnosis, as in part 4. Do not ask the owner what to do, unless the round rule has reached the human. |
| The same case fails again after a fix | The diagnosis was wrong | The cluster runs again. Each new diagnosis says why the last fix did not hold. After three fix rounds on the same finding, escalate once to a different engine; if it is still open after that, ask the human. |
| The coordinator's round limit or expiry is reached | A checkpoint | Change the approach, write the reason, and continue. The round rule still applies to a finding that stays open. |
| The owner's round limit, spend cap or deadline is reached | A true gate | Save the state and ask for that one thing. After approval, use the [restart command](lane-templates.md) recorded in `STATUS.md`. |
| Two planners disagree | A missing fact, or a real trade-off | Run the cheapest check that settles it, then use the rule |
| An engine holds because of the brief | The brief is stricter than the owner | Reassess, as in part 2.4 |
| A verdict is missing, says "cannot judge" or names another revision | Missing evidence, or an old prompt | Repair the evidence and start both reviews again under new names. Do not change the work. |
| A reviewer accepted, and then a file changed | The verdict covers the old revision | Review the new revision |
| A draft has passing local checks but the remote head or stack changed | The live evidence covers an older revision | Keep it in draft. Repeat the [readiness checks](#ready-for-review) for the latest heads. |
| A worker was interrupted, for example the machine dropped or the session ended | It may have left partial work or a sub-run still going | Resume from live state: the process list, the run folders and `git log`. If a sub-run is still going, keep watching it instead of starting a duplicate. Continue from the last finished step; do not redo finished work. |
| A worker's guard blocks a push to its own draft branch | The worker can commit, but it cannot publish | If the orchestrator is authorized to push that branch (a handoff from the worker, or project rules that let it push lane branches), it checks every [safe-push condition](bounded-routines.md#5-and-6-review-and-push), then pushes. Otherwise it records the blocker. Never force the push. |
| A local safety hook blocks a shell command that contains the word "Merged", even a read-only one | The hook matches the word, not the action | For read-only commands, keep that word out, for example by filtering on another field. Never use this to get a real merge past the hook. |
| A command or tool fails while reading a very large file | The file is too large for one read | Read large files in smaller pieces. |
| The live state moved after the plan | Somebody else pushed or changed it | Stop, read it again, and plan that step again |
| One planner failed and cannot run again | Its engine or login is not available | Start a new session of another engine as the second planner. After a failed check, make no fix with one diagnosis. |
| The planner failed and the executor started anyway | The chain does not check exit codes | Stop the executor and fix the chain |

## What was observed, and what was not

This protocol was written after several working lanes on one day. It is the recommended form, not a transcript.

- **The lanes used variants.** Some had a lane lead with parallel advisors. One was sequenced by the coordinator. In one, a planner, a builder and a reviewer who also applied fixes worked in turn. File names differed.
- **Most rules in parts 1 to 3 answer a problem that was seen in use:** an empty file that belonged to an advisor still at work, a model sent to the wrong tool, an exit-code check that was never called, and a brief stricter than its owner.
- **The closed loop in part 4 is a rule that an owner asked for.** Its evaluation task uses offline stand-ins for the engines. How many laps real work needs was not measured.
- **Not measured:** whether several engines give a better result than one engine with a fresh reviewer. No comparison was run.
- **Not enforced:** nothing here locks a branch, limits spending or proves that two sessions are independent.
