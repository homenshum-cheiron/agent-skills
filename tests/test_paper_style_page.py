"""Static lint for paper-style Pages. Synthetic template only; no browser needed."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "skills/paper-style-page/kit"
LINT = KIT / "lint_page.py"
TEMPLATE = (KIT / "template.canvas.tsx").read_text(encoding="utf-8")


def lint(text: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "page.canvas.tsx"
        p.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(LINT), str(p)], capture_output=True, text=True, check=True).stdout


class Lint(unittest.TestCase):
    def test_template_is_clean(self):
        self.assertNotIn("WARN", lint(TEMPLATE))

    def test_table_of_contents_is_reported(self):
        self.assertIn("table of contents present", lint(TEMPLATE + "\nconst toc = <TableOfContents />;\n"))

    def test_duplicate_figure_number_is_reported(self):
        self.assertIn("figure 1 used 2 times", lint(TEMPLATE + "\nconst dup = <Fig n={1} cap=\"again\" />;\n"))

    def test_build_script_rebuilds_template(self):
        before = TEMPLATE
        subprocess.run([sys.executable, str(KIT / "build_template.py")], capture_output=True, text=True, check=True)
        self.assertEqual((KIT / "template.canvas.tsx").read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
