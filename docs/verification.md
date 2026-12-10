# Verification scope

The included checks can establish local package consistency and helper behavior. They cannot establish that any model will follow every instruction, that an external service works, or that a product is ready to release.

## Reproduce

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
python3 skills/proof-before-review/scripts/check_packet.py skills/proof-before-review/examples/packet.json
python3 skills/proof-before-review/scripts/score_coverage.py skills/proof-before-review/examples/coverage.json
python3 skills/measure-the-path/scripts/summarize_intervals.py skills/measure-the-path/examples/spans.json
python3 skills/archived-trace-tables/scripts/trace_tables.py report skills/archived-trace-tables/examples/report-data.json -
python3 skills/walk-the-document/scripts/docwalk.py outline skills/walk-the-document/examples/sample-guideline.md --depth 2
python3 skills/page-overhaul/scripts/check_page.py skills/page-overhaul/examples/page.md
python3 skills/explain-a-code-change/scripts/check_artifact.py skills/explain-a-code-change/examples/retry-with-backoff.html
bash skills/paper-style-page/kit/tests/run_tests.sh
python3 skills/agent-requirement-doc/scripts/ard_check.py --gate discovery skills/agent-requirement-doc/examples/ard-discovery.md
python3 skills/narrated-story-clip/scripts/check_story.py heard skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/transcript.txt
python3 skills/measure-the-path/scripts/check_trace_record.py skills/measure-the-path/examples/trace-hypothetical.json
python3 skills/match-methods/scripts/check_report.py skills/match-methods/examples/report-hypothetical.json
python3 skills/match-methods/scripts/check_report.py skills/match-methods/examples/report-hypothesis-only.json
python3 scripts/check_autonomy_map.py docs/autonomy-map.json
python3 skills/eval-scorecard/scripts/scorecard.py skills/eval-scorecard/examples/cases.csv --cost-scope "model only"
python3 skills/focus-routines/scripts/focus_check.py --selftest
python3 skills/focus-routines/scripts/design_gate.py --selftest
python3 skills/focus-routines/scripts/tier_route.py --selftest
python3 skills/worker-brief/scripts/lint_brief.py skills/worker-brief/examples/worked.md
python3 skills/brief-and-forecast/scripts/forecast_packet.py check skills/brief-and-forecast/examples/packet.json
```

The packet command checks a deliberately synthetic local example. The coverage command checks mark arithmetic for another synthetic example. Neither is evidence for a real pull request. Exit 0 from the coverage scorer means the nine marks are well formed. It does not mean every prompt was supported.

## What the checks cover

- Frontmatter names and required descriptions; bounded entrypoint size; every skill has a worked example.
- The root README links to every skill entrypoint.
- Local Markdown link existence, in-folder skill links, and no symlinks.
- Proof packet malformed inputs, revision drift, missing/changed evidence, failed/not-run/blocked checks, and pass bookkeeping.
- Coverage marks: unknown or duplicate prompts, N/A without a rationale, a claimed report that does not match supported/applicable, and the fixture's 6/7 result.
- Interval overlap, nesting, gaps, invalid numbers, and a specified observation window.
- Recorded-trace tables: concurrent spans not added into wall time, contiguous intervals that cover the window, a span with no recorded end kept unknown, the time after such a span starts marked unknown and not unattributed, a zero-length span not filed as outside the window, a parent missing from the archive, partial coverage unless the row counts agree and nothing was cut, spans clipped to or outside the window, a repeated id and an end before its start refused, a partition whose stored intervals, totals or coverage status differ from a fresh computation refused before rendering, table cells that cannot break a table, a null cell printed as Unknown, a relative source pointer printed as text and an http(s) source as a link, an absolute path or another scheme refused, and an unwritable output reported with exit 2 and no traceback. Synthetic trace only.
- Document reader: section nesting, exact offsets for find and read, budget cuts with a continuing cursor, page and line ranges, files without headings, non-ASCII text, and refused requests.
- Page-shape gate: a missing or renamed first screen, a step not named there, a step line without its stage or the step it builds on, steps or stages out of order, a missing or reordered part, a Before and After table without both columns, a number with no measured, derived or estimated mark, a missing source or picture line, a proposed change with no prototype line, a checkpoint that is missing, placed before its stage ends, or without measure, table, dated run log or stop rule, and a plain paragraph over 70 words outside a collapsed block. Synthetic page only.
- Code-change page gate: a script, style or link loaded from the network, layers out of order or misnamed, more or fewer than one `requestAnimationFrame` call site, a timer in the script, a missing control, no reduced-motion rule, a number with no kind or no source, no "Not measured" line, a node with no actor, proposed work with no dashed style, an svg with no label, and a story step with no snippet or a snippet with no file, lines, commit or status. Synthetic page only. A run of the page's stub program checks the measured numbers when Node is installed. A person still opens the page and checks that the facts and the look are right.
- Paper-style layout checker: a deliberately bad Page fails on height, figure size, text-block length, console errors, captions and invisible SVG text, and the kit template passes. The static lint checks open sections, figure numbering and a table of contents. The checker renders with an open stand-in for the Grok Bot canvas runtime, so it checks layout, not the live look. Synthetic template only. Needs Node with esbuild and React (`npm install` in the kit), python playwright and Chrome or Chromium.
- Agent requirement document checker: the synthetic example passes the discovery gate and fails the build gate on its owned gaps. A filled copy passes build and go-live. A missing, renamed or reordered section, a bare placeholder, an open question without an owner, and a secret-like string each fail, and the string is never printed. The checker reads headings, labels and dates. It does not judge whether a baseline is true or a bar is fair. Synthetic example only.
- External research first and stick-figure direction animation are instructions only. They ship no script, and no test here shows that a model follows them. The animation snippets were not run in a browser for this repository.
- Story-clip checker: a step with no text or more than 40 words, a key phrase in no step, a cloned voice without consent, a recording named in the story file, a page that did not finish, a caption that differs from the story, start times that do not rise, a spoken line longer than its slot, a transcript with a cut-off ending or lines in the wrong order, two missing key phrases, and entries of the wrong type reported as a finding or exit 2 with no traceback. It reads text and numbers; no audio or video is included or checked, and nothing checks that a line is spoken over the right step.
- Trace records: missing time or tokens stored as a number, overlapping spans reported as wall time, a hypothesis labeled measured, a verdict treated as permission, and a prompt body exported under the minimal policy.
- Report records: prose that disagrees with a figure, a chart series that disagrees with its table, a numeric chart on a hypothesis-only report, and a recommendation treated as permission.
- Instruction scan: effort above a configurable cap (negated and quoted mentions ignored), non-instruction files skipped, past-dated pending lines, missing home paths, banned-versus-allowed pairs, duplicated copies, loader-size warnings, dated reports that never overwrite, and the `--fail-on-findings` exit code. Synthetic files only.
- Skill installer: dry run changes nothing, only existing host folders are used by default, existing folders are never overwritten, `--remove` deletes only its own links, and folder overrides and `--copy` work. Uses a temporary `HOME`.
- Focus principles: each of the eleven `principle-*` folders has frontmatter that parses, a name that matches its folder, an "Apply when" description, `disable-model-invocation: true`, a short body that names its check, and a synthetic worked example; `focus-routines` indexes every one, and the README lists every one.
- Focus routines: each of the seven state checks can fail, missing data is unverified and a broken file is inconclusive; design-first order by commit position (including same-second commits), thin or deleted design files, the exemption limit and its reason, and the ledger; the tier decision in and out of a block, on a weekend, at block edges and with a stale or broken state file; and the example hook on real pushes to a throwaway bare repository (block, pass, scope, grandfathering, chaining, broken setup, delete). Synthetic state only.
- Work-reply and worker-brief checkers: missing or reordered labels, a Done? line that does not start with Yes / No / Partly, a buried decision block, a problem or guardrail line with no reason, a Job section that is mostly numbered steps, and a long reply with no write-up path. Synthetic examples only.
- Forecast packets: a probability that is not the counted prior plus its adjustments, a vague or missing base rate, a no-cases prior without two checked records and a reason, a confirmed claim without source, quote or date, an inferred claim with no known parent, an empty not-checked list, an unzoned or past deadline, a group that does not sum to 100%, a missing pre-mortem or action cost, and entries of the wrong type reported as findings or exit 2 with no traceback. `render` runs the check first. Ledger: no default location, nothing logged from a failed packet, an unknown key or a silent second resolution refused, a correction appended, a forecast logged after its outcome or after its deadline refused, a second log of one key refused, and the first logged row scored even when a later row is appended by hand. Synthetic packet only.
- Nested-report checker: the stored example reply passes as printed, more than two acknowledgement sentences, a bullet over seven words, a one-level list, prose after the list, a link outside a last Files branch, and skipped code blocks. It counts words; it does not judge the report.
- Example prompt hook: the expected reminder list for 24 synthetic prompts, silence and exit 0 on bad input, a should-trigger and a should-not-trigger prompt for every skill, every skill named in the ingestion design, and every rule-line skill named in its proposed always-on block. No host loads the hook and no model reads the reminder in these tests. The other 118 routing prompts are a prepared set with no model result.

## What remains human or runtime work

- Whether a scenario matches the user's actual goal and the expected output is independent.
- Whether a test is meaningful, a receipt is authentic, a coverage rationale is true, or declared check coverage is complete.
- Whether a handoff has stopped the old writer; a JSON field is not a lock.
- Whether reading a document by place improves answers or cost on real long documents; no benchmark result is included.
- Whether a method match improves a real task. `match-methods` ships no runner and no score. Publishing it is not a product improvement.
- Whether the collection is autonomous or self-improving. `scripts/check_autonomy_map.py` only checks that the qualitative map does not claim a number or a demonstrated path. A passing map is not that proof.
- Whether the focus routines shorten real work, whether a done-picture is a good one, and whether a design is sound. The checks see shape, timing and commit order only. The example hook was not installed anywhere by these checks.
- Actual host installation/discovery, model behavior, live provider compatibility, authorization, and spending controls.
- Confidentiality and legal review. The publication scan flags common patterns but is not a complete secret or privacy audit.

A successful local check is necessary evidence for its own narrow claim, not permission to publish or merge.
