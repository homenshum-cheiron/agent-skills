# Codex variant: what differs from the base skill, and why

Base: the host-neutral long-run skill. The base was built from Codex `/goal` templates, so Codex needs the least change. Tags name quotes in `SOURCES.md`.

| # | Base behavior | Codex variant | Why (vendor text) |
|---|---|---|---|
| 1 | Restates the completion audit and blocked rule in full | Thin: mirrors the audit into the plan and defers to the injected one under `/goal` | The runtime already injects the completion audit and the blocked audit (at least three consecutive goal turns). [CX-goal] |
| 2 | Gates listed as the owner's list plus ours | Gates are the user's list plus three usual ones; each stop must say why it is stopping and what it needs; "do not invent requirements" is explicit | The system prompt says the user's instruction beats skill guidance, not to invent rules, and to explain any confirmation stop. [CX-sys] |
| 3 | "Keep going" prose | Positive form: complete authorized work, state reversible assumptions, stop only for scope change, concrete block, a user decision, or irreversible action | GPT-6.2 prompting guide wording. [CX-gpt62] [CX-sys] |
| 4 | Install anywhere | `.agents/skills` or `$HOME/.agents/skills`, plus an AGENTS.md pointer (32 KiB chain cap), `agents/openai.yaml` for invocation policy | Skills docs and AGENTS.md docs. [CX-skills] [CX-agentsmd] |
| 5 | Prompt text for a goal | `GOAL-PROMPT.md` pasted after `/goal`; custom prompts are not used | Goal text is the first prompt and the completion criteria; custom prompts are deprecated. [CX-lrw] [CX-prompts] |
| 6 | Plan file as state; notes in context | Plan file is the notes tool; the model's own notes tools are disabled by default | `token_budget` block is disabled in the model config. [CX-tb] |
| 7 | Plan and goal status | The plan file's Progress wins for state | Goals are persisted thread state, not project instructions. [CX-goalcb] |
| 8 | Lap with no action is "no progress" | Same, with the runtime fact that a no-tool continuation suppresses the next automatic continuation | Goals cookbook. [CX-goalcb] |
| 9 | Reasoning effort not specified | Medium by default, high or xhigh for the audit; do not change settings mid-conversation (prefix edits drop reasoning items) | GPT-6.2 guide and Codex prompting guide. [CX-gpt62] [CX-cb] |
| 10 | No guidance on progress updates | GPT-6.2: commentary updates; older GPT-5.x Codex: do not prompt for preambles | System prompt and older prompting guide. [CX-sys] [CX-cb] |
| 11 | Judge on a different model family | A read-only custom agent (`judge.toml`); it inherits model and effort, and cannot enforce read-only by itself | Subagent docs: custom agent TOML, sandbox settings do not override the parent. [CX-sub] |
| 12 | Subagents for bulk reads | Read-heavy parallelism is the default; be careful with parallel writers; non-interactive approvals fail back to the parent | Subagent docs. [CX-sub] |
| 13 | Budget caps | Config key `goals.max_goal_token_budget`; the runtime tells the model to stop starting substantive work at the limit | Config reference and goal templates. [CX-cfg] [CX-goalbl] |
| 14 | Context hygiene | Compaction is automatic; SessionStart hook with source `compact` and Stop hook are the enforcement points; `codex exec resume` for pipelines | Hooks and exec docs. [CX-hooks] [CX-exec] |
| 15 | Final report | Final answer self-contained; disclose flaws and unguided decisions in it, not only in commentary | System prompt. [CX-sys] |

## Deliberately unchanged

Goal contract, plan skeleton, exhaustive read and claim list, evidence labels, status order, close-out.

## Not done, and why

- The brief named GPT-5.x guidance. Current Codex runs GPT-6.2 (Sol and Astra), so the GPT-6.2 prompt and guide are quoted; the GPT-5.3 Codex guide and an older Codex prompt are kept only for contrast. [CX-cb] [CX-old]
- The core prompt is now `instructions_template` inside the model catalog, extracted and quoted as the system prompt. [CX-sys]
