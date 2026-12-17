# Worked example (Synthetic)

*Synthetic example for a generic vendor-onboarding checklist. All names, forms, and field numbers are invented.*

## Before (ambiguous labels and unnumbered tree)

```markdown
- Vendor onboarding output
  - Inputs: vendor tier, onboarding date, active contracts
  - Required items
    - Form B2 (rev 04/26)
    - Field 4 (tax ID)
    - The signature, field 12
    - SOC2 report (conditional)
  - Does not approve payment terms
  - Current status: local script works, API key pending
```

Problems:
- A reader without prior context does not know what `Form B2`, `Field 4`, `field 12`, or `SOC2` mean or why they are required.
- The tree mixes sequential stages (inputs -> required items) with non-sequential notes (scope boundaries and current status) without numbering or captions.

## After (zero-context plain English and numbered sequential stages)

```markdown
- **Vendor Onboarding Checklist** *(caption: one review checklist per new supplier before procurement activates the account)*
  - **Stage 1 — Inputs: what enters the check** *(caption: supplier details and review date)*
    - **1.1 Supplier risk tier:** e.g., Tier 1 (handles customer data), decided earlier during intake
    - **1.2 Governing date:** the explicit review date used to check which form editions apply
    - **1.3 Existing account records:** whether this supplier already has an active contract on file
  - **Stage 2 — Output: required onboarding items** *(caption: read-only checklist with plain-English explanations)*
    - **Always required:**
      - **Vendor Form B2** *(rev 04/26)* — the main supplier registration form collecting legal entity and banking details
      - **Vendor Form B2, Field 4 (taxpayer identification number)** — the supplier's official tax ID used for annual tax reporting
      - **Vendor Form B2, Field 12 (authorized signer's signature)** — the signature of the supplier's authorized official confirming the submission is accurate
    - **Conditional (depends on risk tier):**
      - **Service Organization Control 2 (SOC 2) security audit report** — an independent security-controls report required only when the supplier handles customer data
  - **Reference — Scope boundaries** *(caption: explicit limits, not part of the sequence)*
    - Does not negotiate or approve payment terms
    - Does not activate the supplier account in the billing system
  - **Reference — Current status** *(caption: snapshot as of review date)*
    - Local checklist generator passes unit tests; live vendor-directory lookup is pending API credentials
```
