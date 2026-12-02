"""Checks for a narrated story clip. Synthetic story only; no audio or video."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/narrated-story-clip"
SCRIPT = SKILL / "scripts/check_story.py"
EX = SKILL / "examples"

spec = importlib.util.spec_from_file_location("check_story", SCRIPT)
CS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CS)


def story():
    return json.loads((EX / "story.json").read_text(encoding="utf-8"))


def page():
    return json.loads((EX / "page-steps.json").read_text(encoding="utf-8"))


DURATIONS = json.loads((EX / "durations.json").read_text(encoding="utf-8"))
TRANSCRIPT = (EX / "transcript.txt").read_text(encoding="utf-8")


class Shape(unittest.TestCase):
    def test_example_passes(self):
        self.assertEqual(CS.shape(story()), [])

    def test_damage_is_reported(self):
        cases = {
            "title": lambda s: s.pop("title"),
            "nonempty list of steps": lambda s: s.update(steps=[]),
            "its own id": lambda s: s["steps"][1].update(id="s1"),
            "needs the text to say": lambda s: s["steps"][0].update(say=" "),
            "split the step": lambda s: s["steps"][0].update(say=" ".join(["word"] * 41)),
            "is not in any step": lambda s: s["key_phrases"].append("eleven o'clock"),
            "one key phrase or more": lambda s: s.update(key_phrases=[]),
            "kind must be": lambda s: s.update(voice={"kind": "mine"}),
        }
        for expected, damage in cases.items():
            s = story()
            damage(s)
            self.assertTrue(any(expected in issue for issue in CS.shape(s)), expected)

    def test_cloned_voice_needs_consent_and_no_recording_is_named(self):
        s = story()
        s["voice"] = {"kind": "cloned"}
        self.assertTrue(any("consent" in i for i in CS.shape(s)))
        s["voice"]["consent"] = {"speaker": "The narrator (synthetic)", "date": "last week"}
        self.assertTrue(any("consent" in i for i in CS.shape(s)))
        s["voice"]["consent"]["date"] = "2026-01-09"
        self.assertEqual(CS.shape(s), [])
        s["voice"]["reference"] = "narrator-sample.WAV"
        self.assertTrue(any("do not name a recording" in i for i in CS.shape(s)))

    def test_not_a_story_does_not_crash(self):
        for junk in ([], "text", {"steps": [3]}, {"steps": "s1"}):
            self.assertTrue(CS.shape(junk))


class Captions(unittest.TestCase):
    def test_example_passes(self):
        self.assertEqual(CS.captions(story(), page()), [])

    def test_whitespace_differences_are_not_caption_differences(self):
        p = page()
        p["steps"][0]["caption"] = "  " + p["steps"][0]["caption"].replace(" ", "  ")
        self.assertEqual(CS.captions(story(), p), [])

    def test_damage_is_reported(self):
        cases = {
            "done flag": lambda p: p.update(done=False),
            "differs from the story": lambda p: p["steps"][1].update(caption="They pick the 10:00 slot and type their first name."),
            "same order": lambda p: p["steps"].reverse(),
            "start_ms after": lambda p: p["steps"][2].update(start_ms=6200),
            "list of steps": lambda p: p.pop("steps"),
        }
        for expected, damage in cases.items():
            p = page()
            damage(p)
            self.assertTrue(any(expected in issue for issue in CS.captions(story(), p)), expected)
        dropped = page()
        dropped["steps"].pop()
        self.assertTrue(any("same order" in i for i in CS.captions(story(), dropped)))


class Fits(unittest.TestCase):
    def test_example_passes(self):
        self.assertEqual(CS.fits(story(), page(), DURATIONS), [])

    def test_overrun_names_the_step_and_the_amount(self):
        self.assertEqual(CS.fits(story(), page(), dict(DURATIONS, s2=4900)),
                         ["fit: s2 speaks for 4900 ms in a 4200 ms slot; hold the step 700 ms longer or shorten the line"])

    def test_last_step_is_measured_against_the_end(self):
        self.assertTrue(any("s3" in i for i in CS.fits(story(), page(), dict(DURATIONS, s3=5300))))
        p = page()
        p.pop("end_ms")
        self.assertEqual(CS.fits(story(), p, DURATIONS), ["timing: the page needs end_ms after the last step starts"])

    def test_missing_or_zero_length_is_not_a_fit(self):
        short = copy.deepcopy(DURATIONS)
        short.pop("s1")
        self.assertTrue(any("no speech length for s1" in i for i in CS.fits(story(), page(), short)))
        self.assertTrue(any("no speech length for s1" in i for i in CS.fits(story(), page(), dict(DURATIONS, s1=0))))

    def test_caption_findings_come_first(self):
        p = page()
        p["done"] = False
        self.assertTrue(any("done flag" in i for i in CS.fits(story(), p, DURATIONS)))


class Heard(unittest.TestCase):
    def test_spelling_variants_pass_with_one_phrase_missing(self):
        issues, share, missing = CS.heard(story(), TRANSCRIPT)
        self.assertEqual(issues, [])
        self.assertAlmostEqual(share, 38 / 40)
        self.assertEqual(missing, ["turns grey"])

    def test_timestamps_are_not_counted_as_words(self):
        self.assertEqual(CS.heard(story(), "[0.00 -> 15.00] ten o'clock")[1], 2 / 40)

    def test_cut_off_ending_fails(self):
        two_lines = "\n".join(TRANSCRIPT.splitlines()[:2])
        issues, share, missing = CS.heard(story(), two_lines)
        self.assertAlmostEqual(share, 26 / 40)
        self.assertTrue(any("65.0%" in i for i in issues))

    def test_right_words_in_the_wrong_order_fail(self):
        lines = TRANSCRIPT.splitlines()
        issues, share, _ = CS.heard(story(), "\n".join(reversed(lines)))
        self.assertLess(share, 0.9)
        self.assertTrue(issues)

    def test_two_missing_key_phrases_fail_even_when_most_words_are_heard(self):
        said = TRANSCRIPT.replace("ten o'clock", "ten")
        issues, share, missing = CS.heard(story(), said)
        self.assertGreaterEqual(share, 0.9)
        self.assertEqual(missing, ["ten o'clock", "turns grey"])
        self.assertTrue(any("more than one key phrase" in i for i in issues))

    def test_threshold_can_be_raised(self):
        self.assertTrue(CS.heard(story(), TRANSCRIPT, 0.99)[0])

    def test_empty_story_is_a_finding(self):
        self.assertTrue(CS.heard({"steps": []}, TRANSCRIPT)[0])


class CommandLine(unittest.TestCase):
    def run_check(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)

    def test_exit_codes(self):
        self.assertEqual(self.run_check("shape", EX / "story.json").returncode, 0)
        self.assertEqual(self.run_check("captions", EX / "story.json", EX / "page-steps.json").returncode, 0)
        self.assertEqual(self.run_check("fits", EX / "story.json", EX / "page-steps.json", EX / "durations.json").returncode, 0)
        run = self.run_check("heard", EX / "story.json", EX / "transcript.txt")
        self.assertEqual(run.returncode, 0)
        self.assertIn("heard 95.0% of expected words in order; key phrases missing: turns grey", run.stdout)
        self.assertEqual(self.run_check("heard", EX / "story.json", EX / "transcript.txt", "--min-share", "0.99").returncode, 1)
        self.assertEqual(self.run_check().returncode, 2)
        self.assertEqual(self.run_check("shape").returncode, 2)
        self.assertEqual(self.run_check("shape", EX / "missing.json").returncode, 2)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json")
            self.assertEqual(self.run_check("shape", bad).returncode, 2)

    def test_entries_of_the_wrong_type_are_a_finding_or_exit_2_never_a_traceback(self):
        self.assertTrue(CS.captions(story(), {"done": True, "steps": ["one", 2]}))
        self.assertTrue(CS.captions({"steps": ["one"]}, {"done": True, "steps": [{"id": "one"}]}))
        with tempfile.TemporaryDirectory() as tmp:
            odd = Path(tmp) / "odd.json"
            for content in ('{"steps": ["one", 2]}', '{"done": true, "steps": [[1]]}', "[]", "7"):
                odd.write_text(content, encoding="utf-8")
                for args in (("shape", odd), ("captions", odd, odd), ("captions", EX / "story.json", odd),
                             ("fits", EX / "story.json", EX / "page-steps.json", odd), ("heard", odd, EX / "transcript.txt")):
                    run = self.run_check(*args)
                    self.assertIn(run.returncode, (1, 2), (args[0], content))
                    self.assertNotIn("Traceback", run.stderr)


if __name__ == "__main__":
    unittest.main()
