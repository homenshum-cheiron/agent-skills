import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "zero-context-plain-english"
CHECKER_PATH = SKILL_DIR / "scripts" / "check_zero_context.py"


def load_checker():
    spec = importlib.util.spec_from_file_location("check_zero_context", CHECKER_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ZeroContextPlainEnglishTests(unittest.TestCase):
    def test_skill_files_exist(self):
        self.assertTrue((SKILL_DIR / "SKILL.md").is_file())
        self.assertTrue((SKILL_DIR / "examples" / "worked.md").is_file())
        self.assertTrue(CHECKER_PATH.is_file())

    def test_flags_bare_field_and_unnumbered_stage(self):
        checker = load_checker()
        bad = (
            "- **Stage — Inputs**\n"
            "  - The signature, field 12\n"
        )
        issues = checker.check_text(bad)
        self.assertEqual(len(issues), 2)
        self.assertTrue(any("Stage heading" in i for i in issues))
        self.assertTrue(any("bare field/section" in i for i in issues))

    def test_accepts_explained_field_and_numbered_stage(self):
        checker = load_checker()
        good = (
            "- **Stage 1 — Inputs** *(caption: supplier details)*\n"
            "  - **Vendor Form B2, Field 12 (authorized signer's signature)** — confirms accuracy\n"
        )
        issues = checker.check_text(good)
        self.assertEqual(issues, [])

    def test_worked_example_passes_checker(self):
        checker = load_checker()
        text = (SKILL_DIR / "examples" / "worked.md").read_text(encoding="utf-8")
        self.assertEqual(checker.check_text(text), [])


if __name__ == "__main__":
    unittest.main()
