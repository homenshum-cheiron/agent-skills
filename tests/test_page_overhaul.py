"""Shape gate for an overhauled page. Synthetic page only."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/page-overhaul"
SCRIPT = SKILL / "scripts/check_page.py"

spec = importlib.util.spec_from_file_location("check_page", SCRIPT)
CP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CP)

PAGE = (SKILL / "examples/page.md").read_text(encoding="utf-8")


def rules(text):
    return sorted({issue.split(":", 1)[0] for issue in CP.check(text)})


class Gate(unittest.TestCase):
    def swap(self, old, new, count=1):
        self.assertIn(old, PAGE)
        return PAGE.replace(old, new, count)

    def test_example_page_passes(self):
        self.assertEqual(CP.check(PAGE), [])

    def test_each_damage_names_its_rule(self):
        cases = {
            "first-screen": [self.swap("## Read this first", "## Overview"),
                             # the map picture also counts as naming a step, so remove both mentions
                             self.swap("- Step 2 drafts the notices", "- The next part drafts the notices").replace("C[Step 2: draft", "C[Draft"),
                             self.swap("```mermaid", "```text")],
            "step-line": [self.swap("Step 2 of 2 · Stage A · builds on Step 1", "Step 2 of 2 · Stage A"),
                          self.swap("Step 2 of 2 · Stage A · builds on Step 1", "Step 2 of 3 · Stage A · builds on Step 1"),
                          self.swap("Step 2 of 2 · Stage A · builds on Step 1", "Step 2 of 2 · builds on Step 1"),
                          self.swap("Step 1 of 2 · Stage A", "Step 1 of 2 · Stage B")],
            "parts": [self.swap("### Pain point\n", "### The problem\n"),
                      self.swap("### Scenario\n\nAna opens the export", "### Notes\n\nAna opens the export")],
            "before-after": [self.swap("| | Before | After |\n|---|---|---|\n| Input | Lending export", "| | Old | New |\n|---|---|---|\n| Input | Lending export")],
            "performance": [self.swap(" (measured, one Friday each)", ""),
                            self.swap("See Checkpoint: Stage A.", "See Checkpoint: Stage Z.")],
            "sources": [self.swap("- [Lending export format](https://example.org/library/export-format)", "- The lending export format page")],
            "picture": [self.swap("No diagram: the map picture above already shows this step.", "")],
            "prototype": [self.swap("Prototype, not built: [today beside proposed](prototype.html)", "")],
            "checkpoint": [self.swap("Stop rule: stop after two Fridays", "Later: stop after two Fridays"),
                           self.swap(" against the 6 November hand process.", "."),
                           self.swap("| | Start | After |", "| | Then | Now |"),
                           self.swap("- 2026-11-06: 70", "- Early November: 70").replace("- 2026-11-13: 46", "- Mid November: 46"),
                           self.swap("## Checkpoint: Stage A", "## Results")],
            "paragraph": [PAGE.replace("<details>", "").replace("</details>", "")],
        }
        for rule, pages in cases.items():
            for page in pages:
                self.assertIn(rule, rules(page), rule)

    def test_checkpoint_must_follow_the_last_step_of_its_stage(self):
        head, tail = PAGE.split("## Checkpoint: Stage A")
        before_step_2, step_2 = head.split("## Draft notices")
        moved = before_step_2 + "## Checkpoint: Stage A" + tail.split("<details>")[0] + "\n## Draft notices" + step_2
        self.assertIn("checkpoint", rules(moved))

    def test_no_prototype_with_a_reason_is_accepted(self):
        page = self.swap("Prototype, not built: [today beside proposed](prototype.html)", "No prototype: the change is not visible to a user.")
        self.assertEqual(CP.check(page), [])

    def test_a_change_in_effect_needs_no_prototype(self):
        page = self.swap("Proposed: the page drafts", "The page drafts").replace("Prototype, not built: [today beside proposed](prototype.html)", "")
        self.assertEqual(CP.check(page), [])

    def test_a_number_without_a_proof_word_is_not_a_performance_claim(self):
        self.assertIn("performance", rules(self.swap("(measured, one Friday each)", "(one Friday each)")))
        self.assertNotIn("performance", rules(self.swap("Listing time fell from 25 minutes to 1 minute (measured, one Friday each).", "No performance change.")))

    def test_long_text_inside_code_or_a_table_is_not_a_paragraph(self):
        filler = " ".join(["word"] * 90)
        self.assertNotIn("paragraph", rules(PAGE + "\n```text\n" + filler + "\n```\n"))
        self.assertNotIn("paragraph", rules(PAGE + "\n| " + filler + " |\n"))
        self.assertIn("paragraph", rules(PAGE + "\n" + filler + "\n"))

    def test_a_page_with_no_cards_fails(self):
        self.assertIn("step-line", rules("# Title\n\n## Read this first\n\nNo diagram: none yet.\n"))


class CommandLine(unittest.TestCase):
    def run_gate(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_exit_codes(self):
        self.assertEqual(self.run_gate(str(SKILL / "examples/page.md")).returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.md"
            bad.write_text(PAGE.replace("Stop rule:", "Later:"))
            run = self.run_gate(str(bad))
            self.assertEqual(run.returncode, 1)
            self.assertIn("checkpoint: Stage A needs 'Stop rule: <when to stop>'", run.stdout)
            self.assertEqual(self.run_gate(str(Path(tmp) / "missing.md")).returncode, 2)
        self.assertEqual(self.run_gate().returncode, 2)

    def test_the_prototype_says_it_is_not_built(self):
        html = (SKILL / "examples/prototype.html").read_text(encoding="utf-8")
        self.assertIn("Prototype, not built", html)
        self.assertNotIn("http", html.replace("http-equiv", ""))      # no outside request
        for state in ("start", "edited", "sent"):
            self.assertIn(f'id="{state}"', html)


if __name__ == "__main__":
    unittest.main()
