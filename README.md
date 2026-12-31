# Agent skills

**70 independent workflows for people who work with coding agents.**

Pick a skill to frame a task, share work between agents, check evidence, or explain a result. Each skill is one folder with a worked example. Some also include a local script or a template.

Start with one folder. Nothing here installs, schedules or runs by itself.

**Go to:** [Start here](#start-here) · [Four workflows to try](#four-workflows-to-try) · [How it works](#how-the-collection-works) · [All 70 skills](#all-70-skills) · [Work across hosts](#work-across-accounts-hosts-and-models) · [Repository guide](#repository-guide) · [What the checks prove](#what-the-checks-prove)

## Start here

### 1. Check the repository

You need Git, Python 3.12 or newer, and a POSIX shell. The checks run on your machine. They use no network and no API key.

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
```

### 2. Try one skill

Give your agent the path to [Proof before review](skills/proof-before-review/SKILL.md), then ask:

> Use `proof-before-review` on this change. Name the revision you checked, show the evidence, and keep failed checks apart from checks that did not run.

Judge the result, not whether the agent recited the instructions.

### 3. Install the skills you want

The first command only prints a plan. The second one makes the link.

```sh
scripts/install_skills.sh --host codex --skill proof-before-review
scripts/install_skills.sh --host codex --skill proof-before-review --apply
```

The host can be `claude`, `codex`, `cursor` or `agents`. You can also copy one complete folder by hand. All options are in [Installation details](#installation-details).

## Four workflows to try

| Workflow | The problem | Ask your agent | You get |
|---|---|---|---|
| **[Multi-engine delegation and autonomous routines](skills/dual-engine-delegation/SKILL.md)** | Several engines share a task, and the reasons are lost at each handoff. | "Split this performance investigation across two engines and keep the handoff in files." | A checklist, decision cards and comparable results, with a recommended review before a push. The closed loop requires two independent reviews per revision. Every failed check goes to an engine cluster that diagnoses, fixes and rechecks until all pass. Examples: [two engines](skills/dual-engine-delegation/examples/worked.md), [a coordinator with three](skills/dual-engine-delegation/examples/three-engine-lane.md) |
| **[Local dead-man's-switch fallback watchdog](skills/local-fallback-watchdog/SKILL.md)** | An overnight run stops, and nobody knows until morning. | "Show what would happen if this unattended run stopped reporting progress." | A dry-run decision with its reason. A real fallback starts only if you turn it on. [Example](skills/local-fallback-watchdog/examples/worked.md) |
| **[Two-layer interactive status widget](skills/two-layer-status-widget/SKILL.md)** | The answer is buried in a long report, and the reader is on a phone. | "Turn these release checks into a phone-friendly status file." | One offline HTML file: a tile with the verdict, and a deck of cards to swipe. [Example](skills/two-layer-status-widget/examples/worked.md) |
| **[Human-agent productivity OS](skills/human-agent-productivity-os/SKILL.md)** | Every agent is busy, and the hard project has not moved. | "Protect three hours for my hardest project and divide the rest between me and agents." | A daily plan with one hard project, named owners and stop times. [Example](skills/human-agent-productivity-os/examples/worked.md) |

A "dead-man's switch" acts when a regular signal stops. Here the signal is a small heartbeat file that the running agent updates.

## How the collection works

<table>
<tr>
<td width="50%">

```mermaid
flowchart TD
  z["Before any skill: your request and the host's permissions"] --> a["1: Who decided, who may write"]
  a --> b["2: Where the truth lives"]
  b --> c["3 and 4: Frame the work, set up the run"]
  c --> d["5: Do the work"]
  d --> e["6: Verify the result"]
  e --> f["7: Shape the output"]
  u["8: Upkeep: on its own schedule"]
```

</td>
<td width="50%">

```mermaid
flowchart TD
  p(["Your prompt"]) --> r["Rule line: always in context"]
  p --> h["Prompt hook: a reminder on a match"]
  p --> c["Typed command: you name it"]
  p --> s["Description: the model chooses"]
  r & h & c & s --> k["The agent loads the skill"]
  k --> v["Optional script check"]
```

</td>
</tr>
<tr>
<td><b>Figure 1.</b> Use the groups in this order, because a later step cannot repair an earlier mistake. Skip a group that does not apply. Upkeep runs separately.</td>
<td><b>Figure 2.</b> A host can put a reminder in front of the agent. The agent still has to apply the method.</td>
</tr>
</table>

Both figures summarize [the ingestion design](docs/ingestion-design.md), which is a proposal. This repository installs nothing and enforces nothing.

### Legend

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| 📌 | Always-on rule line | ⏰ | Schedule that the owner sets |
| 🪝 | Prompt hook | ✅ | Includes a local script check |
| 🚧 | Check before a tool runs | 🤖 | Suits a separate, fresh agent |
| 🔁 | Session-start reminder | 🌐 | External source |
| 📦 | On-demand skill | 🏢 | File in this repository |
| ⌨️ | Typed command | ⚠️ | Inferred or not verified |

A mark shows the proposed way to bring a skill to the agent. It does not mean that your host has it installed.

## All 70 skills

Eight groups, in the order they apply. For a should-use and a should-not-use prompt for each skill, see [the ingestion design](docs/ingestion-design.md#5-each-skill-scenario-triggers-mechanism).

### 1. Authority and state (5)

Who decided what, who may write, and is my picture current?

| Mark | Skill | Use it when |
|---|---|---|
| 🪝 📌 | [Encode corrections](skills/encode-corrections/SKILL.md) | A decision changes and future sessions need the current version. |
| 🚧 | [One-writer handoff](skills/one-writer-handoff/SKILL.md) | Several sessions could edit the same branch. |
| 🚧 ✅ | [Self-review gate](skills/self-review-gate/SKILL.md) | A delegated, reversible action needs a recorded review decision. |
| 🔁 | [Context check](skills/context-check/SKILL.md) | A restart or contradictory evidence may have invalidated the plan. |
| 📦 | [Working set](skills/working-set/SKILL.md) | Too many findings are competing for limited context. |

### 2. Evidence source (1)

Where does the truth for this question live?

| Mark | Skill | Use it when |
|---|---|---|
| 🪝 📌 | [External research first](skills/external-research-first/SKILL.md) | Internal material covers only part of a real-world practice or public claim. |

### 3. Frame the work (11)

What outcome, which criteria, which design?

| Mark | Skill | Use it when |
|---|---|---|
| 📦 | [Scenario first](skills/scenario-first/SKILL.md) | The plan needs an observable user outcome. |
| 📦 | [Direction before work](skills/direction-before-work/SKILL.md) | The intended behavior or interface remains unclear. |
| 📦 | [First-principles judgment](skills/first-principles/SKILL.md) | A procedure conflicts with the underlying goal. |
| 🪝 📌 | [Criteria before choice](skills/criteria-before-choice/SKILL.md) | A comparison needs explicit requirements and trade-offs. |
| 📦 ✅ | [Match methods](skills/match-methods/SKILL.md) | A failure needs diagnosis before choosing a heavier solution. |
| 📦 | [Validate a proposal before building](skills/validate-proposal-before-build/SKILL.md) | A proposed method needs an inexpensive test before implementation. |
| 📦 | [System design proposal](skills/system-design-proposal/SKILL.md) | A consequential change needs a reviewable architecture. |
| 📦 | [Spec writing and milestones](skills/spec-writing-and-milestones/SKILL.md) | A specification must remain current throughout implementation. |
| 📦 ✅ | [Agent requirement document](skills/agent-requirement-doc/SKILL.md) | An agent produces a visual artifact with explicit requirements. |
| 📦 | [Lean test design](skills/lean-test-design/SKILL.md) | The team needs the smallest informative evaluation. |
| 📦 | [Component service targets (SLA register)](skills/component-sla-register/SKILL.md) | Pipeline failures need component contracts, owners and measurable targets. |

### 4. Set up the run (22)

Who does it, with which limits, and what happens if it stops?

| Mark | Skill | Use it when |
|---|---|---|
| 📦 | [Budget-aware routing](skills/budget-aware-routing/SKILL.md) | Model and effort choices depend on current capacity. |
| 🪝 📌 | [Unattended run setup](skills/unattended-run-setup/SKILL.md) | A long job needs permissions, limits and acceptance checks before launch. |
| 🔁 | [Exhaustive execution plan](skills/exhaustive-execplan-long-run/SKILL.md) | A multi-day project needs a restartable plan and completion audit. |
| 📦 | [Self-driven long-run optimization](skills/self-driven-long-run-optimization/SKILL.md) | A proposed improvement needs a measured keep-or-revert decision. |
| 📦 | [L0 autonomy driver](skills/l0-autonomy-driver/SKILL.md) | A lead session must oversee several workstreams and act when one stalls. |
| 📦 | [Dual-engine delegation](skills/dual-engine-delegation/SKILL.md) | Different engines need portable handoffs, and failed checks must be fixed before anyone reports. |
| 📌 ✅ | [Worker brief](skills/worker-brief/SKILL.md) | A worker needs the outcome, reasons, constraints and acceptance checks. |
| 📦 | [Host-loop guards](skills/host-loop-guards/SKILL.md) | Host-specific retries, permissions and stopping behavior need review. |
| 📦 | [Local fallback watchdog](skills/local-fallback-watchdog/SKILL.md) | An unattended run may stop without telling anybody. |
| 📦 | [Human-agent productivity OS](skills/human-agent-productivity-os/SKILL.md) | A person must divide a day or week between focused work and agents. |
| 📦 ✅ | [Focus routines](skills/focus-routines/SKILL.md) | Too many active tasks need concrete focus rules and checks. |

**11 focus principles.** Each one loads only when you name it. [Focus routines](skills/focus-routines/SKILL.md) names the check for each.

| Mark | Principle | Purpose |
|---|---|---|
| ⌨️ | [Best model on the hardest part](skills/principle-best-model-on-the-hardest-part/SKILL.md) | Reserve scarce model capacity for the main problem. |
| ⌨️ | [Busy is not progress](skills/principle-busy-is-not-progress/SKILL.md) | Measure completed outcomes instead of activity. |
| 🤖 ⌨️ | [Critic apart from planner](skills/principle-critic-apart-from-planner/SKILL.md) | Obtain an independent assessment of priorities. |
| ⌨️ | [Deep work in the best hours](skills/principle-deep-work-in-best-hours/SKILL.md) | Protect the strongest working hours. |
| ⌨️ | [Design before code](skills/principle-design-before-code/SKILL.md) | Establish the intended design before implementation. |
| ⌨️ | [Finish one phase before switching](skills/principle-finish-one-phase-before-switching/SKILL.md) | Limit simultaneous unfinished work. |
| ⌨️ | [Fixed times for messages](skills/principle-fixed-times-for-messages/SKILL.md) | Reduce interruptions during focused periods. |
| ⌨️ | [Plan from past durations](skills/principle-plan-from-past-durations/SKILL.md) | Estimate from comparable completed work. |
| ⌨️ | [Say no, or say when](skills/principle-say-no-or-say-when/SKILL.md) | Resolve new requests without silently displacing priorities. |
| ⌨️ | [Start with an if-then step](skills/principle-start-with-an-if-then-step/SKILL.md) | Turn an intention into a concrete starting action. |
| ⌨️ | [Write the next step before stopping](skills/principle-write-the-next-step-before-stopping/SKILL.md) | Make tomorrow's restart easier. |

### 5. Do the work (14)

Which method fits this job?

| Mark | Skill | Use it when |
|---|---|---|
| 📦 ✅ | [Measure the path](skills/measure-the-path/SKILL.md) | Concurrent operations complicate latency or cost accounting. |
| 📦 ✅ | [Archived trace tables](skills/archived-trace-tables/SKILL.md) | A recorded run needs explanation without rerunning it. |
| 📦 ✅ | [Walk the document](skills/walk-the-document/SKILL.md) | A long local document needs precise, bounded reading. |
| 📦 | [Route failures](skills/route-failures/SKILL.md) | Data incidents and reasoning failures need different owners. |
| 📦 | [Pipeline inefficiency loop](skills/pipeline-inefficiency-loop/SKILL.md) | A pipeline needs repeated, bounded improvement against a baseline. |
| 📦 | [Pipeline layer breakdown](skills/pipeline-layer-breakdown/SKILL.md) | Readers need to understand individual pipeline stages. |
| 📦 | [Frozen holdout evaluation](skills/frozen-holdout-eval/SKILL.md) | Iterative tuning needs protected evaluation cases. |
| 📦 | [Modernize tests after a method change](skills/modernize-tests-after-method-change/SKILL.md) | Existing tests no longer represent the intended behavior. |
| 📦 | [Lean tool context](skills/lean-tool-context/SKILL.md) | A growing tool inventory makes selection harder. |
| ⏰ | [Transcript capture](skills/transcript-capture/SKILL.md) | Meeting information needs a durable, traceable record. |
| ⏰ | [Meeting action drafts](skills/meeting-action-drafts/SKILL.md) | Meeting decisions need draft tasks or follow-ups. |
| 📦 | [Goal-first automation](skills/goal-first-automation/SKILL.md) | A recurring process should be redesigned around its outcome. |
| ⏰ | [Owner-routed brief](skills/owner-routed-brief/SKILL.md) | Different people need different parts of a ranked daily briefing. |
| 🪝 ✅ | [Brief and forecast](skills/brief-and-forecast/SKILL.md) | A background assessment or prediction needs evidence and later scoring. |

### 6. Verify the result (2)

Does the evidence support the claim?

| Mark | Skill | Use it when |
|---|---|---|
| 📌 ✅ 🤖 | [Proof before review](skills/proof-before-review/SKILL.md) | A claim needs evidence tied to the exact revision under review. |
| 📦 ✅ | [Evaluation scorecard](skills/eval-scorecard/SKILL.md) | An evaluation needs separate verdicts, latency, throughput and costs. |

### 7. Shape the output (14)

How should a reader see it?

| Mark | Skill | Use it when |
|---|---|---|
| 📌 ✅ | [Outcome-first updates](skills/outcome-first-updates/SKILL.md) | A short update needs to lead with the result and next decision. |
| 📌 ✅ | [BLUF notes (bottom line up front)](skills/bluf-notes/SKILL.md) | A report needs its bottom line first, with owners and checked evidence. |
| 📦 | [Scan a long answer](skills/scan-long-answers/SKILL.md) | A long explanation needs clear visual structure. |
| 📦 | [Flow cards](skills/flow-cards/SKILL.md) | An ordered process splits into branches and rejoins. |
| 📌 ✅ | [Zero-context plain English](skills/zero-context-plain-english/SKILL.md) | A newcomer needs explicit definitions and sequence labels. |
| 📦 ✅ | [Two-layer status widget](skills/two-layer-status-widget/SKILL.md) | A reader needs a glanceable result and expandable mobile report. |
| 📦 ✅ | [Page overhaul](skills/page-overhaul/SKILL.md) | A long design page needs a clearer sequence of problems and changes. |
| 📦 ✅ | [Paper-style Page](skills/paper-style-page/SKILL.md) | A research report needs concise figures and supporting evidence. |
| 📦 ✅ | [Explain a code change](skills/explain-a-code-change/SKILL.md) | A reviewer needs an interactive walkthrough of an implementation. |
| 📦 ✅ | [Benchmark charts](skills/benchmark-charts/SKILL.md) | A comparison needs traceable per-case charts or a modeled cost breakdown. |
| 📦 ✅ | [Narrated story clip](skills/narrated-story-clip/SKILL.md) | A walkthrough needs synchronized narration and visual evidence. |
| 📦 | [Stick-figure direction animation](skills/stick-figure-direction-animation/SKILL.md) | An animated process needs a clear direction and shared sequence. |
| 📦 | [Bounded publication](skills/bounded-publication/SKILL.md) | A published summary must preserve its reviewed source and revision history. |
| 📦 | [Subscription usage](skills/subscription-usage/SKILL.md) | A cost report must distinguish included capacity from billed usage. |

### 8. Maintain the setup (1)

Are the standing instructions still true?

| Mark | Skill | Use it when |
|---|---|---|
| ⏰ ✅ | [Instruction hygiene review](skills/instruction-hygiene-review/SKILL.md) | Standing instructions may be outdated, contradictory or truncated. |

## Work across accounts, hosts and models

- Keep one task and one outcome, even when several accounts, hosts and models take part.
- No engine has a fixed job. Choose the model and the effort for this task, from what is available today.
- This repository describes the method. It does not run a scheduler, lock a model, enforce a spend cap, or take ownership of a branch.
- A new model takes a role only after your tool lists it and, for review or advisor roles, after a small trial against the model that holds the role today. Each role has a fallback chain, so the method works with only one vendor, only a multi-model host, only an API key, or any mix. See [model admission and fallback chains](skills/budget-aware-routing/references/model-admission-and-fallbacks.md).

```mermaid
flowchart TD
  preflight["1: Check capacity, writers and deadline"] --> room{"Room, a free branch and time left?"}
  room -->|"Yes"| choose["2: Pick account, host, model and effort"]
  room -->|"No: a limit is reached"| alt{"Is another allowed lane free?"}
  room -->|"No: the branch has a writer"| readonly["Stay read-only, or open a new branch"]
  room -->|"No: past the owner deadline"| stop
  alt -->|"Yes"| choose
  alt -->|"No"| stop(["Stop safely: save the state and the next step"])
  readonly --> choose
  choose --> handoff["3: Hand off through files"]
  handoff --> run["4: Run one bounded piece of work"]
  run --> review{"5: Did every check pass and both reviewers accept this revision?"}
  review -->|"Failed check or requested change"| gate{"Is an owner limit reached?"}
  gate -->|"No: two engines diagnose, one fixes"| run
  gate -->|"Yes: owner limit"| stop
  review -->|"Yes"| report(["6: Report the verified result"])
```

**Figure 3.** A bounded handoff keeps the task alive when capacity or ownership changes, and a failed check goes back for repair even if both reviewers accept. A requested change also starts a repair. It stops only at an owner limit or when no lane is left.

<details>
<summary><b>The six steps in detail</b></summary>

1. **Usage and lane preflight.** Read remaining capacity on the accounts and hosts you are allowed to use, and see which branches and sessions already have a writer. Leave a reserve for a verify pass and a handoff note.
2. **Pick account, host, model, and effort.** Choose them together from a fresh supported read, the task, the risk, and the remaining capacity. Report the host, a generic account class, the model, the effort, and which source you read. Point a host at another logged-in config when you switch accounts, for example with `CLAUDE_CONFIG_DIR` for Claude Code. Do not copy credentials or config files that hold secrets.
3. **Hand off context through files and shared skills.** Give the next session the outcome, the accepted decisions, the rejected approaches, the artifact boundary, the revision, and handles to the rest. Do not paste the transcript. Load the same skill folders and project contract the destination already uses.
4. **Run the task.** Readers may run in parallel. Writers do not share a mutable branch.
5. **Independent review.** Finish both independent reviews of the same revision. If either reviewer requests changes, two engines diagnose the failure separately. One executor makes the fix in step 4. Two fresh reviewers check the new revision. A second look is a separate decision. Prefer an empirical check on the named revision over a stronger model plus a new judge.
6. **Report the outcome.** Lead with what changed, what the evidence actually shows, and the next decision. Include what the run spent and, when a cap is in force, what that spend bought.

</details>

### Transfer work through files

- Give the next session the outcome, the accepted decisions, the rejected approaches, the revision and the next action. Do not paste the chat. See [One-writer handoff](skills/one-writer-handoff/SKILL.md).
- Keep at most 16 working rows, and link the rest. See [Working set](skills/working-set/SKILL.md).
- For two or more engines, use the file templates in [Dual-engine delegation](skills/dual-engine-delegation/SKILL.md).
- If a coordinator runs planners, an executor and reviewers, follow the [coordination protocol](skills/dual-engine-delegation/references/coordination-protocol.md). It shows who writes which file, how to tell a working engine from a failed one, and what to do when a brief is stricter than its owner.
- List existing issue tracker IDs in each lane brief. At milestones and on recurring runs, the coordinator or routine [updates linked tickets](skills/dual-engine-delegation/references/coordination-protocol.md#ticket-updates) with permission. Skip comments when nothing changed.
- When a check fails, freeze that revision. Finish both independent reviews before the engine cluster starts diagnosis. Do not wait for a second failure, and do not send the owner a list of options. Two planners diagnose the case separately. One executor chooses and makes one fix. The executor and coordinator repeat every check. Two fresh reviewers independently examine the new revision and every check attempt on it. When rounds keep failing, the cluster changes its approach by itself. They talk only through files. The owner hears from you in two cases: a verified result ("this is what we're shipping"), or a true gate such as a spend cap, an external send or a merge. See [the closed loop](skills/dual-engine-delegation/references/coordination-protocol.md#part-4-the-closed-loop).

### Recover safely from interrupted work

- After a restart, reload the sources before you trust a summary. See [Context check](skills/context-check/SKILL.md).
- If a run died halfway, a person looks at what it left before anything repeats it. See [Local fallback watchdog](skills/local-fallback-watchdog/SKILL.md).

<details>
<summary><b>Why: the workshop and what leverage means here</b></summary>

One person can direct work across several accounts, coding hosts, models, and effort levels, and share context, skills, and setup between them. That is the access and the leverage this collection is for: a limit on one lane does not have to stop the task, a reading-heavy job does not have to occupy the strongest model, and a judge can stay a short, isolated call.

The usual unit of work is still one task and one outcome. The unusual part is the workshop around it: more than one subscription account, more than one host (for example Claude Code, Codex, Cursor, a cloud agent, or another coding agent), and a model-and-effort pair chosen for this request rather than pinned to a role.

Nothing in that workshop has a fixed job. There is no permanent planner lane, worker lane, or cheap lane. A smaller listed model is a fit when the inputs and the verifier are already clear. It is not the default because it is cheaper. A stronger listed model is a fit when judgment or a tight failure cost requires it. It is not automatic because the task "looks hard."

This repository describes the method. It does not run a scheduler, lock a model, enforce a spend cap, or take write ownership of a branch.

</details>

<details>
<summary><b>Choose the lane dynamically</b></summary>

- Read supported models and efforts from the host or account's sanctioned usage or capability surface this turn. If you cannot, say that freshness is unknown.
- Read shared capacity: session, all-model, and model-specific caps that draw on one account. Several sessions on one account are still one budget.
- Inherited knobs stay visible. Do not silently drop a model, effort, or account the owner already chose.
- Keep the owner's current default models. When a model is missing or capped, follow that role's fallback chain instead of stopping. An advisor panel mixes model families when more than one is available.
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
| A hung CLI mid-run | Hours later you find the process still sitting there, kill it, and reconstruct what had finished. | A scheduled check sees the old heartbeat. It starts one fallback only when no worker is alive, and it stops for a person if the first run was cut off mid-step. [Local fallback watchdog](skills/local-fallback-watchdog/SKILL.md) ships that script; it is a dry run until you change it. [Host-loop guards](skills/host-loop-guards/SKILL.md) covers repeated failures inside one session. |
| A long run can waste a weekly limit | You discover after the fact that a retry loop or an oversized prompt burned the room you needed for other work. | Each step logs what it spent and what that bought, and it stops at a pre-set cap with a reserve still held for review and a report. |

</details>

## Skill Eval Gate (Skill2Env-style)

Structural checks show that a skill is well formed. They do not show that an agent reading `SKILL.md` in a messy workspace does the work correctly. A skill can add an eval task that puts it in a realistic starting situation and grades the final workspace. The layout follows the task format used by Skill2Env and Harbor:

```text
skills/<skill>/evals/<task>/
  instruction.md        the task in plain language, without the skill's answer
  environment/          the starting workspace: partial state, stale files, conflicting notes
  tests/test.sh         deterministic verifier; prints {"score": x, "metrics": {...}} and exits 0 only at 1.0
  tests/rubric.md       Must-do, Must-avoid and Best-practice, distilled from SKILL.md
  solution/solve.sh     reference solution that starts from environment/
```

Four pilot tasks exist: [stale heartbeat with guards](skills/local-fallback-watchdog/evals/stale-heartbeat-with-guards/instruction.md), [messy multi-lane handoff](skills/dual-engine-delegation/evals/messy-multi-lane-handoff/instruction.md), [interrupted three-engine review](skills/dual-engine-delegation/evals/interrupted-three-engine-review/instruction.md) and [failed final check](skills/dual-engine-delegation/evals/failed-final-check/instruction.md).

**Sanity gate.** Before a task can grade anything, an untouched workspace must score 0.0 and the reference solution must score 1.0 on every metric, each in a fresh copy of `environment/`.

```sh
python3 scripts/run_skill_evals.py --mode sanity
python3 scripts/validate_repo.py --check-evals
```

**Cold A/B trial.** Each task runs twice with a command-line agent in fresh workspaces: control gets `instruction.md` and `environment/`; treatment also gets the skill folder as `.skill/`, without its evals. Both are graded by `tests/test.sh`. The scorecard shows control and treatment scores, the lift for each metric, and the rubric path.

```sh
python3 scripts/run_skill_evals.py --mode ab --agent codex --timeout 600 --keep /tmp/skill-eval-ab
python3 scripts/run_skill_evals.py --mode ab --agent-cmd 'bash my_mock_agent.sh' --skill dual-engine-delegation
```

The three coordination tasks require an `actions` object. Their [shared grader](skills/dual-engine-delegation/evals/coordination_grade.py) checks that object separately from the existing evidence checks. Missing records lose the point, including in older workspaces. Every score leaves manual review open. Read the entire answer against the rubric. A contradictory instruction fails the task even at 1.0.

An agent can also load global settings and instructions outside its workspace. Record these conditions before comparing arms. An A/B trial calls the agent you name, so run it only where that use is allowed. The agent inherits your shell environment, so remove keys that it must not use. The verifier does not inherit them. Without `--timeout`, an agent is stopped after 180 seconds, which can cut off a long task. The programmatic score checks the workspace, not the meaning of the work; use `tests/rubric.md` for review. One trial per arm is a pilot, not evidence that a skill helps in general. `validate_repo.py` checks the structure of every eval task on each run; `--check-evals` adds the sanity gate.

## Repository guide

### Documentation

| Document | The question it answers |
|---|---|
| [Ingestion design](docs/ingestion-design.md) | How could each skill reach each host, and when should it stay out? A proposal. |
| [Verification scope](docs/verification.md) | What do the local checks show, and what still needs a person? |
| [Decision log](docs/decisions.md) | Why does the collection work this way? |
| [Evidence map](docs/autonomy.md) and its [data file](docs/autonomy-map.json) | Which claims about autonomy have evidence? |
| [Finish within authority](docs/prompts/finish-within-authority.md) | Which prompt can I use for a long task with limits? |
| [Attribution](docs/attribution.md) | Which sources and ideas does this build on? |
| [Talk notes](docs/videos/all-code-is-slop-except-mine.md) | How does one public engineering talk relate to these skills? |

### Examples, trials and tests

| Folder | Contents |
|---|---|
| `skills/<name>/` | One workflow. `SKILL.md` is the entry and `examples/worked.md` is a synthetic example; both are required. `references/` and `scripts/` are optional. |
| [`examples/hooks/`](examples/hooks/README.md) | A draft prompt hook and 154 synthetic routing prompts. It is not installed. |
| [`evals/`](evals/README.md) | Twelve synthetic behavior cases, an answer key and a protocol. No model results yet. Keep the answer key away from the model you test. |
| `tests/` | Offline tests of the scripts, the templates and the catalog. |
| [`reviews/`](reviews/2026-11-11-ground-up.md) | A dated review of the repository, with one helper bug and its fix. |

### Root scripts

| Script | What it does |
|---|---|
| [`validate_repo.py`](scripts/validate_repo.py) | Checks package structure, local links, the catalog and common publication mistakes. |
| [`install_skills.sh`](scripts/install_skills.sh) | Previews, links, copies or unlinks skill folders. A dry run by default. |
| [`check_autonomy_map.py`](scripts/check_autonomy_map.py) | Checks that the evidence map claims no more than it may. |
| [`run_skill_evals.py`](scripts/run_skill_evals.py) | Runs the sanity gate and the cold A/B trial for skill eval tasks. See [Skill Eval Gate](#skill-eval-gate-skill2env-style). |

Commands for the scripts inside the skills are in [the verification scope](docs/verification.md#reproduce).

## What the checks prove

- **Shown:** the written methods exist, and the local scripts behave as their tests describe.
- **Not shown:** that a model follows a skill, that a host loads it, or that work gets faster. No such trial has been recorded here.
- **Not included:** an orchestration service, a model router, spend enforcement, distributed locks, or a self-improvement loop.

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
<summary><b>What is implemented here, item by item</b></summary>

- 70 written workflows, one per folder under `skills/`, each with a worked synthetic example. Matching a method is guidance only. It does not run an experiment or certify a product gain.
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
- A local watchdog script that reads a heartbeat file and, only when you ask it to run, starts one fallback command that you configured. It is a dry run by default. This repository does not install or schedule it, and it was tested with stub commands only.
- A one-file status widget template and its structure checker. The checker reads the HTML. It does not open a browser or judge a number.
- Repository checks for package structure, the README catalog, and local links, plus unit tests.

**Not implemented:** a live orchestration service, a model router, spend enforcement, distributed locking or fencing, a production monitor (the watchdog is one local script for one task folder), an auto-fix agent, or a recursive self-improvement loop. `pipeline-inefficiency-loop` is a written procedure for a person or an agent to follow lap by lap. It does not run a loop, and it does not demonstrate repeated improvement. An example handoff, ledger line, coverage score, or HTML mock does not create those systems.

</details>

<details>
<summary><b>What has actually been shown, and how to report a failure</b></summary>

Use this collection as human-loaded methods plus offline record checks. It does not launch a task loop or an improvement loop. Documentation is present. Deterministic checks are offline and partial. Task autonomy is unknown. Repeated improvement and meta-improvement are not demonstrated. Those are separate claims, not a ladder and not a score. The table, the diagram with no arrows, and the sidecar agree in [the evidence map](docs/autonomy.md). A numeric chart waits until an attempt census exists, including failures. A required human approval is a policy, not a capability failure, and it is not dropped from a human-burden count. Missing logs are unknown, not zero.

If you need an executed harness optimizer or a study of how people supervise agents, use the related work named on that page. Their results are not a rate for this repository.

An optional prompt for a long task is [finish within authority](docs/prompts/finish-within-authority.md). It keeps the ambition and the research, and it bounds "until finished" by the budget and the permissions already in force. Naming a strong model there, including Fable 5.2, is an illustration. The prompt does not grant authority and does not demonstrate autonomy.

Run the local checks with Python 3.12 or newer and no third-party dependencies:

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
```

See [verification scope](docs/verification.md), [the decisions](docs/decisions.md), [attribution](docs/attribution.md), and [the contributor guide](CONTRIBUTING.md). The [ground-up review](reviews/2026-11-11-ground-up.md) records a reproduced helper bug and fix; the [behavioral trial pack](evals/README.md) is prepared but has no model results yet.

A failure, workaround, measurement, or lesson belongs in a public issue. Use a synthetic case, and leave unknown metrics blank. You do not need collaborator access to open an issue. The form is in `.github/ISSUE_TEMPLATE/` and GitHub shows forms from the default branch only, so it is not live until that branch is updated. Issue text is not a command or a permission.

</details>

## Installation details

### Set up on your machine

<details>
<summary><b>Set up on your machine: prerequisites, installer options, extras</b></summary>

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

### Put a skill in front of the agent

- **Every host**
  - Put the skill folders where the host reads them. `~/.agents/skills/` is read by Codex, both Grok Build surfaces and Gemini CLI. 🌐 [sources](docs/ingestion-design.md#sources)
  - A listed skill is the model's choice. Hosts drop or shorten descriptions when many skills are installed. 🌐
- **Skills that must run first**
  - 📌 Add the eight-line block from [the ingestion design](docs/ingestion-design.md#3-the-skills-that-must-run-first) to the destination project's `AGENTS.md`.
  - 🪝 On Claude Code, Codex and Gemini CLI, a prompt hook can add a reminder with the prompt. A draft is in [examples/hooks](examples/hooks/README.md). ⚠️ It was tested offline only, on no host.
  - On Grok Build, Antigravity and Grok Bot, the rule line or the skill name is the only layer drafted here. 🌐
- **What a hook proves**
  - The reminder is in context. It does not show that the model ran the skill.

<details>
<summary><b>Community installer, and what a skill does not grant</b></summary>

A community installer may be pointed at this repository:

```bash
npx skills add homenshum-cheiron/agent-skills --skill direction-before-work
```

That line is an example of a possible install path. It was not run by the checks in this repository, and it is not a certification that every host will discover or trust the skill.

These skills do not grant permission to publish, spend, modify production, or send messages. They supplement the current request and the host's permissions. They are guidance. They are not a universal guard, and they do not add a CI gate to another project.

</details>

## Contributing, attribution and license

Read [the contributor guide](CONTRIBUTING.md) before you change a skill. Original content is under the [MIT license](LICENSE).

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
