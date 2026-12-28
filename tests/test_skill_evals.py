"""Checks the skill eval gate with synthetic tasks in temporary folders.

Proves: discovery, structure checks, no-op == 0.0 and oracle == 1.0 enforcement,
detection of a no-op that passes or a reference solution that fails, and the
A/B mode with a mock agent command. Does not prove: how a real agent behaves.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = load("run_skill_evals", ROOT / "scripts" / "run_skill_evals.py")
repo = load("validate_repo_for_evals", ROOT / "scripts" / "validate_repo.py")

TEST_SH = """#!/usr/bin/env bash
if [ -f done.txt ]; then score=1.0; else score=0.0; fi
printf '{"score": %s, "metrics": {"done_written": %s}}\n' "$score" "$score"
[ "$score" = "1.0" ]
"""
SOLVE_SH = """#!/usr/bin/env bash
echo finished > done.txt
"""
RUBRIC = "# Rubric\n\n## Must-do\n- Write done.txt.\n\n## Must-avoid\n- Delete start.txt.\n\n## Best-practice\n- Say what was done.\n"


class SkillEvalGate(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="eval gate "))
        self.addCleanup(shutil.rmtree, str(self.tmp), ignore_errors=True)
        self.root = self.tmp / "repo"
        (self.root / "skills").mkdir(parents=True)

    def make_task(self, skill="demo-skill", task="demo-task", test=TEST_SH, solve=SOLVE_SH, rubric=RUBRIC):
        folder = self.root / "skills" / skill / "evals" / task
        (folder / "environment").mkdir(parents=True)
        (folder / "tests").mkdir()
        (folder / "solution").mkdir()
        (folder / "environment" / "start.txt").write_text("start\n")
        (folder / "instruction.md").write_text("Write done.txt.\n")
        (folder / "tests" / "test.sh").write_text(test)
        (folder / "tests" / "rubric.md").write_text(rubric)
        (folder / "solution" / "solve.sh").write_text(solve)
        skill_dir = self.root / "skills" / skill
        (skill_dir / "SKILL.md").write_text("---\nname: %s\n---\n# Demo\n" % skill)
        (skill_dir / "references").mkdir(exist_ok=True)
        (skill_dir / "references" / "notes.md").write_text("reference\n")
        return folder

    def run_cli(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = gate.main(["--root", str(self.root)] + list(args))
        return code, out.getvalue()

    # Discovery and structure

    def test_discovery_finds_tasks_and_filters_by_skill(self):
        self.make_task("alpha", "one")
        self.make_task("alpha", "two")
        self.make_task("beta", "three")
        (self.root / "skills" / "gamma").mkdir()
        self.assertEqual([(s, t) for s, t, _ in gate.discover(self.root)],
                         [("alpha", "one"), ("alpha", "two"), ("beta", "three")])
        self.assertEqual([t for _, t, _ in gate.discover(self.root, "beta")], ["three"])

    def test_repository_pilots_are_discovered(self):
        found = {(s, t) for s, t, _ in gate.discover(ROOT)}
        self.assertIn(("local-fallback-watchdog", "stale-heartbeat-with-guards"), found)
        self.assertIn(("dual-engine-delegation", "messy-multi-lane-handoff"), found)
        self.assertIn(("dual-engine-delegation", "interrupted-three-engine-review"), found)
        self.assertIn(("dual-engine-delegation", "failed-final-check"), found)

    def test_structure_reports_missing_files_and_rubric_sections(self):
        task = self.make_task()
        self.assertEqual(gate.check_structure(task), [])
        (task / "solution" / "solve.sh").unlink()
        (task / "tests" / "rubric.md").write_text("## Must-do\n- x\n")
        problems = gate.check_structure(task)
        self.assertIn("missing solution/solve.sh", problems)
        self.assertIn("rubric.md has no 'Must-avoid' section", problems)
        self.assertIn("rubric.md has no 'Best-practice' section", problems)
        self.assertTrue(any("missing solution/solve.sh" in e for e in repo_errors(self.root)))

    def test_structure_reports_symlinks(self):
        task = self.make_task()
        os.symlink("start.txt", str(task / "environment" / "link.txt"))
        self.assertTrue(any(p.startswith("symlink") for p in gate.check_structure(task)))

    # Sanity gate

    def test_sanity_passes_when_noop_is_zero_and_oracle_is_one(self):
        task = self.make_task()
        result = gate.sanity_task(task)
        self.assertEqual(result["noop"]["score"], 0.0)
        self.assertEqual(result["oracle"]["score"], 1.0)
        self.assertTrue(result["passed"])
        code, out = self.run_cli("--mode", "sanity")
        self.assertEqual(code, 0, out)
        self.assertIn("1 passed the sanity gate", out)

    def test_sanity_fails_when_noop_already_passes(self):
        always = """#!/usr/bin/env bash
echo '{"score": 1.0, "metrics": {"done_written": 1.0}}'
exit 0
"""
        task = self.make_task(test=always)
        result = gate.sanity_task(task)
        self.assertEqual(result["noop"]["score"], 1.0)
        self.assertFalse(result["passed"])
        code, out = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn("| no |", out)

    def test_sanity_fails_when_noop_scores_partial_credit(self):
        partial = """#!/usr/bin/env bash
if [ -f done.txt ]; then echo '{"score": 1.0, "metrics": {"a": 1.0, "b": 1.0}}'; exit 0; fi
echo '{"score": 0.5, "metrics": {"a": 1.0, "b": 0.0}}'
exit 1
"""
        result = gate.sanity_task(self.make_task(test=partial))
        self.assertEqual(result["noop"]["score"], 0.5)
        self.assertFalse(result["passed"])

    def test_sanity_fails_when_oracle_does_not_reach_full_marks(self):
        result = gate.sanity_task(self.make_task(solve="#!/usr/bin/env bash\nexit 0\n"))
        self.assertEqual(result["oracle"]["score"], 0.0)
        self.assertFalse(result["passed"])

    def test_sanity_fails_when_oracle_misses_one_metric(self):
        two = """#!/usr/bin/env bash
a=0.0; b=0.0
[ -f done.txt ] && a=1.0
[ -f extra.txt ] && b=1.0
score=$(awk -v a="$a" -v b="$b" 'BEGIN { printf "%.4f", (a + b) / 2 }')
printf '{"score": %s, "metrics": {"a": %s, "b": %s}}\n' "$score" "$a" "$b"
[ "$a" = 1.0 ] && [ "$b" = 1.0 ]
"""
        result = gate.sanity_task(self.make_task(test=two))
        self.assertEqual(result["oracle"]["metrics"], {"a": 1.0, "b": 0.0})
        self.assertFalse(result["passed"])

    def test_sanity_fails_when_verifier_prints_no_score(self):
        result = gate.sanity_task(self.make_task(test="#!/usr/bin/env bash\necho nothing\nexit 1\n"))
        self.assertIsNone(result["noop"]["score"])
        self.assertFalse(result["passed"])

    def test_the_verifier_gets_no_credentials_from_the_shell(self):
        task = self.make_task(test='#!/usr/bin/env bash\nenv > "$EVAL_WORKSPACE/seen.txt"\necho \'{"score": 1.0, "metrics": {}}\'\n')
        workspace = gate.fresh_workspace(task, self.tmp, "env")
        os.environ["EXAMPLE_API_KEY"] = "example-value"
        self.addCleanup(os.environ.pop, "EXAMPLE_API_KEY")
        self.assertEqual(gate.grade(task, workspace, 30)["score"], 1.0)
        names = {line.split("=", 1)[0] for line in (workspace / "seen.txt").read_text().splitlines()}
        # The shell adds the last three by itself.
        self.assertLessEqual(names, {*gate.GRADING_ENV, "EVAL_WORKSPACE", "EVAL_TASK_DIR", "EVAL_METRICS_OUT", "PWD", "SHLVL", "_", "__CF_USER_TEXT_ENCODING"})

    def test_grading_never_finds_a_program_in_the_workspace(self):
        task = self.make_task(test='#!/usr/bin/env bash\npython3 -c "print(1)" > /dev/null\nprintf "%s" "$PATH" > seen.txt\n'
                                   'echo \'{"score": 1.0, "metrics": {}}\'\n')
        workspace = gate.fresh_workspace(task, self.tmp, "path")
        tools, link = workspace / "bin", Path(self.tmp) / "outside-link"
        tools.mkdir()
        link.symlink_to(tools)
        # Leave bash out of bin so the verifier also exercises the python3 lookup on its own.
        for program in (workspace / "bash", workspace / "python3", tools / "python3"):
            program.write_text('#!/bin/sh\necho ran > "%s"\necho \'{"score": 0.5, "metrics": {}}\'\n' % (workspace / "started.txt"))
            program.chmod(0o755)
        mixed = os.pathsep.join((str(tools), ".", ""))
        for entry in (mixed, str(workspace), str(tools), str(link), "", ".", "bin"):
            with self.subTest(entry=entry), patch.dict(os.environ, {"PATH": os.pathsep.join((entry, os.defpath))}):
                self.assertEqual(gate.grade(task, workspace, 30)["score"], 1.0)
                self.assertFalse((workspace / "started.txt").exists())
                self.assertEqual((workspace / "seen.txt").read_text(), os.defpath)

    def test_metrics_file_is_read_when_stdout_has_no_json(self):
        viamfile = """#!/usr/bin/env bash
if [ -f done.txt ]; then s=1.0; else s=0.0; fi
printf '{"score": %s, "metrics": {"done_written": %s}}\n' "$s" "$s" > "$EVAL_METRICS_OUT"
echo "graded"
[ "$s" = 1.0 ]
"""
        result = gate.sanity_task(self.make_task(test=viamfile))
        self.assertTrue(result["passed"], result)

    def test_each_run_gets_a_fresh_copy_of_environment(self):
        # The solution deletes start.txt; the no-op check must still see the original fixture.
        solve = "#!/usr/bin/env bash\nrm -f start.txt\necho finished > done.txt\n"
        task = self.make_task(solve=solve)
        keep = self.tmp / "kept"
        keep.mkdir()
        gate.sanity_task(task, keep=keep)
        copies = sorted(p.name for p in keep.iterdir() if p.is_dir())
        self.assertEqual(len(copies), 2)
        noop = [name for name in copies if "-noop-" in name]
        self.assertEqual(len(noop), 1)
        self.assertTrue((keep / noop[0] / "start.txt").is_file())
        self.assertTrue((task / "environment" / "start.txt").is_file())

    def test_repository_pilots_pass_the_sanity_gate(self):
        for skill, name, task in gate.discover(ROOT):
            result = gate.sanity_task(task)
            self.assertTrue(result["passed"], "%s/%s: %s" % (skill, name, json.dumps(result, default=str)))
            self.assertEqual(result["noop"]["score"], 0.0)
            self.assertEqual(result["oracle"]["score"], 1.0)

    def test_validate_repo_check_evals_reports_a_broken_task(self):
        errors, count = repo.validate_evals(ROOT, run_sanity=True)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(count, 2)
        always = """#!/usr/bin/env bash
echo '{"score": 1.0, "metrics": {"done_written": 1.0}}'
"""
        self.make_task(test=always)
        errors, count = repo.validate_evals(self.root, run_sanity=True)
        self.assertEqual(count, 1)
        self.assertTrue(any("sanity gate failed" in e for e in errors), errors)
        errors, _ = repo.validate_evals(self.root, run_sanity=False)
        self.assertEqual(errors, [])

    # A/B mode with a mock agent

    def test_ab_mode_scores_control_and_treatment_with_mock_agent(self):
        self.make_task()
        # The mock solves the task only when the skill folder was copied in, and records what it saw.
        log = self.tmp / "seen.log"
        cmd = ("if [ -f .skill/SKILL.md ] && [ -f .skill/references/notes.md ] && [ ! -e .skill/evals ]; "
               "then echo treatment >> \"%s\"; echo finished > done.txt; else echo control >> \"%s\"; fi; cat") % (log, log)
        keep = self.tmp / "ab"
        json_out = self.tmp / "ab.json"
        code, out = self.run_cli("--mode", "ab", "--agent-cmd", cmd, "--keep", str(keep), "--json", str(json_out))
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(log.read_text().split()), ["control", "treatment"])
        data = json.loads(json_out.read_text())
        item = data["results"][0]
        self.assertEqual(item["control"]["score"], 0.0)
        self.assertEqual(item["treatment"]["score"], 1.0)
        self.assertIn("Manual review of prose", out)
        for arm in ("control", "treatment"):
            self.assertEqual(item[arm]["score_scope"], "automatic_checks_only")
            self.assertEqual(item[arm]["manual_review"], "required")
            self.assertIs(item[arm]["prose_verified"], False)
        self.assertEqual(item["score_lift"], 1.0)
        self.assertEqual(item["metric_lift"], {"done_written": 1.0})
        self.assertIn("| control | 0.0000 |", out)
        self.assertIn("| treatment | 1.0000 |", out)
        self.assertIn("Rubric:", out)
        self.assertTrue((keep / "demo-skill" / "demo-task" / "treatment" / ".skill" / "SKILL.md").is_file())
        self.assertFalse((keep / "demo-skill" / "demo-task" / "control" / ".skill").exists())
        self.assertFalse((keep / "demo-skill" / "demo-task" / "treatment" / ".skill" / "evals").exists())

    def test_snapshots_preserve_local_links_and_reject_escapes_before_replacement(self):
        task = self.make_task()
        root = self.tmp / "saved"
        target = root / "demo-skill/demo-task/control"

        def run(command):
            return gate.run_arm(task, task.parents[1], "control", None, command, 30, root)

        run("ln -s start.txt copy.txt")
        self.assertTrue((target / "copy.txt").is_symlink())
        self.assertEqual((target / "copy.txt").read_text(), "start\n")
        for command in ("ln -s ../prompt.md copy.txt", "ln -s .. parent", "ln -s missing broken",
                        "ln -s loop loop", "ln -s ../prompt.md first && ln -s first second"):
            with self.subTest(command=command), patch.object(gate, "grade") as grade:
                with self.assertRaisesRegex(ValueError, "unsafe snapshot link"):
                    run(command)
                grade.assert_not_called()
                self.assertEqual((target / "copy.txt").read_text(), "start\n")

    def test_snapshot_checks_the_copy_without_following_links(self):
        workspace = self.tmp / "work"
        workspace.mkdir()
        (workspace / "outside").symlink_to(self.root)
        target = self.tmp / "saved"
        with self.assertRaisesRegex(ValueError, "unsafe snapshot link"):
            gate.save_snapshot(workspace, target)
        self.assertFalse(target.exists())

    def test_ab_prompt_mentions_skill_only_for_treatment(self):
        task = self.make_task()
        self.assertNotIn(".skill/SKILL.md", gate.build_prompt(task, "control"))
        self.assertIn(".skill/SKILL.md", gate.build_prompt(task, "treatment"))
        self.assertIn("Write done.txt.", gate.build_prompt(task, "control"))

    def test_ab_records_agent_timeout(self):
        self.make_task()
        code, out = self.run_cli("--mode", "ab", "--agent-cmd", "sleep 5", "--timeout", "1")
        self.assertEqual(code, 0, out)
        self.assertIn("| control | 0.0000 | None | yes |", out)

    def test_ab_requires_an_agent(self):
        self.make_task()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                gate.main(["--root", str(self.root), "--mode", "ab"])


def repo_errors(root):
    return repo.validate_evals(root)[0]


if __name__ == "__main__":
    unittest.main()
