"""Checks the example prompt hook and its synthetic routing cases.

Proves: the script returns the expected reminder list for each case that carries
a hook expectation, never blocks, and stays silent on bad input; every skill
folder has a should-trigger and a should-not-trigger prompt and is named in the
ingestion design. Does not prove: that any host loads the hook, or that a model
follows the reminder. No host and no model is run.
"""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "examples/hooks/route_prompt.py"
DATA = json.loads((ROOT / "examples/hooks/routing_cases.json").read_text())
CASES = DATA["cases"]
SKILLS = sorted(path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md"))


class RoutePromptTests(unittest.TestCase):
    def run_hook(self, stdin):
        return subprocess.run([sys.executable, str(SCRIPT)], input=stdin, capture_output=True, text=True)

    def test_cases_route_as_expected(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--eval", str(ROOT / "examples/hooks/routing_cases.json")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("0 mismatches", done.stdout)
        self.assertGreaterEqual(sum(1 for case in CASES if "hook" in case), 15)

    def test_reminder_is_json_in_precedence_order(self):
        done = self.run_hook(json.dumps({"prompt": "Which vector database should we use for search?", "hook_event_name": "BeforeAgent"}))
        self.assertEqual(done.returncode, 0)
        output = json.loads(done.stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "BeforeAgent")
        text = output["additionalContext"]
        self.assertLess(text.index("external-research-first"), text.index("criteria-before-choice"))
        self.assertIn("not a block", text)

    def test_never_blocks_and_stays_silent(self):
        for stdin in ("", "not json", "[]", '{"prompt": 5}', '{"no_prompt": true}', '{"prompt": "Run the tests and commit."}', '{"prompt": "Can you fix the typo in the heading?"}'):
            done = self.run_hook(stdin)
            self.assertEqual(done.returncode, 0, stdin)
            self.assertEqual(done.stdout, "", stdin)

    def test_every_skill_has_both_cases_and_real_targets(self):
        for name in SKILLS:
            kinds = {case["expect"] for case in CASES if case["skill"] == name}
            self.assertEqual(kinds, {"trigger", "skip"}, name)
        for case in CASES:
            self.assertIn(case["skill"], SKILLS)
            self.assertIn(case.get("instead", "none"), SKILLS + ["none"])
            for routed in case.get("hook", []):
                self.assertIn(routed, SKILLS)

    def test_design_names_every_skill(self):
        text = (ROOT / "docs/ingestion-design.md").read_text()
        for name in SKILLS:
            self.assertIn(f"skills/{name}/SKILL.md", text, name)

    def test_always_on_block_names_every_rule_line_skill(self):
        text = (ROOT / "docs/ingestion-design.md").read_text()
        block = text.split("## Skill order", 1)[1].split("```", 1)[0]
        self.assertGreaterEqual(len(DATA["rule_line_skills"]), 8)
        for name in DATA["rule_line_skills"]:
            self.assertIn(f"`{name}`", block, name)


if __name__ == "__main__":
    unittest.main()
