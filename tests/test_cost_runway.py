"""Contract and CLI checks for the offline cost chart."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "benchmark-charts"
SCRIPT = SKILL / "scripts" / "render_cost_runway.py"
EXAMPLE = SKILL / "examples" / "cost-runway.json"


class CostRunway(unittest.TestCase):
    def render(self, data, *flags):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            source, output = path / "source.json", path / "chart.html"
            source.write_text(json.dumps(data), encoding="utf-8")
            output.write_text("keep prior chart", encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(output), *flags],
                                    capture_output=True, text=True)
            return result, output.read_text(encoding="utf-8")

    def example(self):
        return json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_documented_example_source_resolves_from_skill_root(self):
        for source in self.example()["sources"]:
            self.assertTrue((SKILL / source["url"]).is_file(), source["url"])

    def test_reuses_parent_at_child_catalyst(self):
        result, chart = self.render(self.example())
        self.assertEqual(result.returncode, 0, result.stderr)
        for token in ("<!doctype html>", "Elapsed time (minutes)", "Cumulative cost (USD)",
                      "First reusable prompt", "First repeat review", 'stroke-dasharray="6 4"',
                      "Before observed", "After modeled", "Show exact data", "Scenario assumptions",
                      "Starts from Reuse stable context", "$19.00"):
            self.assertIn(token, chart)

    def test_child_fork_discontinuity_leaves_output_unchanged(self):
        data = self.example()
        data["points"][2]["modeled"]["checklist"] = 14
        result, chart = self.render(data)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("catalyst", result.stderr)
        self.assertEqual(chart, "keep prior chart")

    def test_refuses_unreconciled_bars_and_unsafe_source(self):
        for mutate, message in (
            (lambda data: data["bars"]["categories"][0].update(after=8), "sum"),
            (lambda data: data["sources"][0].update(url="//invalid.example/"), "source URL"),
            (lambda data: data["points"][3].update(observed=0), "never decrease"),
            (lambda data: data["scenarios"][1].update(start=11), "catalyst at a point"),
            (lambda data: data["notes"][0]["children"][0].update(text="One two three four five six seven eight"), "seven words"),
        ):
            data = self.example()
            mutate(data)
            result, chart = self.render(data)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(message, result.stderr)
            self.assertEqual(chart, "keep prior chart")

    def test_fragment_preserves_subcent_dollars_and_escapes_text(self):
        data = self.example()
        data["title"] = "Sample & <test>"
        for point in data["points"]:
            point["observed"] = f"{point['observed'] / 10000:.4f}"
            point["modeled"] = {key: f"{value / 10000:.4f}" for key, value in point["modeled"].items()}
        for row in data["bars"]["categories"]:
            for key in ("before", "after"):
                row[key] = f"{row[key] / 10000:.4f}"
        result, chart = self.render(data, "--fragment")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("<!doctype html>", chart)
        self.assertIn("Sample &amp; &lt;test&gt;", chart)
        self.assertIn("$0.0019", chart)
        self.assertIn('<td>$0.0013</td><td>$0.0013</td><td>$0.00</td>', chart)

    def test_records_exact_large_dollar_difference(self):
        data = self.example()
        data["points"][-1]["observed"] = "43.000001"
        data["bars"]["categories"][2]["before"] = "13.000001"
        result, chart = self.render(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('<span title="$43.000001">$43.00</span>', chart)
        self.assertIn('<td>$13.000001</td><td>$13.00</td><td>−$0.000001</td>', chart)


if __name__ == "__main__":
    unittest.main()
