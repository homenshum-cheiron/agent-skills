# Paper-style Page kit: start every new Page here

Layout feedback on report Pages came back round after round: too long, too big, cards instead of lists, screenshots too large.
This kit bakes the answers in, so a new Page starts right. A canvas is ONE file, so the kit is pasted into it.

## Where it runs

The Page components (`paper-kit.tsx`, `paper-kit-ard.tsx`, `template.canvas.tsx`) are written for the **Grok Bot canvas runtime**. They import `Page`, `Section`, `Text`, `Image` and React hooks from `grok/canvas`, and a finished Page is published with the canvas tools of that host. That runtime is not included in this repository.

The checkers (`check_page.py`, `snap_page.py`) render a Page locally in headless Chrome. They use `harness/canvas-shim.mjs`, an open stand-in that rebuilds the few canvas blocks the kit uses from plain React, with the spacing measured on a live canvas render. It is an approximation for layout checks. It is not the live renderer, so small pixel differences are expected. `lint_page.py` and `make_edits.py` only read source text, so they work anywhere.

## Set up the checker

```sh
cd skills/paper-style-page/kit
npm install                                   # esbuild, react, react-dom (not vendored in this repo)
python3 -m pip install playwright pillow      # pillow is only for redbox.py
bash tests/run_tests.sh                       # bad page must fail, template must pass, lint must be clean
```

Chrome or Chromium must be installed. If it is not on `PATH`, set `CHROME=/path/to/chrome`, or run `python3 -m playwright install chromium`. Set `ESBUILD=/path/to/esbuild` to use another esbuild.

## Quick start
1. `cp kit/template.canvas.tsx <task>/page.canvas.tsx`
2. Edit only the block under `// ---- PAGE BODY` (sample data and the `App` component). Leave the kit above it alone.
3. Run the checker before you show anything: `python3 kit/check_page.py <task>/page.canvas.tsx --assets <dir with pngs>`
4. Run the static lint too: `python3 kit/lint_page.py <task>/page.canvas.tsx`
5. Fix every FAIL and WARN. Then publish the new Page, or update an existing one with the region edits from `make_edits.py`.
6. Upload cropped images as Page assets and reference them as `asset:<name>.png`.

## Files
| File | What it does |
|---|---|
| `paper-kit.tsx` | The kit: problem tabs and card, mind map, metric tree, small SVG charts, numbered figures, screenshot carousel, nested and ranked lists. |
| `paper-kit-ard.tsx` | Optional: builds the requirement-doc (ARD) mind map from generated `PT_*` data. |
| `template_body.tsx` | The sample Page body (synthetic library-catalogue example). |
| `template.canvas.tsx` | Built file: imports + `paper-kit.tsx` + `template_body.tsx`. Start here. |
| `build_template.py` | Rebuilds `template.canvas.tsx` after a kit change. |
| `check_page.py` | Headless layout checker: height per tab, figure size, text-block length, console errors, captions, invisible SVG text. |
| `lint_page.py` | Static lint: open sections with no folded parent, duplicate or missing figure numbers, a table of contents. |
| `snap_page.py` | Readable screenshots: top, each tab, the mind map, the carousel. |
| `make_edits.py` | Turns "live source → new build" into a few region edits, and proves they reproduce the new build. |
| `redbox.py` | Crop a screenshot and draw red boxes and labels on it. |
| `harness/` | The open canvas stand-in and the HTML shell for the local render. |
| `sample-assets/` | Three placeholder screenshots used by the template. |
| `tests/` | `bad.canvas.tsx` (breaks every rule) and `run_tests.sh` (checker self-test). |

To change the kit, edit `paper-kit.tsx`, then `python3 build_template.py`, then `bash tests/run_tests.sh`.

## Page shape (the rules, in order)
1. `<Page width="column">`. Narrow column. Small body text. Little prose.
2. ONE plain sentence at the top (what is wrong, how big). Under it one line of emoji legend.
3. `ProblemTabs`, one tab per problem. Mount only the active tab's content (`{tab === "a" ? ... : null}`).
4. Inside a tab: `ProblemCard`, then a `FigRow` of small figures, then a `MetricTree`. Long detail goes in a collapsed `Section`.
5. The requirement doc (ARD) as a `MindMap`, below the tabs.
6. Everything else is a collapsed `<Section collapsible defaultOpen={false}>` with a one-line heading.
7. Budget: default height under 7,000 px per tab at 1280 px wide. `check_page.py` enforces it.

## The pieces
| Piece | Use | Notes |
|---|---|---|
| `ProblemTabs` + `ProblemCard` | `<ProblemTabs probs={P} active={tab} onPick={setTab} />` then `<ProblemCard p={cur} />` | Arrow, Home, End keys work. Each `Prob` has a one-sentence `statement`, a key-number `chip`, `why`, `fix`, `lands`, a status `mark`. |
| `MindMap` + `TNode` + `mdLeaf` | `<MindMap root={node} />` | Root > sections > claims. `mdLeaf("claim text ✅ \`source\`", "⚠️")` pulls a trailing backticked source to the line end and picks the status emoji. A leaf like `**Steps** 1. A. 2. B. 3. C.` splits into sub-leaves by itself. Opens two levels deep. Has Expand all, Collapse all, Reset. |
| `MetricTree` | `<MetricTree rows={[[label, today, after, change, "✅ source"]]} groups={[["🧭","🧭 Group name"]]} />` | Nested list: group > metric > today → after · change, source at the end. Never use a stack of metric cards. `groups` maps a leading emoji to a group name. |
| `MiniChart` + `groupedBar` / `shareBar` | `<MiniChart spec={groupedBar(cats, series, max, unit)} label="..." />` | Native SVG. Hover or focus a bar to see its value. For a single bar pass one series. `shareBar` is one thin stacked bar (parts of a whole). Legend is HTML. Wrap in `Fig`. |
| `Fig` + `FigRow` | `<FigRow><Fig n={1} w={300} cap="One line that says what it proves."> ... </Fig></FigRow>` | Numbered figure with a caption. Number figures in reading order. Put 2 or 3 figures side by side. |
| `ShotCarousel` + `Shot` | `<ShotCarousel shots={[{ n: 2, src: "asset:x.png", alt, ratio: "1200/700", cap }]} />` | 230 px thumbnails, prev/next, click opens a lightbox (Esc, arrows). Each `cap` says what the image proves. Make crops with `redbox.py`. |
| `ZoomImage` | `<ZoomImage src="asset:x.png" alt="..." ratio="1200/700" />` | One 260 px click-to-enlarge thumbnail. Put it inside a `Fig` so it has a caption. |
| `NestList`, `RankList` | `<NestList groups={[["On main", ["✅ PR 15 · what it does"]]]} />`, `<RankList rows={rows} />` | `NestList`: group > one-line items. `RankList`: rows of `[rank·method, gain, cost, effort, status]`, top 3 shown as a nested list, the rest folded. |
| `PaperInline` | used inside the pieces | Renders `**bold**`, `` `code` ``, inline links. Fill `KIT_TERMS` for dotted-underline term help. A pipeline Page that already has the same function as `PtInline` (with `PT_TERMS`): delete `PaperInline` from the pasted kit and rename its calls to `PtInline`. |
| `ArdMap` (`paper-kit-ard.tsx`) | `<ArdMap title="Catalogue search: requirement doc (ARD)" />` | Builds the mind map from the generated `PT_STRIP`, `PT_ANS`, `PT_BODY`. Put `PT_AGENT` in a collapsed Section under it. Delete any generated checklist, blockers, headline and chips code. |

## Rules the checker enforces (`check_page.py`)
Height, figure size (at most 1/2 column wide, 260 px tall), text blocks (60 words), console errors, captions, invisible SVG text. See the file header.

## Gotchas learned the hard way
* A canvas rejects `<script>` tags, so no Plotly or other CDN charts. Use `MiniChart` (native SVG).
* The canvas runtime recolours literal SVG colours using a guess about the page paper. Light text anywhere on the Page (white on a coloured node) can make it guess "dark" and hide dark SVG text. Inside `<svg>` use `MS_INK` for text and non-grey series colours (`MS_SLATE`, `MS_GREEN`, ...). Put legends in HTML. `check_page.py` fails on invisible SVG text. The local stand-in does not recolour, so it only catches SVG text that is already low-contrast.
* Page edits on the canvas host are exact-string replacements. For a big rewrite, diff your local file against the live source and pass the changed regions (at most 4 per call; do not run two edit calls at once, the second hits a conflict).
* Image and chart sizes: the `Image` tag scales to the column. Crop first, then show a thumbnail; never place a full screenshot inline.
* Only the active tab is mounted, so animations in hidden tabs are stopped. Keep it that way.
* The canvas host type-checks after every edit call. If a region only compiles together with a later one (for example dead code deleted while the old top still calls it), the call fails and the host keeps your source as a draft. Send the next regions to that draft; it publishes once everything type-checks. `make_edits.py LIVE NEW OUTDIR` builds the regions and proves they reproduce NEW.
* A canvas allows 20 assets and old ones count. Count the existing assets before you plan crops; reuse names with a `-vN` suffix only when needed.
* After the last edit, read the Page again and compare it with the tested build. They must be equal.
* Old Pages have many full-width `<Image>` tags inside folded sections. Swap them for `<ZoomImage>` so an opened fold still shows 260 px thumbnails.
* `check_page.py` ends with `WARN dead-code`: names declared once and never used. Delete them before you publish (the template keeps some unused kit imports on purpose).
* Heights: a long single-scroll Page can pass 40,000 px; the paper shape keeps each tab to a few thousand px because everything else is folded. Fold first, then trim.
* `check_page.py` only sees what is open, so run `python3 lint_page.py PAGE.canvas.tsx` too. It warns about a `<Section>` that is open and has no folded parent, a figure number used twice or missing, and a table of contents. A folded section heading that starts "Figure N." counts in the numbering.
* A pipeline Page that already has its own requirement-doc tree code can use `ArdMap` by keeping its branch builder and adding a small `ArdMap` that calls `MindMap`. Do not paste a second copy of the branch builder (`ardBranch`).
