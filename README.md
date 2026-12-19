# Agent skills

Sixty-four small workflows that tell a coding agent what to do first, how to do the work, and how to prove it, across more than one account, host and model.

Legend: 📌 always-on rule line · 🪝 prompt hook · 🚧 tool-time gate · 🔁 session-start reminder · 📦 on-demand skill · ⌨️ typed command · ⏰ owner-set schedule · ✅ ships a script check · 🤖 fits a fresh subagent · 🌐 external source · 🏢 file in this repository · ⚠️ inferred

<table>
<tr>
<td width="50%">

```mermaid
flowchart TD
  a["Rank 1: who decided, who may write"] --> b["Rank 2: where the truth lives"]
  b --> c["Ranks 3 and 4: frame, then run setup"]
  c --> d["Rank 5: do the work"]
  d --> e["Rank 6: verify"]
  e --> f["Rank 7: shape the output"]
```

</td>
<td width="50%">

```mermaid
flowchart TD
  p(["Prompt"]) --> h["Hook or rule line: present every time"]
  p --> s["Description match: the model's choice"]
  p --> c["Typed command"]
  h & s & c --> k["Skill loads"]
  k --> v["Script check, where one ships"]
```

</td>
</tr>
<tr>
<td><b>Figure 1.</b> Skills apply in this order, because a later step cannot repair an earlier mistake.</td>
<td><b>Figure 2.</b> Only a hook or a rule line is present every time; a description match is the model's choice.</td>
</tr>
</table>

Both figures summarize [the ingestion design](docs/ingestion-design.md), which is a proposal. This repository installs nothing and enforces nothing.

## Start here

1. **Check the repository.** Standard library only, no network.

   ```sh
   python3 scripts/validate_repo.py
   python3 -m unittest discover -s tests
   ```

2. **Try one skill.** Copy one complete folder from `skills/` into your host's skill folder, or give the agent that folder's `SKILL.md` path. Then ask: "Use `proof-before-review` on this diff."
3. **Link all of them, if you want.** `scripts/install_skills.sh` prints what it would link. Add `--apply` to do it. It never overwrites.

<details>
<summary><b>Set up on your machine: prerequisites, installer options, extras</b></summary>

### Set up on your machine

Prerequisites: `git`, Python 3.12 or newer for the full test suite (standard library only; the scripts themselves run on 3.9+), a POSIX shell, and at least one agent host such as Claude Code, Codex CLI, or Cursor. Nothing here needs an API key, a network call, or a background service.

```bash
git clone https://github.com/homenshum-cheiron/agent-skills.git "$HOME/agent-skills"
cd "$HOME/agent-skills"
python3 scripts/validate_repo.py                 # structure, links, catalog, publication scan
python3 -m unittest discover -s tests            # offline unit tests
scripts/install_skills.sh                        # dry run: prints what it would link
scripts/install_skills.sh --apply                # link every skill into each host found
```

`install_skills.sh` links each folder under `skills/` into the skill folders of the hosts it finds: `~/.claude/skills` (Claude Code), `${CODEX_HOME:-~/.codex}/skills` (Codex), `~/.cursor/skills` (Cursor), and `~/.agents/skills` (a shared folder some hosts also read). It only uses folders whose parent already exists, never overwrites an existing skill, and `--remove --apply` deletes only the links it made. Use `--host claude` (repeatable) to pick hosts, `--skill NAME` to install one skill, `--copy` for hosts that do not follow links, and `CLAUDE_SKILLS_DIR`, `CODEX_SKILLS_DIR`, `CURSOR_SKILLS_DIR`, or `AGENTS_SKILLS_DIR` to point at other folders. Skill folders differ between host versions, so check your host's current documentation. If your host has no skill folder, paste the path of one `SKILL.md` into the request instead.

To check that a host sees a skill, start a fresh session and ask it to name the skills it can load, or ask for one by name, for example: "Use `unattended-run-setup` to plan this job." Update later with `git pull`; links pick up changes, copies need `--copy --apply` again after you delete the old copy.

Optional extras:

- **Weekly instruction scan.** [Instruction hygiene review](skills/instruction-hygiene-review/SKILL.md) ships an offline scanner and launchd and cron examples. It writes reports under `~/.local/state/instruction-hygiene` and changes no instruction file.
- **Per-session plugins.** When a skill points at a third-party plugin, such as the test principles from Anthropic's `code-modernization` plugin credited in [Modernize tests after a method change](skills/modernize-tests-after-method-change/SKILL.md), prefer loading it for one session from a local clone (`claude --plugin-dir <path-to-plugin>`) over a user-scope install, read its hooks first, and turn its telemetry off with the switches its documentation lists.
- **Your own rules.** Keep personal standing rules (model choices, folders an agent may write, approval rules) in your own host files, not in shared or employer repositories. [Unattended run setup](skills/unattended-run-setup/SKILL.md) lists what to write down.

</details>

<details>
<summary><b>Try one skill: the four steps and what a skill does not grant</b></summary>

### Try one skill

1. Inspect the skill and its scripts.
2. Copy **one complete folder** from `skills/` into the skill directory your host already uses, or give the agent that folder's `SKILL.md` path. The optional installer only links folders; it does not change host settings.
3. Try the example request. Check the result, not whether the agent recited the instructions.
4. Adapt the practice to the destination repository's commands, risks, and permissions.

For example: "Use `proof-before-review` on this diff. Name the base, merge-base, and tip, and separate passed, failed, blocked, and not-run checks."

A community installer may be pointed at this repository:

```bash
npx skills add homenshum-cheiron/agent-skills --skill direction-before-work
```

That line is an example of a possible install path. It was not run by the checks in this repository, and it is not a certification that every host will discover or trust the skill.

These skills do not grant permission to publish, spend, modify production, or send messages. They supplement the current request and the host's permissions. They are guidance. They are not a universal guard, and they do not add a CI gate to another project.

</details>

## The skills, in the order they apply

Eight ranks. Open a rank to see its skills. The mark says how each skill should reach the agent, and [the ingestion design](docs/ingestion-design.md) gives the reason, a should and a should-not prompt, and the host mapping for each one.

<details>
<summary><b>1. Authority and state</b> (5): Who decided what, who may write, and is my picture current?</summary>

- 🪝 [Encode corrections](skills/encode-corrections/SKILL.md): The owner changes a cap mid-thread; an hour later the agent quotes the old cap.
- 🚧 [One-writer handoff](skills/one-writer-handoff/SKILL.md): Two sessions push to one branch and one session's commits vanish.
- 🚧 ✅ [Self-review gate](skills/self-review-gate/SKILL.md): The agent waits hours for an approval the owner already delegated, or merges with no check.
- 🔁 [Context check](skills/context-check/SKILL.md): After a restart the agent builds on a summary that the evidence has since contradicted.
- 📦 [Working set](skills/working-set/SKILL.md): Forty findings pile up in context and the early ones are silently dropped.

</details>

<details>
<summary><b>2. Evidence source</b> (1): Where does the truth for this question live?</summary>

- 🪝 [External research first](skills/external-research-first/SKILL.md): Asked how nurses double-check a dose, the agent reads only the internal wiki and reports a partial procedure as the practice.

</details>

<details>
<summary><b>3. Frame</b> (11): What outcome, which criteria, which design?</summary>

- 📦 [Scenario first](skills/scenario-first/SKILL.md): A plan lists components and nobody can say which user outcome it serves.
- 📦 [Direction before work](skills/direction-before-work/SKILL.md): The agent builds a settings screen while its behavior is still undecided, then rebuilds it.
- 📦 [First-principles judgment](skills/first-principles/SKILL.md): A checklist demands 900 reruns after a one-line prompt change.
- 🪝 [Criteria before choice](skills/criteria-before-choice/SKILL.md): A library is picked from a blog post; the deal-breaker surfaces after the migration.
- 📦 ✅ [Match methods](skills/match-methods/SKILL.md): Three missed citations are answered with a bigger model, and the misses stay.
- 📦 [Validate a proposal before building it](skills/validate-proposal-before-build/SKILL.md): A paper's headline claim becomes a two-week build with no cheap test first.
- 📦 [System design proposal](skills/system-design-proposal/SKILL.md): A cross-team service starts as code, and the scope argument happens in review.
- 📦 [Spec writing and milestones](skills/spec-writing-and-milestones/SKILL.md): A spec is written once and no longer matches the work by milestone three.
- 📦 ✅ [Agent requirement document (ARD)](skills/agent-requirement-doc/SKILL.md): An agent that builds a dashboard ships with nobody having written what the page must show.
- 📦 [Lean test design](skills/lean-test-design/SKILL.md): Five prompt variants run on all 400 cases, paid, before anyone asks which cases can change.
- 📦 [Component SLA register](skills/component-sla-register/SKILL.md): Failed rows are blamed on the last component that touched them.

</details>

<details>
<summary><b>4. Run setup</b> (19): Which model, budget, brief and stop rules?</summary>

- 📦 [Budget-aware routing](skills/budget-aware-routing/SKILL.md): The strongest model reads changelogs all night and the weekly limit is gone by Tuesday.
- 🪝 [Unattended run setup](skills/unattended-run-setup/SKILL.md): An overnight job stops at 1 a.m. on a question nobody is awake to answer.
- 🔁 [Exhaustive ExecPlan for long-running work](skills/exhaustive-execplan-long-run/SKILL.md): A multi-day task loses its plan at the first compaction.
- 📦 [Self-driven long-run optimization](skills/self-driven-long-run-optimization/SKILL.md): A model swap is adopted on one good run and regresses the next week.
- 📦 [L0 autonomy driver](skills/l0-autonomy-driver/SKILL.md): Several lanes or pull-request stacks run in parallel, stall when nobody nudges them, and the owner becomes the bottleneck.
- 📌 ✅ [Worker brief](skills/worker-brief/SKILL.md): A worker gets a list of steps, follows them, and misses the outcome.
- 📦 [Host-loop guards](skills/host-loop-guards/SKILL.md): A viral loop checklist is pasted into hooks and the agent retries one failing command all night.
- 📦 ✅ [Focus routines](skills/focus-routines/SKILL.md): Nine threads are open and none is finished.
- ⌨️ Eleven focus principles, loaded only when named:
  - [Best Model on the Hardest Part](skills/principle-best-model-on-the-hardest-part/SKILL.md): The top model tier is spent on side chores during the deep block.
  - [Busy Is Not Progress](skills/principle-busy-is-not-progress/SKILL.md): A day is judged by threads touched, not by the one job finished.
  - [Critic Apart From Planner](skills/principle-critic-apart-from-planner/SKILL.md) 🤖: One agent plans the day and also judges what matters most.
  - [Deep Work in the Best Hours](skills/principle-deep-work-in-best-hours/SKILL.md): A meeting lands in the best-energy block.
  - [Design Before Code](skills/principle-design-before-code/SKILL.md): A branch starts with code and the design is written after review asks for it.
  - [Finish One Phase Before Switching](skills/principle-finish-one-phase-before-switching/SKILL.md): A second job opens while the first is half done.
  - [Fixed Times for Messages](skills/principle-fixed-times-for-messages/SKILL.md): Pings interrupt focused work all day.
  - [Plan From Past Durations](skills/principle-plan-from-past-durations/SKILL.md): A date is promised from a feeling, not from how long the last similar job took.
  - [Say No, or Say When](skills/principle-say-no-or-say-when/SKILL.md): A new ask is accepted at once and displaces the active phase.
  - [Start With an If-Then Step](skills/principle-start-with-an-if-then-step/SKILL.md): A plan's first step is too vague to start.
  - [Write the Next Step Before Stopping](skills/principle-write-the-next-step-before-stopping/SKILL.md): Work stops for the day and the next morning starts with re-reading.

</details>

<details>
<summary><b>5. Do the work</b> (14): Which method fits this job?</summary>

- 📦 ✅ [Measure the path](skills/measure-the-path/SKILL.md): Parallel spans are added up and a 12-second request is reported as 40 seconds of work.
- 📦 ✅ [Archived trace tables](skills/archived-trace-tables/SKILL.md): A failed run is rerun to explain it, and the rerun behaves differently.
- 📦 ✅ [Walk the document](skills/walk-the-document/SKILL.md): A 300-page file is dumped into context to find one clause.
- 📦 [Route failures](skills/route-failures/SKILL.md): A dropped-rows incident and a wrong-citation bug land on one owner as one ticket.
- 📦 [Pipeline inefficiency loop](skills/pipeline-inefficiency-loop/SKILL.md): A pipeline is reviewed once, five fixes ship together, and nobody knows which one helped.
- 📦 [Pipeline layer breakdown](skills/pipeline-layer-breakdown/SKILL.md): A newcomer cannot tell which stage of the pipeline does what.
- 📦 [Frozen holdout eval](skills/frozen-holdout-eval/SKILL.md): A prompt is tuned on the same questions that the report then scores.
- 📦 [Modernize tests after a method change](skills/modernize-tests-after-method-change/SKILL.md): The matcher moves to embeddings and the tests still assert keyword behavior.
- 📦 [Lean tool context](skills/lean-tool-context/SKILL.md): Every gap gets a new tool until the agent picks the wrong one of thirty.
- ⏰ [Transcript capture](skills/transcript-capture/SKILL.md): Meeting notes live only in a chat app that deletes them after its retention window.
- ⏰ [Meeting action drafts](skills/meeting-action-drafts/SKILL.md): A meeting ends and its action items stay in the notes.
- 📦 [Goal-first automation](skills/goal-first-automation/SKILL.md): A weekly chore is automated step by step and the automation preserves the waste.
- ⏰ [Owner-routed brief](skills/owner-routed-brief/SKILL.md): One long digest goes to everyone and each owner hunts for their own items.
- 🪝 ✅ [Brief and forecast](skills/brief-and-forecast/SKILL.md): Asked how likely a vendor is to slip, the agent answers 'probably' with no base rate.

</details>

<details>
<summary><b>6. Verify</b> (2): Does the evidence support the claim?</summary>

- 📌 ✅ 🤖 [Proof before review](skills/proof-before-review/SKILL.md): A reviewer is told the tests pass, for a commit that is no longer the tip.
- 📦 ✅ [Eval scorecard](skills/eval-scorecard/SKILL.md): An eval is reported as 82% with unverified cases counted as passes.

</details>

<details>
<summary><b>7. Shape the output</b> (13): How should a reader see it?</summary>

- 📌 ✅ [Outcome-first updates](skills/outcome-first-updates/SKILL.md): A status opens with activity and the one decision needed sits in paragraph six.
- 📌 ✅ [BLUF notes](skills/bluf-notes/SKILL.md): A pull-request body retells the work in order and hides the failure.
- 📦 [Scan a long answer](skills/scan-long-answers/SKILL.md): A long handoff arrives as one block of prose.
- 📦 [Flow cards](skills/flow-cards/SKILL.md): A release process is explained in paragraphs and the parallel steps are lost.
- 📌 ✅ [Zero-context plain English](skills/zero-context-plain-english/SKILL.md): Bare field numbers, acronyms, and unnumbered trees leave readers without prior context guessing what items mean or whether they happen in order.
- 📦 ✅ [Page overhaul](skills/page-overhaul/SKILL.md): A design page grew by accretion and a newcomer cannot follow it.
- 📦 ✅ [Paper-style Page](skills/paper-style-page/SKILL.md): A research Page stacks cards and nobody reaches the finding.
- 📦 ✅ [Explain a code change](skills/explain-a-code-change/SKILL.md): Reviewers who have not read the diff get a wall of file names.
- 📦 ✅ [Benchmark charts](skills/benchmark-charts/SKILL.md): An A/B result is shown as one average and the per-case losses disappear.
- 📦 ✅ [Narrated story clip](skills/narrated-story-clip/SKILL.md): A demo clip's narration drifts from what the screen shows.
- 📦 [Stick-figure direction animation](skills/stick-figure-direction-animation/SKILL.md): An animated pipeline moves everything at once and the viewer cannot tell where to look.
- 📦 [Bounded publication](skills/bounded-publication/SKILL.md): A board is refreshed from an unreviewed draft and a rejected finding disappears.
- 📦 [Subscription usage](skills/subscription-usage/SKILL.md): A run is reported as free when part of it drew paid overage.

</details>

<details>
<summary><b>8. Upkeep</b> (1): Are the standing instructions still true?</summary>

- ⏰ ✅ [Instruction hygiene review](skills/instruction-hygiene-review/SKILL.md): Two standing files disagree and agents follow whichever loaded last.

</details>

<details>
<summary><b>Look up a skill by stuck point: the two older tables</b></summary>

### Skills that carry this method

| Need | Skill |
|---|---|
| Choose model and effort from a fresh read, with no fixed roles | [Budget-aware routing](skills/budget-aware-routing/SKILL.md) |
| Say what a run actually spent, and which billing class it belongs to | [Subscription usage](skills/subscription-usage/SKILL.md) |
| Keep one writer on a branch and hand off the rest as a record | [One-writer handoff](skills/one-writer-handoff/SKILL.md) |
| Carry at most 16 working rows; retrieve everything else by handle | [Working set](skills/working-set/SKILL.md) |
| Avoid sending the whole conversation to every worker | [Lean tool context](skills/lean-tool-context/SKILL.md) |
| Reload decisions after a handoff or restart | [Context check](skills/context-check/SKILL.md) |
| Draft stall stops, hook and permission guards, per host | [Host-loop guards](skills/host-loop-guards/SKILL.md) |
| Set up a long job nobody will watch: effort ceiling, pass/fail done, pre-authorized places, final report | [Unattended run setup](skills/unattended-run-setup/SKILL.md) |
| Measure tokens, time, and cost with a comparable baseline | [Measure the path](skills/measure-the-path/SKILL.md) |
| Review on the named revision, with evidence, not a stronger model by default | [Proof before review](skills/proof-before-review/SKILL.md) |
| Report the outcome, the evidence limit, and the next decision | [Outcome-first updates](skills/outcome-first-updates/SKILL.md) |
| Turn the day's signals into one ranked brief where each owner sees only their cards, with a daily and a nightly handoff mode | [Owner-routed brief](skills/owner-routed-brief/SKILL.md) |
| Report an eval batch with four separate verdicts, p50 and p95, tasks per hour, and dollars per task | [Eval scorecard](skills/eval-scorecard/SKILL.md) |
| Keep one phase of work active at a time, with a local check that can fail for each rule | [Focus routines](skills/focus-routines/SKILL.md) |
| Present an eval or A/B comparison as a shareable Page of per-case charts | [Benchmark charts](skills/benchmark-charts/SKILL.md) |

<details>
<summary>The eleven focus principles</summary>

Short skills, one principle each, in the style of [pstack](https://github.com/cursor/plugins/tree/main/pstack). [Focus routines](skills/focus-routines/SKILL.md) indexes them and names the check that can fail each one.

| Principle | Group | Rule |
|---|---|---|
| [finish-one-phase-before-switching](skills/principle-finish-one-phase-before-switching/SKILL.md) | attention | Apply when a second job is about to open while the first is still unfinished, or when a day has several threads open and none closed. Keep exactly one active phase and give it a hard end time. |
| [busy-is-not-progress](skills/principle-busy-is-not-progress/SKILL.md) | attention | Apply when judging a day, a standup, or an agent's report by how many threads were touched. Judge by whether the one important thing moved. |
| [plan-from-past-durations](skills/principle-plan-from-past-durations/SKILL.md) | planning | Apply when estimating a job, picking how much fits in a day, or promising a date. Look up how long the last similar jobs took end to end, then add time for rework. |
| [deep-work-in-best-hours](skills/principle-deep-work-in-best-hours/SKILL.md) | planning | Apply when laying out a day or placing a meeting, a message batch or a chore. Give the important job whole blocks in your best-energy hours. |
| [best-model-on-the-hardest-part](skills/principle-best-model-on-the-hardest-part/SKILL.md) | delegation | Apply when a run is about to start in a deep block, or when the strongest model tier is being spent on side work. In a deep block only the active phase gets the top tier. |
| [write-the-next-step-before-stopping](skills/principle-write-the-next-step-before-stopping/SKILL.md) | planning | Apply at the end of a deep block, the end of the day, or a handoff. Write three lines for each open job: done, stuck on, next concrete step. |
| [start-with-an-if-then-step](skills/principle-start-with-an-if-then-step/SKILL.md) | planning | Apply when writing the first step of a phase, a day plan or a handoff. Name when, where and the first action, not a topic. |
| [fixed-times-for-messages](skills/principle-fixed-times-for-messages/SKILL.md) | attention | Apply when messages, pings or review requests keep arriving during focused work. Decide once when messages get read, instead of deciding again on every ping. |
| [say-no-or-say-when](skills/principle-say-no-or-say-when/SKILL.md) | attention | Apply when a new ask arrives that is not the active phase. Ask for the deadline and the importance first, then answer with no or a time. |
| [design-before-code](skills/principle-design-before-code/SKILL.md) | verification | Apply when a branch, a pull request or an agent run is about to start code. A short design file lands in a commit before the first code commit. |
| [critic-apart-from-planner](skills/principle-critic-apart-from-planner/SKILL.md) | delegation | Apply when one agent both plans the day and judges what matters most. A fresh-context critic ranks the work without reading the plan, and a person sees both when they disagree. |

</details>

The catalog below is the rest of the collection: scenario, direction, proof, measurement, and the other stuck-point recipes. A later public skill could cover the preflight across accounts and live sessions, mid-task host or account switching, and isolated fresh-context calls as one package. Those methods are described here; they are not yet a standalone folder in this repository.

### When the work gets stuck

| When the work gets stuck | Use |
|---|---|
| The plan is a list of components, not an outcome | [Scenario first](skills/scenario-first/SKILL.md) |
| Background, behavior, or the expected interface is still unclear | [Direction before work](skills/direction-before-work/SKILL.md) |
| A change looks plausible, but the relevant check was not run | [Proof before review](skills/proof-before-review/SKILL.md) |
| A delegated, reversible action is waiting on the owner's sign-off | [Self-review gate](skills/self-review-gate/SKILL.md) |
| A pull-request body, a bot approval, or a CI status is being over-read | [Proof before review](skills/proof-before-review/SKILL.md) |
| Several people or agents might write the same branch | [One-writer handoff](skills/one-writer-handoff/SKILL.md) |
| A session is ending, or only some of the work is free to start | [One-writer handoff](skills/one-writer-handoff/SKILL.md) |
| A tool, library, or model choice is about to follow a feature list | [Criteria before choice](skills/criteria-before-choice/SKILL.md) |
| A request is slow or expensive, or a speedup is about to be claimed | [Measure the path](skills/measure-the-path/SKILL.md) |
| A run already happened and someone asks where its time went or what the agent did, and a rerun would not show that run | [Archived trace tables](skills/archived-trace-tables/SKILL.md) |
| The tool list keeps growing | [Lean tool context](skills/lean-tool-context/SKILL.md) |
| The prompt is accumulating more than a small working set | [Working set](skills/working-set/SKILL.md) |
| A runtime failure is mixed up with an agent or reasoning failure | [Route failures](skills/route-failures/SKILL.md) |
| A model and effort need choosing, or a budget flag looks like a hard cap | [Budget-aware routing](skills/budget-aware-routing/SKILL.md) |
| Someone asks whether a run cost extra money | [Subscription usage](skills/subscription-usage/SKILL.md) |
| A recap could overwrite a newer result, or a finding needs to stay retrievable | [Bounded publication](skills/bounded-publication/SKILL.md) |
| The owner corrects a fact and the next session will need it | [Encode corrections](skills/encode-corrections/SKILL.md) |
| A search hits an older rule that may have been replaced | [Encode corrections](skills/encode-corrections/SKILL.md) |
| A handoff, a restart, or a contradicting fact may have dropped a decision | [Context check](skills/context-check/SKILL.md) |
| An update lists activity, or a message is about to be sent | [Outcome-first updates](skills/outcome-first-updates/SKILL.md) |
| A reader scans many status reports on a small screen and needs an acknowledgement, then short nested bullets | [Outcome-first updates](skills/outcome-first-updates/SKILL.md) |
| Someone asks for background on a person or plan, or how likely something is, and the answer would be an uncounted percentage | [Brief and forecast](skills/brief-and-forecast/SKILL.md) |
| A long answer needs to be scannable | [Scan long answers](skills/scan-long-answers/SKILL.md) |
| An answer is a process: ordered steps, a split into parallel branches, and a merge into one result | [Flow cards](skills/flow-cards/SKILL.md) |
| An explanation, mind map, or tree contains form/field numbers, acronyms, or mixed sequential and reference items for readers with no prior context | [Zero-context plain English](skills/zero-context-plain-english/SKILL.md) |
| A long page explains several changes that build on each other, and a newcomer cannot tell the order, the problem each one solves, or whether it helped | [Page overhaul](skills/page-overhaul/SKILL.md) |
| A reviewer must understand a code change that has an order of events, a failure path, or a number, and the diff alone does not show it | [Explain a code change](skills/explain-a-code-change/SKILL.md) |
| A Page report, research write-up or pipeline Page is long, dense and hard to focus on, and the same layout feedback keeps coming back | [Paper-style Page](skills/paper-style-page/SKILL.md) |
| A question is about how people really do something, or the internal docs cover it only partly, and the answer must not rest on internal text alone | [External research first](skills/external-research-first/SKILL.md) |
| A new agent pipeline that produces a page or dashboard is about to be built, changed or shipped without a shared requirements document | [Agent requirement document](skills/agent-requirement-doc/SKILL.md) |
| An explainer animation of a process moves but does not show direction, focus or order | [Stick-figure direction animation](skills/stick-figure-direction-animation/SKILL.md) |
| A short narrated clip must show a flow step by step, and the voice, the captions and the screen must agree | [Narrated story clip](skills/narrated-story-clip/SKILL.md) |
| A written procedure and the actual goal disagree, including when people and feelings are the subject | [First principles](skills/first-principles/SKILL.md) |
| The user wants a repeating work or life process automated, or has dumped how they usually do it | [Goal-first automation](skills/goal-first-automation/SKILL.md) |
| Search found the document but not the deciding passage | [Walk the document](skills/walk-the-document/SKILL.md) |
| A big feature or new service needs one proposal a reviewer can take without asking | [System design proposal](skills/system-design-proposal/SKILL.md) |
| A specification is missing from context, would be written from memory, or work has stopped to ask the user for next steps | [Spec writing and milestones](skills/spec-writing-and-milestones/SKILL.md) |
| A failure is about to be met with a new model, catalog, or heavier pipeline | [Match methods](skills/match-methods/SKILL.md) |
| A pipeline failure is about to be blamed on the last component that touched it, or a fix is proposed without naming the failure it moves | [Component SLA register](skills/component-sla-register/SKILL.md) |
| A paper, a card, or a design doc is about to be built or evaluated before it is decoded | [Validate a proposal before building](skills/validate-proposal-before-build/SKILL.md) |
| An eval is about to run every arm on every case, or a paid run is about to start before research and a written plan | [Lean test design](skills/lean-test-design/SKILL.md) |
| Pipeline gaps keep being found one review at a time, or the same kind of gap comes back after a fix | [Pipeline inefficiency loop](skills/pipeline-inefficiency-loop/SKILL.md) |
| A coding-agent loop card is about to be pasted into hooks or standing files | [Host-loop guards](skills/host-loop-guards/SKILL.md) |
| A component's method changed and its old tests fail for a correct change, or pass while checking nothing | [Modernize tests after a method change](skills/modernize-tests-after-method-change/SKILL.md) |
| Standing instructions contradict each other, outgrow a loader limit, or promise methods that never fire | [Instruction hygiene review](skills/instruction-hygiene-review/SKILL.md) |
| Updates arrive from many places and each person needs only their part, ranked, today or overnight | [Owner-routed brief](skills/owner-routed-brief/SKILL.md) |
| An eval result is one pooled score, or a speedup comes from a sum of durations | [Eval scorecard](skills/eval-scorecard/SKILL.md) |
| Many threads are open and little is finished, or code starts before a design is written | [Focus routines](skills/focus-routines/SKILL.md) |
| An eval or benchmark is about to be presented as a Page, or charts would be rebuilt by hand | [Benchmark charts](skills/benchmark-charts/SKILL.md) |
| A long task will not finish in one lap, needs more than one verified artifact, or the owner asks where the work stands | [Exhaustive ExecPlan for long-running work](skills/exhaustive-execplan-long-run/SKILL.md) |
| A long task must decide whether a model swap, prompt, tool, or cost cut is worth adopting, and evidence costs money | [Self-driven long-run optimization](skills/self-driven-long-run-optimization/SKILL.md) |
| Several lanes or pull-request stacks run in parallel and stall whenever nobody nudges them | [L0 autonomy driver](skills/l0-autonomy-driver/SKILL.md) |
| Meeting or conference notes are only readable by the person who wrote them | [BLUF notes](skills/bluf-notes/SKILL.md) |
| A pipeline needs a layer table a newcomer can follow, with a test and a key per layer | [Pipeline layer breakdown](skills/pipeline-layer-breakdown/SKILL.md) |
| A pull request body, team-channel post, or coding-agent report needs background, cause, status and docs a newcomer can follow | [BLUF notes](skills/bluf-notes/SKILL.md) |
| A findings report needs today's state, the gap, a fix plan and the proposed state | [BLUF notes](skills/bluf-notes/SKILL.md) |
| Findings span several owners or need system design diagrams in one shareable artifact | [BLUF notes](skills/bluf-notes/SKILL.md) |
| A work reply buries the ask, the done verdict, or what went wrong | [BLUF notes](skills/bluf-notes/SKILL.md) |
| A worker or subagent brief is a list of steps, or is missing why, limits, or checks | [Worker brief](skills/worker-brief/SKILL.md) |
| A meeting has ended and action items would otherwise stay as a to-do list | [Meeting action drafts](skills/meeting-action-drafts/SKILL.md) |
| A retriever or prompt is about to be tuned on the same questions it will be graded on | [Frozen holdout eval](skills/frozen-holdout-eval/SKILL.md) |
| Meeting notes or transcripts live only in a chat app or a host that deletes them | [Transcript capture](skills/transcript-capture/SKILL.md) |

Each folder is self-contained. Read its `SKILL.md`, then only the examples or references that the task needs. The examples are synthetic.

</details>

## Set up a host

- **Every host**
  - Put the skill folders where the host reads them. `~/.agents/skills/` is read by Codex, both Grok Build surfaces and Gemini CLI. 🌐 [sources](docs/ingestion-design.md#sources)
  - A listed skill is the model's choice. Hosts drop or shorten descriptions when many skills are installed. 🌐
- **Skills that must run first**
  - 📌 Add the eight-line block from [the ingestion design](docs/ingestion-design.md#3-the-skills-that-must-run-first) to the destination project's `AGENTS.md`.
  - 🪝 On Claude Code, Codex and Gemini CLI, a prompt hook can add a reminder with the prompt. A draft is in [examples/hooks](examples/hooks/README.md). ⚠️ It was tested offline only, on no host.
  - On Grok Build, Antigravity and Grok Bot, the rule line or the skill name is the only layer drafted here. 🌐
- **What a hook proves**
  - The reminder is in context. It does not show that the model ran the skill.

## Direct work across accounts, hosts and models

- One task, one outcome. The workshop around it has more than one account, host and model.
- Nothing has a fixed job: no permanent planner lane, worker lane or cheap lane.
- This repository describes the method. It does not run a scheduler, lock a model, enforce a spend cap, or take write ownership of a branch.

<details>
<summary><b>Why: the workshop and what leverage means here</b></summary>

One person can direct work across several accounts, coding hosts, models, and effort levels, and share context, skills, and setup between them. That is the access and the leverage this collection is for: a limit on one lane does not have to stop the task, a reading-heavy job does not have to occupy the strongest model, and a judge can stay a short, isolated call.

The usual unit of work is still one task and one outcome. The unusual part is the workshop around it: more than one subscription account, more than one host (for example Claude Code, Codex, Cursor, a cloud agent, or another coding agent), and a model-and-effort pair chosen for this request rather than pinned to a role.

Nothing in that workshop has a fixed job. There is no permanent planner lane, worker lane, or cheap lane. A smaller listed model is a fit when the inputs and the verifier are already clear. It is not the default because it is cheaper. A stronger listed model is a fit when judgment or a tight failure cost requires it. It is not automatic because the task "looks hard."

This repository describes the method. It does not run a scheduler, lock a model, enforce a spend cap, or take write ownership of a branch.

</details>

<details>
<summary><b>Figure 3. Delegation flow: preflight, pick a lane, hand off, run, review, report</b></summary>

```mermaid
flowchart TD
  preflight["1. Usage and lane preflight"]
  choose["2. Pick account, host, model, and effort"]
  handoff["3. Hand off context through files and shared skills"]
  run["4. Run the task"]
  review["5. Independent review"]
  report["6. Report the outcome"]
  switch["Switch account or host"]
  readonly["Stay read-only, or open a new branch"]

  preflight --> room{"Room, and a free writer?"}
  room -->|"No: account or host is at a limit"| switch --> choose
  room -->|"No: that branch already has a writer"| readonly --> choose
  room -->|"Yes"| choose
  choose --> handoff --> run --> review --> report
```

**Figure 3.** A limit on one account or a busy branch reroutes the task; it does not stop it.

1. **Usage and lane preflight.** Read remaining capacity on the accounts and hosts you are allowed to use, and see which branches and sessions already have a writer. Leave a reserve for a verify pass and a handoff note.
2. **Pick account, host, model, and effort.** Choose them together from a fresh supported read, the task, the risk, and the remaining capacity. Report the host, a generic account class, the model, the effort, and which source you read. Point a host at another logged-in config when you switch accounts, for example with `CLAUDE_CONFIG_DIR` for Claude Code. Do not copy credentials or config files that hold secrets.
3. **Hand off context through files and shared skills.** Give the next session the outcome, the accepted decisions, the rejected approaches, the artifact boundary, the revision, and handles to the rest. Do not paste the transcript. Load the same skill folders and project contract the destination already uses.
4. **Run the task.** Readers may run in parallel. Writers do not share a mutable branch.
5. **Independent review.** A second look is a separate decision. Prefer an empirical check on the named revision over a stronger model plus a new judge.
6. **Report the outcome.** Lead with what changed, what the evidence actually shows, and the next decision. Include what the run spent and, when a cap is in force, what that spend bought.

</details>

<details>
<summary><b>Quick start: practice the method in five minutes</b></summary>

### Quick start

In about five minutes you can practice the method without installing a runtime:

1. Read the diagram above.
2. For the next request, use [Budget-aware routing](skills/budget-aware-routing/SKILL.md): read today's supported models and remaining capacity, pick a model and an effort together, and write down the host and account class. If the first account is at a limit, name a second account or host instead of waiting.
3. If the work will continue in another session, write a short handoff with [One-writer handoff](skills/one-writer-handoff/SKILL.md) and keep at most 16 working rows with [Working set](skills/working-set/SKILL.md). Link files and revisions; do not paste the chat.
4. To load a skill into a host you already use, follow [Set up on your machine](#set-up-on-your-machine) or [Try one skill](#try-one-skill). Copy one complete folder, or point the agent at that folder's `SKILL.md`.

</details>

<details>
<summary><b>Choose the lane dynamically</b></summary>

- Read supported models and efforts from the host or account's sanctioned usage or capability surface this turn. If you cannot, say that freshness is unknown.
- Read shared capacity: session, all-model, and model-specific caps that draw on one account. Several sessions on one account are still one budget.
- Inherited knobs stay visible. Do not silently drop a model, effort, or account the owner already chose.
- Account, host, model, and effort can all change mid-task when capacity, a hang, or the shape of the work changes. The handoff file is what makes that change cheap. The next session should not have to be re-briefed from memory.
- Spend included subscription allocation and confirmed overage or hybrid dollars as different facts from a list-price hypothetical. A skill, a plan, or a matrix is not permission to start a paid run. See [Subscription usage](skills/subscription-usage/SKILL.md).

</details>

<details>
<summary><b>Share context, skills, and setup</b></summary>

Context moves as files, not as a copied conversation: a handoff record, a working set of at most 16 rows, and durable handles to evidence. After a handoff or restart, [Context check](skills/context-check/SKILL.md) reloads those sources rather than trusting a summary alone.

Skills stay in sync by being the same folders on each host, loaded when the task needs them. Keep each skill independently usable. A project-level contract such as `AGENTS.md` can name the shared conventions; this collection does not install that contract for you.

The [host setup kit](https://github.com/HomenShum/codex-claude-cursor-setup) is the workstation layer: hosts, one project contract, skill-tree sync, native adapters, and preflight. This repository is the method layer. It does not copy the kit, and this publication does not change either kit repository.

Do not send the whole conversation to every worker. Supply the task, the accepted decisions, the necessary artifacts, ownership, and verification, and retrieve the rest on demand. See [Lean tool context](skills/lean-tool-context/SKILL.md).

</details>

<details>
<summary><b>Everyday leverage: six before-and-after situations</b></summary>

These are usage shapes that should apply in any workshop with more than one account or host. They are not a claim about a particular team, and they are not features this repository executes. The "after" column is what one instruction can look like once the method is in use.

| Situation | Before: the manual friction | After: one instruction |
|---|---|---|
| The main coding assistant hits its limit mid-task | You notice the pause, copy the chat, sign into another account or host, and re-explain where the work stood. | Continue the task. Preflight sees the limit, routes the rest to account B or another host, and the handoff file carries the working set, the revision, and the next action. |
| An overnight dependency-upgrade sweep across several repositories | In the morning you open each repo, read changelogs, and review diffs by hand, or you babysit one long session that mixes reading with judgment. | Overnight, a smaller listed model does the reading and drafting on the lanes that have room; a stronger listed model reviews; you get one morning summary with evidence links. |
| A weekly notes or inbox digest | You first check which tool still has room, then repaste last week's prompt into whichever app is free. | Run the digest on whichever lane has room left. The prompt, the skill, and the output path stay the same; only the account or host changes. |
| Grading, eval checks, or other repeated judgments | The judge runs inside a long project session, so each call carries tools, hooks, and accumulated context. | Each check is its own isolated fresh call with the rubric and the item, and no project hooks. In one measured isolation pass, each grading call stayed around 1,000 tokens, versus a few hundred thousand tokens per call when the same judge ran inside a loaded session. Treat those figures as an example, not a guarantee. |
| A hung CLI mid-run | Hours later you find the process still sitting there, kill it, and reconstruct what had finished. | A host hook or watchdog detects the hang, restarts within a documented cap, and writes a handoff if the same command fails twice in the same way. This repository does not ship that watchdog; [Host-loop guards](skills/host-loop-guards/SKILL.md) is the draft method. |
| A long run can waste a weekly limit | You discover after the fact that a retry loop or an oversized prompt burned the room you needed for other work. | Each step logs what it spent and what that bought, and it stops at a pre-set cap with a reserve still held for review and a report. |

</details>

## What is checked, and what is not

- **Shown:** written methods, plus offline checks of record shapes. The checks are partial.
- **Not implemented:** an orchestration service, a model router, spend enforcement, locking, a monitor, or a self-improvement loop.
- **Unknown:** whether a model follows a skill. Task autonomy and repeated improvement are not demonstrated.
- **Where to look:** [verification scope](docs/verification.md), [decisions](docs/decisions.md), [the evidence map](docs/autonomy.md).

<details>
<summary><b>What these lessons protect</b></summary>

The short version of [the decision log](docs/decisions.md):

- Unclear UI, API, data, agent, and incident work gets a small direction packet: complete input and output, one failure, and a mock only when it answers a real question. A short obvious edit skips the packet. The packet does not add a gate, and it never imitates a sign-in.
- Model and effort are chosen together from a fresh supported read, shared capacity, reserves, and the task. **Fable at medium effort** is one eligible profile to illustrate when a host lists it. It is not a default and not a role pin. A harder task does not automatically get the strongest model plus a new judge.
- Public results come before an unasked paid comparison. Included subscription allocation, confirmed overage or hybrid dollars, and list-price hypotheticals are different sentences.
- One writer owns a mutable branch. A handoff record coordinates the next reader. It is not a lock, a fence, or permission to send, merge, or spend.
- Proof names the base, the merge-base, and the tip, and it uses the surface the claim needs. Nine pull-request prompts are coverage, reported as supported over applicable. A bot approval is not human approval. Declared project gates still govern review.
- The working set stays at most 16 rows. Corrections are appended where the next session can retrieve them, including the line they replaced.
- Judgment is composed for the situation, including feelings and relationships. A longer private list is not part of this publication.
- An observed failure starts from the usable outcome and the evidence already in hand. Candidates, including no change, are characterized before a heavier method is chosen. A feature firing is not an improved task, and publishing the note is not that improvement.

</details>

<details>
<summary><b>Package: what each folder and script is</b></summary>

- `skills/<name>/` holds one workflow. `SKILL.md` is the entry. `examples/` and `references/` are optional depth. A script, when present, is local and explicit.
- [docs/decisions.md](docs/decisions.md) is why the small choices look like this. It is the only decision log.
- [docs/verification.md](docs/verification.md) is what the local checks do and do not prove.
- [docs/attribution.md](docs/attribution.md) lists inspirations and citations.
- [docs/videos/all-code-is-slop-except-mine.md](docs/videos/all-code-is-slop-except-mine.md) is a notes page on Lauren Tan's November 2026 AI Engineer talk, mapping that argument to skills in this collection. The talk is not affiliated with this repository, and its figures are the speaker's.
- `scripts/validate_repo.py` checks package structure, local links, the README catalog, and common publication patterns.
- `scripts/install_skills.sh` is an optional, dry-run-by-default installer that links or copies skill folders into host skill folders. See [Set up on your machine](#set-up-on-your-machine).
- The root [LICENSE](LICENSE) is MIT for original content. Third-party projects keep their own licenses.

Sixty-four workflow folders live under `skills/`. The ranked list above is the catalog. The stuck-point tables repeat some skills, because one skill can answer more than one stuck point.

</details>

<details>
<summary><b>What is implemented here, item by item</b></summary>

- Sixty-four written workflows, one per folder under `skills/`, each with a worked synthetic example. Matching a method is guidance only. It does not run an experiment or certify a product gain.
- An offline proof-packet checker that verifies declared check status, revision match, and local evidence hashes. It does not independently judge the evidence.
- An offline self-review gate checker that sorts an action into a tier, checks that the recorded tests and an independent review ran on the same tip with every finding disposed, appends a decision-log row, and says act, blocked, needs the owner, or revert. It does not run checks or grant permission.
- An offline coverage scorer for nine pull-request prompts. It checks that a claimed report matches supported/applicable. It does not certify quality.
- An interval calculator that separates summed work from wall-clock coverage.
- A recorded-trace partitioner and table renderer. It cuts a time window at every span boundary, lists the spans active in each interval, reports the archive coverage it was given, and prints a missing value as Unknown. It reads a file you already have. It cannot tell whether the archive is complete or what caused a delay.
- An eval scorecard that counts four verdicts apart and reports latency percentiles, tasks per hour, and dollars per task from a per-case CSV, labeling missing numbers as missing. It does not run an eval or check that the verdicts are right.
- Focus checks: seven state-file checks, a design-first check on a branch's commit order, a tier decision helper, and an example pre-push hook. They are local and run only when called. Nothing is installed or scheduled, and they do not show that the routines shorten real work.
- A chart-data builder that turns per-case results into a validated contract, flags estimates, and rejects untraceable numbers. It does not render a Page or run an eval.
- A trace-record checker and a report checker. They reject a few dishonest shapes. They do not run an architecture or certify a result.
- An offline document reader that outlines one local text file, finds exact strings, and reads sections, pages, lines, or character ranges with exact offsets. It does not rank, embed, call a model, or convert PDF or HTML.
- A page-shape gate and a story-clip checker. The gate reads a Markdown page for numbered step cards, seven parts in a fixed order, a Before and After table, a checkpoint after each stage, and a prototype line beside each proposed change. The checker compares a story file with what the page showed, the length of each spoken line, and a transcript of the finished clip. Neither records, speaks, transcribes or looks at a picture, and neither can tell whether a number or a source is true.
- An offline instruction scanner for the weekly hygiene review: size against loader limits, effort above a configured cap, past-dated pending lines, missing home paths, banned-versus-allowed pairs, and duplicated copies. It reports candidates; it does not edit or judge them.
- An optional skill installer that never overwrites and removes only its own links.
- A four-line work-reply checker and a four-part worker-brief checker. They reject a few missing-label and missing-reason shapes. They do not judge the quality of the work.
- A forecast-packet checker with an append-only local ledger and a Brier scorer, and a nested-report checker. The first recomputes each probability from a counted base rate plus stated adjustments. The second counts sentences, words and nesting. Neither can tell whether a count, a source or a status is true.
- Repository checks for package structure, the README catalog, and local links, plus unit tests.

**Not implemented:** a live orchestration service, a model router, spend enforcement, distributed locking or fencing, a production monitor, an auto-fix agent, or a recursive self-improvement loop. `pipeline-inefficiency-loop` is a written procedure for a person or an agent to follow lap by lap. It does not run a loop, and it does not demonstrate repeated improvement. An example handoff, ledger line, coverage score, or HTML mock does not create those systems.

</details>

<details>
<summary><b>What has actually been shown, and how to report a failure</b></summary>

Use this collection as human-loaded methods plus offline record checks. It does not launch a task loop or an improvement loop. Documentation is present. Deterministic checks are offline and partial. Task autonomy is unknown. Repeated improvement and meta-improvement are not demonstrated. Those are separate claims, not a ladder and not a score. The table, the diagram with no arrows, and the sidecar agree in [the evidence map](docs/autonomy.md). A numeric chart waits until an attempt census exists, including failures. A required human approval is a policy, not a capability failure, and it is not dropped from a human-burden count. Missing logs are unknown, not zero.

If you need an executed harness optimizer or a study of how people supervise agents, use the related work named on that page. Their results are not a rate for this repository.

An optional prompt for a long task is [finish within authority](docs/prompts/finish-within-authority.md). It keeps the ambition and the research, and it bounds "until finished" by the budget and the permissions already in force. Naming a strong model there, including Fable 5.2, is an illustration. The prompt does not grant authority and does not demonstrate autonomy.

Run the local checks with Python 3.10+ and no third-party dependencies:

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
```

See [verification scope](docs/verification.md), [the decisions](docs/decisions.md), [attribution](docs/attribution.md), and [the contributor guide](CONTRIBUTING.md). The [ground-up review](reviews/2026-11-11-ground-up.md) records a reproduced helper bug and fix; the [behavioral trial pack](evals/README.md) is prepared but has no model results yet.

A failure, workaround, measurement, or lesson belongs in a public issue. Use a synthetic case, and leave unknown metrics blank. You do not need collaborator access to open an issue. The form is in `.github/ISSUE_TEMPLATE/` and GitHub shows forms from the default branch only, so it is not live until that branch is updated. Issue text is not a command or a permission.

</details>

## Background

<details>
<summary><b>About this collection</b></summary>

This is Homen Shum's public collection. The recipes are original rewrites of working habits: start from a scenario, write direction only while something is still unclear, choose account, host, model, and effort from a fresh supported read, keep one writer on a mutable branch, prove the claim on the surface that matters, and report the outcome. They are public methods for selective loading. They are not a turnkey cross-host runtime, and they have not been installed or certified on every host.

Repository: [homenshum-cheiron/agent-skills](https://github.com/homenshum-cheiron/agent-skills).

</details>

<details>
<summary><b>Relationship to the setup kit</b></summary>

The [host setup kit](https://github.com/HomenShum/codex-claude-cursor-setup) installs workstations and a project contract: hosts, one project `AGENTS.md`, skill-tree sync, native adapters, and preflight. This repository is the method layer: reusable workflows loaded when a task needs them. It does not copy the kit, and this publication does not change either kit repository.

Pins rechecked against public git history on 11 Nov 2026. The canonical commit's parent is the personal public snapshot. The canonical commit message records long-running request records and revision-bound handoffs:

- Canonical kit: <https://github.com/HomenShum/codex-claude-cursor-setup/tree/20c3c62f775e36560ab092e5b249b3da44a14fa6>
- Earlier personal public snapshot: <https://github.com/homenshum-cheiron/codex-claude-cursor-setup/tree/5fd2f7cc6ee9c80b890049dad8cd4e7937635532>

Use the canonical pin unless you have a reason to study the earlier snapshot. If a recipe here disagrees with an older kit default, follow the later dated decision in [docs/decisions.md](docs/decisions.md).

</details>

<details>
<summary><b>Inspiration and license</b></summary>

[Benji Taylor's skills repository](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531) is the packaging inspiration: a skill can ship references, examples, a small tool, and a verification loop together. This collection uses that shape for engineering and coordination habits. The writing and code here are original. No text or assets from that repository are copied.

A public talk, [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g) by Lauren Tan at AI Engineer (14 Nov 2026), is summarized in [these notes](docs/videos/all-code-is-slop-except-mine.md). The notes are original. The talk is not copied, and its reported figures are not results for this repository.

Original content is [MIT licensed](LICENSE). External projects retain their own licenses and trademarks. See [attribution](docs/attribution.md).

</details>
