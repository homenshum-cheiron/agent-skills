# Example: a launch-readiness update, before and after (synthetic)

All names and numbers are invented for this example.

## Before: prose

The team finished the install script on Monday and it passed all 12 checks. After that we need a packaging step, which is mostly done, and then three independent checks can run: a Linux check, a macOS check, and a Windows check. The Linux and macOS checks passed, but the Windows check failed on 2 of 12 tests because of a path-separator bug. When all three pass we can publish. The decision for the owner is whether to publish for Linux and macOS now and ship Windows later, or wait for the fix, which looks like about one day of work.

## After: flow cards

**Title line: Two of three platforms are ready; the Windows fix adds about one day.**

> **1. Install script (done, Mon)**
> - 12 of 12 checks pass
> - No open issues

↓ then

> **2. Packaging (mostly done)**
> - Archive builds on all three platforms
> - Signing step not yet run

↓ then, in parallel (one box per platform)

> **3a. Linux: passed**
> - 12 of 12 tests
>
> **3b. macOS: passed**
> - 12 of 12 tests
>
> **3c. Windows: failed**
> - 10 of 12 tests
> - **Cause:** a path-separator bug
> - Fix estimate: about 1 day (a guess, not measured)

↓ merge

> **4. Result and decision**
> - Option A (default): publish Linux and macOS now, ship Windows after the fix
> - Option B: wait one day and publish all three together
> - Not verified: whether the signing step passes on Windows

## What changed

- The title line gives the point. The reader sees the split and the failed branch at once.
- The two options sit in the result box with a default, so the owner approves or adjusts.
- The prose and the cards hold the same facts. The cards add no claim.
- A two-sentence answer would have stayed prose.
