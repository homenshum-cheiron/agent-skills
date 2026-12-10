#!/usr/bin/env python3
"""Check the shape of an Agent Requirement Document (ARD). It checks shape, not truth.

Usage: python3 ard_check.py --gate discovery|build|go-live path/to/ard.md
Exit code 0 on PASS, 1 on FAIL. Secret-like strings are reported by line number only.
"""
import argparse
import re
import sys

SECTIONS = [
    "0. Header and outcome-first top line",
    "1. Business problem and impact",
    "2. Current-state workflow",
    "3. Proposed agent scope",
    "4. Guardrails and human review",
    "5. Evaluation and success criteria",
    "6. Security and governance",
    "7. Roles, risks, and timeline",
    "8. Visual artifact contract",
    "9. Data sources and run provenance",
    "10. Open questions and decision log",
]
HEADER_FIELDS = ["Pipeline:", "ARD owner:", "ARD version:", "Pipeline version:", "Status:",
                 "Target reader:", "Outcome-first top line:"]
BUILD_SECTIONS = {1, 2, 3, 4, 7}
BARE = re.compile(r"\b(TBD|TODO|FIXME)\b(?!\s*\(owner:)")
PLACEHOLDER = re.compile(r"GAP\([^)]*\)|TBD\s*\(owner:[^)]*\)")
SECRET = re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
DATE = r"\d{4}-\d{2}-\d{2}"


def split_sections(lines):
    """Return {index: (heading_line_no, [body lines])} for `## N. title` headings."""
    found, current = {}, None
    for no, line in enumerate(lines, 1):
        m = re.match(r"##\s+(\d+)\.\s", line)
        if m and not line.startswith("###"):
            current = int(m.group(1))
            found[current] = (no, line.strip()[3:].strip(), [])
        elif current is not None:
            found[current][2].append((no, line))
    return found


def check(text, gate):
    errors = []
    lines = text.splitlines()
    for no, line in enumerate(lines, 1):
        if SECRET.search(line):
            errors.append(f"line {no}: secret-like string (value not shown)")
    sections = split_sections(lines)
    last_line = 0
    for i, title in enumerate(SECTIONS):
        if i not in sections:
            errors.append(f"missing section: ## {title}")
            continue
        no, found_title, _ = sections[i]
        if found_title != title:
            errors.append(f"line {no}: section {i} title is '{found_title}', expected '{title}'")
        if no < last_line:
            errors.append(f"line {no}: section {i} is out of order")
        last_line = no
    for no, line in enumerate(lines, 1):
        if BARE.search(line):
            errors.append(f"line {no}: bare TBD/TODO/FIXME (write GAP(owner): name or TBD (owner: name))")
    if 0 in sections:
        header = "\n".join(l for _, l in sections[0][2])
        for field in HEADER_FIELDS:
            if not re.search(re.escape(field) + r"\s*\S", header):
                errors.append(f"section 0: field '{field}' missing or empty")
    if 10 in sections:
        for no, line in sections[10][2]:
            if re.match(r"\s*-\s*Q:", line) and not re.search(r"Owner:\s*\S", line):
                errors.append(f"line {no}: open question without 'Owner:'")
            if re.match(r"\s*-\s*Q:", line) and not re.search(r"Blocks:\s*(discovery|build|go-live|none)", line):
                errors.append(f"line {no}: open question without 'Blocks:' discovery|build|go-live|none")
    if gate in ("build", "go-live"):
        for idx in sorted(BUILD_SECTIONS):
            for no, line in sections.get(idx, (0, "", []))[2]:
                if PLACEHOLDER.search(line):
                    errors.append(f"line {no}: unresolved placeholder in section {idx}")
        body5 = "\n".join(l for _, l in sections.get(5, (0, "", []))[2])
        if not re.search(r"Criteria agreed:\s*" + DATE, body5):
            errors.append("section 5: need 'Criteria agreed: YYYY-MM-DD' (acceptance criteria agreed in writing)")
    if gate == "go-live":
        for no, line in enumerate(lines, 1):
            if PLACEHOLDER.search(line):
                errors.append(f"line {no}: unresolved placeholder (go-live allows none)")
        body5 = "\n".join(l for _, l in sections.get(5, (0, "", []))[2])
        if not re.search(r"Bar locked:\s*" + DATE, body5):
            errors.append("section 5: need 'Bar locked: YYYY-MM-DD'")
        rows = [l for _, l in sections.get(9, (0, "", []))[2] if l.strip().startswith("|")]
        if len(rows) < 3:
            errors.append("section 9: need a provenance table with at least one data row")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gate", choices=["discovery", "build", "go-live"], required=True)
    parser.add_argument("path")
    args = parser.parse_args(argv)
    with open(args.path, encoding="utf-8") as handle:
        errors = check(handle.read(), args.gate)
    for error in errors:
        print(error)
    print(f"RESULT: {'FAIL' if errors else 'PASS'} ({args.gate})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
