"""Forecast packet checker and nested-report checker. Synthetic packets and replies only."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/brief-and-forecast/scripts/forecast_packet.py"
EXAMPLE = ROOT / "skills/brief-and-forecast/examples/packet.json"
NESTED = ROOT / "skills/outcome-first-updates/scripts/lint_nested_report.py"
NESTED_DOC = ROOT / "skills/outcome-first-updates/references/ack-then-nested-report.md"
NESTED_EXAMPLE = ROOT / "skills/outcome-first-updates/examples/nested-report.md"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FP = load("forecast_packet", SCRIPT)
NR = load("lint_nested_report", NESTED)
KEY = "choir-programmes-example/f1"
MONDAY = datetime(2026, 5, 11, 9, 0, tzinfo=timezone.utc)        # after as_of, before both deadlines
WEDNESDAY = datetime(2026, 5, 13, 18, 0, tzinfo=timezone.utc)    # f2 is due, f1 is not
FRIDAY = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)        # both deadlines have passed


def packet():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def rules(problems):
    return {line.split(":", 1)[0] for line in problems}


class PacketCheck(unittest.TestCase):
    def test_example_is_ready(self):
        self.assertEqual(FP.check(packet()), [])

    def test_prior_uses_count_and_number_of_outcomes(self):
        forecast = packet()["forecasts"][0]
        self.assertAlmostEqual(FP.prior(forecast, 2), 7 / 11)
        self.assertAlmostEqual(FP.prior(forecast, 3), 7 / 12)

    def test_uncounted_probability_fails_arithmetic(self):
        p = packet()
        p["forecasts"][0]["probability"] = 0.80
        self.assertEqual(FP.check(p), ["arithmetic: f1 states 0.80; prior plus adjustments gives 0.57"])

    def test_vague_base_rate_fails(self):
        p = packet()
        p["forecasts"][0]["base_rate"] = {"reference_class": "print shops are normally on time"}
        self.assertIn("base-rate", rules(FP.check(p)))

    def test_no_cases_needs_two_checked_records_and_a_reason(self):
        p = packet()
        p["forecasts"][1]["base_rate"] = {"none_found": True, "checked": ["one place"], "prior": 0.5}
        problems = FP.check(p)
        self.assertEqual(rules(problems), {"base-rate"})
        self.assertEqual(len(problems), 2)

    def test_confirmed_claim_needs_source_quote_and_date(self):
        p = packet()
        del p["claims"][0]["quote"]
        self.assertEqual(rules(FP.check(p)), {"claim"})

    def test_inferred_claim_needs_a_known_parent(self):
        p = packet()
        p["claims"][3]["from"] = ["c9"]
        self.assertEqual(rules(FP.check(p)), {"claim"})

    def test_empty_not_checked_fails(self):
        p = packet()
        p["not_checked"] = []
        self.assertEqual(rules(FP.check(p)), {"not-checked"})

    def test_question_needs_zoned_deadline_after_as_of(self):
        p = packet()
        p["forecasts"][0]["resolves_by"] = "2026-05-14T17:00:00"
        self.assertEqual(rules(FP.check(p)), {"question"})
        p["forecasts"][0]["resolves_by"] = "2026-05-10T17:00:00+01:00"
        self.assertEqual(rules(FP.check(p)), {"question"})

    def test_adjustment_needs_claims_and_bounded_points(self):
        p = packet()
        p["forecasts"][0]["adjustments"][0]["claims"] = []
        self.assertIn("adjustment", rules(FP.check(p)))
        p = packet()
        p["forecasts"][0]["adjustments"][0]["pp"] = 45
        self.assertIn("adjustment", rules(FP.check(p)))

    def test_entries_of_the_wrong_type_are_findings_not_crashes(self):
        p = packet()
        p["claims"][3]["from"] = [["c1"]]
        p["forecasts"][0]["adjustments"][0]["claims"] = [{"id": "c2"}]
        self.assertEqual(rules(FP.check(p)), {"claim", "adjustment"})
        p = packet()
        p["forecasts"][0]["id"] = ["f1"]
        self.assertIn("question", rules(FP.check(p)))

    def test_a_claim_without_its_own_id_is_a_finding_not_a_silent_drop(self):
        for broken in ({"status": "CONFIRMED", "fact": "A fact with no id and no source."}, "c9", None):
            p = packet()
            p["claims"].append(broken)
            self.assertEqual(rules(FP.check(p)), {"claim"})
        p = packet()
        p["claims"].append(copy.deepcopy(p["claims"][0]))          # the same id twice
        self.assertEqual(rules(FP.check(p)), {"claim"})
        p = packet()
        p["claims"] = {"c1": p["claims"][0]}                       # not a list
        self.assertIn("claim", rules(FP.check(p)))

    def test_a_forecast_entry_that_is_not_an_object_is_a_finding(self):
        for broken in ("f3", None, ["f3"]):
            p = packet()
            p["forecasts"].append(broken)
            self.assertEqual(rules(FP.check(p)), {"question"})
        p = packet()
        p["forecasts"] = "f1"
        self.assertIn("question", rules(FP.check(p)))

    def test_missing_premortem_and_action_fail(self):
        p = packet()
        p["forecasts"][0]["update"] = []
        del p["forecasts"][0]["wrong_if"]
        del p["action"]["cost"]
        self.assertEqual(rules(FP.check(p)), {"premortem", "action"})

    def test_group_must_cover_every_outcome(self):
        p = packet()
        base = copy.deepcopy(p["forecasts"][0])
        outcomes = []
        for name, hits, stated in (("early", 2, 0.25), ("late", 3, 0.33), ("never", 1, 0.17)):
            item = copy.deepcopy(base)
            item.update(id=name, group="arrival", adjustments=[], probability=stated)
            item["base_rate"]["hits"], item["base_rate"]["n"] = hits, 9
            outcomes.append(item)
        p["forecasts"] = outcomes
        self.assertEqual(rules(FP.check(p)), {"group"})          # 0.25 + 0.33 + 0.17 = 0.75
        p["forecasts"][1]["base_rate"]["hits"], p["forecasts"][1]["probability"] = 6, 0.58
        self.assertEqual(FP.check(p), [])                         # (2+1)/12 + (6+1)/12 + (1+1)/12 = 1

    def test_render_shows_the_arithmetic(self):
        text = FP.render(packet())
        self.assertIn("6 of 9", text)
        self.assertIn("prior 64%", text)
        self.assertIn("+8 pp", text)
        self.assertIn("-15 pp", text)
        self.assertIn("no cases found; estimated prior 50%", text)


class CommandLine(unittest.TestCase):
    def run_tool(self, command, content):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.json"
            path.write_text(content, encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), command, str(path)], capture_output=True, text=True)

    def test_unreadable_packet_exits_2(self):
        self.assertEqual(self.run_tool("check", "{not json").returncode, 2)

    def test_render_checks_first(self):
        good = self.run_tool("render", json.dumps(packet()))
        self.assertEqual(good.returncode, 0)
        self.assertIn("## Forecasts", good.stdout)
        p = packet()
        p["forecasts"][0]["adjustments"][0]["pp"] = "eight"
        bad = self.run_tool("render", json.dumps(p))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("adjustment:", bad.stdout)
        self.assertNotIn("## Forecasts", bad.stdout)

    def test_wrong_types_exit_without_a_traceback(self):
        for content in ('{"claims": 5, "forecasts": 7}', '{"forecasts": [{"id": "f1", "adjustments": 3}]}', "[]", '"text"'):
            for command in ("check", "render"):
                run = self.run_tool(command, content)
                self.assertIn(run.returncode, (1, 2), (command, content))
                self.assertNotIn("Traceback", run.stderr)


class Ledger(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = str(Path(self.tmp.name) / "ledger.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_record_then_due_then_scored(self):
        self.assertEqual(FP.score(self.ledger, MONDAY), ("No track record yet: 0 resolved forecasts.", []))
        self.assertEqual(FP.log(packet(), self.ledger, MONDAY), [])
        self.assertEqual(FP.score(self.ledger, MONDAY)[1], [])                       # nothing is due on Monday
        summary, due = FP.score(self.ledger, WEDNESDAY)
        self.assertTrue(summary.startswith("No track record yet"))
        self.assertEqual([row["key"] for row in due], ["choir-programmes-example/f2"])   # f1 is not due yet
        self.assertEqual(FP.resolve(KEY, "no", "order thread 12", None, False, self.ledger, FRIDAY), "")
        summary, due = FP.score(self.ledger, FRIDAY)
        self.assertIn("1 resolved, Brier 0.325 (bare base rates 0.405", summary)
        self.assertIn("Adjustments helped.", summary)
        self.assertEqual([row["key"] for row in due], ["choir-programmes-example/f2"])

    def test_failed_packet_is_not_logged(self):
        p = packet()
        p["forecasts"][0]["probability"] = 0.9
        self.assertTrue(FP.log(p, self.ledger, MONDAY))
        self.assertFalse(Path(self.ledger).exists())

    def test_resolve_refuses_unknown_key_and_silent_overwrite(self):
        FP.log(packet(), self.ledger, MONDAY)
        self.assertIn("no logged forecast", FP.resolve("nope/f1", "yes", "x", None, False, self.ledger, FRIDAY))
        self.assertEqual(FP.resolve(KEY, "no", "thread 12", None, False, self.ledger, FRIDAY), "")
        before = Path(self.ledger).read_text()
        self.assertIn("already resolved", FP.resolve(KEY, "yes", "thread 12", None, False, self.ledger, FRIDAY))
        self.assertEqual(Path(self.ledger).read_text(), before)
        self.assertEqual(FP.resolve(KEY, "yes", "thread 12, read again", "first read was wrong", True, self.ledger, FRIDAY), "")
        self.assertTrue(Path(self.ledger).read_text().startswith(before))            # append-only
        self.assertIn("Brier 0.185", FP.score(self.ledger, FRIDAY)[0])               # the correction is what is scored

    def test_forecast_after_the_outcome_is_refused(self):
        FP.log(packet(), self.ledger, MONDAY)
        FP.resolve(KEY, "no", "thread 12", None, False, self.ledger, FRIDAY)
        self.assertIn("already resolved", FP.log(packet(), self.ledger, FRIDAY)[0])

    def test_forecast_after_its_deadline_is_refused_and_nothing_is_written(self):
        problems = FP.log(packet(), self.ledger, FRIDAY)
        self.assertEqual(len(problems), 1)
        self.assertIn("deadline", problems[0])
        self.assertFalse(Path(self.ledger).exists())
        self.assertIn("deadline", FP.log(packet(), self.ledger, WEDNESDAY)[0])       # one late question blocks the packet
        self.assertFalse(Path(self.ledger).exists())

    def test_a_second_log_cannot_replace_the_number_that_is_scored(self):
        FP.log(packet(), self.ledger, MONDAY)
        before = Path(self.ledger).read_text()
        self.assertIn("already logged", FP.log(packet(), self.ledger, MONDAY)[0])
        self.assertEqual(Path(self.ledger).read_text(), before)
        # Even a row that someone appends by hand does not replace the first one.
        late = json.loads(before.splitlines()[0])
        late.update(probability=0.01, prior=0.01)
        FP.append(self.ledger, [late])
        FP.resolve(KEY, "no", "thread 12", None, False, self.ledger, FRIDAY)
        self.assertIn("Brier 0.325 (bare base rates 0.405", FP.score(self.ledger, FRIDAY)[0])

    def test_ledger_has_no_default_location(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "score"], capture_output=True, text=True, env={"PATH": ""})
        self.assertEqual(run.returncode, 2)
        self.assertIn("no default location", run.stderr)


GOOD = """I will move the export and list every failure. I will not delete the old bucket.

- Export move: done, one failure open
  - Job now writes to new bucket
  - One failure: orders file, schema mismatch
- Files
  - [Move notes](docs/export-move.md)
"""


class NestedReport(unittest.TestCase):
    def test_example_file_passes_as_printed(self):
        run = subprocess.run([sys.executable, str(NESTED), str(NESTED_EXAMPLE)], capture_output=True, text=True)
        self.assertEqual((run.returncode, run.stdout.strip()), (0, "PASS"))

    def test_reference_shows_the_same_list_as_the_example_file(self):
        shown = NESTED_DOC.read_text(encoding="utf-8").split("```text\n")[1].split("```")[0]
        example = NESTED_EXAMPLE.read_text(encoding="utf-8")
        self.assertTrue(example.endswith(shown))
        self.assertEqual(NR.lint("```text\n" + shown + "```\n"), ["no bullet list found"])   # a fenced reply is not checked

    def test_good_reply_passes(self):
        self.assertEqual(NR.lint(GOOD), [])

    def test_long_bullet_fails(self):
        problems = NR.lint(GOOD.replace("Job now writes to new bucket", "The job now writes every file to the new bucket"))
        self.assertEqual(len(problems), 1)
        self.assertIn("10 words", problems[0])

    def test_flat_list_fails(self):
        self.assertIn("the list has one level; nest the detail under a topic line", NR.lint("Done.\n\n- One thing\n- Another thing\n"))

    def test_long_acknowledgement_fails(self):
        self.assertTrue(any("3 sentences" in p for p in NR.lint("I will do it. " + GOOD)))

    def test_link_outside_files_branch_fails(self):
        text = GOOD.replace("Job now writes to new bucket", "See [the log](docs/log.md)")
        self.assertTrue(any("link outside" in p for p in NR.lint(text)))

    def test_prose_after_the_list_fails_and_code_is_skipped(self):
        self.assertTrue(any("prose after the list" in p for p in NR.lint(GOOD + "\nAnd here is a long closing paragraph.\n")))
        self.assertEqual(NR.lint(GOOD + "\n```sh\npython3 a_long_command.py --with many words in the line here\n```\n"), [])

    def test_no_list_is_inconclusive_failure(self):
        self.assertEqual(NR.lint("Just a sentence."), ["no bullet list found"])

    def test_cli_exit_codes(self):
        ok = subprocess.run([sys.executable, str(NESTED), "-"], input=GOOD, capture_output=True, text=True)
        bad = subprocess.run([sys.executable, str(NESTED), "-"], input="- flat\n", capture_output=True, text=True)
        self.assertEqual((ok.returncode, bad.returncode), (0, 1))


if __name__ == "__main__":
    unittest.main()
