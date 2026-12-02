# Sources

Short attributed quotations only. The skill body, templates, and example are original rewrites. These excerpts are included so a reader can see what was borrowed, not as a substitute for the source texts. Licenses stay with their owners.

Fetched and rechecked against the public pages on 2 Dec 2026. Pin any later reread by commit or date.

## OpenAI Codex `/goal` templates

- Continuation prompt: [continuation.md](https://github.com/openai/codex/blob/main/codex-rs/ext/goal/templates/goals/continuation.md) in [openai/codex](https://github.com/openai/codex) (Apache-2.0).
- Related: the budget-limit and objective-updated templates in the same `codex-rs/ext/goal/templates/` tree, and the goal tool definitions in that repository.

> This goal persists across turns. Ending this turn does not require shrinking the objective to what fits now.

> Keep the full objective intact. If it cannot be finished now, make concrete progress toward the real requested end state, leave the goal active, and do not redefine success around a smaller or easier task.

> Only use status "blocked" when the same blocking condition has repeated for at least three consecutive goal turns, counting the original/user-triggered turn and any automatic goal continuations.

> Never use status "blocked" merely because the work is hard, slow, uncertain, incomplete, or would benefit from clarification.

> Do not mark a goal complete merely because the budget is nearly exhausted or because you are stopping work.

## OpenAI cookbook: Using Goals in Codex

- Guide: [Using Goals in Codex: Persistent Objectives for Long-Running Work](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex) (also mirrored from the OpenAI cookbook; MIT).
- Related Learn pages: "Follow a goal" and "Long-running work" on ChatGPT Learn, which describe the same `/goal` loop.

The skill's six-part goal contract, the "when not to use a goal" test, and the rule that a status reply should lead with progress against the objective rather than a ticket dump are adapted from this guide. Wording in the skill is original.

## OpenAI cookbook: PLANS.md

- Article: [Using PLANS.md for multi-hour problem solving](https://cookbook.openai.com/articles/codex_exec_plans) (OpenAI cookbook; MIT).

The living-plan sections (Purpose, Progress, Surprises, Decision Log, Outcomes, a novice-readable Context section, and Revision notes), the "restart from only this file" reader test, and the "do not ask for next steps" rule are adapted from that article's ExecPlan pattern. The skeleton and rules here are original rewrites; the article's full template is not copied.

## pstack, by Lauren Tan

- Tree: [cursor/plugins/pstack](https://github.com/cursor/plugins/tree/main/pstack)
- License: [MIT License, Copyright (c) 2026 Lauren Tan](https://github.com/cursor/plugins/blob/main/pstack/LICENSE)
- README: [pstack/README.md](https://github.com/cursor/plugins/blob/main/pstack/README.md)

pstack is the source of the autonomy and proof mechanics this skill borrows: proceed on reversible work, keep a decision log, write a check before the work, prefer a rerunnable script, keep or revert one change at a time, label claims, and have a different model family review consequential work. Skills and playbooks cited in the rules include poteto-mode, figure-it-out, show-me-your-work, sharpen, recall, ketchup, swarm, arena, and the principle skills for never blocking on the human, proving it works, building a lever, sequencing verifiable units, guarding the context window, and explaining the number.

> if you want to go fast, go deep first.

## Claude Code `/goal` (host notes only)

- Docs: Claude Code's page on keeping the agent working toward a goal (`/goal`). Used only to describe how this skill sits on that host: the evaluator sees the transcript, not files, so the audit table must be printed, and the condition should be bounded. No Claude documentation is copied here.

## What is not quoted

Private or unpublished sibling skills are not named and are not quoted. Where this skill shares a practice with another public skill in this collection (for example a specification-and-milestones or optimization-plan skill), that practice is stated in neutral wording and is not imported by link, because each skill folder must stay self-contained.
