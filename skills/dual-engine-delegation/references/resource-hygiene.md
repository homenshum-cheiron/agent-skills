# Resource hygiene

Parallel worktrees fill a disk and overload a laptop. A full disk corrupts more than the lane that filled it.

## Set limits before the run

| Resource | Example limit | At the limit |
|---|---|---|
| Free disk | Keep 20 GB free | Clean finished lanes, then pause the lowest lane |
| Load average | At or below the number of cores | Start no new worker |
| Swap | Not growing over several minutes | Drop one worker |
| Workers | Two or three | Queue the rest |

The numbers are illustrations. Measure your own machine. A machine that is swapping makes every worker slower, so three workers can finish later than two.

Read the state before you start a worker, for example with `df -h .`, `uptime`, and `vm_stat` or `free -m`.

**When the pre-start check is red.** A pre-start check fails when free disk is below the machine's limit or too many agent processes are already running. While it is red, small read-only checks may still run, such as recounting results, reading logs, or diagnosing without writes or heavy installs. Builds, full test suites and paid runs wait until the check passes. Stop any running job if free disk falls below a lower hard-stop level that you set before the run. Small read-only checks are the one exception to the limits in the table above.

## Rank the lanes

1. The lane a person is waiting for.
2. A lane in review.
3. A lane with a measured gain that is not finished.
4. Exploration.

Pause from the bottom. A paused lane keeps its branch, its result file, and its next action.

## Remove a worktree safely

Check every line. One "no" means keep it.

1. The lane is marked done or dropped in `CHECKLIST.md`.
2. `git -C <worktree> status --porcelain --ignored` shows nothing you need, including untracked and ignored files.
3. Its commits exist on the remote: `git -C <worktree> fetch`, then `git -C <worktree> branch -r --contains HEAD` prints the expected branch. For a dropped lane, that is its `record/*` branch. If you may not push, keep the worktree.
4. No process has it open: `lsof +D <worktree>` prints nothing.
5. You or your routine created it.

Then use `git worktree remove <worktree>` without a force option. If Git refuses, read why. Let it refuse.

## Caches

Delete only what a tool can rebuild and nothing is using: package caches, build output, test caches. Look at the size and the content first. Do not remove databases, recordings, downloaded data, or anything you cannot name.

Automatic cleanup is a separate permission. Without it, list the candidates with their sizes and ask.
