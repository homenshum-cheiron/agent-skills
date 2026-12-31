# Model admission, roles and fallback chains

Use this when a new model appears, when a team wants a default model per role, or when people who share these skills have different subscriptions. It extends [Budget-aware routing](../SKILL.md). It names model families only as examples; model lists change, so read what your tools list today.

## 1. Availability gate

A model enters a role only after the tool that would run it lists it on this run.

- Check the tool's own model list, for example the agent CLI's list-models command, the model picker, or the provider's models endpoint for an API key.
- A plan name, a vendor announcement, a beta invite, or an earlier successful run is not proof that the model is listed now. Some plans advertise a new model before it appears in every tool.
- Record the command or surface, the time, and whether the model was listed.
- If the model is not listed, use the next entry in the role's fallback chain. Do not report the task as blocked because one named model is missing.

## 2. Admit a new model with a small trial

Before a new model takes a role that matters (investigation, review, advisor, final gate), compare it with the model that holds that role today.

1. Pick 3 to 5 real past tasks with known outcomes: for example one hard root-cause investigation, one code review with known findings, one long-document task with a graded answer, one codebase cleanup or performance investigation, and one research question with checkable sources.
2. Give both models the same brief, tools and permissions. Keep the runs read-only and within the owner's budget.
3. Score each run: correct answer against the known outcome, known issues missed, false findings, unsupported claims or citations, failed tool calls, wall time, and usage.
4. Pass for a review or advisor role: finds at least as many known issues as the current model, has no more false findings, fabricates no citations or results, and finishes every task.
5. Pass for a worker or long-document role: passes the same checks as the current model's output on every task, with no drop in the graded score.
6. Record the host, account class, model and effort for every run. A failed or partial trial keeps the new model out of that role; it can still give an extra opinion, labeled as such.

## 3. Roles and fallback chains

Map your listed models to tiers: **Top** (the strongest listed reasoning model of a family), **Mid** (a strong mid-size model) and **Fast** (a small or low-effort model). For each role, take the first entry that the availability gate lists and that has passed any required trial.

| Role | Fallback chain |
|---|---|
| Investigator | Your current default Top model, at its highest allowed effort for hard problems → another family's Top model → a trial-passed new Top model → a Mid model → the best listed Top model |
| Reviewer | Current Top reviewer → another family's Top model → a trial-passed new model → a Mid model. The reviewer is a different model from the one that wrote the change. |
| Advisor panel | Your current panel → swap one seat for a different family, or a trial-passed new model, to mix families → any three Top or Mid seats from at least two families → if only one family is available, three separate fresh sessions, and say so |
| Executor or worker | Current Mid workers → another family's Mid or Top model at medium effort → a trial-passed new model → the best listed Mid model |
| Long-document reading | Current Top model with a long context → a trial-passed new long-context model → a Mid model → the best listed long-context model |
| Fast triage | A Fast model at low effort → a Top model at low or high effort when it is cheap per task → a Mid model at low effort |
| Research | Current Top model → another family's Top model → a trial-passed new model → a Mid model |

Keep your own default chain written down in your private host files. A shared skill does not replace a setup that already works; it adds fallbacks for people with other subscriptions.

### By subscription mix

- **Only one vendor (for example only Claude, or only Codex):** fill every role from that vendor's listed models. Keep reviewers in separate fresh sessions, and say in the report that the panel has one family.
- **Only Grok, Cursor or another multi-model host:** use the models that host lists today, and prefer different families for review when the host lists more than one.
- **Only an API key:** follow the owner's spend rules. Label list-price figures as hypothetical, and keep long inputs in mind, because some models bill long context at a higher rate.
- **Any mix:** use the chain above and skip entries that are not listed.

## 4. Independence rule

An advisor panel should mix model families. At least two seats should come from different families, because models from one family tend to miss the same things. Three seats from one family are acceptable only when no other family is available, and the report says so. A second review uses a different model from the first.

## 5. Report

For each role, report the model chosen, why earlier entries in the chain were skipped (not listed, capped, trial not passed), and the host, account class, model and effort used.
