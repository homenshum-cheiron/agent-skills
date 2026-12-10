"""Tests for the ARD shape checker. Synthetic example only; the checker checks shape, not truth."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/agent-requirement-doc/scripts/ard_check.py"
EXAMPLE = (ROOT / "skills/agent-requirement-doc/examples/ard-discovery.md").read_text(encoding="utf-8")


def run(text: str, gate: str):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "ard.md"
        path.write_text(text, encoding="utf-8")
        done = subprocess.run([sys.executable, str(SCRIPT), "--gate", gate, str(path)], capture_output=True, text=True)
        return done.returncode, done.stdout


def filled(text: str) -> str:
    """The example with every placeholder resolved and the go-live evidence added."""
    text = re.sub(r"GAP\([^)]*\):\s*", "", text)
    text = text.replace("- Criteria:", "- Criteria agreed: 2026-01-15\n- Bar locked: 2026-01-18\n- Criteria:")
    return text.replace("| none yet | n/a | n/a | n/a | n/a |", "| help-desk export | saved query A | run-001 | 0.1 | trace-001 |")


class ArdChecker(unittest.TestCase):
    def test_example_passes_discovery(self):
        code, out = run(EXAMPLE, "discovery")
        self.assertEqual(code, 0, out)

    def test_example_fails_build_because_of_gaps(self):
        code, out = run(EXAMPLE, "build")
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder", out)
        self.assertIn("Criteria agreed", out)

    def test_filled_example_passes_build_and_go_live(self):
        self.assertEqual(run(filled(EXAMPLE), "build")[0], 0, run(filled(EXAMPLE), "build")[1])
        self.assertEqual(run(filled(EXAMPLE), "go-live")[0], 0, run(filled(EXAMPLE), "go-live")[1])

    def test_missing_section_fails(self):
        code, out = run(EXAMPLE.replace("## 6. Security and governance", "## Security"), "discovery")
        self.assertEqual(code, 1)
        self.assertIn("missing section", out)

    def test_reordered_section_fails(self):
        a, b = "## 2. Current-state workflow", "## 3. Proposed agent scope"
        code, out = run(EXAMPLE.replace(a, "@@").replace(b, a).replace("@@", b), "discovery")
        self.assertEqual(code, 1)

    def test_bare_tbd_fails_but_owned_tbd_passes(self):
        self.assertEqual(run(EXAMPLE + "\nTBD\n", "discovery")[0], 1)
        self.assertEqual(run(EXAMPLE + "\nTBD (owner: ops lead)\n", "discovery")[0], 0)

    def test_question_needs_owner_and_blocks(self):
        code, out = run(EXAMPLE.replace("Owner: support SME. Blocks: build", ""), "discovery")
        self.assertEqual(code, 1)
        self.assertIn("without 'Owner:'", out)

    def test_secret_is_reported_by_line_without_value(self):
        fake = "gh" + "p_" + "a" * 24
        code, out = run(EXAMPLE + f"\nnote {fake}\n", "discovery")
        self.assertEqual(code, 1)
        self.assertIn("secret-like string (value not shown)", out)
        self.assertNotIn(fake, out)

    def test_go_live_needs_provenance_row(self):
        text = filled(EXAMPLE).replace("| help-desk export | saved query A | run-001 | 0.1 | trace-001 |\n", "")
        code, out = run(text, "go-live")
        self.assertEqual(code, 1)
        self.assertIn("provenance table", out)


if __name__ == "__main__":
    unittest.main()
