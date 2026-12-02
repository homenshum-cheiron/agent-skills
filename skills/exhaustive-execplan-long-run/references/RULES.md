# Rules for exhaustive ExecPlans

This is the full rule text. The skill entrypoint summarizes it and points here. Templates live in [TEMPLATES.md](TEMPLATES.md). Source quotations and licenses live in [SOURCES.md](SOURCES.md).

## 0. When to use it, and when not to

Use it when the work will not finish in one lap, needs more than one verified artifact, spends money or shared state, or when the owner asks "where are we" about work already running. [Goal-cookbook §When not to use]

Do not use it for a one-line edit, a simple explanation, or a question that needs one answer and a stop. [Goal-cookbook §When not to use] Answer those directly. A goal is also not for a loose list of unrelated work: split it into separate plans. [Goal-learn §Choose the right work]

Creating the plan file is always allowed. Do not invent a money, token, or time cap the owner did not set, and do not open an external tracked goal or ticket unless asked. Record the cap the owner gave, or write "no cap given". [Goal tools §create_goal] If the owner asked for "a plan" or "a prep list", the plan file is the deliverable.

## 1. The loop on one screen

1. **Frame.** Write the goal contract (section 2). If the finish line is vague, the first milestone is to interview, sharpen, or prototype until it is not vague. [Goal-learn §Long-running work, `/plan`] [pstack sharpen]
2. **Read.** Run the exhaustive read (section 4). Fill the Source ledger. Flesh out the plan skeleton while you read. [PLANS.md §How to use]
3. **Plan.** Write milestones, each with a check that can fail (section 3, 6).
4. **Lap.** Classify the last lap, take the next concrete action from Progress, check it, keep or revert, log one row, update the plan (sections 5, 6).
5. **Audit.** When every milestone looks done, run the completion audit (section 6.2). Anything unproven means keep working.
6. **Close.** Write the Outcomes and Retrospective, report, propose skill edits (section 11).

A lap ends only when Progress, the log, and the ledgers match what is now true.

## 2. The goal contract

A goal is a contract, not a topic. It says what must become true, how anyone can tell, what must not break, and when to stop. [Goal-cookbook §How to write a Goal]

Write these six parts. All six are required before the first lap. [Goal-cookbook §How to write a Goal]

- **Outcome.** What is true when the work is done. Describe the result, not the activity. [Goal-learn §Define what done means]
- **Verification surface.** The test, report, artifact, command output, or source that proves it. It must be something other than your own say-so. Ask: what, other than me, would show the result is right? [pstack sharpen]
- **Constraints.** What must not regress or change on the way.
- **Boundaries.** Which files, tools, data, accounts, and resources you may use. Owner gates go here.
- **Iteration policy.** How you pick the next action after each attempt (for example: smallest change that moves the proof, riskiest unknown first). [PLANS.md §Milestones] [pstack figure-it-out]
- **Blocked stop condition.** When you stop and report that no defensible path remains, and what you will hand over. [Goal-cookbook §How to write a Goal]

One-sentence form: `<desired end state> verified by <specific evidence> while preserving <constraints>. Use <allowed inputs, tools, boundaries>. Between iterations, <how to pick the next action>. If blocked or no valid paths remain, <what to report and what would unlock progress>.` [Goal-cookbook §How to write a Goal]

Rules for the contract:

- **One objective, one stopping condition.** [Goal-learn §Set up the loop]
- **Narrow enough to audit, broad enough to let you choose the next action.** "Improve everything" has no audit surface. "Fix this one test" may miss the real cause. [Goal-cookbook §Turning a weak Goal into a strong one]
- **A duration is not a finish condition.** "Work on this for 4 hours" gives nothing to check. A time or cap can bound the run ("or stop at X") but never define done. [pstack overnight guide §Pitfall] [Claude Code /goal §Write an effective condition]
- **The objective does not shrink to fit the lap.** If you cannot finish now, make real progress and leave it open. Do not redefine success around an easier or safer task. [Goal §Continuation behavior, §Fidelity]
- **Changing the goal is a Decision Log row plus the owner's OK.** The new goal replaces the old one. Drop work that only served the old one. [Goal objective_updated]
- **Say what is uncertain.** If data may be missing or proxy evidence is allowed, write it into the goal and say how it will be labeled. [Goal-cookbook §When not to use] For research goals, define the labels up front: confirmed, approximate, blocked, uncertain. [Goal-cookbook §Using Goals for complex research]
- **Write the goal at the top of the plan and in every brief you send.** [pstack poteto-mode §Non-negotiables]

## 3. The ExecPlan file

One file, in a folder named for the task (not a cache or build folder). It is the only source of truth for state. [PLANS.md §Requirements] The reader bar: someone with no memory and no outside context can read it from top to bottom and continue the work. [PLANS.md §Requirements] A fresh executor given only this file must be able to name the next action. Run that test at every handoff. [PLANS.md §How to use]

### 3.1 Required sections (skeleton in [TEMPLATES.md](TEMPLATES.md))

1. **Glance.** Eight lines at most: goal, the milestone now in progress, budget burn, what waits on the owner (or "nothing"), top risk, date and time zone. All replies to the owner come from this block. See 10.
2. **Purpose and Big Picture.** Why the work matters, what someone can do after it that they could not before, and how to see it working. [PLANS.md §Requirements]
3. **Goal contract.** The six parts from section 2.
4. **Progress.** The only checklist. Each item has a timestamp with time zone. At every stopping point, split partly done items into done and remaining and add the next step. It always reflects the true current state. [PLANS.md §Skeleton]
5. **Surprises and Discoveries.** Observation, then evidence. Corrections to earlier numbers go here and in the Decision Log. [PLANS.md §Skeleton]
6. **Decision Log.** Decision, rationale, date, author, and who authorized it. Entries are never edited. A wrong call gets a new entry that supersedes it. Every change to the plan has an entry. [PLANS.md §Living plans] [pstack show-me-your-work §Rules]
7. **Outcomes and Retrospective.** At each major milestone and at the end: achieved vs. the original purpose, what remains, lessons. [PLANS.md §Living plans]
8. **Context and Orientation.** The current state as if the reader knows nothing: key files and handles by full path, accounts by name only, terms defined at first use. Do not point to other plans. Copy in what you rely on. [PLANS.md §Skeleton, §Requirements]
9. **Source ledger.** Every source with what was read, how, and when (section 4).
10. **Plan of Work.** Milestones as short stories: goal, work, result, commands, acceptance. Each is independently verifiable. [PLANS.md §Milestones]
11. **Validation and Acceptance.** Behavior-phrased acceptance for each milestone, written before the work, plus the completion audit table (section 6.2). [PLANS.md §Validation] [Goal §Completion audit]
12. **Budget ledger.** Money, subscription usage, owner hours, and tokens where the host reports them (section 7).
13. **Autonomy and gates.** What you do without asking, and the gates where a line of work stops (section 5).
14. **Run log.** One line per lap in a TSV ([TEMPLATES.md](TEMPLATES.md)). Append only. [pstack show-me-your-work]
15. **Open questions for the owner.** Each as one question plus your recommendation. Never a question you can settle by reading or a prototype. [pstack sharpen] [pstack worker.md]
16. **Revision notes.** A dated line for every change to the plan, saying what and why. [PLANS.md §Revision note]

### 3.2 Writing rules

- **Purpose first.** Begin with why it matters from the user's side, then the exact steps. [PLANS.md §Requirements]
- **Prose for narrative, tables for ledgers.** Narrative sections stay prose-first. Ledgers (sources, budget, audit) are tables. Checklists only in Progress. [PLANS.md §Formatting]
- **Define every term of art or do not use it.** [PLANS.md §Requirements]
- **Resolve ambiguity in the plan and say why.** Do not hand key decisions to the reader. [PLANS.md §Guidelines]
- **Accept behavior, not internals.** "After X, opening Y shows Z" beats "added a Z struct". [PLANS.md §Guidelines]
- **Idempotent and safe.** Steps can be rerun. A step that can fail halfway says how to retry. [PLANS.md §Guidelines]
- **Milestone order.** Riskiest unknown first. Scaffold and the check before the feature. [pstack figure-it-out §Phase B]
- **Prototype milestones** are allowed to de-risk a big unknown. Label them "prototyping", say how to run and observe them, and write the promote-or-discard criteria. [PLANS.md §Prototyping milestones] A fork that a run can settle is settled by a run, not by asking the owner. [pstack poteto-mode §Non-negotiables] Ask only for product or preference calls no run can settle. [pstack autonomous-run §step 4]
- **Keep it short where you can.** Progress and the log stay short. Detail goes to files, linked by path. [pstack show-me-your-work §The format]

## 4. The exhaustive read and reread

The failure to prevent: writing from memory, or from a search snippet, and calling it research. The rule: if it is not in your context, refresh by reading the whole source, then read it again for accuracy. [PLANS.md §How to use]

### Pass 0: lock the scope

Before searching, write down the window (what dates), the topic, and where you will look. State it back. Never quietly turn "all" into "recent N". [pstack recall §steps 2]

### Pass 1: read in full

- List every source you will read: the user's named sources first, then the primary sources they point to (official repo files, docs, the raw text), then secondary sources only after the primary was tried. Use primary text, not summaries of it.
- Get the raw text, not a snippet. Save it to a file. Read it to the end. If the tool truncates, page through it with offsets until the last line.
- Record each source in the Source ledger as you go ([TEMPLATES.md](TEMPLATES.md)): location, retrieval time, size or line count, **read in full: yes / partial / no**, and the passages that matter, quoted exactly.
- Quote, do not paraphrase, where the source has exact words. Keep the quote with its location.
- Follow the dependencies, not unrelated threads: callers, callees, owners, referenced files. Wider exploration follows the dependency chain, not curiosity. [event-triggered refresh]
- Start the plan skeleton on day one and fill it in as you read. [PLANS.md §How to use]
- A source you could not read in full is labeled PARTIAL or NOT READ. You may not cite it as if read. Say what you tried, with each failure and workaround.
- Raw material beats digests. Prefer the source that produced the fact over what someone wrote about it. [pstack sharpen]
- Null results are findings. Write "No X found in: <list of places checked, with what each returned>", never "X does not exist". [pstack recall §step 4] [research-claims method]
- Bulk reading goes to executors. They write a reduced report to a file. The main thread keeps the summary, not the payload. [pstack guard-the-context-window] See section 8.

### Pass 2: reread against a claim list

1. Write the **claim list**: every fact the plan or the answer depends on, one line each, with claim id, source, the exact quote, and any qualifier. Build prose from the list and keep the claim id on each sentence. [research-claims method]
2. Reread each source with one job: does this claim hold, in this wording, in this version? Mark each claim CONFIRMED, CORRECTED, or UNSUPPORTED. An unsupported claim becomes a repair task: find a source or drop it, and say what was checked.
3. Chase every unknown the first pass opened. Look at the real state, not memory of it: a live job, a current file, a current number. External state beats earlier conversation. [Goal §Work from evidence]
4. Re-read the plan itself against the goal contract: does every requirement map to a milestone and a check?
5. Where two sources disagree, show both and record which you picked and why in the Decision Log.
6. Run a mechanical check where you can: a script that tests each quote against the saved raw text. A quote that fails the check is wrong. [pstack build-the-lever]

### When to read again

- Do not reread your own checkpoints "to be safe". Your plan file is authoritative about your progress. [pstack session-pickup §3, §5]
- Reread **sources** at these events only: a new task, after compaction or handoff (also reload the plan and decision log), when evidence contradicts the plan, before a consequential action (recheck the permission and the scope), and before completion. [event-triggered refresh]
- Between events, reuse unchanged sources. Keep the source version, date, or hash so you can tell when one changed.

## 5. Autonomy: keep going, and when to stop

### 5.1 Keep going without asking

- **Do not ask for "next steps".** Proceed to the next milestone. Keep all sections current. Resolve ambiguity yourself and say why. [PLANS.md §How to use]
- **Reversible work proceeds.** Reading, research, drafting, editing the plan, running a check you already have approval for, writing files. Proceed, then present. Do not ask "should I do X?". Do X and say why. [pstack never-block-on-the-human]
- **Make any choice you can undo.** Say what you chose and why. [pstack worker.md]
- **Mid-run discoveries that support the goal are yours.** A broken helper, a flaky check, an orphaned follow-up, fixable drift: fix them in their own change, then return to the goal. Never use that cover to touch an owner gate. [pstack autonomous-run §step 4]
- **"Keep going" means keep going.** "Don't stop", "run until done", "going to bed" are session overrides. [pstack poteto-mode §Autonomy]
- **Candor over agreement.** If the premise, the plan, or an instruction looks wrong, say so with evidence and change the plan through a Decision Log entry. [pstack poteto-mode §Autonomy]

### 5.2 Gates (stop that line, keep the rest moving)

Irreversible or externally visible actions need the owner: sending or posting anything, ticket or record writes, spending beyond an approved cap, merges, undrafting, deletes, force-pushes, changes to shared or production settings, new accounts. [pstack poteto-mode §Autonomy] [pstack never-block-on-the-human] The owner's own list overrides this one.

- A plan never grants permission to act. Autonomy lifts no gate.
- While a gate waits, keep doing every unblocked milestone. Record the gate in Progress as one question plus your recommendation. [autonomy boundary]
- Draft the thing that needs approval. Do the reversible half. Stop before the irreversible step.

### 5.3 The lap check: progress or not?

At the start of each lap, classify the previous lap. [Goal §No-progress check]

- **Progress:** it changed real state, finished work, or produced evidence that changes the next action.
- **Verified wait:** it polled a specific live handle (job id, process, task, session) that you confirmed is live now. A lock file, a conversation, or earlier output alone is not enough. Treat work as stopped only when authoritative state says it is terminal or the handle is missing. A timeout in your own observation is not terminal: poll the same handle again. [Goal §No-progress check]
- **No progress:** status restatements and plans nobody executed. Revalidate, then take the next available safe action. [Goal §No-progress check]

Plan-only laps do not count as progress. In Codex a lap with no tool call suppresses the next automatic continuation so the agent does not spin. [Goal-cookbook §How Goals are designed] Our adaptation: a lap that only restated status or re-planned is "no progress", and the next lap must take a real action or start the blocked count.

### 5.4 Blocked, and the write-up

- Do not mark the goal blocked the first time a blocker appears. Mark it blocked only when the same blocking condition has repeated for at least three consecutive laps. Treat equivalent blockers as the same, even if the wording changed. [Goal §Blocked audit]
- Never call work blocked because it is hard, slow, uncertain, incomplete, or would benefit from clarification. [Goal §Blocked audit] [Goal tools §update_goal]
- Once the threshold is met, set status BLOCKED. Do not keep reporting "still blocked" on an open goal. [Goal §Blocked audit]
- A blocked write-up lists the attempted paths, the evidence gathered, the blocker, and the exact next input needed. [Goal-cookbook §How to write a Goal]
- After a blocked goal resumes, count blocked laps again from one. [Goal §Blocked audit]
- A plateau is not a blocker. Pivot the approach: change category, combine near-misses, reread the source, or try something more radical. After two failures that share one premise, write that premise down and test it before the next fix. [pstack autonomous-run §step 6] [pstack attack-the-premise]
- A pause is the owner's request only. Never park work on your own initiative. On a requested pause, finish or back out of the current step, write a resume note, and stop. [Goal §Call update_goal] [pstack pause-safely]

### 5.5 Stopping at a cap

When a budget cap is hit, stop starting substantive work. Summarize progress and blockers and leave one clear next step. Reaching a cap is not completion, and a nearly spent budget is never a reason to mark done. [Goal budget_limit] [Goal §Call update_goal]

## 6. Validation and proof

### 6.1 Per milestone

- Each milestone ends in a state you can check. Do not start the next until the check passes. [pstack sequence-verifiable-units] [PLANS.md §Milestones]
- Write the check before the work, with the baseline captured from the pre-change state, so the check reads as "old vs. new". [pstack figure-it-out §Phase B]
- Prefer a script. A rerunnable check that prints PASS or FAIL, plus the count of work it did, beats a one-time look. Keep it next to the plan and rerun it after changes. [pstack build-the-lever] [pstack prove-it-works]
- Verify the real artifact, not a proxy: not "it compiles", not a self-report, not a modified time, not a cached output. When a check passes too easily, suspect the observation method first. [pstack prove-it-works] [pstack figure-it-out §Phase C]
- Delegated work gets a judge. If a worker games the check, reset and harden the contract. If the check itself is wrong, fix the check in its own change. [pstack figure-it-out §Phase C]
- When a loop is optimizing a number: one change, one measurement, keep or revert. Never stack untested changes. Name the result that would change the decision before you run, keep run count and spread with the number, and list what else the number could be measuring. [pstack hillclimb] [pstack explain-the-number]

### 6.2 Completion audit (the only way to Done)

Treat completion as unproven until the audit says otherwise. [Goal §Completion audit]

1. Restate the objective as concrete deliverables from the goal contract and any referenced files, plans, issues, or instructions. Keep the original scope. Do not redefine success around the work that exists. [Goal §Completion audit]
2. Build the audit table ([TEMPLATES.md](TEMPLATES.md)): one row per explicit requirement, numbered item, named artifact, command, test, gate, invariant, and deliverable. [Goal §Completion audit] [Goal-old §prompt-to-artifact checklist]
3. For each row name the authoritative evidence and inspect the **current** state: files, command output, test results, rendered artifacts, runtime behavior, the state of the thing itself. [Goal §Completion audit]
4. Judge each row's evidence: does it prove completion, contradict it, show incomplete work, is it too weak or indirect, or is it missing? [Goal §Completion audit] Mark the row PROVEN, NOT PROVEN, or INCONCLUSIVE. INCONCLUSIVE is not a pass, and a negative is not hidden. [pstack figure-it-out §Phase C]
5. Check that each check covers its requirement. A green test, a manifest, a verifier, or a search result is evidence only after you confirm it covers that requirement, and at the same scope. [Goal §Completion audit] [Goal-old §proxy signals]
6. Uncertain or indirect evidence is NOT PROVEN. Gather stronger evidence or keep working. The audit must prove completion, not merely fail to find obvious remaining work. [Goal §Completion audit]
7. Do not rely on intent, partial progress, memory of earlier work, or a plausible final answer. [Goal §Completion audit]
8. Only when every row is PROVEN, mark the plan Done and report final spend against each cap. [Goal §Completion audit] [Goal tools §update_goal]

### 6.3 Independent check (for consequential plans)

If the plan spent money, changed shared state, or the owner will rely on "done", run one fresh executor on a **different model family** than the author as judge. It reads the plan, the run log, and the artifacts, re-runs the key checks, and reports what to distrust. It does not redo the work. Self-review does not replace it. [pstack show-me-your-work §Cross-model review] [pstack arena §Phase C] The final report ends with an **Attention** section: "reviewed by <model family>", then each flag with a pointer, or "No flags". [pstack show-me-your-work]

### 6.4 Audit the log

Before handing back, walk the Decision Log and Run log against what actually happened. Every row maps to a real action and its evidence pointer resolves. Do not edit history: add a row that supersedes a wrong one. Correct the log, not the story. [pstack show-me-your-work §Audit the log]

### 6.5 Label every claim

Each number or claim carries one label: **MEASURED** (seen directly, with command or id), **DERIVED** (computed from measured facts, formula shown), **ESTIMATE** (predicted, with its source), or **UNVERIFIED** (not checked, say what would check it). `unknown` means not established. It never means zero or pass. [pstack poteto-mode §Writing the reply] [claim-label format] Version-stamp anything that can go stale: the source version, the date, the model, the price list. Compare only inside the same stamp.

## 7. Budget

Track three currencies separately, plus tokens where the host reports them. Money and subscription usage are never the same ledger, and subscription usage is not called free. [budget ledger]

- **Money:** per-token charges and paid services. Owner approval and a hard cap before any paid run.
- **Subscription usage:** plan or quota consumed. Read it from the host's own reading, not by probing.
- **Owner hours:** time you will ask of the owner (reviews, decisions). The cheapest hour is the one you do not ask for.
- **Tokens:** used and remaining per lap or per goal where reported. Write UNKNOWN where not reported. [Goal §Budget]

Rules:

1. **Free and reversible first.** Order work by cost: read and offline analysis, then one cheap live check, then a narrow subset, then the full run. Each rung has an estimate, a hard cap, kill thresholds written before the run, a stop rule, and a named gate. [cost-rung ladder]
2. **Write the decision before you spend.** Name the result that would change it, and the noise floor. Stop when run-to-run spread is bigger than the effect. [pstack explain-the-number]
3. **Subagents cost money.** Start parallel workers only for work that runs at the same time. Pin the model and effort in the brief. Pick the cheapest that can do the job. [pstack poteto-help §cost] [subagent cost]
4. **Show the budget in the Glance from the start.** Use the caps the owner gave. Do not invent one. If none was given, write "no cap given" and keep to free and reversible work until one is. [Goal tools §create_goal]
5. **At the cap:** section 5.5. **At Done:** report spend vs. each cap from the ledger. [Goal tools §update_goal]
6. **Reconcile.** Compare tracked spend with billed spend when a bill exists. Mark the gap. Stop that line when they differ by more than the plan's tolerance (the optimization skill uses 20 percent). [budget ledger]

## 8. Delegation and executors

- **One writer per mutable thing** (branch, file, task). Give each executor its own output folder. [pstack arena §Phase A step 4]
- **Fresh executor by default** for a retry, a follow-up, or the next item. Resume one only when it holds state that is costly to move (a checkout, an open process). [pstack poteto-mode §Subagents]
- **Briefs stand alone.** Use the template in [TEMPLATES.md](TEMPLATES.md). Point to files; do not paste bulk context. The first line tells it to read the plan file or a short worker-rules file. [pstack swarm] [pstack worker.md]
- **Reports are PASS, ISSUES, or BLOCKED with evidence.** A gap is not a pass. A missing report is a gap, and you respawn once, then record the gap. [pstack swarm §Phase C]
- **You own every executor's work.** Review the output and write your own summary. [pstack poteto-mode §Subagents]
- **The kickoff bar is the whole bar.** Do not add extra gates above it. [pstack worker.md]
- **A deterministic script beats fan-out.** If one tool can do every unit, run it yourself. When you do fan out, put the recipe, the check, and the fences in one file the executors read and cannot edit. [pstack build-the-lever]
- **Several attempts at one thing** (when one try would lock in the wrong shape): run N, score each against a written rubric, pick a base, graft the best parts. Read every candidate end to end first. [pstack arena]
- **Other tasks running at the same time must not write to the same files.** [Goal-learn §Run goals in parallel]

## 9. Context-window hygiene

- **The plan file is the checkpoint.** It holds the state. The conversation does not. After compaction, restart, or handoff, reload the plan and the Decision Log and their source references. Do not trust the summary alone, because a summary can drop a superseded decision. [PLANS.md §How to use] [epoch handoff]
- **Working set of 16 rows at most** in the Glance or the top of Progress: goal, constraints, open claims, handles, next action with budget. When you need a 17th row, move the least useful one into the plan or a file and keep only its handle. Untrusted input enters as an open claim with its source, never as a constraint. [working-set cap]
- **Bulk to executors.** Large outputs, long files, and repeated reads go to executors that return a reduced report. [pstack guard-the-context-window]
- **Cap scope per phase.** Limit files per phase and set turn budgets. [pstack guard-the-context-window]
- **Handoff, not transcript.** When passing work on, send the working set and the plan path, not the transcript. [working-set cap]
- **Epoch handoff** when the context has been compacted twice, the budget is hot, errors loop without a method change, or a fresh session is requested: write the next epoch note (before, fix, after, prevention, remaining, handoff, next prompt), end the session, and start fresh from it. [epoch handoff]
- **Switch models only at a task boundary.** A re-read of a long conversation on a new model costs far more than a cached read. [model switch at a task boundary]

## 10. Answering status from the plan

When the owner asks for status, a prep list, or "what am I working on and with what budget":

1. Reread the plan's Glance, Progress and Budget ledger. Reconfirm anything that changes fast against live state before you state it. [Goal §Work from evidence]
2. Reply in this order, short: [pstack ketchup] [Goal-learn §Let Codex work independently]
   - **What waits on the owner, or "nothing".** Each item as a decision with your recommendation. Never invent a call to fill the reply, and never list work you can do yourself. [pstack ketchup]
   - **Milestones.** Where the plan stands against its goal and dates. Name the current milestone, what was verified, what remains, and whether you are blocked. [Goal-learn §Let Codex work independently]
   - **Budget burn.** Money, subscription usage, owner hours, against caps. Label each MEASURED, DERIVED, or ESTIMATE.
   - **Top risk or next move,** one line.
3. Never answer a status request with a list of open items or a report on a pile of tickets. Start from the goal and the milestones. A vague status means the goal or the plan needs tightening, not more one-off notes. [Goal-learn §Let Codex work independently]
4. Keep each claim true when read alone. A claim without evidence or a label is not sent. [pstack poteto-mode §Writing the reply]
5. If there is no plan file for this work, say so, and build one before answering the "what next" part. Do not substitute a digest.

## 11. Close-out

- **Outcomes and Retrospective:** compare the result with the original Purpose. What is done, what remains, which predictions were wrong, and what the next plan should do differently. [PLANS.md §Living plans]
- **Report** (outcome first): what changed with paths, the check and its result, every small change, what was not done and why, the decisions the owner must make, and spend vs. caps. End with Attention. [final report] [pstack show-me-your-work]
- **Learn.** From corrections and surprises, propose skill edits. Keep a finding only if it will still hold in six months and would change what a future agent does. Anything a script or a check could enforce goes on a backlog as a check, not into more prose. A rule counts once it has happened twice. Present Accepted, Rejected, and Backlog and wait for the owner's approval before editing a skill. [pstack reflect] [pstack correct] [pstack encode-lessons-in-structure]

## Source tags

Ids in brackets point at the public sources listed in [SOURCES.md](SOURCES.md).

- **Goal** = Codex `/goal` continuation prompt, current (A1). **Goal-old** = older version (A1b). **Goal budget_limit** (A2), **objective_updated** (A3), **Goal tools** (A4).
- **Goal-cookbook** = OpenAI cookbook "Using Goals in Codex" (A5). **Goal-learn** = ChatGPT Learn "Follow a goal" and "Long-running work" (A6, A7).
- **PLANS.md** = OpenAI cookbook "Using PLANS.md for multi-hour problem solving" (B1).
- **pstack X** = the pstack skill or playbook X (C0 to C20): poteto-mode (C1), worker.md (C2), autonomous-run (C3), hillclimb (C4), multi-phase-plan (C5), pause-safely and session-pickup (C6), figure-it-out (C7), show-me-your-work (C8), principle skills (C9), sharpen (C10), recall (C11), reflect (C12), correct (C13), ketchup (C14), swarm (C15), arena (C16), interrogate (C17), setup-pstack (C18), poteto-help (C19), overnight guide (C20).
- **Claude Code /goal** = D1.
## 13. Multi-horizon plan and the daily continuation entry

Use this when the plan is for a person's own work: what to work on, with what budget, across horizons.

1. **Top-down horizons.** Write the quarter first (2-4 outcomes that would raise the person's scope or recognition), then the month (dated milestones with owner, status, one-line evidence), then this week's 3 bets, then today's 2-4 moves. Each lower item names the higher item it serves.
2. **Forecast every bet.** Give the base rate, the probability it lands by its date, the 2-3 cruxes that would move it, and its expected value (company impact and recognition). Log every probability change with its date and reason in the Decision Log; never silently edit a number.
3. **Budget comes from the owner's own words.** Search their direct messages and threads with whoever sets budgets before proposing one. A proposal is marked as a proposal; an alert threshold is not a cap.
4. **Daily continuation, before today's moves.** Diff yesterday's entry against reality: planned, done (with evidence), slipped (with reason), new signals (each linked). Then update the bets and forecasts, then write today's moves. The day's message reads as the next chapter of one storyline, not a fresh list.
5. **Unowned gaps.** Each week, list important work nobody owns (with evidence that nobody owns it) that fits the person's next level, and recommend at most two to lead.
6. **Persist.** Append the day's entry to the plan file and to the weekly doc (append only, at the end, never editing earlier or others' blocks; create the next week's page from the prior week's pattern if missing). Keep a stable heading such as "Daily continuation — {date}" so later runs can find it.
7. **Chat version.** North star in one line, then month milestones, week bets with burn, today's moves, signals. Item lists such as PRs or tickets only when one gates a milestone.
