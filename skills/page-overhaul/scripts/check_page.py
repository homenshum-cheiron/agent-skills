#!/usr/bin/env python3
"""Check the shape of an overhauled page written in Markdown.

Usage: check_page.py PAGE.md
Exit 0: every rule passed. Exit 1: findings, one per line as "rule: message".
Exit 2: the file could not be read.

It checks structure only. It cannot tell whether a number, a source, a picture
or a scenario is true.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PARTS = ["Why this section", "Pain point", "Change", "Before and after", "Performance", "Scenario", "Sources"]
STEP = re.compile(r"^Step (\d+) of (\d+) · Stage ([A-Z])(?: · builds on Step (\d+))?$")
PROOF = re.compile(r"\b(measured|derived|estimated)\b", re.I)
DATED = re.compile(r"^\s*[-*] \d{4}-\d{2}-\d{2}\b")
MAX_PARAGRAPH, MAX_FIRST_SCREEN = 70, 200


def words(text):
    return len(re.findall(r"\S+", text))


def has_picture(lines):
    return any(re.search(r"!\[[^\]]*\]\(", x) or x.strip().startswith("```mermaid") for x in lines)


def no_diagram(lines):
    return any(re.match(r"\s*No diagram: \S+", x) for x in lines)


def table_with(lines, first, second):
    """A table whose header has both cells, a separator row and one data row or more."""
    for i, line in enumerate(lines[:-2]):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and first in cells and second in cells:
            if re.match(r"\s*\|[\s:|-]+\|\s*$", lines[i + 1]) and lines[i + 2].lstrip().startswith("|"):
                return True
    return False


def split(lines, level):
    """[(title, body lines)] for headings of this level; text before the first one is dropped."""
    out, mark, fenced = [], "#" * level + " ", False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith(mark):
            out.append((line[len(mark):].strip(), []))
        elif out:
            out[-1][1].append(line)
    return out


def long_paragraphs(lines):
    """Word counts of plain paragraphs over the limit, outside code, tables and <details>."""
    found, block, fenced, details = [], [], False, 0

    def flush():
        if block and words(" ".join(block)) > MAX_PARAGRAPH:
            found.append((words(" ".join(block)), " ".join(block)[:40]))
        block.clear()

    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            fenced = not fenced
            flush()
            continue
        details += s.lower().count("<details") - s.lower().count("</details>")
        if fenced or details > 0 or not s or s.startswith(("#", "|", "<", ">")):
            flush()
            continue
        if re.match(r"([-*]|\d+\.) ", s):
            flush()
        block.append(s)
    flush()
    return found


def check(text):
    issues, lines = [], text.splitlines()
    sections = split(lines, 2)
    cards = []                                   # (index, n, m, stage, builds_on, title, body)
    for i, (title, body) in enumerate(sections):
        first = next((x.strip() for x in body if x.strip()), "")
        m = STEP.match(first)
        if m:
            cards.append((i, int(m[1]), int(m[2]), m[3], int(m[4]) if m[4] else None, title, body))
        elif first.startswith("Step "):
            issues.append(f"step-line: '{title}' needs 'Step N of M · Stage A' and, after step 1, ' · builds on Step K'")

    # First screen.
    if not sections or sections[0][0] != "Read this first":
        issues.append("first-screen: the first section must be '## Read this first'")
    else:
        body = sections[0][1]
        if not (has_picture(body) or no_diagram(body)):
            issues.append("first-screen: add a map picture or a 'No diagram: <reason>' line")
        if words(" ".join(x for x in body if not x.lstrip().startswith(("!", "```")))) > MAX_FIRST_SCREEN:
            issues.append(f"first-screen: more than {MAX_FIRST_SCREEN} words")
        named = {int(n) for n in re.findall(r"\bStep (\d+)\b", " ".join(body))}
        missing = sorted({c[1] for c in cards} - named)
        if missing:
            issues.append("first-screen: does not name step " + ", ".join(map(str, missing)))

    # Step numbering.
    if not cards:
        issues.append("step-line: no step cards found")
    totals = {c[2] for c in cards}
    if len(totals) > 1 or (totals and [c[1] for c in cards] != list(range(1, totals.pop() + 1))):
        issues.append("step-line: steps must be numbered 1 to M in order, with one M")
    stages = [c[3] for c in cards]
    if stages != sorted(stages):
        issues.append("step-line: stages must run in order (A, then B)")

    for i, n, m, stage, builds_on, title, body in cards:
        where = f"step {n}"
        if n > 1 and (builds_on is None or builds_on >= n):
            issues.append(f"step-line: {where} must say which earlier step it builds on")
        parts = split(body, 3)
        names = [p[0] for p in parts]
        if names != PARTS:
            issues.append(f"parts: {where} needs these parts in this order: " + ", ".join(PARTS))
            continue
        part = dict(parts)
        if not table_with(part["Before and after"], "Before", "After"):
            issues.append(f"before-after: {where} needs a table with Before and After columns and one row or more")
        perf = " ".join(part["Performance"])
        checkpoint = re.search(r"Checkpoint: Stage ([A-Z])", perf)
        if not (re.search(r"\d", perf) and PROOF.search(perf) or "No performance change" in perf
                or checkpoint and checkpoint[1] in stages):
            issues.append(f"performance: {where} needs a number marked measured, derived or estimated, "
                          "'No performance change', or a named checkpoint")
        sources = " ".join(part["Sources"])
        if not (re.search(r"\]\(\S+\)", sources) or re.search(r"No source found in: \S+", sources)):
            issues.append(f"sources: {where} needs a link or 'No source found in: <places checked>'")
        if not (has_picture(body) or no_diagram(body)):
            issues.append(f"picture: {where} needs a picture or a 'No diagram: <reason>' line")
        change = " ".join(part["Change"]).strip()
        if change.startswith("Proposed") and not any(
                re.match(r"\s*Prototype, not built: .*\]\(\S+\)", x) or re.match(r"\s*No prototype: \S+", x) for x in body):
            issues.append(f"prototype: {where} proposes a change, so it needs "
                          "'Prototype, not built: [..](..)' or 'No prototype: <reason>'")

    # One checkpoint per stage, after the last card of that stage.
    for stage in sorted(set(stages)):
        last = max(c[0] for c in cards if c[3] == stage)
        found = [(i, body) for i, (title, body) in enumerate(sections) if title == f"Checkpoint: Stage {stage}"]
        if not found or found[0][0] < last:
            issues.append(f"checkpoint: Stage {stage} needs '## Checkpoint: Stage {stage}' after its last step")
            continue
        body = found[0][1]
        if not any(re.match(r"\s*Measure: \S.* against \S", x) for x in body):
            issues.append(f"checkpoint: Stage {stage} needs 'Measure: <measure> against <comparator>'")
        if not table_with(body, "Start", "After"):
            issues.append(f"checkpoint: Stage {stage} needs a table with Start and After columns")
        if not any(DATED.match(x) for x in body):
            issues.append(f"checkpoint: Stage {stage} needs a run log with one dated entry or more (YYYY-MM-DD)")
        if not any(re.match(r"\s*Stop rule: \S+", x) for x in body):
            issues.append(f"checkpoint: Stage {stage} needs 'Stop rule: <when to stop>'")

    for count, start in long_paragraphs(lines):
        issues.append(f"paragraph: {count} words in the paragraph that starts '{start}' (limit {MAX_PARAGRAPH})")
    return issues


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"cannot read {argv[1]}: {error}")
        return 2
    issues = check(text)
    for issue in issues:
        print(issue)
    print(f"{len(issues)} finding(s)" if issues else "ok: shape checks passed; truth of the content was not checked")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
