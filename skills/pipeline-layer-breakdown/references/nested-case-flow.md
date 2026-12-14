# Nested end-to-end case flow

Use this format for a full scenario in Chat, a product spec, or a PR stack. Keep the layer table for comparisons. Carry one example from its request to its final output. Label synthetic inputs. A workflow stage does not automatically need its own agent.

## Display format: up to five levels

1. **Plain-English child pipeline name · current status**
   - **Behavior:** user-facing input → what happens → visible output. Name any human decision.
     - **Tools / API:** exact registered agent tools or HTTP method/path, separately labeled; otherwise “proposed” or “not applicable.”
       - **Gap / proof:** what's missing or works today, with the scenario, pass condition and direct evidence link.
         - **Delivery:** named PR stack → individual PR title and exact link/state if one exists. Proposed is not opened. Connect frontend and backend by user outcome; list repository-local stack order without inventing a cross-repo Graphite dependency.

Legend: ✅ Exists in checked code, 🟡 Partial or requires wiring, ⬜ Missing or proposed, 🔁 Loop. Include words, not emoji alone. A local prototype or registered endpoint does not mean signed-in behavior is verified. Do not force every branch five levels deep or invent a PR for unchanged behavior. Use common nouns at the top; put exact internal labels where an implementer needs them.

## Complete the case

- Name where inputs converge and how a real, representative input becomes an intermediate decision and a final artifact. List blockers, side effects and explicit human actions.
- For each loop, describe the trigger, tool/retry choice, stopping condition, and fallback. A source not found may need a new query. A known URL that cannot be read needs an extraction fallback, not more search. Keep existing cost and permission limits.
- For recording, keep original and target prototype visibly separate. Outline the specific missing control or the surrounding region and caption what's missing, what should happen and the responsible PR. Link original HTML, the actual video and the signed-in test separately. A recorded mock does not pass a real app test.

**Synthetic example:** 🟡 Approve a furniture order → ✅ quote reader shows today's price → ⬜ approval lacks an expired-quote check → proposed stack **Order acceptance**, PR **Reject expired quotes at approval** → negative proof: refresh the quote, attempt approval of the old version and verify it remains unapproved. Put the box around the approval action or missing error panel, not around the entire screen.
