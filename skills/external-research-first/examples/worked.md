# Worked example (synthetic)

All sources, links and figures below are invented to show the shape of the answer.

## The question

"How do small teams usually approve a new software vendor before the first payment, and does our onboarding checklist match?"

## What goes wrong without the skill

The agent reads the internal checklist first, finds a one-line "get approval" step, and repeats it as if it were the process. The answer sounds complete, and it describes only what the team wrote down.

## With the skill

**Step 1, web first.** Four searches with different wording: "vendor onboarding approval process small company", "new vendor security questionnaire who reviews", "vendor due diligence checklist before first invoice", "procurement approval thresholds startup".

**Step 2, open and quote.** Two pages are kept and two dead links are dropped.

**Step 3, then internal.** The onboarding checklist and the finance runbook are read.

**Step 4, merged answer**

| Step | Claim | Label |
|---|---|---|
| 1 | The requester describes the need and the data the vendor will touch | 🌐 example-procurement-guide.test, "state what data the tool will access" |
| 2 | Someone reviews the vendor's security questionnaire before approval | 🌐 example-standards-body.test, "review the completed questionnaire" |
| 3 | A second person approves spend above a set amount | 🌐 forum thread, color only |
| 4 | Our checklist records the requester and the amount | 🏢 `docs/vendor-checklist.md` |
| 5 | Our checklist has no step for the questionnaire review | 🏢 `docs/vendor-checklist.md`, compared with step 2 |
| 6 | The review probably takes a few days | ⚠️ inferred from one guide's wording. No source gives a number |

**Step 6, still missing.** No source says who signs off when the reviewer is also the requester. A finance lead could confirm the local rule.
