# Skill ingestion design

A skill the model may or may not load cannot be relied on to run first, so each of the 66 skills here gets a place in one order and the lightest host mechanism that puts it in front of the agent at the right moment.

Legend: 🌐 external source (link and quote under [Sources](#sources)) · 🏢 file in this repository · ⚠️ inferred, no source · ✅ ships a script check · 🤖 fits a fresh subagent

## Summary

Status: **proposed**. Nothing here is installed, and no host was run. Last checked 10 Dec 2026.

- **Order.** Nine ranks, 0 to 8: request and permissions, authority and state, evidence source, frame, run setup, method, verify, output shape, upkeep. An earlier rank feeds the next, and a later rank cannot repair an earlier mistake.
- **Mechanism.** 36 skills stay plain on-demand skills. 4 get a prompt hook and a rule line, 1 a prompt hook alone, 4 a rule line alone, 2 a tool-time gate, 2 a session-start reminder, 4 an owner-set schedule, and 11 stay typed commands. 19 also ship a script check.
- **The key problem.** `external-research-first` is rank 2. Three hosts document context injection with the prompt (Claude Code, Codex, Gemini CLI). Grok Build's Terminal UI documents that it discards it. Antigravity can inject before each model call through a different contract, which is not drafted here. Everywhere else the layer is an always-on rule line. A hook puts the reminder in context. It does not show that the model ran the skill.
- **Detection.** Regex in a prompt hook for 5 skills with distinct cue words, tool events for 2, session events for 2, the model's own reading of the description for the rest. A classifier is not recommended yet.
- **Evidence.** The example hook returns the expected route on 24 of 24 synthetic cases. On 118 prompts written for other skills it fired 3 times; 2 of those are judged unnecessary. No model and no host was part of that test.

## Decided and proposed

- **Decided already** 🏢 [decision log](decisions.md): skills guide decisions and are not enforcement; host configuration is a separate layer; this repository installs nothing on its own.
- **Proposed here, for the owner to accept or change:**
  - the rank order and each skill's rank;
  - the mechanism for each skill and the eight-line always-on block;
  - the example hook under [examples/hooks](../examples/hooks/README.md) as a draft to copy by hand;
  - four repository follow-ups listed under [Findings](#findings-in-this-repository).

## The flow

```mermaid
flowchart TD
  entry(["Prompt arrives"]) --> r0{"Rank 0: request, project rules and permissions allow it?"}
  r0 -->|"no"| ask(["Stop and ask the owner"])
  r0 -->|"yes"| classify["Classify the prompt"]
  classify --> hook["Prompt hook: regex routes"]
  classify --> rule["Always-on rule lines"]
  classify --> desc["Skill descriptions: the agent decides"]
  classify --> cmd["Typed command"]
  hook & rule & desc & cmd --> g1{"Rank 1: authority and state clear?"}
  g1 -->|"needs the owner, or a second writer"| ask
  g1 -->|"clear"| g2{"Rank 2: can only the internal system answer?"}
  g2 -->|"no, or unsure"| web["external-research-first: web, then internal, labelled"]
  g2 -->|"yes"| g3
  web --> g3{"Rank 3: outcome, criteria or design unclear?"}
  g3 -->|"yes"| frame["Frame skills"]
  g3 -->|"short obvious edit"| g5
  frame --> g4{"Rank 4: long, paid or delegated?"}
  g4 -->|"yes"| setup["Run-setup skills"]
  g4 -->|"no"| g5
  setup --> g5["Rank 5: one method skill does the work"]
  g5 --> tool{"Tool-time gate on merge, push and similar"}
  tool -->|"deny or ask"| ask
  tool -->|"allow"| g6{"Rank 6: script checks and a fresh reviewer pass?"}
  g6 -->|"fail"| g5
  g6 -->|"pass"| g7["Rank 7: shape the output"]
  g7 --> lint{"Output check, where a script exists"}
  lint -->|"fail"| g7
  lint -->|"pass"| done(["Done: report with labels and limits"])
```

**Figure 1.** Every prompt passes the same gates in rank order, and three of them can stop the work.

```mermaid
flowchart TD
  p(["'How do hospital pharmacies double-check infusions in practice?'"]) --> h{"Does the host inject context at prompt time?"}
  h -->|"yes"| inj["Hook matches 'in practice' and adds the reminder"]
  h -->|"no"| line["Always-on line names the trigger"]
  inj & line --> sk["Agent loads external-research-first"]
  sk --> w["Web pass, several phrasings"]
  w --> i["Then the internal pass on the same question"]
  i --> m["Merge with labels"]
  m --> v{"Proposed after-check: labels and a link present?"}
  v -->|"no"| sk
  v -->|"yes"| d(["Answer"])
```

**Figure 2.** For an outside question, the hook or the rule line gets the skill loaded; only the after-check would show that it ran.

Rank 8 (upkeep) runs on a clock or an event, outside this flow. The after-check in Figure 2 is proposed and not built.

## 1. Precedence order

0. **Request, project rules and host permissions.** Not a skill. Every skill supplements them and none overrides them. 🏢 [README](../README.md)
1. **Authority and state.** Who decided what, who may write, and is my picture current? A wrong owner fact or a second writer spoils every later step, and no later step can detect it.
2. **Evidence source.** Where does the truth for this question live? The first source read anchors the answer, so the choice of source comes before any framing. 🏢 [External research first](../skills/external-research-first/SKILL.md)
3. **Frame.** What outcome, which criteria, which design? A frame built before the evidence is a guess.
4. **Run setup.** Which model, budget, brief and stop rules? These only make sense once the frame says what done means.
5. **Do the work.** Method skills are peers. The agent picks one by task.
6. **Verify.** Checks run on the finished artifact, so they follow the work and precede any report.
7. **Shape the output.** Format last. A well-shaped report of unverified work is the costly failure.
8. **Upkeep.** Scheduled review of the standing instructions, outside any single task.

Rules that settle a tie:

- An earlier rank can stop the work. A later rank never cancels an earlier one.
- A rank with no matching skill is skipped. A short obvious edit skips ranks 2 to 4. 🏢 [Direction before work](../skills/direction-before-work/SKILL.md)
- Inside one rank, a deterministic trigger (a tool event, a typed command) wins over a judged one.
- Two skills fire twice: `context-check` at the start and again before completion, and `self-review-gate` when the delegation is given and again at the action.
- ⚠️ The rank order is this design's judgment. No file in the repository states it, and no trial compared it with another order.

## 2. Mechanisms and what each one guarantees

| Mechanism | What it guarantees | What it costs | Use it for |
|---|---|---|---|
| 📌 Always-on rule line | The line is in context every session | Context on every turn; long files lower adherence 🌐 C12 | A trigger that must never be missed, in one line |
| 🪝 Prompt hook | The reminder is in context on matching prompts | One local process per prompt; a draft to maintain | Skills that must run first and have clear cue words |
| 🚧 Tool-time gate | A matching command is denied or asked about | A hook on every tool call | Actions: merge, push, send |
| 🔁 Session-start reminder | Text is present after start, resume or compaction | Small, once per session | State skills |
| 📦 On-demand skill | Only that the name is listed | Nothing until loaded | Most method and format skills |
| ⌨️ Typed command | Loads only when named | A person must remember it | The eleven focus principles |
| ✅ Script check | An exit code on a finished artifact | A run at the end; a rework lap on failure | Output with a checkable shape |
| 🤖 Fresh subagent | A reader that did not write the work | A second context | Review and critique |
| ⏰ Owner-set schedule | Runs on a clock or event | Usage on every run | Weekly and after-meeting work |

None of these is enforcement by this repository. Each is a host feature that the host's owner configures. 🏢 [AGENTS.md](../AGENTS.md)

### Host mapping, by mechanism

| Mechanism | Claude Code | Codex | Grok Build (Agents Window / Terminal UI) | Antigravity (and Gemini CLI) | Grok Bot |
|---|---|---|---|---|---|
| Always-on file | `CLAUDE.md`, which can import `AGENTS.md` 🌐 C12 C13 | `AGENTS.md`, 32 KiB combined 🌐 X1 | `AGENTS.md` on both; `.mdc` Always Apply / `.grok/rules/*.md` 🌐 G1 G2 | `AGENTS.md` or `GEMINI.md`, 20,000-token budget 🌐 A1 | No rule found 🌐 B3 |
| On-demand skill | Listed by description; budget 1% of context 🌐 C8 C9 | Implicit by description; may be shortened 🌐 X2 | Agent decides from the list 🌐 G7 | Listed every turn; largest evicted first 🌐 A2 | Asked for by name 🌐 B1 |
| Command only | `disable-model-invocation: true` 🌐 C10 | `allow_implicit_invocation: false` in `agents/openai.yaml` 🌐 X3 | `disable-model-invocation` 🌐 G6 | `/<skill-name>` exists; no off switch found ⚠️ A2 | By name is the default 🌐 B1 |
| Prompt-time injection | `UserPromptSubmit` `additionalContext` 🌐 C1 C2 | `UserPromptSubmit` `additionalContext` 🌐 X5 | Terminal UI: an allowing hook's output is discarded 🌐 G8. Agents Window: no context field found ⚠️ G5 | Antigravity: `PreInvocation` `injectSteps` before every model call; the text persists; not drafted 🌐 A3. Gemini CLI: `BeforeAgent` 🌐 M1 | No rule found 🌐 B3 |
| Tool-time gate | `PreToolUse` 🌐 C4 | `PreToolUse` 🌐 X5 | `PreToolUse`; fails open unless `failClosed` 🌐 G4 | `PreToolUse` `decision` 🌐 A3 | Approval rule written in the skill 🌐 B1 |
| Session-start text | `SessionStart` `additionalContext` 🌐 C5 | `SessionStart`, 2,500-token default 🌐 X6 | Window: `additional_context`, fire-and-forget 🌐 G5. Terminal: stdout ignored 🌐 G8 | `SessionStart` `injectSteps` 🌐 A3 | No rule found 🌐 B3 |
| End-of-turn check | `Stop` can continue the turn 🌐 C4 | `Stop` `decision: "block"` continues 🌐 X5 | Terminal UI: `Stop` can block the stop 🌐 G8 | `Stop` `decision: "continue"` 🌐 A3 | No rule found 🌐 B3 |
| Subagent | `.claude/agents/`, `skills:` preloads full text 🌐 C14 | `.codex/agents/*.toml`; skills inherit 🌐 X7 | Not read | Not read | Another Bot ⚠️ |
| Schedule | Not read | Not read | Not read | `/schedule` 🌐 A4 | Routine, 5 minutes apart at least 🌐 B1 B2 |

"Not read" means the page was not fetched for this design. It does not mean the host lacks the feature.

⚠️ "cursor-agent" is treated here as the Grok Build Terminal UI. The pages read describe two surfaces under one product and do not use that name.

## 3. The skills that must run first

A user asks a coding agent, inside a hospital software repository: "How do pharmacies double-check high-risk infusions in practice?" The repository wiki has a half page on it. An agent that reads the wiki first reports that half page as the practice.

Why a plain skill does not prevent this:

- The model chooses whether to load a listed skill. 🌐 C8 X2 G7 A2
- With many skills installed, hosts drop or shorten descriptions, which removes the words the model matches on. 🌐 C9 X2 A2
- The 66 descriptions here total 15,073 characters (mean 228), measured from the frontmatter. ⚠️ At about four characters per token that is near 3,800 tokens, above 1% of a 200,000-token window. Whether a host drops any of them was not tested.

The proposed stack for `external-research-first`, strongest layer first:

1. **Prompt hook** where the host injects context: Claude Code, Codex, Gemini CLI. The [example hook](../examples/hooks/route_prompt.py) fires on an outside cue, and on any open question with no internal anchor. The skill itself says unsure counts as yes. 🏢
2. **One always-on line** on every host. It is the only drafted layer on Grok Build and Antigravity. On Grok Bot the equivalent is the skill body or a routine instruction.
3. **The skill**, loaded by the model after the reminder or the line.
4. **Proposed after-check**: a `Stop`-type hook or a script that looks for a 🌐 label with a link when the hook fired. Not built. It costs one more turn on failure and needs a loop guard.

What stays true after all four: the reminder being in context is certain on the three hosts, the model following it is not.

<details>
<summary><b>Proposed always-on block</b>: eight lines for a destination project's <code>AGENTS.md</code></summary>

```markdown
## Skill order
1. An owner decision, correction, rename or cap: record it first (`encode-corrections`).
2. A branch someone else may be writing: check the writer before you edit (`one-writer-handoff`).
3. A question about a real-world process, an outside practice, or anything internal
   material covers only partly: run `external-research-first` before anything else.
   Unsure counts as yes. Skip it only when just the internal system can answer.
4. After a handoff, restart or compaction: reload the sources (`context-check`).
5. A choice between tools, models or designs: criteria before options (`criteria-before-choice`).
6. A job nobody will watch: `unattended-run-setup` before launch.
7. Before asking for review: `proof-before-review` on the named revision.
   A delegated reversible action: `self-review-gate`.
8. Anything a person will read: `outcome-first-updates`. A pull-request body or an owner
   report: `bluf-notes`. A brief for a worker: `worker-brief`.
```

- It is a proposal. This repository's own `AGENTS.md` is unchanged. It already names `bluf-notes` and `worker-brief`. 🏢 [AGENTS.md](../AGENTS.md)
- Keep it short. Hosts cap or budget always-on text. 🌐 C12 X1 A1 G1
- One file reaches most hosts: `AGENTS.md` is read by Codex, both Grok Build surfaces and Antigravity, and by Claude Code through an import. 🌐 X1 G1 G2 A1 C13

</details>

<details>
<summary><b>Host limits that change the stack</b></summary>

- **Claude Code.** A hook that reaches its timeout is cancelled and its context is dropped; the prompt still goes through. 🌐 C3
- **Claude Code.** One sentence says repeated identical hook text is skipped. It sits under background hooks. ⚠️ Whether it applies to a normal prompt hook was not tested. The example reminder quotes the matched cue, so its text differs between prompts.
- **Codex.** `matcher` is not used for the prompt event, so the script must do the matching. 🌐 X5
- **Grok Build.** The Terminal UI reads Claude Code hook files, and it discards the output of a prompt hook that allows the prompt. A hook written for injection runs there with no effect on context. 🌐 G4 G8
- **Antigravity.** `PreInvocation` can inject steps before every model call. It reads `lastUserInput`, and injected steps stay in the conversation, so a port needs its own inject-only-on-change logic. Not drafted. 🌐 A3
- **Gemini CLI.** Stdout must be JSON only. The pages read are dated April to June 2026 and carry a banner that the free tier moved to Antigravity CLI. 🌐 M1 M2
- **Grok Bot.** No hook and no instruction file was found. A routine's instruction can name the skill, which makes the order explicit for scheduled work. 🌐 B1 B3
- **Subagents.** A Claude Code subagent can preload a skill's full text, except a skill with `disable-model-invocation`. That rules out preloading the eleven principles. 🌐 C14

</details>

## 4. How a trigger is detected

| Method | False positives | False negatives | Added latency | Cost | Recommended for |
|---|---|---|---|---|---|
| Regex in a prompt hook | A cue word without the scenario. Measured: 3 of 118 other-skill prompts, 2 judged unnecessary | Paraphrase, other languages. Not measured | One local process. One run took 21 ms on one laptop | A reminder of about 40 words per route, only when fired | 5 skills with distinct cues and a costly miss |
| Tool event | A harmless command that matches | The same action through another tool | One process per tool call | None | 2 action skills |
| Session event | Fires on every resume, needed or not | None for the events it covers | Once per session | A few lines | 2 state skills |
| Agent reads the description | A skill with similar words loads | Description dropped or shortened; model does not load 🌐 C9 X2 A2 | None | The listing itself | 36 method and format skills |
| Typed command | None | The person forgets | None | None | 11 principles |
| Small classifier before the prompt | ⚠️ Fewer keyword errors. Not measured | ⚠️ Fewer paraphrase misses. Not measured | One model call per prompt. Claude Code allows up to 30 s by default 🌐 C6 | One model call per prompt | Not yet. See below |
| Check after the answer | A correct answer without the marks | Marks present, content wrong | One script run; one more turn on failure | None unless it fails | The 19 skills that ship a script |

- **Why not a classifier now.** It adds a model call to every prompt, and a shipped script here may not call a provider. 🏢 [AGENTS.md](../AGENTS.md) Claude Code has a prompt-type hook that could do it on the host side. 🌐 C6 Revisit when real prompts show regex misses that matter.
- **Why regex leans toward firing.** A wrong reminder costs a few lines that the agent can dismiss. A missed one costs an answer built on a partial source.
- **Limits of the measurement.** The prompts are synthetic, in English, and written by the author of the patterns. Most other-skill prompts are commands, not questions, so the 3 of 118 figure understates over-firing on real chat. A first version also fired on polite requests such as "Can you fix the typo in the heading?". The pattern now treats those as tasks, and six such prompts are in the cases. The 21 ms is one run, not a distribution.
- **Negative triggers.** Each row below names where a should-not prompt belongs. Adding that as one sentence at the end of a description is the Antigravity documentation's advice for look-alike skills. 🌐 A2 No description was changed in this work.

## 5. Each skill: scenario, triggers, mechanism

The scenarios and prompts are synthetic. Each row gives the pain point as a scenario, one prompt that should load the skill, one that should not with where it belongs, and the recommended mechanism with its detection method. The trade-offs for each method are in section 4.

<details>
<summary><b>Rank 1. Authority and state</b>: 5 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Encode corrections](../skills/encode-corrections/SKILL.md) | The owner changes a cap mid-thread; an hour later the agent quotes the old cap. | “Actually, the cap is now 5 runs a day, not 10.” | “Read the decision log and list the open items.” (none) | 🪝 Prompt hook + rule line + skill. Regex in a prompt hook, then the agent confirms. |
| [One-writer handoff](../skills/one-writer-handoff/SKILL.md) | Two sessions push to one branch and one session's commits vanish. | “Take over the export fix on the branch the other session was using.” | “Create a new branch for this experiment.” (none) | 🚧 Tool-time gate + skill. Tool event: the command about to run. |
| [Self-review gate](../skills/self-review-gate/SKILL.md) | The agent waits hours for an approval the owner already delegated, or merges with no check. | “You may merge it yourself once the checks pass; it is my own repository.” | “Open a draft pull request and wait for my review.” (proof-before-review) | 🚧 Tool-time gate + skill ✅ `check_gate.py`. Tool event: the command about to run. |
| [Context check](../skills/context-check/SKILL.md) | After a restart the agent builds on a summary that the evidence has since contradicted. | “Resume the migration from yesterday's handoff note.” | “Fix the typo in this heading.” (none) | 🔁 Session-start reminder + skill. Session event: resume, restart or compaction. |
| [Working set](../skills/working-set/SKILL.md) | Forty findings pile up in context and the early ones are silently dropped. | “This investigation has forty open findings; keep track as we go.” | “Rename this variable.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |

</details>

<details>
<summary><b>Rank 2. Evidence source</b>: 1 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [External research first](../skills/external-research-first/SKILL.md) | Asked how nurses double-check a dose, the agent reads only the internal wiki and reports a partial procedure as the practice. | “How do hospital pharmacies double-check high-risk infusions in practice?” | “Why does test_export.py fail on this branch?” (none) | 🪝 Prompt hook + rule line + skill. Regex in a prompt hook, then the agent confirms. |

</details>

<details>
<summary><b>Rank 3. Frame</b>: 11 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Scenario first](../skills/scenario-first/SKILL.md) | A plan lists components and nobody can say which user outcome it serves. | “Plan the review of the new export feature.” | “Bump the version number.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Direction before work](../skills/direction-before-work/SKILL.md) | The agent builds a settings screen while its behavior is still undecided, then rebuilds it. | “Build the settings screen; I have not decided how it should behave.” | “Apply this exact diff.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [First-principles judgment](../skills/first-principles/SKILL.md) | A checklist demands 900 reruns after a one-line prompt change. | “The checklist says rerun all 900 cases, but only one prompt changed.” | “Run the checklist as written.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Criteria before choice](../skills/criteria-before-choice/SKILL.md) | A library is picked from a blog post; the deal-breaker surfaces after the migration. | “Which vector database should we use for search?” | “Use Postgres, as already decided; write the migration.” (none) | 🪝 Prompt hook + rule line + skill. Regex in a prompt hook, then the agent confirms. |
| [Match methods](../skills/match-methods/SKILL.md) | Three missed citations are answered with a bigger model, and the misses stay. | “The agent missed three citations; switch to a bigger model.” | “Update the model version string in the config as planned.” (none) | 📦 On-demand skill ✅ `check_report.py`. The agent self-classifies from the description. |
| [Validate a proposal before building it](../skills/validate-proposal-before-build/SKILL.md) | A paper's headline claim becomes a two-week build with no cheap test first. | “This paper says a planner-critic loop doubles accuracy; add it.” | “Implement the approved design in the spec.” (spec-writing-and-milestones) | 📦 On-demand skill. The agent self-classifies from the description. |
| [System design proposal](../skills/system-design-proposal/SKILL.md) | A cross-team service starts as code, and the scope argument happens in review. | “We need a new ingestion service shared by three teams.” | “Fix the null check in the parser.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Spec writing and milestones](../skills/spec-writing-and-milestones/SKILL.md) | A spec is written once and no longer matches the work by milestone three. | “Write the spec for the importer and keep it current as milestones land.” | “Summarize this spec in two lines.” (bluf-notes) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Agent requirement document (ARD)](../skills/agent-requirement-doc/SKILL.md) | An agent that builds a dashboard ships with nobody having written what the page must show. | “Build an agent that produces the weekly dashboard page.” | “Fix the broken link on the dashboard page.” (none) | 📦 On-demand skill ✅ `ard_check.py`. The agent self-classifies from the description. |
| [Lean test design](../skills/lean-test-design/SKILL.md) | Five prompt variants run on all 400 cases, paid, before anyone asks which cases can change. | “Run all five prompt variants on the full 400-case eval.” | “Run the unit tests.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Component SLA register](../skills/component-sla-register/SKILL.md) | Failed rows are blamed on the last component that touched them. | “Half the rows failed; it must be the retriever. Propose a fix.” | “The retriever timed out once; retry it.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |

</details>

<details>
<summary><b>Rank 4. Run setup</b>: 19 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Budget-aware routing](../skills/budget-aware-routing/SKILL.md) | The strongest model reads changelogs all night and the weekly limit is gone by Tuesday. | “Pick the model and effort for this refactor.” | “Use the model already set for this lane.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Unattended run setup](../skills/unattended-run-setup/SKILL.md) | An overnight job stops at 1 a.m. on a question nobody is awake to answer. | “Run the migration overnight while I'm asleep.” | “Run the migration now; I'm watching.” (none) | 🪝 Prompt hook + rule line + skill. Regex in a prompt hook, then the agent confirms. |
| [Exhaustive ExecPlan for long-running work](../skills/exhaustive-execplan-long-run/SKILL.md) | A multi-day task loses its plan at the first compaction. | “This will take several days and spends API budget; keep one plan file.” | “Answer one question about the plan file.” (none) | 🔁 Session-start reminder + skill. Session event: resume, restart or compaction. |
| [Self-driven long-run optimization](../skills/self-driven-long-run-optimization/SKILL.md) | A model swap is adopted on one good run and regresses the next week. | “Over the next days, decide whether swapping the reranker is worth it.” | “Swap the reranker; the decision is made.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [L0 autonomy driver](../skills/l0-autonomy-driver/SKILL.md) | Several lanes or pull-request stacks run in parallel, stall when nobody nudges them, and the owner becomes the bottleneck. | “Drive the docs refresh and the export-tool fix end to end and keep both lanes moving until done.” | “Fix the failing unit test in the exporter.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Worker brief](../skills/worker-brief/SKILL.md) | A worker gets a list of steps, follows them, and misses the outcome. | “Hand the log cleanup to a subagent.” | “Do the log cleanup yourself.” (none) | 📌 Rule line + skill ✅ `lint_brief.py`. Always present; the agent self-classifies. |
| [Host-loop guards](../skills/host-loop-guards/SKILL.md) | A viral loop checklist is pasted into hooks and the agent retries one failing command all night. | “Set up hooks so the agent stops when the same command fails twice.” | “Explain what a hook is.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Focus routines](../skills/focus-routines/SKILL.md) | Nine threads are open and none is finished. | “I have nine threads open and nothing finished; plan my week.” | “Add one item to the task list.” (none) | 📦 On-demand skill ✅ `focus_check.py`. The agent self-classifies from the description. |
| [Best Model on the Hardest Part](../skills/principle-best-model-on-the-hardest-part/SKILL.md) | The top model tier is spent on side chores during the deep block. | `/principle-best-model-on-the-hardest-part` | “The strongest model is doing side chores during the deep block.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Busy Is Not Progress](../skills/principle-busy-is-not-progress/SKILL.md) | A day is judged by threads touched, not by the one job finished. | `/principle-busy-is-not-progress` | “I touched twelve threads today. Good day.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Critic Apart From Planner](../skills/principle-critic-apart-from-planner/SKILL.md) | One agent plans the day and also judges what matters most. | `/principle-critic-apart-from-planner` | “The same agent planned the day and ranked the work.” (focus-routines) | ⌨️ Typed command only 🤖. Explicit: a person or an index skill names it. |
| [Deep Work in the Best Hours](../skills/principle-deep-work-in-best-hours/SKILL.md) | A meeting lands in the best-energy block. | `/principle-deep-work-in-best-hours` | “Place this meeting somewhere in my day.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Design Before Code](../skills/principle-design-before-code/SKILL.md) | A branch starts with code and the design is written after review asks for it. | `/principle-design-before-code` | “Start coding the new branch right away.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Finish One Phase Before Switching](../skills/principle-finish-one-phase-before-switching/SKILL.md) | A second job opens while the first is half done. | `/principle-finish-one-phase-before-switching` | “Open a second job while the first is unfinished.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Fixed Times for Messages](../skills/principle-fixed-times-for-messages/SKILL.md) | Pings interrupt focused work all day. | `/principle-fixed-times-for-messages` | “Pings keep arriving during focused work.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Plan From Past Durations](../skills/principle-plan-from-past-durations/SKILL.md) | A date is promised from a feeling, not from how long the last similar job took. | `/principle-plan-from-past-durations` | “Promise a date for the importer.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Say No, or Say When](../skills/principle-say-no-or-say-when/SKILL.md) | A new ask is accepted at once and displaces the active phase. | `/principle-say-no-or-say-when` | “A new ask arrived that is not the active phase.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Start With an If-Then Step](../skills/principle-start-with-an-if-then-step/SKILL.md) | A plan's first step is too vague to start. | `/principle-start-with-an-if-then-step` | “Write the first step of tomorrow's plan.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |
| [Write the Next Step Before Stopping](../skills/principle-write-the-next-step-before-stopping/SKILL.md) | Work stops for the day and the next morning starts with re-reading. | `/principle-write-the-next-step-before-stopping` | “I'm stopping for the day with three jobs open.” (focus-routines) | ⌨️ Typed command only. Explicit: a person or an index skill names it. |

</details>

<details>
<summary><b>Rank 5. Do the work</b>: 14 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Measure the path](../skills/measure-the-path/SKILL.md) | Parallel spans are added up and a 12-second request is reported as 40 seconds of work. | “Here are the spans for the slow request; explain where the time went.” | “Add a 40-second timeout.” (none) | 📦 On-demand skill ✅ `summarize_intervals.py`. The agent self-classifies from the description. |
| [Archived trace tables](../skills/archived-trace-tables/SKILL.md) | A failed run is rerun to explain it, and the rerun behaves differently. | “Explain yesterday's failed run from its saved trace; do not rerun it.” | “Rerun the job with tracing on.” (none) | 📦 On-demand skill ✅ `trace_tables.py`. The agent self-classifies from the description. |
| [Walk the document](../skills/walk-the-document/SKILL.md) | A 300-page file is dumped into context to find one clause. | “Find the retention clause in this 300-page export.” | “Search the repository for the word retention.” (none) | 📦 On-demand skill ✅ `docwalk.py`. The agent self-classifies from the description. |
| [Route failures](../skills/route-failures/SKILL.md) | A dropped-rows incident and a wrong-citation bug land on one owner as one ticket. | “The nightly sync dropped rows and the agent also cited the wrong source; split the ownership.” | “Fix this one failing unit test.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Pipeline inefficiency loop](../skills/pipeline-inefficiency-loop/SKILL.md) | A pipeline is reviewed once, five fixes ship together, and nobody knows which one helped. | “Find the waste in the answer pipeline and keep improving it lap by lap.” | “Describe the stages of the answer pipeline.” (pipeline-layer-breakdown) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Pipeline layer breakdown](../skills/pipeline-layer-breakdown/SKILL.md) | A newcomer cannot tell which stage of the pipeline does what. | “Break the answer pipeline into layers for a newcomer.” | “Find the waste in the answer pipeline.” (pipeline-inefficiency-loop) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Frozen holdout eval](../skills/frozen-holdout-eval/SKILL.md) | A prompt is tuned on the same questions that the report then scores. | “I am tuning the retriever prompt against the question set.” | “Run the eval once and report it.” (eval-scorecard) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Modernize tests after a method change](../skills/modernize-tests-after-method-change/SKILL.md) | The matcher moves to embeddings and the tests still assert keyword behavior. | “We replaced the keyword matcher with embeddings; update what the tests assert.” | “Add a test for the new endpoint.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Lean tool context](../skills/lean-tool-context/SKILL.md) | Every gap gets a new tool until the agent picks the wrong one of thirty. | “The agent needs a new tool for date lookup.” | “Call the existing date tool.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Transcript capture](../skills/transcript-capture/SKILL.md) | Meeting notes live only in a chat app that deletes them after its retention window. | “The meeting notes only live in the chat app; keep a copy we control.” | “Summarize this transcript.” (bluf-notes) | ⏰ Owner-set schedule + skill. Clock or event the owner configures. |
| [Meeting action drafts](../skills/meeting-action-drafts/SKILL.md) | A meeting ends and its action items stay in the notes. | “The planning meeting just ended; turn the action items into drafts.” | “Schedule the planning meeting.” (none) | ⏰ Owner-set schedule + skill. Clock or event the owner configures. |
| [Goal-first automation](../skills/goal-first-automation/SKILL.md) | A weekly chore is automated step by step and the automation preserves the waste. | “Automate how I prepare the Monday report.” | “Prepare this Monday's report.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Owner-routed brief](../skills/owner-routed-brief/SKILL.md) | One long digest goes to everyone and each owner hunts for their own items. | “Build today's brief with each owner's cards.” | “List my calendar for today.” (none) | ⏰ Owner-set schedule + skill. Clock or event the owner configures. |
| [Brief and forecast](../skills/brief-and-forecast/SKILL.md) | Asked how likely a vendor is to slip, the agent answers 'probably' with no base rate. | “How likely is the vendor to ship the fix by March?” | “When did the vendor ship the last fix?” (external-research-first) | 🪝 Prompt hook + skill ✅ `forecast_packet.py`. Regex in a prompt hook, then the agent confirms. |

</details>

<details>
<summary><b>Rank 6. Verify</b>: 2 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Proof before review](../skills/proof-before-review/SKILL.md) | A reviewer is told the tests pass, for a commit that is no longer the tip. | “Tests pass; review my pull request.” | “Write the tests for this function.” (none) | 📌 Rule line + skill ✅ `check_packet.py` 🤖. Always present; the agent self-classifies. |
| [Eval scorecard](../skills/eval-scorecard/SKILL.md) | An eval is reported as 82% with unverified cases counted as passes. | “Report the results of last night's eval batch.” | “Design the eval.” (lean-test-design) | 📦 On-demand skill ✅ `scorecard.py`. The agent self-classifies from the description. |

</details>

<details>
<summary><b>Rank 7. Shape the output</b>: 13 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Outcome-first updates](../skills/outcome-first-updates/SKILL.md) | A status opens with activity and the one decision needed sits in paragraph six. | “Write the status update for the team.” | “Write the function docstring.” (none) | 📌 Rule line + skill ✅ `lint_nested_report.py`. Always present; the agent self-classifies. |
| [BLUF notes](../skills/bluf-notes/SKILL.md) | A pull-request body retells the work in order and hides the failure. | “Write the pull-request body for this change.” | “Reply yes to confirm.” (none) | 📌 Rule line + skill ✅ `lint_output_style.py`. Always present; the agent self-classifies. |
| [Scan a long answer](../skills/scan-long-answers/SKILL.md) | A long handoff arrives as one block of prose. | “Format this long handoff so a reader can scan it.” | “Give me a one-line answer.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Flow cards](../skills/flow-cards/SKILL.md) | A release process is explained in paragraphs and the parallel steps are lost. | “Show the release process as steps.” | “Compare two options in a table.” (criteria-before-choice) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Zero-context plain English](../skills/zero-context-plain-english/SKILL.md) | Bare field numbers, acronyms, and unnumbered trees leave readers without prior context guessing what items mean or whether they happen in order. | “Write a plain-English mind map of the onboarding checklist for someone with no background.” | “Run the unit tests and print the exit code.” (none) | 📌 Rule line + skill ✅ `check_zero_context.py`. Always present; the agent self-classifies. |
| [Page overhaul](../skills/page-overhaul/SKILL.md) | A design page grew by accretion and a newcomer cannot follow it. | “Rebuild this long design page so a newcomer can follow it in order.” | “Fix a broken link on the page.” (none) | 📦 On-demand skill ✅ `check_page.py`. The agent self-classifies from the description. |
| [Paper-style Page](../skills/paper-style-page/SKILL.md) | A research Page stacks cards and nobody reaches the finding. | “Build a Page that reports the research results.” | “Give the results as a short chat reply.” (outcome-first-updates) | 📦 On-demand skill ✅ `check_page.py`. The agent self-classifies from the description. |
| [Explain a code change](../skills/explain-a-code-change/SKILL.md) | Reviewers who have not read the diff get a wall of file names. | “Explain this refactor to reviewers who have not read the diff.” | “Review this diff.” (proof-before-review) | 📦 On-demand skill ✅ `check_artifact.py`. The agent self-classifies from the description. |
| [Benchmark charts](../skills/benchmark-charts/SKILL.md) | An A/B result is shown as one average and the per-case losses disappear. | “Chart the A/B eval results on a shareable Page.” | “Print the eval numbers in the terminal.” (eval-scorecard) | 📦 On-demand skill ✅ `check_premium.py`. The agent self-classifies from the description. |
| [Narrated story clip](../skills/narrated-story-clip/SKILL.md) | A demo clip's narration drifts from what the screen shows. | “Make a short narrated clip that walks through the new page.” | “Take one screenshot of the page.” (none) | 📦 On-demand skill ✅ `check_story.py`. The agent self-classifies from the description. |
| [Stick-figure direction animation](../skills/stick-figure-direction-animation/SKILL.md) | An animated pipeline moves everything at once and the viewer cannot tell where to look. | “Animate how a request moves through the pipeline.” | “Draw a static box diagram.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Bounded publication](../skills/bounded-publication/SKILL.md) | A board is refreshed from an unreviewed draft and a rejected finding disappears. | “Refresh the board from the reviewed snapshot.” | “Draft a first summary for my eyes only.” (none) | 📦 On-demand skill. The agent self-classifies from the description. |
| [Subscription usage](../skills/subscription-usage/SKILL.md) | A run is reported as free when part of it drew paid overage. | “Did last night's run cost extra money?” | “Estimate the cost of adding a cache.” (criteria-before-choice) | 📦 On-demand skill. The agent self-classifies from the description. |

</details>

<details>
<summary><b>Rank 8. Upkeep</b>: 1 skills</summary>

| Skill | Scenario and pain point | Should trigger | Should not trigger (goes to) | Mechanism and detection |
|---|---|---|---|---|
| [Instruction hygiene review](../skills/instruction-hygiene-review/SKILL.md) | Two standing files disagree and agents follow whichever loaded last. | “Agents keep following an outdated rule; scan the standing files.” | “Add one rule to the project instructions.” (none) | ⏰ Owner-set schedule + skill ✅ `scan_instructions.py`. Clock or event the owner configures. |

</details>

<details>
<summary><b>Host mapping for each skill</b>: 66 rows</summary>

Cell words follow the mechanism table in section 2. "+ gate" means the skill's own script check, run from a shell. "flag gap" and "flag not found" are explained under Findings.

| Skill | Claude Code | Codex | Grok Build | Antigravity | Grok Bot |
|---|---|---|---|---|---|
| `encode-corrections` | hook + rule + skill | hook + rule + skill | rule + skill | rule + skill (Gemini CLI: hook) | skill by name |
| `one-writer-handoff` | tool hook + skill | tool hook + skill | tool hook + skill | tool hook + skill | skill by name |
| `self-review-gate` | tool hook + skill + gate | tool hook + skill + gate | tool hook + skill + gate | tool hook + skill + gate | skill by name |
| `context-check` | session hook + skill | session hook + skill | rule + skill | session hook + skill | skill by name |
| `working-set` | skill | skill | skill | skill | skill by name |
| `external-research-first` | hook + rule + skill | hook + rule + skill | rule + skill | rule + skill (Gemini CLI: hook) | skill by name |
| `scenario-first` | skill | skill | skill | skill | skill by name |
| `direction-before-work` | skill | skill | skill | skill | skill by name |
| `first-principles` | skill | skill | skill | skill | skill by name |
| `criteria-before-choice` | hook + rule + skill | hook + rule + skill | rule + skill | rule + skill (Gemini CLI: hook) | skill by name |
| `match-methods` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `validate-proposal-before-build` | skill | skill | skill | skill | skill by name |
| `system-design-proposal` | skill | skill | skill | skill | skill by name |
| `spec-writing-and-milestones` | skill | skill | skill | skill | skill by name |
| `agent-requirement-doc` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `lean-test-design` | skill | skill | skill | skill | skill by name |
| `component-sla-register` | skill | skill | skill | skill | skill by name |
| `budget-aware-routing` | skill | skill | skill | skill | skill by name |
| `unattended-run-setup` | hook + rule + skill | hook + rule + skill | rule + skill | rule + skill (Gemini CLI: hook) | skill by name |
| `exhaustive-execplan-long-run` | session hook + skill | session hook + skill | rule + skill | session hook + skill | skill by name |
| `self-driven-long-run-optimization` | skill | skill | skill | skill | skill by name |
| `l0-autonomy-driver` | skill | skill | skill | skill | skill by name |
| `worker-brief` | rule + skill + gate | rule + skill + gate | rule + skill + gate | rule + skill + gate | skill by name |
| `host-loop-guards` | skill | skill | skill | skill | skill by name |
| `focus-routines` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `principle-best-model-on-the-hardest-part` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-busy-is-not-progress` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-critic-apart-from-planner` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-deep-work-in-best-hours` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-design-before-code` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-finish-one-phase-before-switching` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-fixed-times-for-messages` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-plan-from-past-durations` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-say-no-or-say-when` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-start-with-an-if-then-step` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `principle-write-the-next-step-before-stopping` | /name only | $name (flag gap) | /name only | /name (flag not found) | skill by name |
| `measure-the-path` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `archived-trace-tables` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `walk-the-document` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `route-failures` | skill | skill | skill | skill | skill by name |
| `pipeline-inefficiency-loop` | skill | skill | skill | skill | skill by name |
| `pipeline-layer-breakdown` | skill | skill | skill | skill | skill by name |
| `frozen-holdout-eval` | skill | skill | skill | skill | skill by name |
| `modernize-tests-after-method-change` | skill | skill | skill | skill | skill by name |
| `lean-tool-context` | skill | skill | skill | skill | skill by name |
| `transcript-capture` | skill (schedule not read) | skill (schedule not read) | skill (schedule not read) | schedule + skill | routine + skill |
| `meeting-action-drafts` | skill (schedule not read) | skill (schedule not read) | skill (schedule not read) | schedule + skill | routine + skill |
| `goal-first-automation` | skill | skill | skill | skill | skill by name |
| `owner-routed-brief` | skill (schedule not read) | skill (schedule not read) | skill (schedule not read) | schedule + skill | routine + skill |
| `brief-and-forecast` | hook + skill + gate | hook + skill + gate | skill + gate | skill (Gemini CLI: hook) + gate | skill by name |
| `proof-before-review` | rule + skill + gate | rule + skill + gate | rule + skill + gate | rule + skill + gate | skill by name |
| `eval-scorecard` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `outcome-first-updates` | rule + skill + gate | rule + skill + gate | rule + skill + gate | rule + skill + gate | skill by name |
| `bluf-notes` | rule + skill + gate | rule + skill + gate | rule + skill + gate | rule + skill + gate | skill by name |
| `scan-long-answers` | skill | skill | skill | skill | skill by name |
| `flow-cards` | skill | skill | skill | skill | skill by name |
| `zero-context-plain-english` | rule + skill + gate | rule + skill + gate | rule + skill + gate | rule + skill + gate | skill by name |
| `page-overhaul` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `paper-style-page` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `explain-a-code-change` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `benchmark-charts` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `narrated-story-clip` | skill + gate | skill + gate | skill + gate | skill + gate | skill by name |
| `stick-figure-direction-animation` | skill | skill | skill | skill | skill by name |
| `bounded-publication` | skill | skill | skill | skill | skill by name |
| `subscription-usage` | skill | skill | skill | skill | skill by name |
| `instruction-hygiene-review` | skill (schedule not read) + gate | skill (schedule not read) + gate | skill (schedule not read) + gate | schedule + skill + gate | routine + skill |

</details>

## 6. Eval set

All 146 prompts are in 🏢 [routing_cases.json](../examples/hooks/routing_cases.json): a should-trigger and a should-not-trigger prompt for each skill, plus 14 more for the hook routes. They are illustrative and synthetic. The 24 below carry an exact expectation for the hook, checked by 🏢 [the test](../tests/test_example_hooks.py).

<details>
<summary><b>Hook cases</b>: 24 prompts with the expected reminder</summary>

| Prompt | Written for | Expected hook reminder, in order |
|---|---|---|
| “Actually, the cap is now 5 runs a day, not 10.” | `encode-corrections` (trigger) | `encode-corrections` |
| “Read the decision log and list the open items.” | `encode-corrections` (skip) | none |
| “How do hospital pharmacies double-check high-risk infusions in practice?” | `external-research-first` (trigger) | `external-research-first` |
| “Why does test_export.py fail on this branch?” | `external-research-first` (skip) | none |
| “Which vector database should we use for search?” | `criteria-before-choice` (trigger) | `external-research-first`, `criteria-before-choice` |
| “Use Postgres, as already decided; write the migration.” | `criteria-before-choice` (skip) | none |
| “Run the migration overnight while I'm asleep.” | `unattended-run-setup` (trigger) | `unattended-run-setup` |
| “Run the migration now; I'm watching.” | `unattended-run-setup` (skip) | none |
| “How likely is the vendor to ship the fix by March?” | `brief-and-forecast` (trigger) | `external-research-first`, `brief-and-forecast` |
| “When did the vendor ship the last fix?” | `brief-and-forecast` (skip) | `external-research-first` |
| “From now on, call it the intake queue, not the inbox.” | `encode-corrections` (trigger) | `encode-corrections` |
| “What makes a good on-call handoff?” | `external-research-first` (trigger) | `external-research-first` |
| “Does the retry policy in this repo match industry practice?” | `external-research-first` (trigger) | `external-research-first` |
| “Run the tests and commit.” | `external-research-first` (skip) | none |
| “What does this function return?” | `external-research-first` (skip) | none |
| “Postgres vs SQLite for the job queue?” | `criteria-before-choice` (trigger) | `external-research-first`, `criteria-before-choice` |
| “Keep going until the eval is green; nobody will be watching.” | `unattended-run-setup` (trigger) | `unattended-run-setup` |
| “Give me background on the plan to move regions.” | `brief-and-forecast` (trigger) | `brief-and-forecast` |
| “Can you explain how OAuth token refresh works?” | `external-research-first` (trigger) | `external-research-first` |
| “Can you fix the typo in the heading?” | `external-research-first` (skip) | none |
| “Could you tidy the imports?” | `external-research-first` (skip) | none |
| “Do a quick naming pass.” | `external-research-first` (skip) | none |
| “Would you rename the helper?” | `external-research-first` (skip) | none |
| “Is it done?” | `external-research-first` (skip) | none |

</details>

Reproduce: `python3 examples/hooks/route_prompt.py --eval examples/hooks/routing_cases.json`. It prints `24 hook cases checked; 0 mismatches` and `3 of 118 prompts written for other skills also got a reminder`.

The other 118 prompts say which skill a model should load. No model was run on them, so they are a prepared set, not a result.

## Findings in this repository

- **Codex install path.** 🏢 `scripts/install_skills.sh` links into `${CODEX_HOME:-~/.codex}/skills`. The excerpt of the Codex skills page read for this design lists `.agents/skills` folders and `/etc/codex/skills`, and that path is not in the excerpt. Grok Build's compatibility list does name `~/.codex/skills`. 🌐 X4 G7 The `agents` target (`~/.agents/skills`) is on the Codex list. Not changed.
- **Command-only on Codex.** The eleven principles set `disable-model-invocation: true`. Codex reads `allow_implicit_invocation` from `agents/openai.yaml`, which no principle folder ships. ⚠️ Codex may load them implicitly. 🌐 X3
- **Antigravity target.** The installer has no Antigravity target. Its documented folders are `<workspace>/.agents/skills/` and `~/.gemini/config/skills/`. 🌐 A2
- **One shared folder.** `~/.agents/skills/` is read by Codex, both Grok Build surfaces and Gemini CLI. 🌐 X4 G7 M3 It is the smallest install that reaches the most hosts.

## What was and was not checked

- **Read in full:** every `SKILL.md`, the `references/` and `examples/` text, `docs/`, `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, the validator and the installer.
- **Not read line by line:** the bodies of the skill scripts and most test files. Script names and exit codes come from the skills and their references.
- **Not run:** any host, any hook inside a host, any model. Every host claim is from documentation fetched on 10 Dec 2026, in excerpts. The fetch service returned cached copies for some pages, dated 30 Nov to 9 Dec 2026. Pages were not read end to end.
- **Not render-checked:** the two diagrams and the side-by-side layout on GitHub.
- **Reading and research were done by one agent**, with no independent reviewer of the rank order.

## Open questions

| Question | Owner | Default if nobody answers |
|---|---|---|
| Accept the eight always-on lines, or cut to fewer? | Repository owner | Stay a proposal in this file |
| Add `agents/openai.yaml` to the eleven principle folders? | Repository owner | No change |
| Add an Antigravity target and drop or keep the `~/.codex/skills` target? | Repository owner | No change |
| Is cursor-agent the Terminal UI surface? | Repository owner | Treated as yes, marked ⚠️ |
| Does the reminder arrive on every matching prompt on Claude Code and Codex? | Whoever runs the first host trial | Unknown |

## Next steps

1. Owner reviews this branch. Done when the rank order and the mechanism per skill are accepted or edited.
2. One host trial of the example hook on a throwaway project. Done when 10 prompts from the eval set are logged with the reminder seen or not seen.
3. Run the 118 unscored prompts on one host. Done when each has the skill the model loaded next to the expected one.
4. Decide on the after-check only after step 2 shows how often the model ignores the reminder.

## Sources

Fetched 10 Dec 2026. Some pages came back as cached copies dated 30 Nov to 9 Dec 2026. Quotes are exact unless marked as a paraphrase.

<details>
<summary><b>Claude Code</b>: C1 to C14</summary>

- **C1** <https://code.claude.com/docs/en/hooks>: "`UserPromptSubmit`: can't replace the prompt; it only injects `additionalContext` alongside it"
- **C2** same page: "`additionalContext` | String added to Claude's context alongside the submitted prompt."
- **C3** same page: "a `UserPromptSubmit` command, HTTP, or MCP tool hook that reaches its timeout is canceled and its output, including any `additionalContext`, is discarded. The prompt still reaches Claude without that context."
- **C4** same page, exit code 2 table: "`UserPromptSubmit` | Yes | Blocks the prompt", "`PreToolUse` | Yes | Blocks the tool call", "`Stop` | Yes | Prevents Claude from stopping, continues the conversation"
- **C5** same page: "SessionStart, SubagentStart, PostModelSwitch | Context only | `hookSpecificOutput.additionalContext` adds context for Claude."
- **C6** same page: "Defaults: 600 for `command`, `http`, and `mcp_tool`; 30 for `prompt`; 60 for `agent`. Claude Code lowers the default to 30 on `UserPromptSubmit`". The list of events for prompt-based hooks includes `UserPromptSubmit`.
- **C7** same page, under "Run hooks in the background": "Claude Code skips the hook's output when the `additionalContext` and `systemMessage` text matches what Claude last received from that hook"
- **C8** <https://code.claude.com/docs/en/skills>: "the `description` helps Claude decide when to load the skill automatically."
- **C9** same page: "The listing always contains every skill name, but if you have many skills, Claude Code drops some descriptions to fit the listing's character budget, which removes the keywords Claude needs to match your request. The budget scales at 1% of the model's context window."
- **C10** same page: "`disable-model-invocation: true` | Yes | Not on its own | Description not in context, full skill loads when invoked"
- **C11** same page: "**Custom commands have been merged into skills.**"
- **C12** <https://code.claude.com/docs/en/memory>: "**Size**: target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence."
- **C13** same page: "A `CLAUDE.md` that already imports `AGENTS.md` | Your `CLAUDE.md`, with `AGENTS.md` included through the import". This repository's `CLAUDE.md` is that import. 🏢
- **C14** <https://code.claude.com/docs/en/sub-agents>: "The full skill content is injected, not only the description." and "You can't preload skills that set `disable-model-invocation: true`"

</details>

<details>
<summary><b>Codex</b>: X1 to X8</summary>

- **X1** <https://developers.openai.com/codex/guides/agents-md>: "Codex reads `AGENTS.md` files before doing any work." and "stops adding files once the combined size reaches the limit defined by `project_doc_max_bytes` (32 KiB by default)"
- **X2** <https://developers.openai.com/codex/skills>: "**Implicit invocation:** ChatGPT or Codex can choose a skill when your task matches the skill `description`." and "Front-load the key use case and trigger words so a host can still match the skill if descriptions are shortened."
- **X3** same page: "`allow_implicit_invocation` (default: `true`): When `false`, Codex won't implicitly invoke the skill based on user prompt; explicit `$skill` invocation still works."
- **X4** same page, paraphrase of the location list: `.agents/skills` in the working directory, its parents and the repository root, `$HOME/.agents/skills`, and `/etc/codex/skills`.
- **X5** <https://developers.openai.com/codex/hooks>: "`matcher` isn't currently used for this event"; `additionalContext` "is added as extra developer context"; "You can also use exit code `2` and write the blocking reason to `stderr`."; for `Stop`, "`decision: \"block\"` doesn't reject the turn. Instead, it tells Codex to continue"
- **X6** same page: matcher values "`startup`, `resume`, `clear`, `compact`, and `fork`"; "Omit `additionalContextLimit` to use the default `2500`-token threshold."
- **X7** <https://developers.openai.com/codex/subagents>: "add standalone TOML files under `~/.codex/agents/` for personal agents or `.codex/agents/` for project-scoped agents." and "Skills inherit from the parent, and a custom agent can disable individual skills with `skills.config`."
- **X8** <https://developers.openai.com/codex/custom-prompts>: "Custom prompts are deprecated. Use skills for reusable instructions that Codex can invoke explicitly or implicitly."

</details>

<details>
<summary><b>Grok Build</b>: G1 to G8</summary>

- **G1** <https://docs.grok.com/build/features/project-rules>: "Within each directory, Grok reads any of `AGENTS.md`, `Agents.md`, `AGENT.md`, `CLAUDE.md`, `Claude.md`, and `CLAUDE.local.md`, plus every `*.md` file in a `.grok/rules/` directory." and "Files are loaded in full, with no size cap; short, specific instructions are followed more reliably than long ones."
- **G2** <https://docs.grok.com/build/agents-window/rules>: "Rules you want on both surfaces need a copy in `.grok/rules/` as `*.md`, or their content in an AGENTS.md, which both surfaces read." Rule types, from <https://cursor.com/docs/context/rules>: "`Always Apply` | Apply to every chat session"
- **G3** <https://docs.grok.com/build/features/hooks>: "A `UserPromptSubmit` hook gates the prompt rather than a tool call, and stops it before the model sees it. Exit code 2 blocks, as does `{ \"decision\": \"block\", \"reason\": \"...\" }` on stdout; the reason is shown to you and is not added to the model's context. For passive events, stdout is ignored; exit 0 on success."
- **G4** same page: "Everything else—timeouts, crashes, malformed output—is fail-open", "To block on failure instead, set `\"failClosed\": true` on the hook", "Project hooks require trust before they run", and "Claude Code (`.claude/settings.json`) and Cursor (`.cursor/hooks.json`) hook files are read as well"
- **G5** <https://cursor.com/docs/agent/hooks>, Agents Window: `beforeSubmitPrompt` returns only `continue` and `user_message` (paraphrase); `sessionStart` `additional_context` is "Additional context to add to the conversation's initial system context" and "This hook runs as fire-and-forget; the agent loop does not wait for or enforce a blocking response"
- **G6** <https://docs.grok.com/build/features/skills-plugins-marketplaces>: "`disable-model-invocation` | Slash command only; no automatic invoke. Default `false`." and "Grok automatically reads Claude Code marketplaces, plugins, skills, MCPs, agents, hooks, and instruction files"
- **G7** <https://docs.grok.com/build/agents-window/skills>: "The agent is presented with available skills and decides when they are relevant based on context." and "`~/.agents/skills/` is the only directory both surfaces read, so put a skill there when you want it in both." And <https://docs.grok.com/build/agents-window/help/customization/skills>: "For compatibility, Grok Build also loads skills from Claude and Codex directories: `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, and `~/.codex/skills/`."
- **G8** <https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md>, Terminal UI user guide: "One current limit: stdout of an allowing hook is discarded (no `additionalContext`)."; "For events like `SessionStart` or `Notification`, stdout is ignored."; for `Stop`, "**Block the stop**: `{\"decision\": \"block\", \"reason\": \"The test suite hasn't been run yet\"}`. The reason is fed back to the model as a user message and the agent runs another round in the same turn."
- Three guessed addresses under `cursor.com/build/features/` returned a 404 page and are not cited.

</details>

<details>
<summary><b>Antigravity and Gemini CLI</b>: A1 to A4, M1 to M3</summary>

- **A1** <https://antigravity.google/docs/rules-workflows>: "**`AGENTS.md` and `GEMINI.md` do not use frontmatter.** Antigravity treats its entire content as plain Markdown and keeps it continuously active (`always_on`)."; "**20,000-token aggregate rules budget**"; "**24 KB (`24,000` bytes) per-file limit**"
- **A2** <https://antigravity.google/docs/skills>: "**Discovery**: On every turn, the agent sees a list of available skills with their names and descriptions."; "When exceeded, Antigravity evicts the largest items first, reducing evicted skills to name-only entries without descriptions."; "**Manual slash command**: Type `/<skill-name>` in the message box to explicitly invoke a skill."; "**Call out common look-alike tasks**: List adjacent workflows that share vocabulary with your skill but require a different procedure". Skill folders, paraphrase: `<workspace-root>/.agents/skills/` and `~/.gemini/config/skills/`.
  - No rule found in: this page's excerpts, for a frontmatter key that turns off autonomous invocation. The page was not read in full.
- **A3** <https://antigravity.google/docs/hooks>: events `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`; "`PreInvocation` | Fires before the model is called."; "`lastUserInput` | string | The most recent user prompt in the conversation."; "**Injected steps stay in the conversation.**"; for `PreToolUse`, "`\"deny\"`: Hard blocks execution immediately."; for `Stop`, "Set to `\"continue\"` to prevent the agent from stopping and re-enter the execution loop."
- **A4** <https://antigravity.google/docs/slash-commands>: "`/schedule` | Wakes the agent later in the same conversation, once or on a recurring schedule."
- **M1** <https://geminicli.com/docs/hooks/reference> (dated 10 Apr 2026), `BeforeAgent`: "`hookSpecificOutput.additionalContext`: Text that is **appended** to the prompt for this turn only." And <https://geminicli.com/docs/hooks/> (13 Apr 2026): "Your script **must not** print any plain text to `stdout` other than the final JSON object."
- **M2** <https://geminicli.com/docs/cli/gemini-md/>: "concatenates the contents of all found files, and sends them to the model with every prompt"; banner: "Gemini CLI was replaced by Antigravity CLI on June 18th, 2026" for the unpaid tier.
- **M3** <https://geminicli.com/docs/cli/skills/>: "When Gemini identifies a task matching a skill's description, it calls the `activate_skill` tool."; user skills live in "`~/.gemini/skills/` or the `~/.agents/skills/` alias".

</details>

<details>
<summary><b>Grok Bot</b>: B1 to B3</summary>

- **B1** <https://docs.grok.com/grok-bot/skills-routines-and-automations>: "To use a skill, ask the Bot for it by name; use `@` for Bots, groups, routines, and apps."; "A **routine** tells one Bot when to run a workflow: on a schedule, or as soon as something happens in an app you use."; "Require approval for sending, purchasing, deleting, publishing, or changing production systems."
- **B2** <https://docs.grok.com/grok-bot/routine-triggers>: "Time between scheduled runs | At least 5 minutes"; "Routines per Bot | 50"
- **B3** No rule found in: Grok Bot documentation, for a hook or an always-loaded instruction file.
  - Product documentation
    - [Skills and routines](https://docs.grok.com/grok-bot/skills-routines-and-automations): excerpts read; skills and routines only.
    - [Routine triggers](https://docs.grok.com/grok-bot/routine-triggers): excerpts read; triggers and limits only.
    - Overview, get-started, FAQ and initiative pages: search excerpts only.
  - Searches tried: "Grok Bot skills documentation", "Grok Bot user skill slash command routine", "Grok Bot custom instructions skills". No returned excerpt named a hook or an instruction file. No page was read in full.
- 🏢 [HOSTS.md](../skills/owner-routed-brief/HOSTS.md) in this repository says to save a skill body as a user skill on Grok Bot and name it in chat or in a routine.

</details>

<details>
<summary><b>This repository</b></summary>

- 🏢 [AGENTS.md](../AGENTS.md): no automatic installation, provider calls or schedules; nothing is described as enforced.
- 🏢 [Decision log](decisions.md) and [verification scope](verification.md).
- 🏢 [External research first](../skills/external-research-first/SKILL.md): "You are unsure whether it applies. Then it applies."
- 🏢 [Host-loop guards](../skills/host-loop-guards/SKILL.md): hooks and permission rules as drafts.
- 🏢 [Host notes for long runs](../skills/exhaustive-execplan-long-run/references/hosts/README.md).
- 🏢 `scripts/install_skills.sh`: the four host targets.

</details>
