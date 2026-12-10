# Recommended process for paper-style Pages

1. **Run `check_page.py` and `lint_page.py` before showing the Page to anyone.** Most layout feedback (too long, too big, no caption, wall of text) is now a mechanical check, so a failing check never reaches the reader.
2. **Start every new Page from `template.canvas.tsx`.** The rounds of feedback are baked into the kit (tabs, mind-map requirement doc, nested metrics, small figures, carousel), so the first draft already has the right shape.
3. **Fold by default; the budget is 7,000 px per tab.** Anything beyond the one-sentence problem, small figures and the requirement doc goes in a collapsed Section with a one-line heading. The reader can still open it, and long stacks stop burying the point.
4. **Crop and box every screenshot with `redbox.py` before upload.** A 230 px cropped thumbnail with a red box and a one-line caption explains the point without a long read.
5. **Ship big edits as a local diff, then read the Page back and compare.** Hand-copying exact strings fails often; a diff-and-compare loop makes a large rewrite a few calls and proves the live Page equals the tested local build.
