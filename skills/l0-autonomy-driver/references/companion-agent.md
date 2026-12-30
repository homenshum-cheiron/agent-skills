# Companion desktop agent

Keep a companion desktop agent in the loop. Each run, read its replies. On real progress, send one short update through a shared helper that takes a lock and keeps a dedupe log. Never block the run on that agent.

If the companion does not reply, continue the run. A missing reply is not a stop.

This skill does not ship the helper, the lock or the log, and it does not grant permission to send.
