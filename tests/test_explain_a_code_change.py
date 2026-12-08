"""Shape gate for an explain-a-code-change page. Synthetic page only."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/explain-a-code-change"
SCRIPT = SKILL / "scripts/check_artifact.py"

spec = importlib.util.spec_from_file_location("check_artifact", SCRIPT)
CA = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CA)

PAGE = (SKILL / "examples/retry-with-backoff.html").read_text(encoding="utf-8")


def rules(text):
    return sorted({issue.split(":", 1)[0] for issue in CA.check(text)})


class Gate(unittest.TestCase):
    def swap(self, old, new, count=1):
        self.assertIn(old, PAGE)
        return PAGE.replace(old, new, count)

    def test_example_page_passes(self):
        self.assertEqual(CA.check(PAGE), [])

    def test_each_damage_names_its_rule(self):
        cases = {
            "self-contained": [
                self.swap("<script>", '<script src="https://cdn.example.org/lib.js"></script>\n<script>'),
                self.swap("</style>", "@import url(https://example.org/a.css);\n</style>"),
                self.swap('const NS = "http://www.w3.org/2000/svg";', 'const NS = "http://www.w3.org/2000/svg"; fetch("/data.json");'),
            ],
            "layers": [
                self.swap('data-layer="3" data-name="system-view"', 'data-layer="3" data-name="diagram"'),
                self.swap('data-layer="2" data-name="closer-look"', 'data-layer="9" data-name="closer-look"'),
            ],
            "clock": [
                self.swap("function schedule() { if (!raf) raf = requestAnimationFrame(loop); }",
                          "function schedule() { if (!raf) raf = requestAnimationFrame(loop); requestAnimationFrame(loop); }"),
                self.swap("function schedule() { if (!raf) raf = requestAnimationFrame(loop); }",
                          "function schedule() { if (!raf) raf = requestAnimationFrame(loop); setInterval(draw, 50); }"),
                self.swap("function draw(t) {", "function render(t) {"),
            ],
            "controls": [
                self.swap('data-ctl="restart"', 'data-ctl="again"'),
                self.swap('<input data-ctl="scrub" type="range"', '<input data-ctl="scrub" type="text"'),
            ],
            "reduced-motion": [PAGE.replace("prefers-reduced-motion", "prefers-nothing")],
            "number-tags": [
                self.swap('class="num" data-kind="calculated"', 'class="num" data-kind="exact"'),
                self.swap('data-source="200 + 400 + 800 ms, jitter and request time left out"', 'data-source=""'),
            ],
            "not-measured": [PAGE.replace("Not measured", "Missing").replace("not measured", "missing")],
            "actors": [
                self.swap('<g class="node human" data-steps="1">', '<g class="node" data-steps="1">'),
            ],
            "proposed-dashed": [
                self.swap('<g class="node code proposed" data-steps="" data-status="proposed">', '<g class="node code" data-steps="" data-status="proposed">'),
            ],
            "svg-label": [self.swap('<svg id="look" viewBox="0 0 900 300" width="100%" role="img"', '<svg id="look" viewBox="0 0 900 300" width="100%"')],
            "diff-steps": [
                self.swap('<div class="hunk" data-step="4">', '<div class="hunk" data-step="44">').replace('<div class="hunk proposedh" data-step="4" data-extra="proposed">', '<div class="hunk proposedh" data-step="44">').replace('<pre data-step="4"', '<pre data-step="44"'),
                self.swap('data-file="fetch-json.js" data-lines="7" data-commit="a1b2c3d"', 'data-file="fetch-json.js" data-lines="7" data-commit=""'),
                self.swap('data-status="built"><span class="del">-  return', 'data-status="done"><span class="del">-  return'),
            ],
        }
        for rule, pages in cases.items():
            for page in pages:
                with self.subTest(rule=rule):
                    self.assertIn(rule, rules(page))

    def test_removed_tag_is_named(self):
        page = self.swap('class="num" data-kind="calculated"', 'class="num"')
        self.assertTrue(any("found None" in line for line in CA.check(page)))

    def test_second_clock_call_is_counted(self):
        page = self.swap("function schedule() { if (!raf) raf = requestAnimationFrame(loop); }",
                         "function schedule() { if (!raf) raf = requestAnimationFrame(loop); requestAnimationFrame(loop); }")
        self.assertIn("clock: need exactly one requestAnimationFrame call site, found 2", CA.check(page))

    def test_empty_page_fails_without_a_traceback(self):
        self.assertTrue(CA.check(""))

    def test_dashed_style_is_needed_for_proposed_work(self):
        page = PAGE.replace("dashed", "solid")
        self.assertIn("proposed-dashed", rules(page))


class Command(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_exit_codes(self):
        ok = self.run_cli(str(SKILL / "examples/retry-with-backoff.html"))
        self.assertEqual(ok.returncode, 0, ok.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.html"
            bad.write_text(PAGE.replace("prefers-reduced-motion", "prefers-nothing"), encoding="utf-8")
            result = self.run_cli(str(bad))
            self.assertEqual(result.returncode, 1)
            self.assertIn("reduced-motion", result.stdout)
        self.assertEqual(self.run_cli("missing-file.html").returncode, 2)
        self.assertEqual(self.run_cli().returncode, 2)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_stub_run_gives_the_numbers_on_the_page(self):
        result = subprocess.run(["node", str(SKILL / "examples/stub-run.js")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn('old [503,503,503,200] {"calls":1,"waits":[],"out":"error: HTTP 503"}', lines)
        self.assertIn('new [503,503,503,200] {"calls":4,"waits":[200,400,800],"out":"summary shown"}', lines)
        self.assertIn('new [404] {"calls":1,"waits":[],"out":"error: HTTP 404"}', lines)
        self.assertIn('new [200] {"calls":1,"waits":[],"out":"summary shown"}', lines)


if __name__ == "__main__":
    unittest.main()
