# Cursor CLI (Grok Build) variant: what differs from the base skill, and why

Base: the host-neutral long-run skill. The Cursor CLI docs moved to docs.grok.com/build (checked 2026-12-02); the unified `grok` CLI replaces the Cursor CLI, and the legacy `cursor-agent` is updated with `--channel grok`. [GB-new] Tags name quotes in `SOURCES.md`.

| # | Base behavior | Grok Build variant | Why (vendor text) |
|---|---|---|---|
| 1 | Skill drives its own loop | Native `/goal` is the loop driver, with `--budget <tokens>`, status, pause, resume, clear | `/goal` works across rounds, with a done check by reviewer subagents. [GB-modes] |
| 2 | Independent judge on a different model family | Rely on `/goal`'s reviewer panel for normal work; add a workflow of read-only verifier agents only for consequential plans | Goal is complete only when most reviewers agree; workflows run bounded subagents and can set per-agent `model`. [GB-modes] [GB-wf] |
| 3 | Plan in one file | Plan file plus AGENTS.md pointer, which loads in full with no size cap every session; Cursor `.mdc` rules are not read by the CLI | Project-rules page. [GB-rules] [GB-aw-rules] |
| 4 | Context handoff by hooks | No hook injection; reload via AGENTS.md; `/compact` accepts preserve-instructions; sessions and todos resume | Hooks docs do not state context injection; sessions page. [GB-hooks] [GB-sess] |
| 5 | Gates as prose | Gates by deny rules and PreToolUse hooks with `failClosed: true` (hooks fail open by default); project hooks need trust | Hooks page. [GB-hooks] [GB-perm] |
| 6 | Autonomy by "keep going" | Auto mode or always-approve only with deny rules and a sandbox profile; `--max-turns` for headless | Permissions, sandbox, CLI reference. [GB-perm] [GB-sandbox] [GB-cli] |
| 7 | One writer per mutable thing | `grok -w` / `/fork --worktree`; plan mode does not edit-gate subagents, and subagents inherit always-approve | Worktree and plan-mode pages. [GB-wt] [GB-plan] |
| 8 | Delegation briefs | Subagents start clean; `explore` is read-only; agent-to-agent messages are never user approval | Subagent and messaging pages. [GB-aw-sub] [GB-sub] [GB-msg] |
| 9 | Externally visible actions listed | Adds cloud send (`&`, `grok cloud send`): pushes uncommitted files to a branch, so it needs approval | What's-new page. [GB-new] |
| 10 | Timers not covered | `/loop` is a timer (7-day expiry, 50 tasks), not a completion loop | Background-tasks page. [GB-bg] |
| 11 | Model advice generic | Effort set explicitly; Grok 4.7 default high; 500K window; auto-compact at 85 percent | Model and settings pages. [GB-model] [GB-model2] [GB-set] |
| 12 | Skill install | `~/.agents/skills/` is read by both the terminal UI and the Agents Window; `model` and `effort` frontmatter are not applied | Skills pages. [GB-aw-skills] [GB-skills] |
| 13 | Skill length | Kept short because short, specific rules are followed better | Project-rules page. [GB-rules] |

## Deliberately unchanged

Goal contract, plan skeleton, exhaustive read, audit verdicts, evidence labels, status order, close-out.

## Not done, and why

- No vendor failure-mode description for the Grok model was found in the pages read; the model section only carries configuration guidance (effort, reasoning replay, timeouts). The variant says so rather than inventing one. [GB-model]
- Cloud-send, dashboard, and the full settings reference were fetched but not read in full; see the read ledger.
- Legacy `cursor-agent` flags are no longer documented at a Cursor URL (they redirect), so they are not covered.
