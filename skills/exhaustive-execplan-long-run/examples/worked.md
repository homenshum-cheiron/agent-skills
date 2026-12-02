# Worked example (hypothetical, no real data)

Every number and source below is invented to show the shape of a plan. Nothing here is a measurement of any real product, team, or model.

Scenario: a documentation site, "Northwind Manuals", wants a citation-check step so that every published how-to page lists the pages it relied on, with a short exact quote and a retrieved date. The owner asked for a plan covering what to build first and with what budget.

## Glance

Goal: a one-page plan and a passing check script that flags any published how-to page missing a citation block, verified by running the script on a 12-page fixture.
Now: Milestone 2, the check script, is in progress. Next: run it on the fixture.
Budget burn: money $0 of $15 cap (MEASURED) | subscription usage not reported (UNVERIFIED) | owner hours 0.25 of 1
Waits on owner: nothing
Top risk: the style guide may already require citations, which would shrink the work to enforcement only.
As of: 2030-03-04 09:40 PT

## Goal contract (excerpt)

Outcome: every how-to page in the published tree has a citation block, or the check script fails the page.
Verification surface: a rerunnable script exits 0 on a fixture of 10 valid pages and 2 missing-citation pages, and exits 1 only on the two bad pages.
Constraints: do not change published page text in this plan; the first slice is the check, not a rewrite.
Boundaries: the `docs-site/` folder and the plan folder. No paid API calls without a cap.
Iteration policy: riskiest unknown first (does a citation standard already exist?), then the check, then a later rewrite milestone.
Blocked stop condition: if the published tree cannot be listed after three attempted paths, report what was tried and what access would unlock it.

## Source ledger (excerpt)

| id | location | retrieved | size | read in full | passes | key passages | notes |
|---|---|---|---|---|---|---|---|
| S1 | `style-guide.md`, in-repo | 2030-03-03 16:10 PT | 420 lines | yes | 1, 2 | "How-to pages should name their sources." (line 88) | no required block format |
| S2 | `CONTRIBUTING.md`, in-repo | 2030-03-03 16:25 PT | 80 lines | yes | 1, 2 | no mention of citations | null result, logged |
| S3 | imagined vendor "cite-lint" README | not fetched | — | no | — | — | NOT READ; later milestone if a vendor is chosen |

## Claim list (excerpt)

- C1 (S1, CONFIRMED): the style guide asks how-to pages to name sources, but does not specify a block format.
- C2 (S2, CONFIRMED): contributing rules are silent on citations. This is a finding, not a proof that no rule exists elsewhere.
- C3 (none, UNSUPPORTED): "most pages already have citations." Dropped after a fixture count showed 2 of 12 pages with any source line.

## Decision Log (excerpt)

- Decision: build a check script before any page rewrite. Rationale: the riskiest unknown is whether pages already comply, and a rewrite without a failing check cannot be verified. Evidence: C3 dropped; fixture count 2 of 12. Date: 2030-03-03. Author: the agent. Authorized by the owner's request for a plan with a check.
- Decision: spend cap stays at $15, with this slice at $0. Rationale: the fixture and script are local. Date: 2030-03-03. Authorized by the owner's cap.

## Completion audit (excerpt, mid-run)

| # | requirement | evidence needed | evidence found | covers it? | verdict |
|---|---|---|---|---|---|
| 1 | One-page plan naming the first slice and the budget | the plan file in the task folder | `citation-check-plan.md` with Glance and budget | yes | PROVEN |
| 2 | Script exits 0 on 10 valid fixture pages and 1 on the two bad pages | command output on the current tree | not yet run | — | NOT PROVEN |
| 3 | No published page text changed | diff of `docs-site/` against the start revision | not yet captured | — | INCONCLUSIVE |

## Status reply (from Glance)

Waits on the owner: nothing. Milestone 2, the check script, is in progress; the plan and the fixture exist; the script has not been run, so the audit is not done. Budget: $0 of $15 (MEASURED), owner hours 0.25 of 1. Next move: run the script on the fixture and fill audit rows 2 and 3.
