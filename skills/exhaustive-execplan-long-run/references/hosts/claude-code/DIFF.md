# Claude Code variant: what differs from the base skill, and why

Base: the host-neutral long-run skill (goal contract, ExecPlan file, exhaustive read, completion audit, budget, delegation). Tags name quotes in `SOURCES.md`.

| # | Base behavior | Claude Code variant | Why (vendor text) |
|---|---|---|---|
| 1 | Long skill, rules spread through 12 sections | The six load-bearing rules sit in section 0, at the top | After compaction Claude Code keeps only the start of an invoked skill, up to 5,000 tokens per skill and 25,000 total. [CC-skills] [CC-ctx] |
| 2 | Loop driven by prose ("keep going") | `/goal` is the loop driver, with a template condition including a turn clause | `/goal` wraps a session-scoped prompt-based Stop hook, accepts up to 4,000 characters, and allows a turn or time clause. [CC-goal] |
| 3 | Completion audit lives in the plan file | The audit table is also printed into the transcript every lap | The `/goal` evaluator is a fresh model that sees only the transcript and runs nothing. [CC-goal] |
| 4 | State in Markdown plan, progress checklist | Adds `requirements.json` with a `passes` field, `progress.md`, `check.sh`, git commits per milestone | Anthropic's long-running harness found JSON less likely to be overwritten than Markdown, and used a progress file plus git. [CC-harness] [CC-pbp] |
| 5 | One kind of session | First window builds the framework; later windows take one requirement and leave structured updates | Vendor-recommended pattern for multiple windows. [CC-pbp] [CC-harness] |
| 6 | "Keep going means keep going", "Never call work blocked because..." | No "don't stop" prose. Names the real stops and the false stops. "Never" rules rewritten as scoped asks | Claude Code best practices say "keep going" lines cause over-work; Fable 5.2 treats "never" as absolute and stops on ordinary obstacles. [CC-bp] [CC-fable] |
| 7 | Stop rule = three blocked laps | Kept, plus loop limits: end after two or three unchanged continuations; the Stop-hook override at eight; `/goal` pauses after three error retries | Opus 5.5 guidance and hook mechanics. [CC-opus] [CC-hooks] [CC-goal] |
| 8 | Gates written as prose | Gates that matter are deny rules or PreToolUse hooks; skill prose is context only | CLAUDE.md and skills are context, not enforcement. [CC-mem] [CC-bp] |
| 9 | Read sources, sometimes via executors | Read cited sources in the main thread; delegate only large mechanical reads | Claude Code says subagents rarely help context now, cost tokens, and must gather context again. [CC-bp] [CC-ctxeng] |
| 10 | Judge on a different model family | Fresh-context reviewer: subagent, `/code-review`, or the advisor tool | Vendor says a fresh reviewer helps because it has not seen your reasoning. Cross-vendor judging is not a Claude Code feature, so it is left to the user. [CC-bp] [CC-adv] |
| 11 | Budget in four currencies, caps from the user | Adds `--max-turns`, `--max-budget-usd` (print mode, client-side estimate), evaluator tokens billed extra; never show Fable 5.2 a token budget | CLI reference, goal cost note, Fable 5.2 page. [CC-cli] [CC-goal] [CC-fable] |
| 12 | Context hygiene: working set, epoch handoff | Uses native survivors: root CLAUDE.md pointer, SessionStart `compact` hook, `/compact focus on`, `/clear`; prefers a fresh window to compaction when state is on disk | Compaction survivor table and window guidance. [CC-ctx] [CC-pbp] |
| 13 | Subagent brief and one writer | Adds frontmatter levers: `model`, `maxTurns`, `isolation: worktree`; main-conversation memory is not loaded into subagents | Subagent reference. [CC-sub] [CC-mem] |
| 14 | Generic model advice | Fable 5.2 and Opus 5.5 table: effort start, early-stop text, checklist file, elapsed-time responsiveness | Model pages. [CC-fable] [CC-opus] |
| 15 | Final report | Written for a low-context reader; review diff against the summary because small changes get dropped | Fable 5.2 report guidance. [CC-fable] |

## Deliberately unchanged

Goal contract, plan skeleton, claim-list reread, audit verdicts, evidence labels, status-answer order, close-out. They are host-neutral and the vendor guidance agrees with them (verification surface, structured state, checks). [CC-bp] [CC-pbp]

## Not done, and why

- The brief named older Claude 4.x guidance. The current docs are Claude Fable 5.2 and Opus 5.5; those pages are quoted. The long-horizon state section of the prompting guide is still live text and is quoted. [CC-pbp]
- Some reference pages (hooks, settings, permission modes) were read in part; see the read ledger in `SOURCES.md`.
