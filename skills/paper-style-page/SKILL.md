---
name: paper-style-page
description: "Use when building or reworking a Page (canvas) report, research write-up or pipeline Page: start from the paper-style kit (problem tabs, mind-map requirement doc, nested metric lists, small SVG figures, screenshot carousels) and pass the layout checker before showing it."
---

# Paper-style Page

## Core principles (repeatable, reusable)
1. **One sentence first.** The top states what is wrong and how big, in plain words. If it takes two sentences, the problem isn't clear yet.
2. **One problem, one tab.** Each tab opens with the same card: the problem, one key number, why it matters, the fix, where it lands, and status.
3. **The figure carries the point and the text captions it.** Small numbered figures with one-line takeaway captions, two or three side by side.
4. **Lists over cards.** Metrics, pull requests and requirements go in nested multi-level lists (the requirement doc as a mind map), never stacks of boxes.
5. **Screenshots must prove something.** Crop, red-box, one-line caption, thumbnail with click to enlarge.
6. **Fold by default.** Only the point and the evidence stay open. Detail, code and caveats sit behind one-line headings, and nothing is deleted.
7. **Budgets beat taste.** Under about 7k px per tab, figures at most half the width and about 200 px tall, no open text block over 60 words. The checker enforces these before anyone sees the Page.
8. **Cut what doesn't help a decision.** No checklist steppers, what-blocks cards, stacked TL;DRs or tables of contents.
9. **Start from the kit, not a blank page.** Every piece of feedback goes into the template and the checker, so it is never given twice.

Goal: a Page that reads like an arXiv paper or textbook. It is compact and visual-first, the first draft already has the right shape, and no layout feedback rounds are needed.

The kit is in [kit/](kit/README.md). It holds the components, the template and the checkers. The components use the Grok Bot canvas runtime (`grok/canvas`). The checkers render with an open stand-in of that runtime. Read the kit README for the piece reference and the gotchas.

## Steps
1. New Page: copy `kit/template.canvas.tsx` and edit only the block under `// ---- PAGE BODY`. Existing Page: read its source, paste the kit in, and rebuild the body. Never hand-build these pieces from scratch.
   - If the Page already defines `PtInline`, drop `PaperInline` from the pasted kit.
   - For a pipeline Page with generated requirement-doc data, use `ArdMap` from `kit/paper-kit-ard.tsx`.
2. Shape, in order:
   - `<Page width="column">`.
   - ONE plain sentence at the top that says what is wrong and how big. Under it, a one-line emoji legend.
   - `ProblemTabs`, one tab per problem. Mount only the active tab.
   - In each tab: `ProblemCard` (statement, key-number chip, why, fix, where it lands, status), then a `FigRow` of 2 or 3 small numbered `Fig`s with one-line takeaway captions, then a `MetricTree`.
   - The requirement doc as a `MindMap`, open two levels, below the tabs.
   - Everything else in collapsed sections with a one-line heading. Agent-only detail goes under a collapsed Agent context.
   - Old full-width images inside folds become `ZoomImage` thumbnails.
   - Number figures once across the whole Page.
3. Never use:
   - a phase-stepper checklist
   - a What-blocks-this card list
   - stacks of metric cards (use `MetricTree` or `NestList`)
   - full-width charts or screenshots
   - stacked TL;DRs
   - a table of contents
4. Charts: `MiniChart` with `groupedBar` or `shareBar` (native SVG, hover values). A canvas blocks `<script>`, so no Plotly or CDN charts. Keep charts at most half the column wide and about 200 px tall.
5. Screenshots: crop and red-box them with `kit/redbox.py`. Show them in a `ShotCarousel` (230 px thumbnails, lightbox), each with a caption saying what it proves. A canvas holds at most 20 assets, and old unused ones still count, so budget crops.
6. Run `python3 kit/check_page.py <page.canvas.tsx> --assets <dir>` and `python3 kit/lint_page.py <page.canvas.tsx>`. Fix every FAIL and every WARN. The checker fails on:
   - over 7,000 px default height per tab at 1280 px
   - figures over half the column or 260 px tall
   - unfolded text blocks over 60 words
   - console errors
   - missing captions
   - invisible SVG text
   Then run `kit/snap_page.py` for screenshots of the top, each tab, the mind map and a carousel.
7. Publish:
   - For a new Page, write the tested file.
   - For an existing Page, `kit/make_edits.py` turns the live source and the new build into a few exact-string region edits.
   - Read the Page back and confirm it equals the tested build.
8. Send screenshots of the top and of one tab with the reply.

## Changing the kit
Edit `kit/paper-kit.tsx`, run `python3 kit/build_template.py`, then `bash kit/tests/run_tests.sh`: the bad page must fail and the template must pass. Add every new layout lesson to the kit README gotchas and, if it can be checked mechanically, to `check_page.py`.

See the [worked example](examples/worked.md).
