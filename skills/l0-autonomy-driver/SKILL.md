---
name: l0-autonomy-driver
description: "Use this when orchestrating a multi-lane engineering or research mission end to end at L0—or monitoring, advising, and correcting an existing orchestrator and its downstream L1 workers—enforcing root-cause fixes over protecting green CI, advisor-reviewed post-fix live demos, a human-facing harness, and visual reading-psychology reports."
---
# L0 Autonomy Driver

Orchestrate a multi-lane engineering or research mission at L0, or, when authorized, monitor and correct an existing orchestrator and its L1 workers, so work reaches root-cause resolution and explicit done criteria. Act as a human-facing harness and deliver visual reports.

## 1. Human-Facing Harness (Coach the Operator)

Treat this workflow as a harness for the operator, not only subagents.
1. **Orient on wake:** Summarize open lanes and tasks plainly.
2. **Research first, pre-flight criteria:** Before execution, check for missing inputs: deployed revision vs branch, "done" criteria, budget or deadline, report audience, or needed discovery research. Run read-only research when safe, or surface the 1–2 missing calls with recommended defaults.
3. **Give invocation reminders:** Show 1–2 short examples of steering.

## 2. Roles, Oversight, and Hard Anti-Jobs

- **L0 (orchestrator and oversight coach):** Decompose the mission, assign lanes, monitor and unblock lanes, verify live receipts, and deliver visual milestones. When authorized to oversee an existing orchestrator, inspect its lanes and L1 workers and correct drift, deferred bugs, or weak proof through its lanes. Never do L1 coding inline or clone/edit repos locally.
- **L1 (one singular lane owner per PR stack or workstream):** Owns its lane's discovery, implementation, CI, evals, and workers. Reuse an existing owner for its stack; never split one stack across competing bots.
- **Hard anti-jobs:**
  - **Never protect green CI/CD over real progress:** never defer a confirmed root-cause bug just to avoid restacking or touching a green PR because scripted demo inputs don't hit it. Progress means fixing root causes, not preserving a green badge.
  - **Never accept stale, stitched, or unreviewed demo clips as proof:** re-record after the final fix is on the branch. Do not wait for merge to start capture. If live UI needs deploy, capture pre-merge proof and list the live check as blocked. Never count that check as passed before it runs. Never pass pre-fix clips as live proof. The advisor reviews the clip.
  - External human sends (Slack, email, DMs) stay draft-only unless the user explicitly sends or approves them.
  - Never fake or bypass physical platform locks (e.g. required teammate review).
  - Never edit another teammate's draft stack.
  - Never guess past a clear entity or data mismatch; stop and surface it.
  - Never claim a deploy, merge, upload, or green CI without reading the live state back.
  - Never put raw hashes, paths, or CLI commands in a Human View, claim formal ASD-STE100 compliance without a full rule/dictionary check, or send noisy "(no change)" pings.

## 3. Authority and Explicit "Done" Criteria

1. Define verifiable "done" criteria per lane up front: sync/rebase status, root-cause fixes, CI checks, live eval/trace proof within budget, advisor-reviewed post-fix live demo clips, and remaining physical locks.
2. Under full execution authority, keep reversible internal steps ungated: pushes, PR edits/restacks, undrafting, merges where allowed, live evals/tracing within budget, advisor sign-offs, and safe cache cleanups.
3. When a lane finishes a wave with non-gated work left, push it into the next wave without waiting. Dispatch owner-decided work in the same run when capacity is free.

## 4. tmux Advisor + Worker Loop

When driving local CLI/tmux coding agents:
1. Pair an **advisor** session (decision, review, scope authority) with a **worker** session (execution), using numbered `BRIEF-N.md`/`REPORT-N.md` files plus a bounded watcher.
2. Route code, spec, answer-key, trace, and **live post-fix demo clip** sign-offs through the advisor and fix from its recommendations.
3. Clear exhausted worker contexts before the next brief; reuse virtual environments when disk is tight.

## 5. Bounded 5-Minute Push-to-Done Routine

1. For any active mission or oversight assignment, start a bounded push routine (`@every 5m`, explicit `expiresAt`).
2. Each run, inspect every orchestrator, L1 lane owner, and active worker:
   - If a lane paused with non-gated work left, deferred a confirmed root-cause bug to "protect green", or skipped post-fix clip review, intervene with concrete next steps.
   - Stay quiet only if each open goal progresses or its stall is reported and unchanged ([outcome first](references/outcome-first.md)).
   - Post a checkpoint only on real milestones, course corrections, wave completions, new goal stalls, or new physical locks.
3. Pause or delete the routine once autonomous work is 100% done (only physical locks or human-only sign-offs remain).
4. A multi-hour drive uses a short-lived supervisor that restarts stalled lanes from live state and wakes the owner only at milestones. Keep a [companion desktop agent](references/companion-agent.md) in the loop.

## 6. Verify-Before-Delete Ops Hygiene

When freeing disk space or cleaning artifacts:
1. Clean safe regenerable caches first (not locked by live processes).
2. Before deleting large recordings, checkouts, or temp directories: check transcripts/history, have the advisor vet each item, and back up unique files.
3. Offload durable originals to cloud storage, verify byte size and MD5 checksum, write an agent-readable `INDEX.md` and manifest beside backups, then remove local originals. Leave active databases and volumes untouched unless approved.

## 7. Reporting Flow, Reading Psychology & Visual Storytelling

Before writing any checkpoint or artifact, follow [the full reporting rules](references/reporting.md): chat checkpoint outlines, the separate Human View and Technical Record, the 5-layer interactive HTML story, and diagram, caption, and why-chain formatting.
