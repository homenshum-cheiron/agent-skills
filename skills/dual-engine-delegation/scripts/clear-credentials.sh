#!/usr/bin/env bash
# Source this in the shell that starts an engine or a verification command.
# Keep the chosen login folders. Record only the names removed, never their values.
cleared=""
for name in ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL \
            CODEX_API_KEY CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX CLAUDE_CODE_USE_FOUNDRY \
            CLAUDE_CODE_USE_GATEWAY CLAUDE_CODE_USE_ANTHROPIC_AWS GOOGLE_APPLICATION_CREDENTIALS \
            "${!ANTHROPIC_FOUNDRY_@}" "${!AWS_@}"; do
  if [ -n "${!name+set}" ]; then
    cleared="$cleared $name"
    unset -v "$name" || return 1
  fi
done
