# Worked example (synthetic)

The returns-triage assistant, its numbers and its people are invented.

## Day one

A support manager asks for a triage assistant. Before any prototype, the agent copies the eleven headings into `ard/returns-triage.md` and fills what is known. Everything else becomes an owned gap. The result is [ard-discovery.md](ard-discovery.md).

```
python3 scripts/ard_check.py --gate discovery ard/returns-triage.md
RESULT: PASS (discovery)
```

The gaps now set the interview agenda: baseline minutes per ticket, one traced real ticket, the golden set, the accuracy bar.

## Before the build

```
python3 scripts/ard_check.py --gate build ard/returns-triage.md
line 19: unresolved placeholder in section 1
line 23: unresolved placeholder in section 2
line 41: unresolved placeholder in section 7
section 5: need 'Criteria agreed: YYYY-MM-DD' (acceptance criteria agreed in writing)
RESULT: FAIL (build)
```

The build waits. The support manager supplies the baseline and agrees the criteria on a date. The gaps are replaced with sourced numbers, and `Criteria agreed:` is written.

## Before go-live

The gate also needs `Bar locked:` with a date and a provenance row that names the saved query and the run. A stale evaluation after a pipeline change fails the review, because section 0 carries a new pipeline version and the decision log has no baseline rerun.

## What the check did not prove

It did not prove that the baseline is true or that the bar is fair. A person reads the document for that.
