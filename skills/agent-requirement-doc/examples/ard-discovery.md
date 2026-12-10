# ARD: returns-triage assistant (synthetic example)

Every name and number here is invented.

## 0. Header and outcome-first top line
- Pipeline: returns-triage assistant
- ARD owner: ops lead (example)
- ARD version: 0.1
- Pipeline version: not built yet
- Status: draft
- Target reader: the support manager, who decides whether to fund a pilot
- Outcome-first top line: Support agents spend a large share of each return ticket finding the order and the policy; a triage assistant could cut that. GAP(support manager): baseline minutes per ticket
- Changes made: none yet
- Before/after: not measured

## 1. Business problem and impact
- Scenario: a customer writes in about a damaged item; the agent looks up the order, the policy and the carrier status, then replies.
- Measurable outcome: median minutes from first reply to resolution.
- Baseline: GAP(support manager): volume per week, minutes per ticket, error rate

## 2. Current-state workflow
1. Open the ticket. 2. Look up the order. 3. Read the return policy for the item class. 4. Reply or escalate.
- Worked case: GAP(support SME): one real ticket traced end to end

## 3. Proposed agent scope
- In scope: draft a reply and cite the policy clause. Out of scope: issue refunds.
- Trigger: a new ticket tagged "return". Done: a draft reply with the order and clause attached.

## 4. Guardrails and human review
- Critical error: promising a refund the policy does not allow. Control: a human approves every draft.
- Entitlements: read orders, read policy, write drafts only.

## 5. Evaluation and success criteria
- Criteria: GAP(support manager): accuracy bar and critical-error rate
- Golden set: GAP(support SME): 50 past tickets with the right answer

## 6. Security and governance
- Data: customer names and order numbers. Credentials: kept in the help-desk vault (store name only).

## 7. Roles, risks, and timeline
- Business DRI: support manager. Engineering owner: GAP(engineering lead): name
- Risk: policy text changes without notice. Owner: support manager. Date: 2026-01-20

## 8. Visual artifact contract
- View: ticket sidebar. Reader: support agent. Decision: send, edit or escalate the draft.
- Every number and clause links to its source. States: loading, empty, partial, stale, failed, denied.

## 9. Data sources and run provenance
| Data source | Location or query | Run ID or time | Pipeline version | Trace link |
|---|---|---|---|---|
| none yet | n/a | n/a | n/a | n/a |

## 10. Open questions and decision log
- Q: Which carrier statuses count as delivered? Owner: support SME. Blocks: build
- Decision log:
  - 2026-01-12 | start the ARD before the prototype | gaps set the interview agenda | ops lead
