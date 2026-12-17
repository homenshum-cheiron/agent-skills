#!/usr/bin/env python3
"""Lightweight structural lint for zero-context plain English and sequential trees.

Heuristic check only; passing this script does not prove semantic clarity.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

INLINE_CODE_RE = re.compile(r"`[^`]*`")
BARE_FIELD_RE = re.compile(
    r"\b(?:field|section)\s+\d+(?:\.\d+)*\b",
    re.IGNORECASE,
)
UNNUMBERED_STAGE_RE = re.compile(
    r"^\s*(?:[-*]|#{1,6})\s+\*{0,2}Stage\b(?!\s+\d)",
    re.IGNORECASE,
)


def check_text(text: str) -> list[str]:
    issues: list[str] = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        if UNNUMBERED_STAGE_RE.search(line):
            issues.append(
                f"line {lineno}: Stage heading has no sequence number (use e.g. 'Stage 1 — ...'): {stripped}"
            )

        outside_code = re.sub(r"^\s*[-*]\s+", "", INLINE_CODE_RE.sub("", line))
        if BARE_FIELD_RE.search(outside_code):
            has_explanation = (
                "—" in outside_code
                or " - " in outside_code
                or "(" in outside_code
                or ":" in outside_code
            )
            if not has_explanation:
                issues.append(
                    f"line {lineno}: bare field/section reference without inline explanation: {stripped}"
                )
    return issues


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: check_zero_context.py <markdown-file> [...]", file=sys.stderr)
        return 2
    all_issues: list[str] = []
    for raw_path in argv[1:]:
        path = Path(raw_path)
        if not path.is_file():
            all_issues.append(f"{path}: file not found")
            continue
        for issue in check_text(path.read_text(encoding="utf-8")):
            all_issues.append(f"{path}: {issue}")
    if all_issues:
        for item in all_issues:
            print(item)
        return 1
    print(f"Checked {len(argv) - 1} file(s); 0 structural issues found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
