# Host-tailored variants of the long-running-work skill

Three hosts, each tailored from that host's own documentation, which was fetched and saved raw. Every quote in each `SOURCES.md` is machine-checked against the saved raw text (`tools/build_host_sources.py <host>`); every `[TAG]` in a `SKILL.md` or `DIFF.md` is checked against the source ids (`tools/check_host_tags.py`). Nothing here is installed anywhere.

| | Claude Code | Codex CLI | Cursor CLI (now Grok Build `grok`) |
|---|---|---|---|
| Folder | `claude-code/` | `codex/` | `cursor-agent/` |
| Docs retrieved from | code.claude.com, platform.claude.com, anthropic.com/engineering, GitHub | learn.chatgpt.com, developers.openai.com, GitHub (`openai/codex` source, extracted model prompt) | docs.grok.com/build (Cursor docs URLs redirect there) |
| Skill location | `~/.claude/skills/<name>/SKILL.md`, `.claude/skills/` | `.agents/skills/`, `$HOME/.agents/skills/`, system folder; optional `agents/openai.yaml` | `~/.agents/skills/` (both surfaces), `.grok/skills/`, `~/.grok/skills/`, `.cursor/skills/` (editor) |
| Always-on instructions | `CLAUDE.md` (context, not enforcement) | `AGENTS.md`, 32 KiB chain cap | `AGENTS.md`, `CLAUDE.md`, `.grok/rules/*.md`, loaded in full, no cap; `.mdc` not read by the CLI |
| Native loop | `/goal`: fresh small-model evaluator sees only the transcript; Stop hooks | `/goal`: runtime injects completion and blocked audits; persisted thread state | `/goal`: panel of reviewer subagents must mostly agree; `--budget` tokens |
| Hard caps | `--max-turns`, `--max-budget-usd` (print mode) | goal token budget in config; sandbox and approvals | `--max-turns`, `/goal --budget`, sandbox profiles |
| Compaction | survivors table; skill bodies re-attached at 5,000 tokens each | automatic; SessionStart `compact` hook | `/compact [context]`, auto at 85 percent; no documented context injection hook |
| Subagents | frontmatter files: `model`, `maxTurns`, `isolation`; 3-layer nesting | TOML in `.codex/agents/`; inherit sandbox, model, effort | `.grok/agents/`; types general-purpose, explore, plan; JS workflows; agent messaging |
| Model guidance used | Fable 5.2 and Opus 5.5 pages, prompting best practices | GPT-6.2 system prompt and guide; GPT-5.3 Codex guide for contrast | Grok 4.7 effort and reasoning guidance (no failure-mode text found) |
| Biggest change from base | State in JSON plus transcript audit; rules at top; no "don't stop" | Thin skill; defer to injected audits; no invented gates | Use native reviewer panel; worktrees and deny rules; hooks fail open |

Shared helper: `templates/TEMPLATES.md` (copy to each skill's `references/TEMPLATES.md`).

Files per host: `SOURCES.md` (URLs, retrieval time, verbatim quotes, read ledger), `SKILL.md`, `DIFF.md`. Codex also has `AGENTS-SNIPPET.md`, `GOAL-PROMPT.md`, `judge.toml`, `openai.yaml`. Raw fetched docs are in each host's `raw/` and reading copies in `clean/`.

Honest limits: "read in full" in a ledger means paged first to last line. Large reference pages (hooks, settings, permission modes, Claude Code and Grok settings references) were read by section, and each ledger says which. Docs move: the Cursor CLI docs now redirect to docs.grok.com/build, the brief's Claude 4.x and GPT-5.x guidance is superseded by Fable 5.2, Opus 5.5 and GPT-6.2 pages.
