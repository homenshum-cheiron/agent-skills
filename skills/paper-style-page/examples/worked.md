# Worked example (synthetic)

The library catalogue, the tools and every number are invented. The finished Page source is the kit's [template](../kit/template.canvas.tsx).

## The request

A teammate asks for a Page about a catalogue-search pipeline with two problems: the right record is often missing from the answer, and one lookup tool is slow.

## The weak first draft

One long scroll. A stacked TL;DR per problem, a phase-stepper checklist, a "What blocks this" card, metric cards in a row, full-width screenshots and a table of contents. A reader cannot tell which problem to focus on, or how big each one is.

## The paper-style rebuild

1. **One sentence at the top.** "The right catalogue record reaches the answer for only 30 of 100 searches (30%)."
2. **One tab per problem.** Tab 1 "Right record missing", tab 2 "Tool is slow". Each tab opens with a `ProblemCard`: statement, key-number chip, why it matters, the fix, where it lands, status.
3. **Small figures.** Figure 1 is a grouped bar (today versus after). Figures 2 to 4 are cropped placeholder screenshots in a carousel, each with a caption that says what it proves.
4. **Nested metrics.** A `MetricTree`: group > metric > today → after · change, source at the end.
5. **Mind-map requirement doc** below the tabs, open two levels.
6. **Folds.** Details, ranked methods and code changes sit in collapsed sections with one-line headings.

## The checks

```text
$ cd skills/paper-style-page/kit
$ python3 check_page.py template.canvas.tsx --assets sample-assets
column 700 px, budget 7000 px
  height tab:ptab-a           1321 px OK
  height tab:ptab-b           1064 px OK
PASS height
PASS size
PASS words
PASS console
PASS captions
PASS svg-text

$ python3 lint_page.py template.canvas.tsx
figures: 1(Fig@447), 2(shot@416), 3(shot@417), 4(shot@418), 5(Fig@453)

$ bash tests/run_tests.sh
ok: bad page fails
ok: template passes
ok: lint clean on template
```

`tests/bad.canvas.tsx` breaks every rule on purpose. The checker names each one: height 8,980 px over the 7,000 px budget, an image and a chart wider than half the column, a 90-word text block, a console error, two caption problems and invisible SVG text.

The render uses the open canvas stand-in in `kit/harness/`, not the live Grok Bot canvas runtime. On the live runtime, the same template measured 1,300 px and 1,040 px per tab, so the stand-in measured each tab within about 2 percent.
