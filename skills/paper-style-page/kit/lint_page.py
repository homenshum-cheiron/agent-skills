#!/usr/bin/env python3
"""Static lint for paper-style Pages: things check_page.py cannot see because it only looks at what is open.

usage: lint_page.py PAGE.canvas.tsx
Reports (exit 0 always, it reports and does not fail the build):
  * a <Section> with no `collapsible` whose PARENT sections are all open too, so it shows without a click.
    A Section inside a folded parent is fine.
  * a figure number used twice, or a gap in the numbering. Figures are <Fig n={..}>, carousel shots { n: .., src: "asset:" }
    and section headings that start "Figure N.".
  * a <TableOfContents> in the body.
"""
import re, sys
s = open(sys.argv[1]).read()
warn = []
stack = []  # list of (is_fold, heading)
tok = re.compile(r"<Section\b|</Section>")
for m in tok.finditer(s):
    if m.group(0) == "</Section>":
        if stack: stack.pop()
        continue
    # read the opening tag up to the '>' that closes it (skip '>' inside braces/strings roughly by scanning)
    i = m.end(); depth = 0; q = None
    while i < len(s):
        c = s[i]
        if q:
            if c == q: q = None
        elif c in "\"'`": q = c
        elif c == "{": depth += 1
        elif c == "}": depth -= 1
        elif c == ">" and depth == 0: break
        i += 1
    tag = s[m.start():i]
    if tag.rstrip().endswith("/"):  # self closing
        continue
    fold = "collapsible" in tag
    # a <Section> written inside a function whose call site is wrapped in a folded <Section> counts as folded
    if not fold:
        fn = None
        for fm in re.finditer(r"\n  function (R_\w+)\(", s[:m.start()]): fn = fm.group(1)
        if fn:
            for cm in re.finditer(r"\{" + fn + r"\(\)\}", s):
                pre = s[max(0, cm.start() - 400):cm.start()]
                k = pre.rfind("<Section")
                if k >= 0 and "collapsible" in pre[k:] and "</Section>" not in pre[k:]:
                    fold = True
    h = re.search(r"heading=[\"']([^\"']*)[\"']", tag) or re.search(r"heading=\{([^}]*)\}", tag)
    if not fold and not any(f for f, _ in stack):
        warn.append("open section with no folded parent (line %d): %s" % (s[:m.start()].count("\n") + 1, h.group(1)[:80] if h else "?"))
    stack.append((fold, h.group(1) if h else ""))
nums = []
for m in re.finditer(r"<Fig n=\{(\d+)\}", s): nums.append((int(m.group(1)), "Fig@%d" % (s[:m.start()].count("\n") + 1)))
for m in re.finditer(r"\{ n: (\d+), src: \"asset:", s): nums.append((int(m.group(1)), "shot@%d" % (s[:m.start()].count("\n") + 1)))
for m in re.finditer(r'heading="Figure (\d+)\.', s): nums.append((int(m.group(1)), "heading@%d" % (s[:m.start()].count("\n") + 1)))
seen = {}
for n, w in nums: seen.setdefault(n, []).append(w)
for n in sorted(seen):
    if len(seen[n]) > 1: warn.append("figure %d used %d times: %s" % (n, len(seen[n]), ", ".join(seen[n])))
if seen:
    miss = [n for n in range(1, max(seen) + 1) if n not in seen]
    if miss: warn.append("figure numbers missing: %s" % ", ".join(map(str, miss)))
if re.search(r"<TableOfContents\b", s): warn.append("table of contents present")
for w in warn: print("WARN " + w)
print("figures: " + ", ".join("%d(%s)" % (n, "/".join(seen[n])) for n in sorted(seen)))
