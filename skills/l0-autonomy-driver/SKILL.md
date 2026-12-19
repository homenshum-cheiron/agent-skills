---
name: l0-autonomy-driver
description: "Use this when orchestrating a multi-lane engineering or research mission end to end at L0—consolidating workstreams under singular L1 lane owners and tmux advisor/worker loops, running a bounded 5-minute push-to-done routine, and delivering proof-first milestones while keeping external sends draft-only."
---
# L0 Autonomy Driver

Orchestrate a multi-lane engineering or research mission end to end at L0 so work pushes autonomously to explicit "done" criteria without turning the user into a bottleneck.

## 1. Roles and Boundaries

- **L0 (this orchestrator):** Decompose the mission, assign lanes, monitor progress, unblock stalls, nudge paused lanes, verify live receipts, and deliver crisp milestone summaries. Never do L1 product coding inline or clone/edit repos locally.
- **L1 (one singular lane owner per PR stack or independent workstream):** Owns discovery, implementation, CI, live evals/traces, and worker delegation for its lane. Reuse an existing lane owner when one covers the stack; never split one PR stack across competing bots.
- **Hard anti-jobs:**
  - External human sends (Slack, email, DMs) stay draft-only unless the user explicitly sends or approves them.
  - Never fake or bypass real physical platform locks (such as branch protection requiring a teammate's approving review).
  - Never edit another teammate's draft stack.
  - Never guess past a clear entity or data mismatch (stop and surface the mismatch).
  - Never claim a deploy, merge, upload, or green CI without reading the live state back.
  - Never send noisy empty-run or "(no change)" pings.

## 2. Authority and Explicit "Done" Criteria

1. Define concrete, verifiable "done" criteria up front per lane (sync/rebase status, CI checks, live eval/trace proof within budget, demo/handoff artifacts, and which physical locks remain).
2. Under full execution authority, keep reversible and internal engineering steps ungated: remote pushes, PR edits/restacks, undrafting, merges where platform rules allow, live evals/grading/tracing within budget, advisor sign-offs, and safe regenerable cache cleanups.
3. Whenever a lane finishes a wave and still has non-gated work left, immediately push it into the next wave instead of waiting for user nudges.

## 3. tmux Advisor + Worker Loop

When driving local CLI/tmux coding agents:
1. Pair an **advisor** session (decision, review, and scope authority) with a dedicated **worker** session (execution) using numbered `BRIEF-N.md` and `REPORT-N.md` handoff files plus a bounded watcher.
2. Route code, spec, answer-key, trace, and demo sign-offs through the advisor session and fix directly from its recommendations so the user is not the bottleneck.
3. Clear exhausted worker contexts before starting the next brief, and reuse existing virtual environments when local disk space is tight.

## 4. Bounded 5-Minute Push-to-Done Routine

1. For any active mission, spin up a bounded push routine (`@every 5m` with an explicit `expiresAt` deadline).
2. On each run, inspect every L1 lane owner and active worker:
   - If a lane paused with non-gated work remaining, nudge it immediately with concrete next steps.
   - If all lanes are actively running and nothing material changed, stay completely quiet.
   - Post a short checkpoint only on real milestones, wave completions, or newly hit physical locks.
3. Pause or delete the push routine as soon as all autonomous work is 100% done (only physical platform locks or human-only sign-offs remain).

## 5. Verify-Before-Delete Ops Hygiene

When freeing local disk space or cleaning old artifacts:
1. Clean safe regenerable caches first (package/build caches that aren't locked by live processes).
2. Before deleting large recordings, checkouts, or temp directories: check existing transcripts/history, have the advisor vet each item against active work, and back up any unique files.
3. Offload durable originals to cloud storage, verify exact byte size and MD5 checksum, write an agent-readable `INDEX.md` and manifest alongside lightweight transcripts/backups, and only then remove the local originals. Leave active databases and live volumes untouched unless approved.

## 6. Proof-First Reporting

- Lead with the short answer in plain, scannable human prose.
- Cite exact PR links/numbers, commit SHAs, trace IDs, measured spend vs budget, and disk figures.
- Always separate measured numbers from estimates or unknowns.
- Keep human asks in a compact **Needs you** section restricted to genuine human-only picks (physical platform locks, external sends, mismatches, or explicit scope trade-offs).
