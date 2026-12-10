# Example prompt hook

A draft that shows how a few skills can be put in front of the agent before it answers. It is not installed, and this repository changes no host setting.

Legend: 🌐 host documentation · 🏢 file in this repository · ⚠️ inferred, not run

## What it does

1. Reads one hook event as JSON on stdin and takes the `prompt` field.
2. Matches the prompt against five routes, in precedence order: `encode-corrections`, `external-research-first`, `criteria-before-choice`, `unattended-run-setup`, `brief-and-forecast`.
3. Prints `hookSpecificOutput.additionalContext` with a numbered reminder when a route matches. It prints nothing when none does.
4. Exits 0 on every path, including bad input. It never blocks a prompt.

A question with no internal anchor (no file name, no "this repo", no "our tests") routes to `external-research-first`, because that skill says: unsure whether it applies, then it applies. 🏢 [the skill](../../skills/external-research-first/SKILL.md)

## Try it without a host

```sh
echo '{"prompt": "How do other teams rotate API keys?"}' | python3 examples/hooks/route_prompt.py
python3 examples/hooks/route_prompt.py --eval examples/hooks/routing_cases.json
python3 -m unittest tests.test_example_hooks
```

`routing_cases.json` holds 142 synthetic prompts: one should-trigger and one should-not-trigger prompt for each of the 64 skills, plus 14 more for the hook routes. Twenty-four carry an exact hook expectation.

## What the reminder does and does not guarantee

- On a host that injects the field, the reminder text is in the model's context for that turn.
- It does not show that the model ran the skill. A check after the turn is a separate step; see [the ingestion design](../../docs/ingestion-design.md).
- The patterns are English keywords. They miss paraphrases and other languages.

## Where the output shape fits

| Host | Prompt-time event | Injected field | Status |
|---|---|---|---|
| Claude Code | `UserPromptSubmit` | `hookSpecificOutput.additionalContext` | 🌐 documented, ⚠️ not run here |
| Codex | `UserPromptSubmit` | `hookSpecificOutput.additionalContext` | 🌐 documented, ⚠️ not run here |
| Gemini CLI | `BeforeAgent` | `hookSpecificOutput.additionalContext` | 🌐 documented, ⚠️ not run here |
| Grok Build | `UserPromptSubmit` / `beforeSubmitPrompt` | Terminal UI discards an allowing hook's output; no field found for the Agents Window | 🌐 use a rule file instead |
| Antigravity | `PreInvocation`, before every model call | `injectSteps`, a different contract; the text persists | 🌐 not drafted; use a rule file |

Sources and quotes are in [the ingestion design](../../docs/ingestion-design.md#sources). The script copies `hook_event_name` from its input into its output, which is what lets one file serve the first three rows. ⚠️ That reuse was not run on any host.

## Before you copy it

- Read the script. A hook runs with your permissions on every prompt.
- Wire it yourself in your own host settings, and keep a note of how to remove it.
- Project hooks need a trust step on some hosts, and cloud sessions may not run local hooks at all. 🏢 [Host-loop guards](../../skills/host-loop-guards/SKILL.md)
