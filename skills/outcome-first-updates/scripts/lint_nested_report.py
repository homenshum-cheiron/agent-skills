#!/usr/bin/env python3
"""Fail (exit 1) when an acknowledge-then-nested-report reply breaks its shape.

Usage: lint_nested_report.py FILE|-

Checks: at most two sentences before the first bullet, seven words or fewer in each bullet, two or more
nesting levels, no prose after the list starts, and links only inside a last top-level "Files" branch.
Fenced code, tables, headings and quoted lines are skipped. This counts words; it does not judge whether the report is true.
"""
import re
import sys

MAX_WORDS = 7
BULLET = re.compile(r"^(\s*)[-*+]\s+(.*\S)\s*$")
LINK = re.compile(r"\[[^\]]*\]\([^)]*\)|https?://\S+")


def word_count(text):
    text = re.sub(r"`[^`]*`", "CODE", text)          # a code span is one word
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", "LINK", text)  # so is a link
    text = re.sub(r"[*_~]", "", text)
    return len([w for w in text.split() if re.search(r"\w", w)])


def lint(text):
    problems, bullets, preamble = [], [], []
    fenced = False
    for raw in text.splitlines():
        if raw.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or raw.lstrip().startswith((">", "|", "#")) or not raw.strip():
            continue
        match = BULLET.match(raw)
        if match:
            bullets.append((len(match.group(1).expandtabs(4)), match.group(2)))
        elif not bullets:
            preamble.append(raw.strip())
        else:
            problems.append(f"prose after the list starts; move it to a bullet or a linked file: {raw.strip()[:60]}")
    if not bullets:
        return ["no bullet list found"]

    sentences = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(preamble)) if re.search(r"\w", s)]
    if len(sentences) > 2:
        problems.append(f"the acknowledgement has {len(sentences)} sentences; two at most")

    depths = sorted({indent for indent, _ in bullets})
    if len(depths) < 2:
        problems.append("the list has one level; nest the detail under a topic line")
    top = depths[0]
    last_top = max(i for i, (indent, _) in enumerate(bullets) if indent == top)
    files_branch = bullets[last_top][1].strip("*_ :").lower() == "files"
    for index, (indent, body) in enumerate(bullets):
        if word_count(body) > MAX_WORDS:
            problems.append(f"bullet has {word_count(body)} words, {MAX_WORDS} at most: {body[:60]}")
        if LINK.search(body) and not (files_branch and index > last_top):
            problems.append(f"link outside a last 'Files' branch: {body[:60]}")
    return problems


if __name__ == "__main__":
    source = sys.stdin.read() if len(sys.argv) < 2 or sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read()
    found = lint(source)
    print("PASS" if not found else "FAIL\n- " + "\n- ".join(found))
    sys.exit(1 if found else 0)
