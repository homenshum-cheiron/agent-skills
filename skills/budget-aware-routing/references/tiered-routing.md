# Tiered routing across two subscription accounts

Use this when one person runs several coding CLIs on more than one subscription account, and long runs keep dying on a usage limit. It is a pattern with synthetic names and one dated example, not a live catalog. Pick the actual models from a fresh read, as the skill says.

## Stages

| Stage | Pick | Why |
|---|---|---|
| Scan | A small listed model, low effort, read only | Finding files and reading logs rarely needs judgment |
| Implement | A strong listed model, medium effort | High effort needs a written reason |
| Intermediate review | Two mid-size models from different vendors, separate contexts | Cheap, and they miss different things |
| Final gate | The strongest listed models, separate contexts, read only | Expensive, so it runs once, on a frozen target |

### Dated example (2026-12-27)

One set of picks on that date. It is an example, not a permanent default: model lists change, so check what your accounts offer first.

| Stage | Models |
|---|---|
| Scan | gpt-6-luna, gpt-6.1-terra or claude-haiku-5-5 |
| Implement | claude-opus-5-6 at medium effort; low for simple work, high for complex architecture |
| Intermediate review | claude-sonnet-5-6 and gpt-6.2-sol, both at medium effort |
| Final gate | claude-opus-5-6, claude-fable-5-2 and gpt-6.3-astra |

In that example (updated 2026-12-28), when usage balancing moves Implement work to Codex, the router runs gpt-6.3-astra, this setup's default Codex model, instead of Opus. A caller who names a model keeps that model.

### Review rules

Start the final gate only when both intermediate reviewers passed the same target with the same review prompt. Discard earlier passes when a review starts again, so a run that breaks off cannot leave an old pass behind. Identify the target by a commit or a hash of the files, and check it again after the review. Every reviewer ends with one verdict line. A missing, unclear or contradictory verdict counts as a fail.

This is one arrangement for work that needs a gate. It is not a reason to add reviewers to a task that a test can settle.

## One shared ledger

Keep a small local file that every launcher reads and writes: active runs, usage per window, reset times, and which account each stream of work uses. Do not put prompts, answers or credentials in it.

- Record unknown usage as null. Zero reads as "plenty left".
- Store when each number was observed. The newest observation wins, so an old snapshot cannot erase a cap that was just hit.
- When a reset time passes, the old percentage becomes unknown. Otherwise yesterday's 100% blocks today.
- Models that share one subscription share one pool. Do not invent a quota per model.
- Lock a separate file and replace the ledger atomically. If the ledger is unreadable, stop. Do not start a fresh one over it.

## Accounts and failover

- Keep a stream of work on one account, so its prompt cache stays warm. Place new streams by active runs and remaining usage.
- Fail over only when the CLI itself reports a plan limit. A model answer that mentions limits is not a limit. Neither is a generic 429, an overload or a crash.
- Use each account at most once per call. Tell the second attempt to inspect partial work first and not to repeat side effects.
- If both accounts are at a limit, stop with a distinct exit code and the earliest reset. Do not swap in a weaker model for a gate. The next-line stand-in is the only exception, and it does not apply to the final gate.
- When a required top-tier reviewer is capped, the next strongest eligible model may stand in, as a separate independent review in a fresh session. A cheaper model does not count. Keep the required review count and the independence rules. A second review uses a different model from the first. This stand-in does not apply to the final gate.
- Each run, live-probe a capped engine instead of trusting a stored reset date. Restore its roles only after a successful live probe and verified included capacity. Check a free usage reading before that probe.

Favor accounts with capacity and an upcoming reset when the task allows a choice. If no reset is near and capacity is tight, use efficient models for routine work, or move the work to another account that has capacity, as in the dated example above. Keep each required reviewer. Move work away from its usual account for extra headroom only when every quota window on the alternate account has a known reading.

## Stay on the subscription

An inherited API key or provider switch can move a run onto a billed path without a warning. Remove those variables from every child process, status checks included. Confirm the login type and the account before launch, and check settings files for helpers that add a key back. A terminal multiplexer passes on its server's environment, not the caller's, so remove them inside the window.

## Synthetic example

Stream `docs-fix` runs on account A. Its next run stops with "session limit, resets 3:00 PM". The launcher records account A as capped until 3:00 PM, moves the stream to account B, and starts the second attempt with a note to inspect the working tree. At 2:00 PM a status job writes a reading for account A taken at noon, 60% used. The cap stays, because it was observed later. At 3:01 PM account A's usage reads as unknown. The launcher does not restore account A on the clock alone. It live-probes account A and restores that account's roles only after the probe succeeds and included capacity is verified.

## Finish draft pull requests without stalling

Use these rules for every worker that builds, checks or reviews a draft pull request.

1. **Check the live development site early.** When the cloud sign-in needed for that site is active, run the live check right away instead of putting it off. Do not wait for merge before any capture. If the change cannot reach that site until it merges, capture the best pre-merge proof now and record the exact post-merge live check.
2. **Keep independent drafts apart.** Work on draft pull requests that do not depend on each other side by side, each in its own lane and not stacked on another. Use fast coding models for quick edit-and-test loops, and the strongest models for hard edge cases and final sign-off. One failing check must not hold up a clean pull request.
3. **Run one loop per pull request.** Fix, then run the live check, then return the proof to the lead. The lead publishes it in the pull request description after revalidating or recapturing it on the latest commit. Then get unanimous sign-off from the three final reviewers, then mark the draft ready for review. Do not stop between these steps. Workers do not publish the proof themselves. Except a live check that cannot run until merge, which is listed as blocked and never counted as passed.
4. **Ask people last.** Ask a person to review or approve only after every run, live check and test is completely done, except a live check that cannot run until merge, which is listed as blocked and never counted as passed.

## Plain status updates

- Write pull request one-liners and status updates in short, friendly plain English that a fifth grader can follow. Leave out jargon, even mild technical words, and internal codes.
- Put the matching issue-tracker ticket ID on every pull request or item, and update the linked ticket when a milestone lands.
- Prepare product-team updates and approval requests cleanly. Ask for human approval only after all runs and tests pass, except a live check that cannot run until merge, which is listed as blocked and never counted as passed.

## Parallel coding workers and merging

Use these rules when several coding workers change one repository at the same time.

1. **Give each worker its own copy.** Each parallel coding worker gets its own git worktree and branch for one task, with clear acceptance criteria. Workers never share a working directory and never edit `main` directly.
2. **Check before handoff.** A worker hands off only a clean diff with passing tests. If a check fails, send the work back to that worker with the exact error output, and repeat within a bounded repair loop.
3. **Merge one at a time.** Merge verified changes one by one onto an integration branch, and run the full test suite on the combined result after each merge. Update `main` only after all combined checks pass and the change is approved.

## Record taste and design decisions

While implementing, keep a running list of taste and design decisions encountered that weren't in the prompt, and output them at the end along with the other options considered for each one.
