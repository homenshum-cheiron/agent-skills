"""Checks run.sh and progress.py of dual-engine-delegation in temporary lanes.

Proves: a dry run changes nothing, inherited keys do not reach the command, a stage
starts once, a result appears only on success, every end is recorded, and the poller
tells running, completed, failed and unknown apart without printing content.
Does not prove: how a real engine behaves. The commands here are shell one-liners.
"""
import base64
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dual-engine-delegation"
RUN = SKILL / "scripts" / "run.sh"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


progress = load("lane_progress", SKILL / "scripts" / "progress.py")
lint_brief = load("lint_brief_for_lanes", ROOT / "skills" / "worker-brief" / "scripts" / "lint_brief.py")


class LaneCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="lane test ")
        self.addCleanup(folder.cleanup)
        self.lane = Path(folder.name) / "lane one"
        self.lane.mkdir()
        self.env = {"PATH": os.defpath, "HOME": folder.name, "TMPDIR": folder.name}

    def write(self, name, text=""):
        (self.lane / name).write_text(text)

    def names(self):
        return sorted(p.name for p in self.lane.iterdir())


class RunStage(LaneCase):
    def run_stage(self, script, *options, stage="plan-a", apply=True, env=None):
        args = ["bash", str(RUN), "--lane", str(self.lane), "--stage", stage, *options]
        args += ["--apply"] if apply else []
        return subprocess.run([*args, "--", "sh", "-c", script], capture_output=True, text=True,
                              env={**self.env, **(env or {})}, timeout=30)

    def record(self, stage="plan-a"):
        return json.loads((self.lane / (stage + ".run.json")).read_text())

    def test_dry_run_is_the_default_and_changes_nothing(self):
        done = self.run_stage("echo hello > made.txt; echo hello", apply=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Dry run", done.stdout)
        self.assertEqual(self.names(), [])

    def test_success_publishes_the_result_and_a_record(self):
        done = self.run_stage("echo 'Keep option A.'")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((self.lane / "plan-a.md").read_text(), "Keep option A.\n")
        self.assertEqual(self.names(), ["plan-a.err", "plan-a.md", "plan-a.run.json", "plan-a.started"])
        record = self.record()
        self.assertEqual((record["status"], record["exit_code"], record["result"]), ("completed", 0, "plan-a.md"))
        self.assertEqual(progress.classify(self.lane, "plan-a")[0], "completed")

    def test_stage_fixture_does_not_forward_parent_values(self):
        with patch.dict(os.environ, {"UNRELATED_PARENT_VALUE": "synthetic-parent"}):
            done = self.run_stage('printf "%s\\n" "${UNRELATED_PARENT_VALUE+inherited}" "end"')
        self.assertEqual(done.returncode, 0)
        self.assertEqual((self.lane / "plan-a.md").read_text().splitlines()[0], "")

    def test_inherited_credentials_are_removed_and_never_printed(self):
        secrets = {"ANTHROPIC_API_KEY": "example-a", "OPENAI_API_KEY": "example-b", "CODEX_API_KEY": "example-c",
                   "AWS_PROFILE": "example-d", "AWS_ODD_NAME": "example-e\nAWS_FAKE=example-f",
                   "CLAUDE_CODE_USE_BEDROCK": "1", "CLAUDE_CODE_USE_FOUNDRY": "1", "ANTHROPIC_FOUNDRY_API_KEY": "example-g"}
        done = self.run_stage('printf "%s\\n" "$KEEP_ME"; bash -c "compgen -e"', env={**secrets, "KEEP_ME": "kept"})
        self.assertEqual(done.returncode, 0)
        kept, *names = (self.lane / "plan-a.md").read_text().splitlines()
        self.assertEqual(kept, "kept")
        self.assertEqual(sorted(set(names) & secrets.keys()), [])
        self.assertNotIn("example-", done.stdout + done.stderr)
        self.assertIn("ANTHROPIC_API_KEY", done.stdout)

    def test_a_chosen_login_folder_is_kept_and_only_its_name_is_shown(self):
        done = self.run_stage('echo "$CLAUDE_CONFIG_DIR"', env={"CLAUDE_CONFIG_DIR": "example-folder", "CODEX_HOME": ""})
        self.assertEqual((self.lane / "plan-a.md").read_text().strip(), "example-folder")
        self.assertIn("login:   chosen with CLAUDE_CONFIG_DIR\n", done.stdout)
        self.assertNotIn("example-folder", done.stdout + done.stderr)

    def test_the_command_keeps_the_file_mode_of_the_shell(self):
        subprocess.run(["bash", "-c", 'umask 022; "$@"', "-", "bash", str(RUN), "--lane", str(self.lane), "--stage", "plan-a",
                        "--apply", "--", "sh", "-c", 'echo x; echo x > "$LANE_DIR/made.txt"'], check=True, capture_output=True, env=self.env)
        self.assertEqual([oct((self.lane / n).stat().st_mode & 0o777) for n in ("made.txt", "plan-a.md")], ["0o644", "0o600"])

    def test_a_record_that_cannot_be_written_is_a_failure(self):
        for stage, script in (("plan-a", 'mkdir "$LANE_DIR/plan-a.run.json.tmp"; echo answer'),
                              ("plan-b", 'mkdir "$LANE_DIR/plan-b.run.json"; echo answer')):
            done = self.run_stage(script, stage=stage)
            self.assertEqual(done.returncode, 1, stage)
            self.assertNotIn("completed (", done.stdout)
            self.assertIn("could not be written", done.stderr)
            self.assertNotEqual(progress.classify(self.lane, stage)[0], "completed")

    def test_failure_leaves_no_result_and_stops_a_chain(self):
        done = self.run_stage("echo half an answer; exit 7")
        self.assertEqual(done.returncode, 1)
        self.assertFalse((self.lane / "plan-a.md").exists())
        self.assertEqual((self.record()["status"], self.record()["exit_code"]), ("failed", 7))

    def test_exit_zero_with_no_text_is_a_failure(self):
        self.assertEqual(self.run_stage("echo '  '").returncode, 1)
        self.assertEqual(self.record()["status"], "failed")
        self.assertEqual(progress.classify(self.lane, "plan-a")[:2], ("failed", "no result text"))

    def test_a_stage_starts_once(self):
        self.assertEqual(self.run_stage("echo first").returncode, 0)
        self.assertEqual(self.run_stage("echo second").returncode, 3)
        self.assertEqual((self.lane / "plan-a.md").read_text(), "first\n")
        self.write("plan-b.started", "2030-01-02T10:00:00+0000\n")
        self.assertEqual(self.run_stage("echo second", stage="plan-b").returncode, 3)
        self.assertEqual(self.run_stage("echo retry", stage="plan-a-2").returncode, 0)

    def test_an_existing_file_is_never_replaced(self):
        self.write("notes.md", "written by hand\n")
        self.assertEqual(self.run_stage("echo new", stage="notes").returncode, 3)
        self.assertEqual((self.names(), (self.lane / "notes.md").read_text()), (["notes.md"], "written by hand\n"))

    INTERMEDIATES = ("partial", "err", "events.jsonl", "run.json.tmp")

    def test_orphaned_streams_are_preserved_before_claiming_a_stage(self):
        for index, suffix in enumerate(self.INTERMEDIATES):
            stage = "orphan-%d" % index
            path = self.lane / (stage + "." + suffix)
            path.write_text("prior evidence")
            options = ("--result", "RESULT.md") if suffix == "events.jsonl" else ()
            done = self.run_stage("echo replacement", *options, stage=stage)
            self.assertEqual(done.returncode, 3, suffix)
            self.assertEqual(path.read_text(), "prior evidence")
            self.assertFalse((self.lane / (stage + ".started")).exists())

    def test_linked_intermediates_are_refused_even_if_dangling(self):
        target = self.lane.parent / "evidence"
        for index, suffix in enumerate(self.INTERMEDIATES):
            stage = "linked-%d" % index
            path = self.lane / (stage + "." + suffix)
            path.symlink_to(target)
            options = ("--result", "RESULT.md") if suffix == "events.jsonl" else ()
            self.assertEqual(self.run_stage("echo replacement", *options, stage=stage).returncode, 3, suffix)
            self.assertFalse(target.exists())
        target.write_text("original")
        for index, suffix in enumerate(self.INTERMEDIATES):
            self.assertEqual(self.run_stage("echo replacement", stage="linked-%d" % index).returncode, 3, suffix)
            self.assertEqual(target.read_text(), "original")

    def test_a_late_result_collision_cannot_count_as_publication(self):
        done = self.run_stage('echo prior > "$LANE_DIR/plan-a.md"; echo new')
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.record()["status"], "failed")
        self.assertIn("could not be published", self.record()["reason"])
        self.assertEqual((self.lane / "plan-a.md").read_text().strip(), "prior")
        self.assertEqual((self.lane / "plan-a.partial").read_text().strip(), "new")

    def test_failed_result_rename_is_recorded_as_a_failure(self):
        stub = self.lane.parent / "mv"
        stub.write_text('#!/bin/sh\ncase "$2" in *.partial) exit 1 ;; esac\nexec %s "$@"\n' % shutil.which("mv", path=os.defpath))
        stub.chmod(0o755)
        done = self.run_stage("echo answer", env={"PATH": str(stub.parent) + os.pathsep + os.defpath})
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.record()["status"], "failed")
        self.assertIn("could not be published", self.record()["reason"])
        self.assertFalse((self.lane / "plan-a.md").exists())

    def test_two_starts_at_once_have_one_winner(self):
        args = ["bash", str(RUN), "--lane", str(self.lane), "--stage", "plan-a", "--apply", "--", "sh", "-c", "sleep 0.5; echo done"]
        runs = [subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=self.env) for _ in range(5)]
        self.assertEqual(sorted(p.wait(timeout=30) for p in runs), [0, 3, 3, 3, 3])

    def test_worker_cannot_replace_evidence_via_an_alias_or_directory(self):
        self.write("review.md", "evidence")
        os.link(self.lane / "review.md", self.lane / "alias.md")
        (self.lane / "folder").mkdir()
        for result in ("alias.md", "folder", "review.RUN.JSON", "stop"):
            with self.subTest(result=result):
                done = self.run_stage('touch "$LANE_DIR/ran"', "--result", result, stage="writer")
                self.assertIn(done.returncode, (2, 3))
                self.assertNotIn("ran", self.names())
                self.assertNotIn("writer.started", self.names())

    def test_worker_cannot_change_or_share_the_start_record_and_publish(self):
        for stage, command in (("edit", 'echo edited > "$LANE_DIR/edit.started"'),
                               ("link", 'ln "$LANE_DIR/link.started" "$LANE_DIR/alias"')):
            done = self.run_stage(command + "; echo answer", stage=stage)
            self.assertEqual(done.returncode, 1)
            self.assertEqual(self.record(stage)["status"], "failed")
            self.assertFalse((self.lane / (stage + ".md")).exists())
            self.assertEqual(progress.classify(self.lane, stage)[0], "unknown")

    def test_stage_stream_aliases_block_publication_and_recovery(self):
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        for suffix in ("err", "events.jsonl"):
            for late in (False, True):
                stage = "writer-" + suffix.split(".")[0] + ("-late" if late else "")
                stream = self.lane / (stage + "." + suffix)
                result = stage + "-report.md"
                alias = self.lane / (stage + "-alias")
                command = 'echo ok > "$LANE_DIR/$STAGE-report.md"'
                if not late:
                    command += '; ln "$LANE_DIR/$STAGE.' + suffix + '" "$LANE_DIR/$STAGE-alias"'
                done = self.run_stage(command, "--result", result, stage=stage)
                self.assertEqual(done.returncode, 0 if late else 1, done.stderr)
                if late:
                    self.assertEqual(gate.completed(self.lane, stage, result), "ok\n")
                    os.link(stream, alias)
                self.assertEqual(progress.classify(self.lane, stage)[0], "unknown")
                with self.assertRaises(OSError):
                    gate.verify_attempt(self.lane, stage, result)

    def test_unexpected_stage_stream_blocks_publication_and_recovery(self):
        for stage, extra, options in (("stdout", "events.jsonl", ()), ("named", "partial", ("--result", "answer.md"))):
            command = 'echo result' + (' > "$LANE_DIR/answer.md"' if options else '')
            bad = command + '; echo other > "$LANE_DIR/$STAGE.' + extra + '"'
            self.assertEqual(self.run_stage(bad, *options, stage=stage).returncode, 1)
            fresh = stage + "-retry"
            if options:
                command = command.replace("answer.md", "retry.md")
                options = ("--result", "retry.md")
            self.assertEqual(self.run_stage(command, *options, stage=fresh).returncode, 0)
            self.assertEqual(progress.classify(self.lane, fresh)[0], "completed")
            self.write(fresh + "." + extra, "other")
            self.assertEqual(progress.classify(self.lane, fresh)[0], "unknown")

    def test_recovery_checks_the_exact_start_record_bytes(self):
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        self.assertEqual(self.run_stage("echo answer").returncode, 0)
        claim = self.lane / "plan-a.started"
        before = claim.read_bytes()
        for changed in (before.rstrip(), before + b"\n", b" " + before, before.replace(b"\n", b"\r\n")):
            claim.write_bytes(changed)
            self.assertEqual(progress.classify(self.lane, "plan-a")[0], "unknown")
            with self.assertRaises(OSError):
                gate.verify_attempt(self.lane, "plan-a")
        claim.write_bytes(before)
        self.assertEqual(gate.completed(self.lane, "plan-a"), "answer\n")

    def test_a_worker_cannot_publish_another_stages_file_as_its_result(self):
        self.write("prior.md", "original")
        done = self.run_stage('ln "$LANE_DIR/prior.md" "$LANE_DIR/report.md"', "--result", "report.md")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.record()["status"], "failed")
        self.assertEqual((self.lane / "prior.md").read_text(), "original")
        done = self.run_stage('echo answer; ln "$LANE_DIR/other.partial" "$LANE_DIR/copy.md"', stage="other")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.record("other")["status"], "failed")
        self.assertFalse((self.lane / "other.md").exists())

    def test_recovery_does_not_trust_a_new_alias_even_when_the_digest_matches(self):
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        for index, suffix in enumerate(("started", "run.json", "md")):
            stage = "final-" + str(index)
            self.assertEqual(self.run_stage("echo answer", stage=stage).returncode, 0)
            self.assertEqual(gate.completed(self.lane, stage), "answer\n")
            os.link(self.lane / (stage + "." + suffix), self.lane / ("alias-" + str(index)))
            self.assertEqual(progress.classify(self.lane, stage)[0], "unknown")
            with self.assertRaises(OSError):
                gate.verify_attempt(self.lane, stage)

    def test_named_result_cannot_claim_a_pending_stage_or_its_files(self):
        self.write("pending.started")
        for result in ("pending.md", "pending.run.json", "pending.run.json.tmp", "pending.partial",
                       "pending.err", "pending.events.jsonl", "pending.started", "STOP"):
            done = self.run_stage("echo started", "--result", result, stage="writer")
            self.assertIn(done.returncode, (2, 3), result)
            self.assertEqual(self.names(), ["pending.started"])
        self.write("writer.md", "previous")
        self.assertEqual(self.run_stage("echo started", "--result", "report.md", stage="writer").returncode, 3)

    def test_named_result_cannot_replace_a_review_after_its_start_file_is_lost(self):
        for suffix in ("run.json", "run.json.tmp", "partial", "err", "events.jsonl"):
            stage = "review-" + suffix.replace(".", "-")
            self.write(stage + "." + suffix)
            self.write(stage + ".md", "earlier evidence")
            done = self.run_stage('echo replaced > "$LANE_DIR/%s.md"' % stage,
                                  "--result", stage + ".md", stage="writer-" + stage)
            self.assertEqual(done.returncode, 3, suffix)
            self.assertEqual((self.lane / (stage + ".md")).read_text(), "earlier evidence")

    def test_runner_rechecks_owner_limit_after_setup(self):
        for stage in ("stop", "deadline"):
            hook = self.lane.parent / "hook.sh"
            action = 'touch "$lane/STOP"' if stage == "stop" else 'owner_deadline=1'
            hook.write_text("set -T\ntrap 'if [[ $BASH_COMMAND = before=* ]]; then " + action + "; fi' DEBUG\n")
            done = self.run_stage('touch "$LANE_DIR/ran"', stage=stage, env={"BASH_ENV": str(hook)})
            self.assertEqual(done.returncode, 4, done.stderr)
            self.assertFalse((self.lane / "ran").exists())
            self.assertEqual(self.record(stage)["status"], "failed")
            if stage == "stop":
                (self.lane / "STOP").unlink()

    def test_worker_written_result_must_change(self):
        self.write("RESULT.md", "round one\n")
        event = json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit"}]}})
        done = self.run_stage("echo '%s'" % event, "--result", "RESULT.md", stage="execute")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not changed", self.record("execute")["reason"])
        # Exit code 0 and text from an earlier round do not make this stage completed.
        self.assertEqual((self.record("execute")["status"], self.record("execute")["exit_code"]), ("failed", 0))
        self.assertEqual(progress.classify(self.lane, "execute")[0], "failed")
        done = self.run_stage("echo '%s'; echo 'round two' > \"$LANE_DIR/RESULT.md\"" % event, "--result", "RESULT.md", stage="execute-2")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(progress.events(self.lane / "execute-2.events.jsonl"), ({"assistant Edit": 1}, "assistant Edit"))

    def test_prompt_reaches_standard_input(self):
        self.write("ask.prompt.md", "Which option?\n")
        self.assertEqual(self.run_stage("cat", "--prompt", str(self.lane / "ask.prompt.md")).returncode, 0)
        self.assertEqual((self.lane / "plan-a.md").read_text(), "Which option?\n")

    def interrupt(self, script, signals=1, env=None, own_signal=False):
        """Run SCRIPT as a stage, wait until it created "up", send TERM, and return the seconds until the runner ended."""
        run = subprocess.Popen(["bash", str(RUN), "--lane", str(self.lane), "--stage", "plan-a", "--apply", "--", "sh", "-c", script],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**self.env, **(env or {})})
        self.addCleanup(self.stop_leftovers)
        deadline = time.monotonic() + 20
        while not own_signal and not (self.lane / "up").exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        sent = time.monotonic()
        for _ in range(0 if own_signal else signals):
            run.send_signal(signal.SIGTERM)
            time.sleep(0.05)
        self.assertEqual(run.wait(timeout=20), 1)
        return time.monotonic() - sent

    def left_over(self):
        """The processes that wrote their number to a pid file and still exist. Each one would live for 30 seconds."""
        found = []
        for path in self.lane.glob("*.pid"):
            try:
                os.kill(int(path.read_text()), 0)
                found.append(path.name)
            except ProcessLookupError:
                pass
        return found

    def stop_leftovers(self):
        for name in self.left_over():
            os.kill(int((self.lane / name).read_text()), signal.SIGKILL)

    def assert_stopped(self):
        self.assertEqual((self.record()["status"], self.record()["reason"]), ("failed", "interrupted"))
        # A stopped process can stay in the process table for a moment, until the system collects it.
        deadline = time.monotonic() + 5
        while self.left_over() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertEqual(self.left_over(), [])

    # The first TERM is swallowed, like the one that a process misses while it is being forked. The second one counts.
    MISSED_ONE = "sh -c 'trap \"trap - TERM\" TERM; echo $$ > \"$LANE_DIR/child.pid\"; touch \"$LANE_DIR/up\"; %s'"
    WAIT = "n=0; while [ $n -lt 300 ]; do sleep 0.1; n=$((n+1)); done"

    def test_an_interrupted_stage_is_recorded_as_failed(self):
        self.interrupt('echo $$ > "$LANE_DIR/leader.pid"; touch "$LANE_DIR/up"; exec sleep 30')
        self.assert_stopped()

    def test_an_interruption_also_stops_what_the_command_started(self):
        """The subshell is forked right after "up", so TERM often arrives in the middle of the fork."""
        self.interrupt('touch "$LANE_DIR/up"; (sleep 1; echo late > "$LANE_DIR/late.txt"); true')
        time.sleep(1.5)
        self.assertFalse((self.lane / "late.txt").exists())

    def test_a_process_that_misses_the_first_signal_is_stopped_too(self):
        """The cause of the late write above, without the race: one TERM per interruption is not enough."""
        self.interrupt(self.MISSED_ONE % (self.WAIT + '; echo late > "$LANE_DIR/late.txt"') + "; true")
        self.assert_stopped()

    def test_a_command_without_its_own_process_group_is_stopped(self):
        """Bash can fail to create the group. The runner must not read "no such group" as "nothing runs"."""
        hook = self.lane.parent / "hook.sh"
        hook.write_text('set() { [ "$1" = -m ] || builtin set "$@"; }\n')
        self.interrupt('echo $$ > "$LANE_DIR/leader.pid"; touch "$LANE_DIR/up"; exec sleep 30', env={"BASH_ENV": str(hook)})
        self.assert_stopped()

    def test_a_command_that_ignores_the_request_is_killed_after_a_grace_period(self):
        took = self.interrupt("trap '' TERM; echo $$ > \"$LANE_DIR/leader.pid\"; touch \"$LANE_DIR/up\"; " + self.WAIT, signals=3)
        self.assert_stopped()
        self.assertGreater(took, 4)

    def test_a_command_may_finish_its_own_clean_up(self):
        self.interrupt("trap 'sleep 1; echo saved > \"$LANE_DIR/saved.txt\"; exit 0' TERM; touch \"$LANE_DIR/up\"; " + self.WAIT)
        self.assertEqual((self.lane / "saved.txt").read_text(), "saved\n")
        self.assertEqual(self.record()["reason"], "interrupted")

    def test_a_signal_during_the_start_leaves_no_engine_and_no_open_stage(self):
        """BASH_ENV makes the runner signal itself just before the named line, so the moment is exact."""
        for moment in ('started="$(now)"', 'child=$!'):
            with self.subTest(moment=moment):
                hook = self.lane.parent / "hook.sh"
                hook.write_text("set -T\ntrap 'if [ \"$BASH_COMMAND\" = \"$MOMENT\" ]; then kill -TERM $$; fi' DEBUG\n")
                self.interrupt('echo $$ > "$LANE_DIR/leader.pid"; exec sleep 30', env={"BASH_ENV": str(hook), "MOMENT": moment}, own_signal=True)
                self.assert_stopped()
                for path in self.lane.iterdir():
                    path.unlink()

    def test_help_shows_the_header_and_no_code(self):
        done = subprocess.run(["bash", str(RUN), "--help"], capture_output=True, text=True, env=self.env)
        self.assertEqual(done.returncode, 0)
        self.assertTrue(done.stdout.startswith("Run one stage"))
        self.assertIn("Exit: 0 completed", done.stdout.splitlines()[-1])

    def test_bad_arguments_are_refused(self):
        for options, stage in ((["--result", "../RESULT.md"], "plan-a"), (["--result", "plan-a.md"], "plan-a"),
                               ([], "../escape"), ([], "Plan A"), (["--prompt", "missing.md"], "plan-a"),
                               ([], "plan-a\nplan-b"), ([], "plan-a\n"), (["--result", "A.md\nB.md"], "plan-a"),
                               (["--result", "plan-b.run.json"], "plan-a")):
            with self.subTest(options=options, stage=stage):
                self.assertEqual(self.run_stage("echo x", *options, stage=stage).returncode, 2)
        self.assertEqual(self.names(), [])
        (self.lane / "RESULT.md").symlink_to(self.lane.parent / "outside.md")
        self.assertEqual(self.run_stage("echo x", "--result", "RESULT.md").returncode, 2)


class ReadProgress(LaneCase):
    START = "2030-01-02T10:00:00+0000\n"

    def poll(self, *options):
        out = io.StringIO()
        with redirect_stdout(out):
            code = progress.main([str(self.lane), *options])
        return code, out.getvalue()

    def end(self, name, **fields):
        self.write(name + ".started", self.START)
        self.write(name + ".run.json", json.dumps({"stage": name, "exit_code": 0, "status": "completed", "result": name + ".md", **fields}))

    def test_started_with_empty_output_is_running_not_failed(self):
        self.write("plan-b.started", self.START)
        self.write("plan-b.partial")
        self.assertEqual(progress.classify(self.lane, "plan-b"), ("running", "", {}))
        self.assertEqual(self.poll()[0], 3)

    def test_failed_and_unknown_are_separate(self):
        self.end("a", exit_code=1, status="failed", reason="command failed")
        self.end("b")
        self.write("c.partial", "text with no start")
        self.write("d.run.json", "{cut off")
        self.write("e.run.json", '{"exit_code": true}')
        self.end("f", result="../outside.md")
        states = {s: progress.classify(self.lane, s)[0] for s in progress.stages(self.lane)}
        self.assertEqual(states, {"a": "failed", "b": "failed", "c": "unknown", "d": "unknown", "e": "unknown", "f": "unknown"})
        self.assertEqual(self.poll()[0], 1)

    def test_a_record_that_contradicts_itself_is_unknown(self):
        for stage, fields in (("a", {"stage": "b"}), ("b", {"status": "running"}), ("c", {"exit_code": 5}), ("d", {"status": None})):
            self.end(stage, **fields)
            self.write(stage + ".md", "Verdict: accept\n")
            self.assertEqual(progress.classify(self.lane, stage)[0], "unknown", fields)
        self.assertEqual(self.poll()[0], 1)

    def test_stage_times_and_digest_must_agree_with_the_saved_files(self):
        self.write("a.md", "accepted\n")
        fields = dict(started=self.START.strip(), finished=self.START.strip(),
                      sha256=hashlib.sha256(b"accepted\n").hexdigest())
        self.end("a", **fields)
        self.assertEqual(self.poll()[0], 0)
        for edit in (dict(finished="2030-01-02T09:59:59+0000"), dict(started="2030-01-02T09:55:00+0000"),
                     dict(finished=None), dict(sha256="changed")):
            self.end("a", **{**fields, **edit})
            self.assertEqual(progress.classify(self.lane, "a")[0], "unknown")
        self.end("a", **fields)
        self.write("a.md", "edited\n")
        self.assertEqual(progress.classify(self.lane, "a")[:2], ("unknown", "changed result"))
        self.assertEqual(self.poll()[0], 1)

    def test_exit_code_zero_only_when_every_stage_completed(self):
        self.assertEqual(self.poll()[0], 3)
        self.end("a")
        self.write("a.md", "Verdict: accept\n")
        self.assertEqual(self.poll()[0], 0)

    def test_event_summary_shows_names_and_no_content(self):
        self.write("execute.started", self.START)
        lines = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "private-command"}}]}},
                 {"type": "item.completed", "item": {"type": "command_execution", "command": "private-command"}},
                 {"type": "private words here"}, ["not", "an", "event"]]
        self.write("execute.events.jsonl", "\n".join(map(json.dumps, lines)) + '\n{"type": "cut')
        self.write("execute.err", "private-error")
        code, out = self.poll()
        self.assertEqual(code, 3)
        self.assertIn("3 events", out)
        self.assertIn("assistant Bash x1", out)
        self.assertIn("item.completed command_execution x1", out)
        self.assertNotIn("private", out)

    def test_progress_does_not_read_linked_starts_status_or_events(self):
        self.write("other", "unrelated text\n")
        self.write("data", '{"type":"unrelated"}\n')
        (self.lane / "a.started").symlink_to("other")
        os.link(self.lane / "other", self.lane / "STATUS.md")
        (self.lane / "a.events.jsonl").symlink_to("data")
        code, text = self.poll()
        self.assertEqual(code, 1)
        self.assertNotIn("unrelated", text)
        self.write("a.run.json", json.dumps(dict(stage="a", status="completed", exit_code=0, result="a.md")))
        self.write("a.md", "legacy answer")
        self.assertEqual(progress.classify(self.lane, "a")[0], "unknown")

    def test_status_tail_and_stale_note(self):
        self.write("execute.started", self.START.replace("2030", "2020"))
        self.write("STATUS.md", "- one\n- two\n\n- three\n")
        out = self.poll("--status-lines", "2", "--stale-after", "5")[1]
        self.assertNotIn("- one", out)
        self.assertIn("status> - three", out)
        self.assertIn("look at its terminal session", out)
        self.assertIn("running", out)
        self.assertNotIn("terminal session", self.poll()[1])

    def test_missing_lane_is_a_usage_error(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
            progress.main([str(self.lane / "absent")])
        self.assertEqual(stop.exception.code, 2)


class CheckRecording(LaneCase):
    """Cut power after each published view, including during recovery."""

    def setUp(self):
        super().setUp()
        self.gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        self.diff = b"the checked bytes"
        self.rev = self.gate.blob(self.diff, "0" * 40)
        self.output = b"FAIL: case one\n\xff"
        self.raw = "check-unit.abcdefgh"
        self.log = "checks-execute.txt"
        self.exit = f"{self.rev}: {self.log} exited 5"
        self.rows = f"{self.rev}: {self.raw} {self.log}\n{self.exit} ({self.raw})\n"
        self.key = f"| {self.rev} unit 5 {'a' * 40} | {self.gate.blob(self.output, self.rev)}"
        self.pending = "failures-1.txt.pending"

    def reserve(self, name, key=True):
        lane = self.lane / name
        lane.mkdir()
        (lane / self.raw).write_bytes(self.output)
        (lane / (self.raw + ".diff")).write_bytes(self.diff)
        (lane / self.pending).write_text(self.rows + (self.key + "\n" if key else ""))
        return lane

    def assert_recovered(self, lane):
        self.gate.publish_check(lane, 1, "")
        self.assertFalse((lane / self.pending).exists())
        failures = (lane / "failures-1.txt").read_text()
        self.assertEqual(failures.count(self.exit), 1)
        self.assertEqual((lane / self.log).read_bytes().count(self.output), 1)
        self.gate.check_evidence(lane, 1, failures)

    def test_revision_reader_and_recovery_reject_shared_files(self):
        pin = self.lane / "review-1.revision"
        pin.write_text(self.rev + "\n")
        for shared in (False, True):
            if shared:
                os.link(pin, self.lane / "other")
            result = subprocess.run(["bash", "-c", 'source "$1/dispatch.sh" && source "$1/checks.sh" && read_revision "$2"',
                                     "bash", str(RUN.parent), str(pin)], env=self.env, text=True, capture_output=True)
            if shared:
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                with self.assertRaises(OSError):
                    self.gate.saved_revision(pin)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), self.gate.saved_revision(pin))

    def test_recover_between_failure_and_key_with_or_without_snapshot_and_pin(self):
        for count in range(3):
            with self.subTest(count=count):
                lane = self.reserve(str(count), key=False)
                (lane / self.log).write_bytes(self.gate.block(self.raw, self.rev, "5", self.output))
                line = f"{self.exit} {self.key}\n"
                (lane / "failures-1.txt").write_text(line)
                if count:
                    (lane / "failed-1.diff").write_bytes(self.diff)
                if count == 2:
                    (lane / "review-1.revision").write_text(self.rev + "\n")
                self.assert_recovered(lane)
                self.assertEqual((lane / "failures-1.txt").read_text(), line)
                self.assertEqual((lane / "failed-1.diff").read_bytes(), self.diff)
                self.assertEqual((lane / "review-1.revision").read_text(), self.rev + "\n")

    def test_each_view_can_be_interrupted_twice_without_losing_or_duplicating_failure(self):
        write = self.gate.materialize
        for name in ("failed-1.diff", "review-1.revision", self.log, "failures-1.txt"):
            with self.subTest(name=name):
                lane = self.reserve(name)

                def interrupt(path, *args, **kwargs):
                    write(path, *args, **kwargs)
                    if path.name == name:
                        raise InterruptedError()

                with patch.object(self.gate, "materialize", interrupt):
                    for expected in (self.raw, ""):
                        with self.assertRaises(InterruptedError):
                            self.gate.publish_check(lane, 1, expected)
                        with self.assertRaisesRegex(OSError, "unfinished"):
                            self.gate.check_evidence(lane, 1, "")
                self.assert_recovered(lane)
                self.assertTrue((lane / (self.raw + ".receipt")).is_file())

    def test_interruption_during_incomplete_recovery_is_idempotent(self):
        lane = self.reserve("incomplete", key=False)
        with patch.object(Path, "rename", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.gate.publish_check(lane, 1, "")
        self.assert_recovered(lane)
        self.assertEqual((lane / "failures-1.txt").read_text().count("Incomplete recording"), 1)

    def test_recovery_keeps_the_reservation_if_evidence_changes_during_replay(self):
        write = self.gate.materialize
        for name in (self.pending, self.raw, self.raw + ".diff", self.log,
                     "failed-1.diff", "review-1.revision", "failures-1.txt"):
            lane = self.reserve(name)
            def alias_after_write(path, *args, **kwargs):
                data = write(path, *args, **kwargs)
                if path.name == "failures-1.txt":
                    os.link(lane / name, lane / "alias")
                return data

            with patch.object(self.gate, "materialize", alias_after_write), self.assertRaises(OSError):
                self.gate.publish_check(lane, 1, "")
            self.assertTrue((lane / self.pending).exists())
            self.assertFalse((lane / (self.raw + ".receipt")).exists())

    def test_replay_preserves_late_conflicts_before_publishing_a_receipt(self):
        write = self.gate.materialize
        for suffix in (".receipt", ".incomplete", ".batch", ".unstarted"):
            lane = self.reserve(suffix)
            conflict = lane / (self.raw + suffix)

            def arrive(path, *args, **kwargs):
                data = write(path, *args, **kwargs)
                if path.name == "failures-1.txt":
                    conflict.write_text("another record\n")
                return data

            with patch.object(self.gate, "materialize", arrive), self.assertRaisesRegex(OSError, "already recorded"):
                self.gate.publish_check(lane, 1, "")
            self.assertEqual(conflict.read_text(), "another record\n")
            self.assertTrue((lane / self.pending).exists())

    def test_interruption_before_exit_rename_preserves_returned_failure(self):
        for code in (5, 126, 127):
            lane = self.reserve(str(code), key=False)
            header = self.rows.splitlines(keepends=True)[0]
            (lane / self.pending).write_text(header)
            staged = lane / (self.raw + ".exit")
            complete = self.rows.replace("exited 5", "exited " + str(code))
            staged.write_text(complete[:-1])
            with self.assertRaises(OSError):
                self.gate.publish_check(lane, 1, "")
            self.assertEqual((lane / self.pending).read_text(), header)
            staged.write_text(complete)
            self.gate.publish_check(lane, 1, "")
            view = self.gate.ReviewChecks(self.rev)
            self.gate.check_evidence(lane, 1, (lane / "failures-1.txt").read_text(), view=view)
            attempt, = view.attempts
            self.assertEqual(attempt["exit"], code)
            self.assertFalse(self.gate.no_result(attempt))

    def test_recovery_checks_staged_key_before_releasing_pending(self):
        lane = self.reserve("staged-key", key=False)
        staged = lane / (self.raw + ".key")
        for wrong in (self.key, self.key + "x\n", self.key + "\nextra\n"):
            staged.write_text(self.rows + wrong)
            with self.assertRaises(OSError):
                self.gate.publish_check(lane, 1, "")
            self.assertEqual((lane / self.pending).read_text(), self.rows)
        staged.write_text(self.rows + self.key + "\n")
        self.assert_recovered(lane)
        self.assertFalse(staged.exists())
        self.assertTrue((lane / (self.raw + ".receipt")).read_text().endswith(self.key + "\n"))
        staged.write_text("conflict")
        with self.assertRaisesRegex(OSError, "staged evidence"):
            self.gate.check_evidence(lane, 1, (lane / "failures-1.txt").read_text())

    def test_completed_receipt_cannot_borrow_batch_command(self):
        lane = self.reserve("command", key=False)
        command = "a" * 40
        text = self.rows.replace(self.log + "\n", self.log + " " + command + "\n") + self.key + "\n"
        (lane / self.pending).write_text(text)
        running = lane / (self.log + ".running")
        running.write_text(self.raw + " " + command + "\n")
        self.gate.publish_check(lane, 1, self.raw)
        running.rename(lane / (self.raw + ".batch"))
        failures = (lane / "failures-1.txt").read_text()
        self.gate.check_evidence(lane, 1, failures)
        (lane / (self.raw + ".receipt")).write_text(self.rows + self.key + "\n")
        with self.assertRaisesRegex(OSError, "command receipt"):
            self.gate.check_evidence(lane, 1, failures)

    def test_recorder_preserves_existing_open_batch(self):
        marker = self.lane / "checks.txt.running"
        marker.write_text("prior command\n")
        script = """
            lane=$1 run=$2 pin=$1/review-1.revision snapshot=$1/failed-1.diff failures=$1/failures-1.txt
            WORKTREE=$3
            source "${run%/*}/checks.sh"
            source "${run%/*}/dispatch.sh"
            may_start() { return 0; }
            current_diff() { printf 'the checked bytes'; }
            required_checks() { check unit true; check second test -n ok; }
            run_checks "$lane/checks.txt"
        """
        args = ["bash", "-c", script, "test", str(self.lane), str(RUN), str(ROOT)]
        run = subprocess.run(args, env=self.env, capture_output=True)
        self.assertEqual(run.returncode, 126, run.stderr)
        self.assertEqual(marker.read_text(), "prior command\n")
        marker.rename(self.lane / "prior")
        run = subprocess.run(args, env=self.env, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(marker.exists())
        self.write("review-1.revision", self.rev + "\n")
        batches, failed = self.gate.check_evidence(self.lane, 1, "")
        self.assertFalse(failed)
        self.assertEqual([name for name, _ in self.gate.commands(batches["checks.txt"])], ["unit", "second"])

    def test_open_batch_and_reservation_must_agree_before_and_after_recovery(self):
        lane = self.reserve("identity", key=False)
        original = "a" * 40
        row = self.raw + " " + original + "\n"
        header = self.rows.splitlines()[0] + " " + original + "\n"
        (lane / self.pending).write_text(header)
        running = lane / (self.log + ".running")
        running.write_text(row)
        (lane / self.pending).write_text(self.rows.splitlines(keepends=True)[0])
        with self.assertRaisesRegex(OSError, "command reservation"):
            self.gate.publish_check(lane, 1, "")
        (lane / self.pending).write_text(header)
        for bad in ("", row[:-1], row * 2, row.replace(original, "b" * 40)):
            running.write_text(bad)
            with self.assertRaisesRegex(OSError, "command reservation"):
                self.gate.publish_check(lane, 1, "")
            self.assertEqual((lane / self.pending).read_text(), header)
        running.write_text(row)
        self.gate.publish_check(lane, 1, "")
        failures = (lane / "failures-1.txt").read_text()
        view = self.gate.ReviewChecks(self.rev)
        self.gate.check_evidence(lane, 1, failures, view=view)
        self.assertEqual(view.attempts[0]["command_digest"], original)
        running.write_text(row.replace(original, "b" * 40))
        with self.assertRaisesRegex(OSError, "command reservation"):
            self.gate.check_evidence(lane, 1, failures)

    def test_legacy_interruption_cannot_borrow_a_later_command(self):
        lane = self.reserve("legacy", key=False)
        (lane / self.pending).write_text(self.rows.splitlines(keepends=True)[0])
        self.gate.publish_check(lane, 1, "")
        view = self.gate.ReviewChecks(self.rev)
        self.gate.check_evidence(lane, 1, (lane / "failures-1.txt").read_text(), view=view)
        batch = [("check-unit.retry", self.rev, "0", "a" * 40)]
        with self.assertRaisesRegex(OSError, "original command"):
            self.gate.require_commands(batch, view.attempts)
        self.gate.require_commands(batch, [dict(view.attempts[0], command_digest="a" * 40)])
        with self.assertRaisesRegex(OSError, "duplicate check"):
            self.gate.require_commands(batch * 2, view.attempts)

    def test_return_codes_do_not_prove_launch_failure_or_reproduction(self):
        for code in (126, 127):
            for incomplete in (False, True):
                attempt = dict(exit=code, incomplete=incomplete)
                self.assertFalse(self.gate.no_result(attempt))
                self.assertTrue(self.gate.no_result(dict(attempt, launch_failed=True)))
            self.write("start-2.revision", self.rev + "\n")
            key = self.key.replace("unit 5", "unit " + str(code))
            line = f"{self.rev}: {self.log} exited {code} {key} ({self.raw})\nDiagnoses: verified\n"
            self.write("failures-1.txt", line)
            self.assertTrue(self.gate.reproduction_marker(self.lane, 2, self.rev, str(code), key))
            self.write("failures-1.txt", line.replace(" | ", " launch-failed | ", 1))
            self.assertIsNone(self.gate.reproduction_marker(self.lane, 2, self.rev, str(code), key))
        for wrong in ("0", "1", "5"):
            rows = self.rows.replace("exited 5", "exited " + wrong).replace(self.log + "\n", self.log + " " + self.rev + "\n")
            with self.assertRaisesRegex(OSError, "invalid launch"):
                self.gate.parse_check(rows.rstrip() + " launch-failed\n", self.raw)

    def test_recovered_exit_rejects_a_truncated_log(self):
        for code in ("0", "5"):
            lane = self.reserve(code, key=False)
            (lane / self.pending).write_text(self.rows.replace("exited 5", "exited " + code))
            self.gate.publish_check(lane, 1, "")
            failures = (lane / "failures-1.txt").read_text()
            self.gate.check_evidence(lane, 1, failures)
            # A legacy interruption could precede publication of the log.
            (lane / self.log).rename(lane / "saved-log")
            self.gate.check_evidence(lane, 1, failures)
            (lane / self.log).write_bytes(b"")
            with self.assertRaisesRegex(OSError, "disagree"):
                self.gate.check_evidence(lane, 1, failures)

    def test_interrupted_executor_evidence_must_match_the_review_revision(self):
        for exit_saved in (False, True):
            with self.subTest(exit_saved=exit_saved):
                lane = self.reserve(str(exit_saved), key=False)
                if not exit_saved:
                    (lane / self.pending).write_text(self.rows.splitlines(keepends=True)[0])
                self.gate.publish_check(lane, 1, "")
                failures = (lane / "failures-1.txt").read_text()
                pin = lane / "review-1.revision"
                pin.write_text(self.rev + "\n")
                view = self.gate.ReviewChecks(self.rev)
                self.gate.check_evidence(lane, 1, failures, view=view)
                self.assertEqual(len(view.attempts), 1)
                attempt = view.attempts[0]
                self.assertTrue(attempt["incomplete"])
                self.assertEqual(attempt["exit"], 5 if exit_saved else None)
                self.assertEqual(base64.b64decode(attempt["output_base64"]), self.output)
                pin.write_text("0" * 40 + "\n")
                with self.assertRaisesRegex(OSError, "revision"):
                    self.gate.check_evidence(lane, 1, failures)

    def test_unstarted_check_cannot_be_replayed_as_an_interruption(self):
        lane = self.reserve("refused", key=False)
        pending = lane / self.pending
        pending.write_text(self.rows.splitlines(keepends=True)[0])
        (lane / (self.raw + ".unstarted")).write_bytes(pending.read_bytes())
        with self.assertRaises(OSError):
            self.gate.publish_check(lane, 1, "")
        self.assertTrue(pending.exists())
        self.assertFalse((lane / "failures-1.txt").exists())

    def test_completed_and_interrupted_receipts_cannot_share_a_raw_file_across_rounds(self):
        lane = self.reserve("shared")
        self.assert_recovered(lane)
        pending = self.rows.splitlines(keepends=True)[0].replace("execute.txt", "execute-2.txt")
        (lane / (self.raw + ".incomplete")).write_text(pending)
        with self.assertRaisesRegex(OSError, "conflicting receipts"):
            self.gate.check_evidence(lane, 1, (lane / "failures-1.txt").read_text())

    def test_recovery_refuses_an_alias_before_replaying_an_interrupted_check(self):
        for name in (self.raw, self.raw + ".diff", self.pending):
            lane = self.reserve(name)
            os.link(lane / name, lane / "other")
            with self.assertRaises(OSError):
                self.gate.publish_check(lane, 1, "")
            self.assertTrue((lane / self.pending).exists())
            self.assertFalse((lane / "failures-1.txt").exists())

    def test_published_receipt_cannot_also_be_unstarted(self):
        lane = self.reserve("recorded")
        self.assert_recovered(lane)
        (lane / (self.raw + ".unstarted")).write_text(self.rows.splitlines(keepends=True)[0])
        with self.assertRaisesRegex(OSError, "unstarted"):
            self.gate.check_evidence(lane, 1, (lane / "failures-1.txt").read_text())

    def test_review_recovery_distinguishes_failed_and_contradictory_records(self):
        stage = "final-astra"
        when = "2030-01-02T10:00:00+0000"
        self.write(stage + ".started", when + "\n")
        record = dict(stage=stage, status="failed", exit_code=1, reason="command failed",
                      result=stage + ".md", started=when, finished=when, sha256="")
        for change in (dict(exit_code=-1), dict(exit_code=256), dict(sha256="a" * 64),
                       dict(result="final-fable.md"), dict(result="../outside.md")):
            with self.subTest(change=change):
                self.write(stage + ".run.json", json.dumps({**record, **change}))
                with self.assertRaises(OSError):
                    self.gate.recover(self.lane, 1, self.rev, "")
        for code in (0, 1, 143):
            self.write(stage + ".run.json", json.dumps(dict(record, exit_code=code)))
            self.gate.recover(self.lane, 1, self.rev, "")


    def test_failed_check_allows_an_interrupted_executor_but_not_conflicting_records(self):
        self.write("attempts-1.txt", "plan\nexecute\n")
        evidence = ({}, {self.log})
        name = "RESULT-1.md"

        def verify():
            return self.gate.verify_execution(self.lane, 1, None, evidence, self.rev)

        self.assertEqual(verify(), name)  # No report was published.
        record = dict(stage="execute", status="failed", exit_code=1, result=name)
        self.write("execute.run.json", json.dumps(record))
        self.assertEqual(verify(), name)
        for change in (dict(stage="plan-astra"), dict(result="RESULT-2.md"),
                       dict(sha256="a" * 64), dict(exit_code=-1), dict(status="completed")):
            with self.subTest(change=change):
                self.write("execute.run.json", json.dumps({**record, **change}))
                with self.assertRaises(OSError):
                    verify()

    def test_batch_commands_preserve_legacy_names_and_reject_damaged_lists(self):
        marker = self.lane / (self.raw + ".batch")
        batch = [(self.raw, self.rev, "0")]
        for text in ("", self.raw + "\n"):
            marker.write_text(text)
            self.assertEqual(self.gate.batch_commands(marker, batch), [None])
        row = self.raw + " " + "a" * 40 + "\n"
        marker.write_text(row)
        self.assertEqual(self.gate.batch_commands(marker, batch), ["a" * 40])
        for damaged in (row[:-1], row[:-2] + "\n", row * 2, row.replace("unit", "other")):
            marker.write_text(damaged)
            with self.assertRaisesRegex(OSError, "damaged batch"):
                self.gate.batch_commands(marker, batch)

    def test_recovery_refuses_conflicting_key_input_output_or_pin(self):
        for name in (self.raw, self.raw + ".diff", "review-1.revision", "failed-1.diff", self.pending):
            with self.subTest(name=name):
                lane = self.reserve(name)
                (lane / name).write_text("conflict\n")
                with self.assertRaises(OSError):
                    self.gate.publish_check(lane, 1, "")
                self.assertTrue((lane / self.pending).exists())
                self.assertFalse((lane / "failures-1.txt").exists())


class Templates(unittest.TestCase):
    ENGINE = r"""#!/bin/sh
case "$*" in
  "auth status"|"login status")
    tool=${0##*/}
    echo "$tool $CLAUDE_CONFIG_DIR $CODEX_HOME ${OPENAI_API_KEY-unset}" >> "$HOME/logins"
    echo "${ACCOUNT:-selected} $tool"
    exit "${LOGIN_EXIT:-0}" ;;
esac
input=$(cat)
revision=$(printf '%s\n' "$input" | sed -n '1s/^Revision: \([0-9a-f]*\).*/\1/p')
round=$(printf '%s' "$STAGE" | tr -dc 0-9); round=${round:-1}
# Like a real executor, this one starts in the worktree and knows the lane folder only from its prompt.
report=$(printf '%s\n' "$input" | sed -n '2s/^Report: //p')
folder=$(printf '%s\n' "$input" | sed -n '1s/.*Lane folder: \(.*\)\. Worktree: .*/\1/p')
diagnose() {
  python3 -I -B - "$LANE_DIR/failures-$((round-1)).txt" <<'PY'
import json, sys
lines = open(sys.argv[1]).read().splitlines()
revision = lines[0].split(":")[0]
cases = {"%s:%s" % (i, line.split()[1]): {"case": "empty input", "cause": "index past end", "fix": "guard empty input"}
         for i, line in enumerate(lines, 1) if line.startswith(revision + ":")}
print(json.dumps({"revision": revision, "failures": cases}))
PY
}
@SPECIAL@
case "$STAGE" in
  plan-*) if [ "$round" -gt 1 ]; then diagnose; else echo "Recommendation of $STAGE"; fi ;;
  # The executor must stop editing on a new failure, including during reproduction.
  execute*)
    if [ ! -s "$CHECK_FAILURES" ]; then
      echo "$STAGE" >> added.txt
      bash "$LANE_DIR/lane.sh" check
    fi
    echo "$STAGE" > "${folder:-.}/$report"; echo '{"type": "result"}' ;;
  final-*) echo "Revision: $revision. Verdict: accept" ;;
  *) echo "Recommendation of $STAGE" ;;
esac
"""

    def lane_folder(self, special="", check="true", deadline=0, checkpoint=2, checks=None, owner_rounds=0):
        """Write the documented launch script with stand-in engines. SPECIAL is shell code that runs first in each engine."""
        folder = tempfile.TemporaryDirectory(prefix="rehearsal-")
        self.addCleanup(folder.cleanup)
        base = Path(folder.name).resolve()
        lane, tree, tools = base / "lane", base / "tree", base / "bin"
        for path in (lane, tree, tools):
            path.mkdir()
        for tool in ("claude", "codex"):
            (base / (tool + " login")).mkdir()
            (lane / (tool + ".expected")).write_text("selected " + tool + "\n")
        git = ["git", "-C", str(tree), "-c", "user.name=t", "-c", "user.email=t"]
        self.env = {"PATH": os.defpath, "HOME": str(base), "TMPDIR": str(base), "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run([*git, "init", "-q"], check=True, env=self.env)
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "start"], check=True, env=self.env)
        templates = (SKILL / "references" / "lane-templates.md").read_text()
        for name, title in (("plan", "Planner"), ("execute", "Executor"), ("final", "Reviewer")):
            prompt = re.search(r"^\*\*%s:\*\*\n\n```text\n(.*?)^```" % title, templates, re.S | re.M).group(1)
            (lane / (name + ".prompt.md")).write_text(prompt)
        for tool in ("codex", "claude"):
            (tools / tool).write_text(self.ENGINE.replace("@SPECIAL@", special))
            (tools / tool).chmod(0o755)
        text = templates.split("**Part 1.", 1)[1].split("| Exit code |", 1)[0]
        script = "\n".join(re.findall(r"^```sh\n(.*?)^```", text, re.S | re.M))
        if checks is None:
            checks = "fixture() {\n%s\n  }\n  check required fixture" % check
        for mark, value in {"<skill-folder>": str(SKILL), "<full-path-to-lane>": str(lane), "<full-path-to-worktree>": str(tree),
                            "<claude-login-folder>": str(base / "claude login"), "<codex-login-folder>": str(base / "codex login"),
                            "<starting-revision>": "HEAD", "<required-checks>": checks, "<checkpoint-rounds>": str(checkpoint),
                            "<owner-deadline-epoch>": str(deadline), "<owner-round-limit-or-0>": str(owner_rounds)}.items():
            script = script.replace(mark, value)
        script = re.sub(r"<(\w+)-model>", r"\1-model", script)
        self.assertIsNone(re.search(r"<[a-z-]+>", script), "placeholder left in the script")
        (lane / "lane.sh").write_text(script)
        return lane

    # Bash cannot trap or reset a signal that was ignored when it started, and a
    # blocked signal stays pending. Reset both in the child before exec, because
    # Python only restores SIGPIPE, SIGXFZ and SIGXFSZ.
    START_LANE = (
        "import os, signal, sys\n"
        "for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):\n"
        "    signal.signal(sig, signal.SIG_DFL)\n"
        "    signal.pthread_sigmask(signal.SIG_UNBLOCK, (sig,))\n"
        "os.execvp('bash', ['bash', sys.argv[1]])\n"
    )

    def start(self, lane, **env):
        run = subprocess.Popen([sys.executable, "-I", "-c", self.START_LANE, str(lane / "lane.sh")],
                               cwd=lane.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               start_new_session=True, env={**self.env, "PATH": "%s:%s" % (lane.parent / "bin", os.defpath), **env})
        self.addCleanup(self.stop_lane, run)
        return run

    def stop_lane(self, run):
        if run.poll() is None:
            try:
                os.killpg(run.pid, signal.SIGKILL)
            except OSError:
                pass
            try:
                run.communicate(timeout=5)
            except (subprocess.TimeoutExpired, ValueError, OSError):
                pass
        if run.stdout:
            run.stdout.close()

    def launch(self, lane, **env):
        run = self.start(lane, **env)
        try:
            self.output = run.communicate(timeout=90)[0]
        except subprocess.TimeoutExpired:
            os.killpg(run.pid, signal.SIGKILL)
            run.communicate()
            self.fail("the launch script did not end")
        return run.returncode

    def states(self, lane):
        return {s: progress.classify(lane, s)[0] for s in progress.stages(lane)}

    ROUND = ("plan-astra", "plan-fable", "execute", "final-astra", "final-fable")
    REVISE = 'case "$STAGE" in final-*) [ "$round" -ge %d ] || { echo "Revision: $revision. Verdict: revise"; exit 0; } ;; esac'

    def test_launch_script_runs_every_stage_and_shows_new_files_to_reviewers(self):
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertEqual(self.states(lane), dict.fromkeys(self.ROUND, "completed"))
        self.assertIn("added.txt", (lane / "change.diff").read_text())
        revision = re.match(r"Revision: ([0-9a-f]{40})\. Diff: change\.diff", (lane / "prompt-final.md").read_text()).group(1)
        for name in ("checks-execute.txt", "checks.txt"):
            self.assertIn("exit code 0 for revision " + revision, (lane / name).read_text())

    def test_report_requires_executor_batch_for_final_revision(self):
        for mode in ("missing", "stale", "mixed", "last-stale"):
            with self.subTest(mode=mode):
                lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo first > added.txt
  if [ "$MODE" = last-stale ]; then bash "$LANE_DIR/lane.sh" check; fi
  if [ "$MODE" = last-stale ]; then echo second > added.txt; fi
  if [ "$MODE" != missing ]; then bash "$LANE_DIR/lane.sh" check; fi
  if [ "$MODE" = stale ]; then echo second > added.txt; fi
  if [ "$MODE" = last-stale ]; then echo first > added.txt; fi
  echo done > "$folder/$report"
  exit 0
fi""", checks="""first() { if [ "$MODE" = mixed ]; then echo second >> added.txt; fi; }
  check first first
  check second true""")
                self.assertEqual(self.launch(lane, MODE=mode), 1, self.output)
                self.assertIn("missing or stale executor checks", self.output)
                self.assertIn("START=execute", self.output)
                self.assertFalse((lane / "review-1.revision").exists())
                self.assertFalse((lane / "checks.txt").exists())
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                self.assertFalse((lane / "checks-b.txt").exists())
                self.assertEqual(self.launch(lane, START="execute", TRY="c"), 0, self.output)

    def test_repair_keeps_failed_and_passing_checks_across_revisions(self):
        checks = """
  parity() { test -n "$known$suffix"; }
  if [ "$MODE" != sibling ] || [ "$round" = 1 ]; then check unit true; fi
  case "$round:$MODE" in
    2:omit) ;;
    2:replace) check parity true ;;
    2:rename) check other parity full ;;
    *) check parity parity full ;;
  esac
  if [ "$round" -gt 1 ]; then check extra true; fi"""
        for mode in ("omit", "replace", "rename", "sibling"):
            with self.subTest(mode=mode):
                lane = self.lane_folder(checks=checks, owner_rounds=2)
                self.assertEqual(self.launch(lane, MODE=mode), 1, self.output)
                self.assertIn(" parity 1 ", (lane / "failures-1.txt").read_text())
                self.assertIn("repeat the original command", self.output)
                self.assertFalse((lane / "review-2.revision").exists())
                self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b", MODE=mode), 1, self.output)
                self.assertFalse(any(lane.glob("prompt-final-2*")))
                self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c", MODE="full"), 0, self.output)
                self.assertIn("check extra", (lane / "checks-2-c.txt").read_text())

    def test_failed_executor_and_rejected_review_cannot_lose_checks(self):
        for source in ("execute", "review"):
            lane = self.lane_folder(self.REVISE % 2, checks="""
  parity() { [ "$SOURCE:$round" != execute:1 ] || [ -z "$known" ]; }
  check unit true
  if [ "$round" = 1 ]; then check parity parity; fi""", owner_rounds=2)
            self.assertEqual(self.launch(lane, SOURCE=source), 1, self.output)
            self.assertIn("repeat the original command for parity", self.output)
            self.assertFalse((lane / "checks-2.txt").exists())

    def test_retry_cannot_shrink_an_executor_batch_before_review(self):
        lane = self.lane_folder(checks="""
  check unit true
  if [ "$SMALL" != yes ]; then check parity true; fi""",
                                special='if [ "$STAGE" = execute ]; then bash "$LANE_DIR/lane.sh" check; exit 1; fi')
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="execute", TRY="b", SMALL="yes"), 1, self.output)
        self.assertIn("repeat the original command for parity", self.output)
        self.assertEqual(self.launch(lane, START="execute", TRY="c"), 0, self.output)

    def test_coordinator_must_repeat_checks_even_when_a_command_fails(self):
        lane = self.lane_folder(checks="""
  unit() { test -n "$known$suffix"; }
  check unit unit
  if [ -n "$known$suffix" ]; then check parity true; fi""", owner_rounds=2)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertFalse(any(lane.glob("prompt-final*")))
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        self.assertIn("Diagnoses:", (lane / "failures-1.txt").read_text())

    def test_passing_checks_must_repeat_the_command_and_arguments_on_resume(self):
        lane = self.lane_folder(checks="""if [ -n "$known" ]; then
    check unit test -n "two words"
  else
    check unit test -n "$INPUT"
  fi""")
        for options in ({}, {"START": "review", "TRY": "b"}):
            self.assertEqual(self.launch(lane, INPUT="different", **options), 1, self.output)
            self.assertIn("different commands", self.output)
            self.assertFalse(any(name.startswith("final-") for name in self.states(lane)))
        self.assertEqual(self.launch(lane, START="review", TRY="c", INPUT="two words"), 0, self.output)
        self.assertNotIn("two words", (lane / "review-checks-c.json").read_text())

    def test_completed_batch_cannot_replace_a_digest_or_drop_a_sibling_on_recovery(self):
        lane = self.lane_folder(checks="check unit true\n  check full test -n suite")
        self.assertEqual(self.launch(lane), 0, self.output)
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        rev = (lane / "review-1.revision").read_text().strip()
        evidence = gate.check_evidence(lane, 1, "", "")
        batch = evidence[0]["checks-execute.txt"]
        original = [dict(check="unit", command_digest=batch[0][3])]
        verify = lambda: gate.verify_execution(lane, 1, "", evidence, rev, original, [batch])
        self.assertEqual(verify(), "RESULT-1.md")
        for log in evidence[0]:
            evidence[0][log] = batch[:1]
        with self.assertRaisesRegex(OSError, "full reviewed batch"):
            verify()
        path = lane / (batch[-1][0] + ".batch")
        saved = path.read_text()
        for changed in ("", saved.replace(batch[0][3], "a" * 40)):
            path.write_text(changed)
            with self.assertRaisesRegex(OSError, "command receipt"):
                gate.check_evidence(lane, 1, "", "")
        path.write_text(saved)
        self.assertEqual(gate.check_evidence(lane, 1, "", "")[0]["checks-execute.txt"], batch)

    def test_damaged_round_revision_stops_planning_and_check_dispatch(self):
        lane = self.lane_folder('[ "$STAGE" != execute ] || exit 1', check='echo ran >> "$HOME/ran"')
        self.assertEqual(self.launch(lane), 1, self.output)
        baseline = lane / "start-1.revision"
        original = baseline.read_text()
        before = self.states(lane)
        baseline.write_text(original + "\n")
        self.assertEqual(self.launch(lane, START="plan", TRY="b"), 1, self.output)
        self.assertEqual(self.states(lane), before)
        pin = lane / "review-1.revision"
        for damaged in (baseline, pin):
            with self.subTest(damaged=damaged.name):
                damaged.write_text(original + "\n")
                log = lane / ("checks-execute-" + ("c" if damaged == baseline else "d") + ".txt")
                env = dict(self.env, CHECK_KNOWN=original.strip(), CHECK_LOG=str(log), CHECK_PIN=str(pin),
                           CHECK_FAILURES=str(lane / "failures-1.txt"), CHECK_SNAPSHOT=str(lane / "failed-1.diff"))
                run = subprocess.run(["bash", str(lane / "lane.sh"), "check"], cwd=lane.parent,
                                     env=env, capture_output=True)
                self.assertEqual(run.returncode, 126, run.stderr)
                self.assertFalse((lane.parent / "ran").exists())
                damaged.write_text(original)

    def test_review_resume_rejects_a_second_starting_commit_line(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        path = lane / "start.commit"
        original = path.read_text()
        path.write_text(original + original)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertIn("cannot verify the saved starting commit", self.output)
        self.assertFalse((lane / "checks-b.txt").exists())
        path.write_text(original)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)

    def test_coordinator_cannot_supply_an_executor_check_or_reuse_its_log(self):
        lane = self.lane_folder(checks="""check first true
  if [ -z "$known" ]; then check second true; fi""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("different commands", self.output)
        self.assertNotIn("final-astra", self.states(lane))
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        saved = (lane / "checks-execute.txt").read_bytes()
        self.assertEqual(self.launch(lane, START="review", TRY="execute"), 0, self.output)
        self.assertEqual((lane / "checks-execute.txt").read_bytes(), saved)
        self.assertIn("Check output: review-checks-execute.json", (lane / "prompt-final-execute.md").read_text())
        attempts = json.loads((lane / "review-checks-execute.json").read_text())["attempts"]
        self.assertEqual([item["log"] for item in attempts], ["checks-execute.txt", "checks.txt", "checks-1-execute.txt"])

    def test_executor_batch_cannot_be_borrowed_from_an_earlier_attempt(self):
        lane = self.lane_folder("""
case "$STAGE" in
  execute) echo edit > added.txt; bash "$LANE_DIR/lane.sh" check; exit 1 ;;
  execute-b) echo done > "$folder/$report"; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 1, self.output)
        self.assertIn("missing or stale executor checks for execute-b", self.output)
        self.assertFalse((lane / "checks-b.txt").exists())

    def test_gate_rechecks_the_executor_batch_even_after_a_review_rejection(self):
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        receipt = next(p for p in lane.glob("*.receipt") if "checks-execute.txt" in p.read_text())
        batch = receipt.with_suffix(".batch")
        saved = batch.read_bytes()
        batch.rename(lane / "lost-marker")
        for stage in ("checks", "final", "finish"):
            with self.subTest(stage=stage), self.assertRaisesRegex(OSError, "executor checks"):
                gate.gate(lane, 1, stage, "")
        batch.write_bytes(saved)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        lane = self.lane_folder(self.REVISE % 2, owner_rounds=1)
        self.assertEqual(self.launch(lane), 4, self.output)
        receipt = next(p for p in lane.glob("*.receipt") if "checks-execute.txt" in p.read_text())
        receipt.with_suffix(".batch").rename(lane / "lost-marker")
        with self.assertRaisesRegex(OSError, "executor checks"):
            gate.reviewed(lane, 1)

    def test_lane_overrides_stale_session_logins_before_checks_and_engines(self):
        lane = self.lane_folder("""
[ "$CLAUDE_CONFIG_DIR" = "$HOME/claude login" ] && [ "$CODEX_HOME" = "$HOME/codex login" ] || exit 8
[ "$(wc -l < "$HOME/logins")" -eq 2 ] || exit 9
""")
        self.assertEqual(self.launch(lane, CLAUDE_CONFIG_DIR="stale", CODEX_HOME="stale", OPENAI_API_KEY="synthetic"), 0, self.output)
        expected = [f"{tool} {lane.parent}/claude login {lane.parent}/codex login unset" for tool in ("claude", "codex")]
        self.assertCountEqual((lane.parent / "logins").read_text().splitlines(), expected)

    def test_account_mismatch_or_failed_status_stops_even_on_resume(self):
        for tool in ("claude", "codex"):
            with self.subTest(tool=tool):
                lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
                self.assertEqual(self.launch(lane), 1, self.output)
                before = self.states(lane)
                (lane / (tool + ".expected")).write_text("different " + tool + "\n")
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                self.assertIn("login", self.output)
                self.assertEqual(self.states(lane), before)
                self.assertFalse((lane / "checks-b.txt").exists())
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane, LOGIN_EXIT="7"), 1, self.output)
        self.assertEqual(self.states(lane), {})

    def test_initial_login_retry_works_but_a_lost_base_cannot_be_recreated(self):
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane, LOGIN_EXIT="7"), 1)
        self.assertFalse((lane / "start.commit").exists())
        self.assertIn("ROUND=1 START=plan TRY= bash", (lane / "STATUS.md").read_text())
        self.assertEqual(self.launch(lane, ROUND="1", START="plan", TRY=""), 0, self.output)
        (lane / "start.commit").rename(lane / "saved.commit")
        for retry in ({"START": "review", "TRY": "b"}, {}):
            self.assertEqual(self.launch(lane, **retry), 1)
            self.assertIn("restore the missing starting commit", self.output)
            self.assertFalse((lane / "start.commit").exists())

    def test_committed_change_stays_in_the_diff_on_resume(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo changed > committed.txt
  git add committed.txt && git -c user.name=t -c user.email=t commit -qm change || exit 1
  bash "$LANE_DIR/lane.sh" check || exit 1
  echo done > "$folder/$report"
  exit 0
fi
[ "$STAGE" != final-fable ] || exit 1
""")
        git = ["git", "-C", str(lane.parent / "tree"), "rev-parse", "HEAD"]
        before = subprocess.check_output(git, text=True, env=self.env)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertNotEqual(subprocess.check_output(git, text=True, env=self.env), before)
        self.assertEqual((lane / "start.commit").read_text(), before)
        diff = (lane / "change.diff").read_text()
        self.assertIn("committed.txt", diff)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        self.assertEqual((lane / "change-b.diff").read_text(), diff)
        self.assertEqual((lane / "start.commit").read_text(), before)

    def test_failed_diff_or_hash_cannot_be_compared_as_an_empty_revision(self):
        for command in ("diff", "hash-object"):
            for when in ("start", "final"):
                with self.subTest(command=command, when=when):
                    lane = self.lane_folder('[ "$STAGE" != final-fable ] || touch "$WORKTREE/.git/fail"')
                    wrapper = lane.parent / "bin" / "git"
                    wrapper.write_text("""#!/bin/sh
if [ "$3" = "$FAIL_COMMAND" ] && { [ "$FAIL_WHEN" = start ] || [ -f "$WORKTREE/.git/fail" ]; }; then
  exit 9
fi
exec "$REAL_GIT" "$@"
""")
                    wrapper.chmod(0o755)
                    self.assertEqual(self.launch(lane, FAIL_COMMAND=command, FAIL_WHEN=when,
                                                 REAL_GIT=shutil.which("git", path=os.defpath)), 1, self.output)
                    self.assertIn("cannot measure the starting diff" if when == "start" else "cannot verify the final diff", self.output)
                    self.assertNotIn("every check passed", self.output)

    def test_the_executor_gets_the_full_path_of_both_folders(self):
        """The executor starts in the worktree. With names only, it would look for the brief there and write the result there."""
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        tree = lane.parent / "tree"
        first, rest = (lane / "prompt-execute.md").read_text().split("\n", 1)
        self.assertEqual(first, "Round 1. Lane folder: %s. Worktree: %s." % (lane, tree))
        self.assertIn("in the lane folder, not in the worktree", rest)
        self.assertEqual((lane / "RESULT-1.md").read_text(), "execute\n")
        self.assertEqual(sorted(p.name for p in tree.iterdir() if p.name != ".git"), ["added.txt"])

    def test_handoff_preserves_both_rounds_and_review_resume_verifies_the_report(self):
        lane = self.lane_folder(self.REVISE % 2)
        self.assertEqual(self.launch(lane), 0, self.output)
        reports = {"execute": "RESULT-1.md", "execute-2": "RESULT-2.md"}
        handoff = lane / "HANDOFF.md"
        handoff.write_text("RESULT-2.md. Both reviewers accepted. Ticket comment pending.\n")
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b"), 0, self.output)
        for stage, name in reports.items():
            record = json.loads((lane / (stage + ".run.json")).read_text())
            self.assertEqual(record["result"], name)
            self.assertEqual((lane / name).read_text(), stage + "\n")
            self.assertEqual(record["sha256"], hashlib.sha256((lane / name).read_bytes()).hexdigest())
        first = (lane / "prompt-final-2-b.md").read_text().splitlines()[0]
        self.assertIn("Read RESULT-2.md last.", first)
        self.assertNotIn("HANDOFF.md", first)
        report = lane / "RESULT-2.md"
        report.write_text(report.read_text() + handoff.read_text())
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="c"), 1, self.output)
        self.assertIn("changed result RESULT-2.md", self.output)
        self.assertIn("ROUND=2 START=review TRY=bb", self.output)
        self.assertNotIn("final-astra-2-c", self.states(lane))
        self.assertNotIn("final-fable-2-c", self.states(lane))

    def test_review_resume_requires_a_matching_completed_record_before_reporting_an_edit(self):
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        path = lane / "execute.run.json"
        record = json.loads(path.read_text())
        (lane / "RESULT-1.md").write_text("edited report")
        (lane / "other.md").write_text("different report")
        for edit in (dict(result="other.md"), dict(finished=None),
                     dict(status="failed", exit_code=1, reason="changed result"), None):
            with self.subTest(edit=edit):
                if edit is None:
                    path.rename(lane / "saved-record")
                else:
                    path.write_text(json.dumps({**record, **edit}))
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                self.assertIn("missing completed stage for RESULT-1.md", self.output)
                self.assertNotIn("changed result", self.output)
                self.assertFalse((lane / "checks-b.txt").exists())

    def test_reserved_report_must_survive_an_execution_retry(self):
        lane = self.lane_folder()
        reserved = lane / "RESULT-1.md"
        reserved.write_text("earlier evidence")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertNotIn("execute", self.states(lane))
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 0, self.output)
        self.assertEqual(reserved.read_text(), "earlier evidence")
        self.assertEqual((lane / "RESULT-1-b.md").read_text(), "execute-b\n")
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertIn("Read RESULT-1-b.md last.", (lane / "prompt-final-c.md").read_text())

    def test_interrupted_edit_can_resume_with_checks_and_report_only(self):
        lane = self.lane_folder("""
case "$STAGE" in
  execute) echo finished > added.txt; exit 1 ;;
  execute-b)
    bash "$LANE_DIR/lane.sh" check || exit 1
    echo verified > "$folder/$report"
    echo done
    exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("START=execute", self.output)
        start = (lane / "start-1.revision").read_text()
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 0, self.output)
        self.assertEqual((lane / "start-1.revision").read_text(), start)
        self.assertEqual((lane.parent / "tree/added.txt").read_text(), "finished\n")
        self.assertEqual((lane / "RESULT-1-b.md").read_text(), "verified\n")
        revision = (lane / "review-1.revision").read_text().strip()
        self.assertNotEqual(revision, start.strip())
        for name in ("checks-execute-b.txt", "checks-b.txt", "final-astra-b.md", "final-fable-b.md"):
            self.assertIn(revision, (lane / name).read_text())

    def test_execute_retry_needs_the_original_round_baseline(self):
        lane = self.lane_folder('[ "$STAGE" != execute ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        baseline = lane / "start-1.revision"
        baseline.rename(lane / "backup.revision")
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 1, self.output)
        self.assertIn("restore the missing starting revision", self.output)
        baseline.write_text("corrupt\n")
        self.assertEqual(self.launch(lane, START="execute", TRY="c"), 1, self.output)
        self.assertIn("cannot read the starting revision", self.output)
        self.assertNotIn("execute-b", self.states(lane))
        self.assertNotIn("execute-c", self.states(lane))

    def test_no_start_can_recreate_a_lost_baseline_after_execution(self):
        lane = self.lane_folder('if [ "$STAGE" = execute ]; then echo edit > added.txt; exit 1; fi')
        self.assertEqual(self.launch(lane), 1, self.output)
        (lane / "start-1.revision").rename(lane / "saved")
        before = self.states(lane)
        for entry in ("plan", "execute", "review"):
            self.assertEqual(self.launch(lane, START=entry, TRY="b"), 1, self.output)
            self.assertIn("restore the missing starting revision", self.output)
            self.assertFalse((lane / "start-1.revision").exists())
            self.assertEqual(self.states(lane), before)
        (lane / "start.commit").rename(lane / "saved.commit")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("restore the missing starting commit", self.output)

    def test_retry_that_undoes_the_only_edit_is_a_no_op(self):
        lane = self.lane_folder("""
case "$STAGE" in
  execute) echo edited > added.txt; exit 1 ;;
  execute-b) mv added.txt "$folder/saved.txt"; bash "$LANE_DIR/lane.sh" check; echo reverted > "$folder/$report"; echo done; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 1, self.output)
        self.assertIn("changed nothing", self.output)
        self.assertNotIn("final-astra-b", self.states(lane))

    def test_restoring_a_failed_revision_after_another_repair_cannot_pass(self):
        # A fails, B passes its checks but is rejected, then the writer restores A.
        lane = self.lane_folder(self.REVISE % 3 + """
if [ "$STAGE" = execute-3 ]; then
  echo execute > added.txt
  bash "$LANE_DIR/lane.sh" check
  echo restored > "$folder/$report"
  exit 0
fi""", check='test -n "$known$suffix" || return 5', owner_rounds=3)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("checks.txt exited 5", (lane / "failures-1.txt").read_text())
        self.assertNotEqual((lane / "change.diff").read_bytes(), (lane / "change-2.diff").read_bytes())
        self.assertIn("previously failed or interrupted", self.output)
        settings = self.restart_settings(lane, "execute", 3)
        self.assertEqual(self.launch(lane, ROUND="3", START="review", TRY="retry"), 1, self.output)
        self.assertFalse((lane / "review-3.revision").exists())
        self.assertFalse(any(lane.glob("prompt-final-3*")))
        self.assertEqual(self.launch(lane, **settings), 0, self.output)
        self.assertNotEqual((lane / "review-3.revision").read_bytes(), (lane / "review-1.revision").read_bytes())

    RECHECK = """
case "$STAGE" in
  plan-*-2*)
    diagnose | sed 's/index past end/tool restored/g;s/guard empty input/Environment repaired/g'
    exit 0 ;;
  execute-2*)
    bash "$LANE_DIR/lane.sh" check || exit 1
    echo rechecked > "$folder/$report"
    exit 0 ;;
esac
"""

    def test_restored_tool_allows_unchanged_revision_after_two_diagnoses(self):
        for code, side in ((127, "coordinator"), (126, "executor")):
            with self.subTest(code=code, side=side):
                lane = self.lane_folder(self.RECHECK, checks='check required "$HOME/tool"', owner_rounds=2)
                tool = lane.parent / "tool"
                # The coordinator sees a missing executable. The executor
                # sees a non-executable file in the other case.
                tool.write_text('#!/bin/sh\nmv "$0" "$0.saved"\n')
                tool.chmod(0o755 if side == "coordinator" else 0o644)
                self.assertEqual(self.launch(lane), 1, self.output)
                self.assertNotIn("final-astra", self.states(lane))
                self.assertIn(f"exited {code} launch-failed", (lane / "failures-1.txt").read_text())
                tool.write_text("#!/bin/sh\nexit 0\n")
                tool.chmod(0o755)
                self.assertEqual(self.launch(lane, **self.restart_settings(lane, "review")), 0, self.output)
                self.assertEqual((lane / "change-b.diff").read_bytes(), (lane / "change-2.diff").read_bytes())
                attempts = json.loads((lane / "review-checks-2.json").read_text())["attempts"]
                self.assertIn(code, [a["exit"] for a in attempts])
                self.assertEqual([a["exit"] for a in attempts if a["launch_failed"]], [code])
                self.assertEqual([(a["log"], a["exit"]) for a in attempts[-2:]],
                                 [("checks-execute-2.txt", 0), ("checks-2.txt", 0)])
                for engine in ("astra", "fable"):
                    for stage in ("final-%s-b", "plan-%s-2", "final-%s-2"):
                        self.assertEqual(self.states(lane)[stage % engine], "completed")
                self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="c"), 0, self.output)

    def test_returned_126_and_127_are_failures_even_with_launch_error_text(self):
        for code in (126, 127):
            with self.subTest(code=code):
                lane = self.lane_folder(self.RECHECK, owner_rounds=2,
                                        checks='check required "$HOME/tool"')
                tool = lane.parent / "tool"
                tool.write_text('#!/bin/sh\ntest -e "$HOME/ran" && exit 0\ntouch "$HOME/ran"\n'
                                'echo "FAIL: wrong total"\necho launch-failed\nexit %d\n' % code)
                tool.chmod(0o755)
                self.assertEqual(self.launch(lane), 1, self.output)
                attempts = json.loads((lane / "review-checks.json").read_text())["attempts"]
                self.assertEqual([(a["exit"], a["launch_failed"]) for a in attempts], [(code, False), (0, False)])
                self.assertIn("cannot verify both plans", self.output)
                self.assertFalse((lane / "prompt-execute-2.md").exists())

    def test_shell_function_returning_launch_codes_needs_a_real_repair(self):
        for code in (126, 127):
            lane = self.lane_folder(check=f'test -n "$known$suffix" || return {code}')
            self.assertEqual(self.launch(lane), 0, self.output)
            self.assertIn(f"exited {code} |", (lane / "failures-1.txt").read_text())
            self.assertIn("Diagnoses:", (lane / "failures-1.txt").read_text())
            self.assertNotEqual((lane / "change.diff").read_bytes(), (lane / "change-2.diff").read_bytes())

    def test_interruption_before_first_coordinator_retry_keeps_original_arguments(self):
        lane = self.lane_folder(self.RECHECK, owner_rounds=2, checks="""
  if [ "$SMALL" = yes ]; then check required test -n small
  else check required test -n "full suite"; fi""")
        scripts = lane.parent / "scripts"
        shutil.copytree(RUN.parent, scripts)
        checks = scripts / "checks.sh"
        line = '    dispatch "$boundary" run_one "$@"'
        self.assertIn(line, checks.read_text())
        checks.write_text(checks.read_text().replace(line, line + '\n    if [ "$STAGE" = execute ]; then exit 126; fi'))
        script = lane / "lane.sh"
        script.write_text(script.read_text().replace(str(RUN), str(scripts / "run.sh")))
        self.assertEqual(self.launch(lane), 1, self.output)
        interrupted = next(lane.glob("*.incomplete"))
        digest = interrupted.read_text().split()[3]
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        self.assertEqual(digest, gate.blob(b"test\0-n\0full suite\0", digest))
        self.assertEqual(self.launch(lane, SMALL="yes", **self.restart_settings(lane, "review")), 1, self.output)
        self.assertIn("repeat the original command", self.output)
        self.assertFalse(any(lane.glob("prompt-final*")))
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertEqual((lane / "change-c.diff").read_bytes(), (lane / "change-2.diff").read_bytes())

    INTERRUPTED = """
case "$STAGE" in
  execute)
    if [ "$MODE" != before-edit ]; then echo edited > added.txt; fi
    bash "$LANE_DIR/lane.sh" check
    raw=check-required.interrupted
    cp "$folder"/check-required.*.diff "$folder/$raw.diff"
    rev=$(git hash-object --no-filters "$folder/$raw.diff")
    echo partial > "$folder/$raw"
    digest=$(awk 'NR == 1 {print $2}' "$folder"/check-required.*.batch)
    echo "$raw $digest" > "$folder/checks-execute.txt.running"
    echo "$rev: $raw checks-execute.txt $digest" > "$CHECK_FAILURES.pending"
    if [ "$SAVE_EXIT" = yes ]; then
      echo "$rev: checks-execute.txt exited 0 ($raw)" >> "$CHECK_FAILURES.pending"
    fi
    echo checked > "$folder/$report"
    exit 0 ;;
"""

    def test_interruption_recovers_only_with_both_planners_and_the_missing_check(self):
        for mode in ("both", "one", "omitted", "changed", "before-edit"):
            with self.subTest(mode=mode):
                lane = self.lane_folder(self.INTERRUPTED + """
  plan-fable-2) if [ "$MODE" = one ]; then diagnose; exit 0; fi ;;
esac
""" + self.RECHECK, owner_rounds=2, checks="""
  case "$round:$MODE" in
    2:omitted) check other true ;;
    2:changed) check required test -n substitute ;;
    *) check required true ;;
  esac""")
                self.assertEqual(self.launch(lane, MODE=mode), 1, self.output)
                self.assertEqual(self.launch(lane, MODE=mode, **self.restart_settings(lane, "review")),
                                 int(mode != "both"), self.output)
                self.assertEqual((lane / "review-2.revision").exists(), mode == "both")
                if mode == "both":
                    attempts = json.loads((lane / "review-checks-2.json").read_text())["attempts"]
                    self.assertTrue(any(a["incomplete"] and a["exit"] is None for a in attempts))
                    self.assertEqual((lane / "change-b.diff").read_bytes(), (lane / "change-2.diff").read_bytes())
                else:
                    message = "changed nothing" if mode == "before-edit" else "previously failed or interrupted"
                    self.assertIn(message, self.output)
                    self.assertEqual(self.launch(lane, ROUND="2", MODE=mode, START="review", TRY="b"), 1, self.output)
                    self.assertFalse(any(lane.glob("prompt-final-2*")))

    def test_interrupted_zero_exit_and_review_finding_need_separate_diagnoses(self):
        lane = self.lane_folder(self.INTERRUPTED + """
  final-astra-b) echo "Revision: $revision. Verdict: revise"; echo "Missing result"; exit 0 ;;
  plan-*-2)
    diagnose | sed 's/index past end/tool restored/g;s/guard empty input/Environment repaired/g' |
      sed 's/Environment repaired/Finding disproved/3'
    exit 0 ;;
esac
""" + self.RECHECK, owner_rounds=2)
        self.assertEqual(self.launch(lane, SAVE_EXIT="yes"), 1, self.output)
        self.assertEqual(self.launch(lane, **self.restart_settings(lane, "review")), 0, self.output)
        attempts = json.loads((lane / "review-checks-2.json").read_text())["attempts"]
        self.assertTrue(any(a["incomplete"] and a["exit"] == 0 for a in attempts))
        self.assertEqual((lane / "change-b.diff").read_bytes(), (lane / "change-2.diff").read_bytes())
        self.assertIn("final-astra-b.md requested changes", (lane / "failures-1.txt").read_text())

    def test_real_failure_cannot_be_cleared_as_a_tool_problem(self):
        for missing_key in (False, True):
            with self.subTest(missing_key=missing_key):
                lane = self.lane_folder(self.RECHECK, check='test -n "$known$suffix" || return 5', owner_rounds=2)
                if missing_key:
                    # Interrupt the recorder after saving the exit, before saving the diagnostic key.
                    scripts = lane.parent / "scripts"
                    shutil.copytree(RUN.parent, scripts)
                    checks = scripts / "checks.sh"
                    checks.write_text(checks.read_text().replace('if [ "$code" -ne 0 ]; then record_failure',
                                                                  'if [ "$code" = 5 ]; then exit 126; fi\n    if [ "$code" -ne 0 ]; then record_failure'))
                    script = lane / "lane.sh"
                    script.write_text(script.read_text().replace(str(RUN), str(scripts / "run.sh")))
                    self.assertEqual(self.launch(lane), 1, self.output)
                    self.assertIn("Incomplete recording", (lane / "failures-1.txt").read_text())
                options = self.restart_settings(lane, "review") if missing_key else {}
                self.assertEqual(self.launch(lane, **options), 1, self.output)
                self.assertIn("exited 5", (lane / "failures-1.txt").read_text())
                self.assertIn("cannot verify both plans", self.output)
                self.assertFalse((lane / "prompt-execute-2.md").exists())

    def test_ordinary_failure_still_blocks_unchanged_passing_retry(self):
        lane = self.lane_folder(self.RECHECK.replace("Environment repaired", "repair the code"),
                                check='test -n "$known$suffix" || return 5', owner_rounds=2)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("exit code 0", (lane / "checks-execute-2.txt").read_text())
        self.assertIn("previously failed or interrupted", self.output)
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "review-2.revision").exists())

    def test_whitespace_example_checks_the_whole_frozen_change(self):
        text = (SKILL / "references/lane-templates.md").read_text()
        example = re.search(r"^check whitespace .*", text, re.M).group()
        for state in ("staged", "committed", "new"):
            for clean in (True, False):
                with self.subTest(state=state, clean=clean):
                    lane = self.lane_folder(r"""
if [ "$STAGE" = execute ]; then
  printf 'content%s\n' "$SPACE" > added.txt
  if [ "$STATE" != new ]; then git add added.txt || exit 1; fi
  if [ "$STATE" = committed ]; then git -c user.name=t -c user.email=t commit -qm change || exit 1; fi
  bash "$LANE_DIR/lane.sh" check
  echo checked > "$folder/$report"
  exit 0
fi""", checks=example, owner_rounds=1)
                    self.assertEqual(self.launch(lane, STATE=state, SPACE="" if clean else " "), 0 if clean else 4, self.output)
                    attempts = json.loads((lane / "review-checks.json").read_text())["attempts"]
                    self.assertEqual([a["log"] for a in attempts], ["checks-execute.txt", "checks.txt"])
                    for attempt in attempts:
                        self.assertEqual(attempt["exit"] == 0, clean)
                        self.assertEqual("added.txt:1" in attempt["output"], not clean)

    def test_disagreeing_plans_use_evidence_without_an_executor_vote(self):
        lane = self.lane_folder("""
case "$STAGE" in
  plan-astra) echo "Choose A"; exit 0 ;;
  plan-fable) echo "Choose B"; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 0, self.output)
        prompt = (lane / "prompt-execute.md").read_text()
        self.assertIn("nonvoting adjudicator", prompt)
        self.assertIn("If the plans disagree, use the evidence", prompt)
        self.assertIn("Never cast a vote", prompt)
        for plan in ("plan-astra.md", "plan-fable.md"):
            self.assertIn(plan, prompt)

    def test_majority_requires_a_blind_third_vote_before_reading_either_plan(self):
        lane = self.lane_folder()
        prompt = (lane / "execute.prompt.md").read_text()
        before, read, _ = prompt.partition("Then read both plans")
        self.assertTrue(read)
        self.assertIn("separate independent session's saved vote for this round", before)
        self.assertIn("If missing or exposed to other votes, record BLOCKED and stop", before)
        self.assertIn("Never cast a vote", before)
        self.assertNotIn("and both plans", before)

    def test_interrupted_check_cannot_pass_on_an_unchanged_review_resume(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ] || [ "$STAGE" = execute-2 ]; then
  if [ "$STAGE" = execute ]; then
    echo edited > added.txt
    bash "$LANE_DIR/lane.sh" check
    raw=check-required.interrupted
    cp "$folder"/check-required.*.diff "$folder/$raw.diff"
    rev=$(git hash-object --no-filters "$folder/$raw.diff")
    echo partial > "$folder/$raw"
    echo "$rev: $raw checks-execute.txt" > "$CHECK_FAILURES.pending"
  else
    bash "$LANE_DIR/lane.sh" check
  fi
  echo checked > "$folder/$report"
  exit 0
fi""", owner_rounds=2)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("Incomplete recording", (lane / "failures-1.txt").read_text())
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b"), 1, self.output)
        self.assertIn("previously failed or interrupted", self.output)
        self.assertFalse((lane / "review-2.revision").exists())
        self.assertEqual(self.launch(lane, **self.restart_settings(lane, "execute", 2)), 0, self.output)

    BLOCKED = """
case "$STAGE" in
  execute%s)
    bash "$LANE_DIR/lane.sh" check || exit 1
    echo "BLOCKED: tests/" >> "$folder/STATUS.md"
    echo blocked > "$folder/$report"
    if [ -n "$STOP_BEFORE_CHECKS" ]; then touch "$folder/STOP"; fi
    echo done; exit 0 ;;
esac
"""

    def test_a_round_that_changes_nothing_goes_to_the_coordinator(self):
        lane = self.lane_folder(self.BLOCKED % "")
        self.assertEqual(self.launch(lane), 1)
        self.assertIn("changed nothing in the worktree", self.output)
        self.assertEqual(set(self.states(lane)), {"plan-astra", "plan-fable", "execute"})
        lane = self.lane_folder(self.BLOCKED % "-2" + self.REVISE % 2)
        self.assertEqual(self.launch(lane), 1)
        self.assertIn("resume with ROUND=2 START=execute", self.output)
        self.assertNotIn("final-astra-2", self.states(lane))
        # Ordinary diagnoses recommend a fix. A retry alone cannot disprove the finding.
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "review-2.revision").exists())

    def test_owner_stop_cannot_turn_a_blocked_execution_into_a_review(self):
        for entry in ("plan", "execute", "review"):
            with self.subTest(entry=entry):
                lane = self.lane_folder(self.BLOCKED % "*")
                self.assertEqual(self.launch(lane, STOP_BEFORE_CHECKS="yes"), 4, self.output)
                settings = self.restart_settings(lane, "review")
                (lane / "STOP").unlink()
                settings["START"] = entry
                self.assertEqual(self.launch(lane, **settings), 1, self.output)
                self.assertIn("changed nothing in the worktree", self.output)
                self.restart_settings(lane, "execute")
                self.assertFalse((lane / "review-1.revision").exists())
                self.assertFalse(any(lane.glob("prompt-final*")))
                self.assertFalse(any(lane.glob("checks-b.txt")))

    def test_unchanged_review_needs_both_diagnoses_to_disprove_every_finding(self):
        for planners, partial, allowed in (("plan-astra-2", False, False), ("plan-*-2", True, False),
                                           ("plan-*-2", False, True)):
            with self.subTest(planners=planners, partial=partial):
                disprove = """
case "$STAGE" in
  %s) diagnose | sed 's/index past end/input is guarded on line 3/g;s/guard empty input/Finding disproved/%s'; exit 0 ;;
esac
""" % (planners, "" if partial else "g")
                lane = self.lane_folder(disprove + self.BLOCKED % "-2" + self.REVISE % 2)
                self.assertEqual(self.launch(lane), 1, self.output)
                self.assertIn("changed nothing", self.output)
                self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="b"), int(not allowed), self.output)
                self.assertEqual((lane / "review-2.revision").exists(), allowed)
                if allowed:
                    self.assertEqual((lane / "review-1.revision").read_bytes(), (lane / "review-2.revision").read_bytes())
                    for engine in ("astra", "fable"):
                        self.assertEqual(self.states(lane)["final-" + engine + "-2-b"], "completed")

    def test_a_planner_cannot_disprove_a_recorded_check_failure(self):
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        case = "1:checks.txt"
        answer = {"case": "empty input", "cause": "index past end", "fix": "Finding disproved"}
        plan = json.dumps({"revision": "r1", "failures": {case: answer}})
        with self.assertRaisesRegex(ValueError, "check failure"):
            gate.check_plan(plan, "r1", {case: None})

    def test_previously_pinned_no_op_is_rejected_at_every_acceptance_gate(self):
        lane = self.lane_folder()
        self.assertEqual(self.launch(lane), 0, self.output)
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        # Recreate a legacy lane with a valid plan receipt and a pin equal to its baseline.
        (lane / "start-1.revision").write_bytes((lane / "review-1.revision").read_bytes())
        gate.receipt(lane, 1, "")
        for stage in ("checks", "final", "finish", "report"):
            with self.subTest(stage=stage), self.assertRaisesRegex(gate.ExecutorChecksError, "changed nothing"):
                gate.gate(lane, 1, stage, "")

    def test_final_report_rechecks_evidence_after_the_verdicts(self):
        lane = self.lane_folder()
        script = lane / "lane.sh"
        hook = '  if [ "$1" = report ]; then echo changed >> "$lane/RESULT-1.md"; fi'
        script.write_text(script.read_text().replace("may_start() {", "may_start() {\n" + hook + "\n"))
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("changed result RESULT-1.md", self.output)
        self.assertNotIn("every check passed", self.output)

    def test_workflow_maps_link_sources_to_steps_without_granting_authority(self):
        refs = SKILL / "references"
        for path in (SKILL / "SKILL.md", refs / "coordination-protocol.md"):
            self.assertIn("decision-lineage.md)", path.read_text())
        for name in ("roles-and-files.md", "lane-templates.md"):
            template = (refs / name).read_text()
            for field in ("Driven by:", "Drives:"):
                self.assertIn(field, template)
        text = (refs / "decision-lineage.md").read_text()
        for term in ("user feedback", "inferred preference", "design decision", "grants no permission",
                     "supersedes", "Record template", "encode-corrections"):
            self.assertIn(term, text)
        example = text.split("## Synthetic diagram")[1]
        for node in ("F1", "P1", "D2", "R2", "S1", "S2", "S3"):
            self.assertIn(node, example)

    def test_reset_example_accounts_for_each_shared_cap_and_reserve(self):
        refs = SKILL / "references"
        for path in (SKILL / "SKILL.md", refs / "community-monitoring.md"):
            self.assertIn("capacity-and-resets.md)", path.read_text())
        text = (refs / "capacity-and-resets.md").read_text()
        for term in ("Official provider websites", "X, Reddit and news", "unconfirmed leads",
                     "effective from", "token-stretching mode", "both independent reviews",
                     "No paid fallback", "rotating accounts", "usage reading"):
            self.assertIn(term, text)
        limits = {}
        example = text.split("## Synthetic example")[1]
        for line in example.splitlines():
            if re.match(r"^\| [ABC] ", line):
                cap, left, reserve, cost, slots, _ = (v.strip() for v in line.strip("|").split("|"))
                self.assertEqual(int(slots), max(0, (int(left) - int(reserve)) // int(cost)))
                limits.setdefault(cap[0], []).append(int(slots))
        self.assertEqual({pool: min(rows) for pool, rows in limits.items()}, {"A": 3, "B": 0, "C": 5})


    def test_engineering_handoffs_apply_the_review_rule_per_pull_request(self):
        references = SKILL / "references"
        protocol = (references / "coordination-protocol.md").read_text()
        rule = protocol.split("#### Ready for review", 1)[1].split("## Part 3", 1)[0]
        for term in ("latest remote commit", "stack", "both independent acceptances",
                     "live quality assurance", "all required checks", "PR body", "artifacts",
                     "human-only", "already-approved", "keep the PR in draft", "closed loop",
                     "no approval or merge authority", "Synthetic example", "before users download"):
            self.assertIn(term, rule)
        for path in (SKILL / "SKILL.md", references / "bounded-routines.md", references / "lane-templates.md",
                     references / "roles-and-files.md"):
            text = path.read_text().split("## Launch commands")[0]
            with self.subTest(path=path.name):
                self.assertIn("coordination-protocol.md#ready-for-review", text)
                self.assertRegex(text, r"automatically marks? [^.]*ready for review")
                self.assertRegex(text, r"Antecedent[^\n]* -> Action[^\n]* -> Advancement")
                self.assertIn("earlier", text.lower())

    def test_public_evidence_and_merge_rules_keep_the_authority_boundary(self):
        protocol = (SKILL / "references/coordination-protocol.md").read_text()
        evidence = protocol.split("#### Evidence in the PR body", 1)[1].split("#### Automatic merge", 1)[0]
        for term in ("screenshots", "clips", "Chart", "node-based workflow", "frontend", "backend",
                     "agents", "prompts", "skills", "tools", "decision tree", "sanitize", "metadata", "link targets"):
            self.assertIn(term, evidence)
        merge = protocol.split("#### Automatic merge", 1)[1].split("#### Engineering lane summaries", 1)[0]
        for term in ("default", "merge queue or stack tool", "explicit owner authorization", "repository rules",
                     "current head", "all applicable approvals", "green required checks", "no holds", "do not enqueue"):
            self.assertIn(term, merge)

    def test_worked_example_freezes_the_failing_test_before_the_fix(self):
        text = (SKILL / "examples/worked.md").read_text()
        worker = text.split("**Worker 1, formatter reuse.**")[1].split("- Worker 2:")[0]
        steps = ("adds a regression test", "test fails", "freezes rev-7", "Both reviewers finish",
                 "diagnose the failure independently", "one formatter per export", "All checks pass",
                 "Two fresh reviewers independently accept rev-8")
        positions = [worker.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))

    def test_launch_script_loops_keeps_each_round_and_changes_the_approach_by_itself(self):
        lane = self.lane_folder(self.REVISE % 4)
        self.assertEqual(self.launch(lane), 0, self.output)
        suffixes = ("", "-2", "-3", "-4")
        self.assertEqual(self.states(lane), {name + n: "completed" for n in suffixes for name in self.ROUND})
        # Every round keeps its own diff, and names another revision to its reviewers.
        self.assertEqual(len({(lane / ("change%s.diff" % n)).read_text() for n in suffixes}), 4)
        self.assertEqual(len({(lane / ("prompt-final%s.md" % n)).read_text().split(".")[0] for n in suffixes}), 4)
        # Two failed rounds are the checkpoint: the planners of round 3 must leave the old approach, and nobody is asked.
        told = [n for n in suffixes if "recommend a different one" in (lane / ("prompt-plan%s.md" % n)).read_text()]
        self.assertEqual(told, ["-3"])
        self.assertIn("round 3 | checkpoint", (lane / "STATUS.md").read_text())

    def test_verification_clears_credentials_and_keeps_both_streams_and_status(self):
        names = ("OPENAI_API_KEY", "OPENAI_BASE_URL", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                 "CODEX_API_KEY", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
                 "CLAUDE_CODE_USE_GATEWAY", "CLAUDE_CODE_USE_ANTHROPIC_AWS", "ANTHROPIC_FOUNDRY_API_KEY",
                 "GOOGLE_APPLICATION_CREDENTIALS", "AWS_PROFILE", "AWS_SESSION_TOKEN", "AWS_CUSTOM")
        lane = self.lane_folder(check="verify")
        verify = lane.parent / "bin" / "verify"
        verify.write_text("""#!/usr/bin/env bash
echo "$KEEP_ME"
echo diagnostic >&2
compgen -e | grep -E '^(%s)$'
test "$(wc -l < added.txt)" -ge 2 || exit 23
""" % "|".join(names))
        verify.chmod(0o755)
        self.assertEqual(self.launch(lane, KEEP_ME="kept", **dict.fromkeys(names, "synthetic")), 0, self.output)
        for suffix, status in (("", 23), ("-2", 0)):
            log = (lane / ("checks%s.txt" % suffix)).read_text()
            self.assertRegex(log, r"\Acheck required \(check-required\.[a-zA-Z0-9]{8}\)\nkept\ndiagnostic\nexit code %d for revision [0-9a-f]+\n\Z" % status)

    def test_each_required_check_keeps_its_status_even_when_the_last_passes(self):
        lane = self.lane_folder(checks="""first() { test -n "$known$suffix"; }
  second() { test -n "$known$suffix" || { echo second >&2; return 9; }; }
  check first first
  check second second
  check last true""")
        self.assertEqual(self.launch(lane), 0, self.output)
        log = (lane / "checks.txt").read_text()
        self.assertEqual(re.findall(r"exit code (\d+)", log), ["1", "9", "0"])
        self.assertIn("second\nexit code 9", log)
        failed = (lane / "failures-1.txt").read_text()
        self.assertIn(" first 1 ", failed)
        self.assertIn(" second 9 ", failed)
        self.assertIn("checks exit 1", (lane / "STATUS.md").read_text())
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", failed)

    def test_a_new_failure_on_the_initial_revision_still_requires_diagnosis(self):
        lane = self.lane_folder('if [ "$STAGE" = execute ]; then bash "$LANE_DIR/lane.sh" check; fi', check=self.FLAKY)
        self.assertEqual(self.launch(lane), 0, self.output)
        failed = (lane / "failures-1.txt").read_text()
        self.assertIn("checks-execute.txt exited 5", failed)
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", failed)

    def test_a_new_regression_test_is_not_an_unchanged_reproduction(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute-2 ]; then
  echo test > regression.txt
  bash "$LANE_DIR/lane.sh" check
  echo failed > "$folder/$report"
  exit 0
fi""", check='grep -q execute-3 added.txt || { echo "FAIL: zones"; return 5; }', owner_rounds=3)
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertIn("regression.txt", (lane / "failed-2.diff").read_text())
        self.assertNotIn("reproduced", (lane / "checks-execute-2.txt").read_text())
        failures = (lane / "failures-2.txt").read_text()
        self.assertIn("Reviews: final-astra-2.md", failures)
        self.assertIn("Diagnoses: plan-astra-3.md plan-fable-3.md", failures)
        self.assertEqual(self.states(lane)["final-fable-2"], "completed")

    def test_variable_timings_do_not_freeze_a_reproduced_failure(self):
        lane = self.lane_folder("""
case "$STAGE" in execute-*) bash "$LANE_DIR/lane.sh" check ;; esac""", owner_rounds=2, check="""
    [ "$(wc -l < added.txt)" -ge 2 ] && return 0
    echo "FAIL: test_total (suite.Cart)"
    echo "AssertionError: 3 != 4"
    echo tick >> "$HOME/times"
    echo "Ran 40 tests in 0.$(wc -l < "$HOME/times")s"
    echo "temporary file: $output"
    return 1""")
        self.assertEqual(self.launch(lane), 0, self.output)
        log = (lane / "checks-execute-2.txt").read_text()
        self.assertIn("reproduced, output differs", log)
        self.assertIn("Ran 40 tests", log)
        self.assertFalse((lane / "failures-2.txt").exists())
        self.assertEqual(len((lane.parent / "times").read_text().splitlines()), 3)
        self.assertIn("exit code 0", (lane / "checks-2.txt").read_text())

    def test_new_case_or_assertion_in_same_command_needs_diagnosis(self):
        for changed in ("FAIL: test_other", "AssertionError: 2 != 3"):
            lane = self.lane_folder("""
if [ "$STAGE" = execute-2 ]; then
  touch "$HOME/retry"
  bash "$LANE_DIR/lane.sh" check
  touch "$HOME/finished"
fi""", owner_rounds=3, check="""
    [ ! -e "$HOME/finished" ] || return 0
    if [ -e "$HOME/retry" ]; then echo "%s"; else echo "%s"; fi
    return 5""" % (changed, "FAIL: test_one" if "FAIL:" in changed else "AssertionError: 1 != 3"))
            self.assertEqual(self.launch(lane), 0, self.output)
            self.assertIn("checks-execute-2.txt exited 5", (lane / "failures-2.txt").read_text())
            self.assertEqual(self.states(lane)["plan-fable-3"], "completed")

    def test_a_diagnosis_exempts_only_that_check_and_failure(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute-2 ]; then
  touch "$HOME/retry"
  bash "$LANE_DIR/lane.sh" check
  mv "$HOME/retry" "$HOME/retried"
fi""", checks="""probe() {
    [ -e "$HOME/retried" ] && return 0
    if [ -e "$HOME/retry" ]; then
      case "$1" in output) echo different ;; code) return 8 ;; esac
    elif [ "$1" = new ]; then return 0
    fi
    return 5
  }
  check same probe same
  check output probe output
  check code probe code
  check new probe new""")
        self.assertEqual(self.launch(lane), 0, self.output)
        failed = (lane / "failures-2.txt").read_text()
        self.assertNotIn(" same 5 ", failed)
        self.assertNotIn(" output 5 ", failed)
        self.assertRegex((lane / "checks-execute-2.txt").read_text(), r"reproduced, output differs .* output 5 ")
        self.assertIn(" code 8 ", failed)
        self.assertIn(" new 5 ", failed)
        self.assertIn("Diagnoses: plan-astra-3.md plan-fable-3.md", failed)

    def test_missing_command_cannot_be_hidden_by_later_checks(self):
        lane = self.lane_folder(checks='if [ -n "$known" ]; then check absent true; else check absent no-such-command-here; fi\n  check last true')
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn(" absent 127 ", (lane / "failures-1.txt").read_text())
        self.assertIn("exit code 0", (lane / "checks.txt").read_text())
        self.assertNotIn("final-astra", self.states(lane))

    def test_a_failed_check_starts_a_round_even_when_both_reviewers_accept(self):
        lane = self.lane_folder(check='test "$(wc -l < added.txt)" -ge 2')
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertIn("exit code 1", (lane / "checks.txt").read_text())
        self.assertEqual(self.states(lane)["plan-fable-2"], "completed")

    def restart_settings(self, lane, stage, number=1):
        line = (lane / "STATUS.md").read_text().splitlines()[-1]
        command = shlex.split(line.split("resume with ", 1)[1])
        self.assertEqual(command[3:], ["bash", str(lane / "lane.sh")])
        settings = dict(pair.split("=", 1) for pair in command[:3])
        self.assertEqual(settings["START"], stage)
        self.assertEqual(settings["ROUND"], str(number))
        self.assertRegex(settings["TRY"], r"^[a-z]+$" if (lane / "start.commit").exists() else "^$")
        return settings

    def test_owner_limit_during_evidence_blocks_each_dispatch(self):
        # Change the clock or stop marker inside the real evidence check.
        for stage, runs, checks in (("plan", 0, 0), ("execute", 2, 0), ("checks", 3, 1), ("final", 3, 2)):
            for limit in ("deadline", "stop"):
                with self.subTest(stage=stage, limit=limit):
                    lane = self.lane_folder(check='echo ran >> "$HOME/checks"', deadline=100)
                    clock = lane.parent / "bin/date"
                    clock.write_text('#!/bin/sh\nif [ "$1" = +%s ]; then cat "$HOME/clock"; else exec /bin/date "$@"; fi\n')
                    clock.chmod(0o755)
                    (lane.parent / "clock").write_text("99\n")
                    trigger = 'echo 100 >| "$HOME/clock"' if limit == "deadline" else 'touch "$lane/STOP"'
                    script = lane / "lane.sh"
                    original = script.read_text()
                    hook = 'evidence() { if [ "$1" = "%s" ]; then %s; fi; ' % (stage, trigger)
                    self.assertIn("evidence() { ", original)
                    script.write_text(original.replace("evidence() { ", hook))
                    self.assertEqual(self.launch(lane), 4, self.output)
                    self.assertEqual(self.states(lane), dict.fromkeys(self.ROUND[:runs], "completed"))
                    seen = lane.parent / "checks"
                    self.assertEqual(seen.read_text().splitlines() if seen.exists() else [], ["ran"] * checks)
                    self.restart_settings(lane, stage if stage in ("plan", "execute") else "review")

    def test_owner_stop_between_commands_blocks_only_unstarted_checks(self):
        for where in ("execute", "checks"):
            with self.subTest(where=where):
                lane = self.lane_folder(checks="""
  first() { if [ "${STAGE:-checks}" = "$STOP_IN" ]; then touch "$lane/STOP"; fi; }
  second() { echo "${STAGE:-checks}" >> "$HOME/second"; }
  check first first
  check second second""")
                self.assertEqual(self.launch(lane, STOP_IN=where), 4, self.output)
                seen = lane.parent / "second"
                self.assertEqual(seen.read_text() if seen.exists() else "", "" if where == "execute" else "execute\n")
                self.assertFalse((lane / "failures-1.txt.pending").exists())
                settings = self.restart_settings(lane, where if where == "execute" else "review")
                (lane / "STOP").unlink()
                self.assertEqual(self.launch(lane, **settings), 0, self.output)
                self.assertFalse((lane / "failures-1.txt").exists())

    def test_stop_after_check_reservation_is_not_a_failed_command(self):
        lane = self.lane_folder(check='echo ran >> "$HOME/checks"')
        script = lane / "lane.sh"
        # Simulate a stop after capturing the input, before starting the command.
        hook = '  if [ -e "$lane/failures-1.txt.pending" ]; then touch "$lane/STOP"; fi'
        script.write_text(script.read_text().replace("may_start() {", "may_start() {\n" + hook + "\n"))
        self.assertEqual(self.launch(lane), 4, self.output)
        self.assertFalse((lane.parent / "checks").exists())
        self.assertFalse((lane / "failures-1.txt.pending").exists())
        self.assertFalse((lane / "failures-1.txt").exists())
        self.assertEqual(len(list(lane.glob("check-required.*.unstarted"))), 1)
        settings = self.restart_settings(lane, "execute")
        (lane / "STOP").unlink()
        script.write_text(script.read_text().replace(hook, ""))
        self.assertEqual(self.launch(lane, **settings), 0, self.output)

    def test_check_exit_four_is_still_a_real_failure(self):
        lane = self.lane_folder(check='test "$(wc -l < added.txt)" -ge 2 || exit 4')
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertIn("exit code 4", (lane / "checks.txt").read_text())
        self.assertIn("plan-astra-2", self.states(lane))

    def test_owner_stop_commands_resume_every_stage(self):
        # Insert STOP at the named boundary, including the two gates after the reviewers return.
        for stage, resume in (("login", "plan"), ("plan", "plan"), ("execute", "execute"),
                              ("checks", "review"), ("final", "review"), ("finish", "review"),
                              ("close", "review"), ("report", "review")):
            with self.subTest(stage=stage):
                lane = self.lane_folder(self.REVISE % (2 if stage in ("finish", "close") else 1))
                script = lane / "lane.sh"
                hook = '  if [ "$1" = "$STOP_AT" ]; then touch "$lane/STOP"; fi'
                script.write_text(script.read_text().replace("may_start() {", "may_start() {\n" + hook + "\n"))
                self.assertEqual(self.launch(lane, STOP_AT=stage), 4, self.output)
                self.assertIn("owner limit reached before: " + stage, self.output)
                settings = self.restart_settings(lane, resume)
                (lane / "STOP").unlink()
                self.assertEqual(self.launch(lane, **settings), 0, self.output)
                if stage in ("finish", "close"):
                    self.assertIn("Reviews complete", (lane / "failures-1.txt").read_text())
                    self.assertIn("execute-2", self.states(lane))

    def test_login_stop_keeps_the_requested_retry_stage_and_avoids_used_names(self):
        for stage in ("execute", "review"):
            with self.subTest(stage=stage):
                failed = "execute" if stage == "execute" else "final-astra"
                lane = self.lane_folder('case "$STAGE" in ' + failed + '|' + failed + '-b) exit 1 ;; esac')
                self.assertEqual(self.launch(lane), 1, self.output)
                self.assertEqual(self.launch(lane, START=stage, TRY="b"), 1, self.output)
                settings = self.restart_settings(lane, stage)
                (lane / "STOP").touch()
                self.assertEqual(self.launch(lane, **settings), 4, self.output)
                self.assertIn("before: login", self.output)
                retry = self.restart_settings(lane, stage)
                self.assertNotEqual(retry["TRY"], "b")
                (lane / "STOP").unlink()
                self.assertEqual(self.launch(lane, **retry), 0, self.output)

    def test_an_owner_limit_starts_nothing(self):
        for stop, deadline in ((True, 0), (False, 1)):
            lane = self.lane_folder(deadline=deadline)
            if stop:
                (lane / "STOP").write_text("")
            self.assertEqual(self.launch(lane), 4, self.output)
            self.assertEqual(self.states(lane), {}, (stop, deadline))

    def test_a_dangling_stop_marker_still_blocks_login(self):
        lane = self.lane_folder()
        (lane / "STOP").symlink_to("absent")
        self.assertEqual(self.launch(lane), 4, self.output)
        self.assertFalse((lane.parent / "logins").exists())
        self.restart_settings(lane, "plan")

    def test_restore_proof_then_resume_a_frozen_review_without_replanning(self):
        lane = self.lane_folder('[ "$STAGE" != final-astra ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        proof = lane / "plans-1.txt"
        saved = proof.read_bytes()
        proof.write_text("damaged")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        settings = self.restart_settings(lane, "review")
        proof.write_bytes(saved)
        self.assertEqual(self.launch(lane, **settings), 0, self.output)
        self.assertEqual([s for s in self.states(lane) if s.startswith("execute")], ["execute"])

    def test_an_owner_limit_during_a_stage_starts_nothing_after_it(self):
        for stage, last in (("execute", 3), ("final-fable", 5)):
            lane = self.lane_folder('[ "$STAGE" != %s ] || touch "$LANE_DIR/STOP"' % stage)
            self.assertEqual(self.launch(lane), 4, self.output)
            self.assertEqual(self.states(lane), dict.fromkeys(self.ROUND[:last], "completed"))

    def test_owner_round_limit_stops_before_new_round_even_on_resume(self):
        lane = self.lane_folder(self.REVISE % 3, owner_rounds=2, checkpoint=1)
        self.assertEqual(self.launch(lane), 4, self.output)
        self.assertEqual(self.states(lane), {name + n: "completed" for n in ("", "-2") for name in self.ROUND})
        self.assertIn("Reviews complete", (lane / "failures-2.txt").read_text())
        settings = self.restart_settings(lane, "plan", 3)
        logins = (lane.parent / "logins").read_text()
        self.assertEqual(self.launch(lane, ROUND="3", START="plan", TRY="b"), 4, self.output)
        self.assertEqual((lane.parent / "logins").read_text(), logins)
        script = lane / "lane.sh"
        script.write_text(script.read_text().replace("owner_rounds=2", "owner_rounds=3"))
        self.assertEqual(self.launch(lane, **settings), 0, self.output)
        lane = self.lane_folder(self.REVISE % 2, owner_rounds=2)
        self.assertEqual(self.launch(lane), 0, self.output)
        for value in ("two", "-1", str(1 << 80)):
            lane = self.lane_folder(owner_rounds=value)
            self.assertEqual(self.launch(lane), 2, self.output)
            self.assertFalse(self.states(lane))

    def test_a_setting_that_is_not_a_number_starts_nothing(self):
        for options, env in (({"deadline": "tomorrow"}, {}), ({"checkpoint": 0}, {}), ({}, {"START": "fix"}), ({}, {"TRY": "2"})):
            lane = self.lane_folder(**options)
            self.assertEqual(self.launch(lane, **env), 2, (options, env))
            self.assertEqual(self.states(lane), {})

    def test_retry_names_are_checked_before_login_or_stage_start(self):
        for value in ("b-c", "retry-one", "-", "-b", "b-", "B", "a\nb", "é"):
            with self.subTest(value=value):
                lane = self.lane_folder()
                self.assertEqual(self.launch(lane, TRY=value), 2, self.output)
                self.assertFalse((lane.parent / "logins").exists())
                self.assertFalse(self.states(lane))

    def test_clean_retry_recovers_interrupted_named_and_legacy_rejections(self):
        lane = self.lane_folder("""
case "$STAGE" in
  final-astra|final-fable-retry) exit 1 ;;
  final-astra-retry) echo "Revision: $revision. Verdict: revise"; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="retry"), 1, self.output)
        log = lane / "failures-1.txt"
        self.assertIn("final-astra-retry.md requested changes", log.read_text())
        # The previous launcher could leave a finalized, hyphenated answer
        # on disk before a signal interrupted the wait for its peer.
        (lane / "final-fable-retry-one.md").write_bytes((lane / "final-astra-retry.md").read_bytes())
        self.assertEqual(self.launch(lane, START="review", TRY="clean"), 0, self.output)
        self.assertEqual(log.read_text().count("requested changes"), 2)
        self.assertIn("final-fable-retry-one.md requested changes", log.read_text())
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", log.read_text())
        self.assertEqual(self.states(lane)["execute-2"], "completed")

    def test_a_failed_planner_does_not_abandon_the_other_and_the_lane_resumes(self):
        lane = self.lane_folder('case "$STAGE" in plan-astra) exit 1 ;; plan-fable) sleep 1 ;; esac')
        self.assertEqual(self.launch(lane), 1)
        self.assertEqual(self.states(lane), {"plan-astra": "failed", "plan-fable": "completed"})
        self.assertIn("resume with ROUND=1 START=plan", self.output)
        before = (lane / "plan-fable.md").read_text()
        # Without a new TRY nothing is overwritten.
        self.assertEqual(self.launch(lane), 1)
        self.assertEqual(self.launch(lane, ROUND="1", START="plan", TRY="b"), 0, self.output)
        self.assertEqual(self.states(lane), {"plan-astra": "failed", "plan-fable": "completed", **{n + "-b": "completed" for n in self.ROUND}})
        self.assertEqual((lane / "plan-fable.md").read_text(), before)

    def test_failed_initial_planner_blocks_both_resume_shortcuts(self):
        for engine in ("astra", "fable"):
            lane = self.lane_folder('[ "$STAGE" != plan-%s ] || exit 1' % engine)
            self.assertEqual(self.launch(lane), 1)
            before = self.states(lane)
            for stage in ("execute", "review"):
                self.assertEqual(self.launch(lane, ROUND="1", START=stage, TRY="b"), 1, self.output)
                self.assertEqual(self.states(lane), before)
                self.assertFalse((lane / "checks-b.txt").exists())
            self.assertEqual(self.launch(lane, START="plan", TRY="c"), 0, self.output)
            self.assertIn("plan-astra-c.md plan-fable-c.md", (lane / "prompt-execute-c.md").read_text())

    def test_initial_recommendations_and_repair_answers_reject_abstentions(self):
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        for answer in ("INCONCLUSIVE", "I abstain.", "I am blocked pending evidence.", "No recommendation.",
                       "I cannot recommend a fix.", "I don't know.", "I am unable to make a recommendation.",
                       "I cannot proceed.", "No actionable recommendation.", "This is inconclusive.",
                       "Not enough information to recommend an approach.", "I do not have a recommendation.",
                       "No decision yet", "TBD", "N/A", "???"):
            with self.subTest(answer=answer):
                with self.assertRaises(ValueError):
                    gate.initial_plan("1. **Recommendation:** " + answer + "\n2. Evidence: use the logs.")
                diagnosis = {"case": "empty input", "cause": "bounds error", "fix": answer}
                with self.assertRaises(ValueError):
                    gate.check_plan(json.dumps({"revision": "r", "failures": {"1": diagnosis}}), "r", {"1": None})
        with self.assertRaises(ValueError):
            gate.initial_plan("## Planner response\nBLOCKED")
        for answer in ("Choose A", "1. Keep the current export.",
                       "## Recommendation\nCompare row counts.\n2. Evidence is inconclusive."):
            gate.initial_plan(answer)
        diagnosis = {"case": "Blocked export", "cause": "Blocked by a stale lock", "fix": "Release the lock"}
        gate.check_plan(json.dumps({"revision": "r", "failures": {"1": diagnosis}}), "r", {"1": None})

    def test_initial_abstention_retries_both_under_fresh_names(self):
        for engine, retry in (("astra", ""), ("fable", "b")):
            first = "-" + retry if retry else ""
            lane = self.lane_folder("""
[ "$SETUP" != failed ] || exit 1
[ "$STAGE" != plan-%s%s ] || { echo INCONCLUSIVE; exit 0; }""" % (engine, first))
            if retry:
                self.assertEqual(self.launch(lane, SETUP="failed"), 1, self.output)
            self.assertEqual(self.launch(lane, TRY=retry), 0, self.output)
            self.assertNotIn("execute" + first, self.states(lane))
            suffix = first + "retry" if first else "-retry"
            marker = "Plans: plan-astra%s.md plan-fable%s.md" % (suffix, suffix)
            self.assertIn(marker, (lane / "plans-1.txt").read_text())
            self.assertIn(marker, (lane / ("prompt-execute" + suffix + ".md")).read_text())
            self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)

    def test_two_unusable_pairs_block_execution_and_legacy_receipt_resume(self):
        lane = self.lane_folder("""
case "$STAGE" in
  plan-fable) echo "1. **Recommendation:** I cannot recommend a fix."; exit 0 ;;
  plan-astra-retry) echo "BLOCKED: need evidence"; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(set(self.states(lane)), {"plan-astra", "plan-fable", "plan-astra-retry", "plan-fable-retry"})
        self.assertFalse((lane / "plans-1.txt").exists())
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        names = ["plan-astra-retry.md", "plan-fable-retry.md"]
        old = gate.digest((lane / "start-1.revision").read_text(), (lane / "start.commit").read_text(),
                          [(lane / name).read_text() for name in names])
        (lane / "plans-1.txt").write_text(" ".join(["Plans:", *names, old]) + "\n")
        for stage in ("execute", "review"):
            self.assertEqual(self.launch(lane, START=stage, TRY="b"), 1, self.output)
            self.assertIn("inconclusive", self.output)
            self.assertFalse(any(lane.glob("execute*started")))
        self.assertEqual(self.launch(lane, START="plan", TRY="c"), 0, self.output)

    def test_initial_plan_receipt_requires_an_unchanged_completed_pair(self):
        lane = self.lane_folder('[ "$STAGE" != execute ] || exit 1')
        self.assertEqual(self.launch(lane), 1)
        for name in ("plan-fable.md", "plan-astra.run.json", "plans-1.txt"):
            path = lane / name
            original = path.read_bytes()
            for edit in (None, b"changed"):
                path.unlink() if edit is None else path.write_bytes(edit)
                self.assertEqual(self.launch(lane, START="execute", TRY="b"), 1, self.output)
                self.assertNotIn("execute-b", self.states(lane))
                path.write_bytes(original)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 1)
        self.assertNotIn("final-astra-c", self.states(lane))
        self.assertEqual(self.launch(lane, START="execute", TRY="d"), 0, self.output)

    def test_failed_replan_cannot_fall_back_to_an_old_pair(self):
        lane = self.lane_folder('case "$STAGE" in execute|plan-astra-b) exit 1 ;; esac')
        self.assertEqual(self.launch(lane), 1)
        self.assertEqual(self.launch(lane, START="plan", TRY="b"), 1)
        self.assertEqual(self.launch(lane, START="execute", TRY="c"), 1)
        self.assertNotIn("execute-c", self.states(lane))

    def test_repair_retry_checks_prior_plans_before_starting_either_role(self):
        lane = self.lane_folder(self.REVISE % 2 + '\n[ "$STAGE" != execute-2 ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        path = lane / "plan-astra.md"
        original = path.read_bytes()
        path.write_bytes(original + b"changed\n")
        before = self.states(lane)
        attempts = (lane / "attempts-2.txt").read_bytes()
        for stage in ("plan", "execute"):
            self.assertEqual(self.launch(lane, ROUND="2", START=stage, TRY="b"), 1, self.output)
            self.assertIn("changed result plan-astra.md", self.output)
            self.assertEqual(self.states(lane), before)
            self.assertEqual((lane / "attempts-2.txt").read_bytes(), attempts)
        path.write_bytes(original)
        self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c"), 0, self.output)

    def test_repair_and_final_report_recheck_the_full_chain_of_plans(self):
        lane = self.lane_folder(self.REVISE % 3)
        self.assertEqual(self.launch(lane), 0, self.output)
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        for name in ("plan-astra.md", "plans-1.txt", "plan-fable-2.md", "final-astra.md"):
            path = lane / name
            original = path.read_bytes()
            path.write_bytes(original + b"changed\n")
            for stage in ("checks", "final", "finish", "report"):
                with self.subTest(name=name, stage=stage), self.assertRaises(OSError):
                    gate.gate(lane, 3, stage, "-3")
            path.write_bytes(original)
        gate.gate(lane, 3, "report", "-3")

    def test_review_recovery_cannot_ignore_a_damaged_prior_run_record(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        path = lane / "final-astra.run.json"
        original = path.read_text()
        path.write_text(json.dumps(dict(json.loads(original), status="complete")))
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertNotIn("final-astra-b", self.states(lane))
        path.write_text(original)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)

    def test_review_evidence_is_checked_again_before_each_repair_stage(self):
        lane = self.lane_folder("""
case "$STAGE" in
  final-astra) echo "Revision: $revision. Verdict: revise"; exit 0 ;;
  execute-2) exit 1 ;;
esac""")
        self.assertEqual(self.launch(lane), 1)
        before = self.states(lane)
        self.assertIn("execute-2", before)
        for name in ("final-astra.md", "final-fable.md"):
            path = lane / name
            text = path.read_text()
            for bad in (None, text.replace("revise", "accept") if "revise" in text else text.replace("accept", "revise"),
                        text + "Different finding."):
                path.unlink() if bad is None else path.write_text(bad)
                damaged = self.states(lane)
                self.assertEqual(set(damaged), set(before))
                for stage in ("plan", "execute", "review"):
                    self.assertEqual(self.launch(lane, ROUND="2", START=stage, TRY="b"), 1, self.output)
                    if bad is not None:
                        self.assertIn("changed result " + name, self.output)
                    self.assertEqual(self.states(lane), damaged)
                path.write_text(text)
        self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c"), 0, self.output)

    def test_evidence_changed_during_execution_blocks_checks_and_review(self):
        lane = self.lane_folder('if [ "$STAGE" = execute ]; then echo altered >> "$folder/plan-astra.md"; fi')
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("changed result plan-astra.md", self.output)
        self.assertFalse((lane / "checks.txt").exists())
        self.assertNotIn("final-astra", self.states(lane))

    def test_the_executor_failure_starts_no_reviewer(self):
        lane = self.lane_folder('[ "$STAGE" != execute ] || exit 1')
        self.assertEqual(self.launch(lane), 1)
        self.assertEqual(self.states(lane), {"plan-astra": "completed", "plan-fable": "completed", "execute": "failed"})

    def test_only_a_clear_verdict_for_this_revision_counts(self):
        accept = "Revision: $revision. Verdict: accept"
        for answer in ("Revision: 0123abc. Verdict: accept", "Verdict: accept", "Revision: $revision\nVerdict: accept", accept + " after a fix",
                       "Revision: $revision. Verdict: cannot judge", accept + "\nRevision: $revision. Verdict: revise",
                       accept + "\nVerdict: revise", accept + "\n**Verdict**: revise", "I cannot judge.\n> " + accept, "I cannot judge.\n" + accept,
                       "> " + accept, "I cannot judge. An answer looks like this:\n---\n" + accept, "- " + accept + "\n- " + accept):
            lane = self.lane_folder('[ "$STAGE" != final-fable ] || { printf \'%%s\\n\' "%s"; exit 0; }' % answer)
            self.assertEqual(self.launch(lane), 1, answer)
            self.assertIn("astra accept, fable unclear", self.output)
            self.assertNotIn("execute-2", self.states(lane))
            self.assertIn("START=review", self.output)
        self.assertEqual(self.launch(lane, ROUND="1", START="review", TRY="b"), 0, self.output)
        self.assertEqual([s for s in self.states(lane) if s.startswith("execute")], ["execute"])

    def test_unclear_verdict_preserves_the_revision_even_after_failure_or_rejection(self):
        for code, astra, fable in ((1, "accept", "unclear"), (0, "revise", "unclear"),
                                   (1, "unclear", "unclear"), (0, "unclear", "revise")):
            with self.subTest(check=code, astra=astra, fable=fable):
                # A clean retry completes the evidence. The original failure still needs both diagnoses.
                lane = self.lane_folder("""
case "$STAGE" in
  final-astra) echo "Revision: $revision. Verdict: %s"; exit 0 ;;
  final-fable) echo "Revision: $revision. Verdict: %s"; exit 0 ;;
esac""" % (astra, fable), check='test -n "$known$suffix" || exit %d' % code)
                self.assertEqual(self.launch(lane), 1, self.output)
                self.assertIn(f"checks exit {code}, astra {astra}, fable {fable}", self.output)
                self.assertIn("ROUND=1 START=review", self.output)
                self.assertEqual(self.states(lane), dict.fromkeys(self.ROUND, "completed"))
                self.assertEqual(self.launch(lane, ROUND="1", START="review", TRY="b"), 0, self.output)
                self.assertEqual((lane / "change-b.diff").read_bytes(), (lane / "change.diff").read_bytes())
                stages = self.ROUND + ("final-astra-b", "final-fable-b") + tuple(s + "-2" for s in self.ROUND)
                self.assertEqual(self.states(lane), dict.fromkeys(stages, "completed"))
                self.assertNotEqual((lane / "change-2.diff").read_bytes(), (lane / "change.diff").read_bytes())
                self.assertIn("failures-1.txt", (lane / "prompt-plan-2.md").read_text())
                self.assertIn("checks.txt" if code else "final-", (lane / "failures-1.txt").read_text())

    def test_interrupted_review_recovers_each_rejection_once_before_retry(self):
        for first in ("astra", "fable"):
            with self.subTest(first=first):
                lane = self.lane_folder("""
case "$STAGE" in
  final-%s) echo "Revision: $revision. Verdict: revise"; exit 0 ;;
  final-astra|final-fable) exec sleep 30 ;;
  final-astra-b) echo unclear; exit 0 ;;
esac""" % first)
                run = self.start(lane)
                end = time.monotonic() + 20
                while time.monotonic() < end and (self.states(lane).get("final-" + first) != "completed"
                                                 or len(list(lane.glob("final-*.started"))) != 2):
                    time.sleep(0.05)
                os.killpg(run.pid, signal.SIGHUP)
                run.communicate(timeout=20)
                self.assertIsNotNone(run.returncode)
                self.assertEqual(self.states(lane)["final-" + first], "completed")
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                log = lane / "failures-1.txt"
                self.assertIn("Skip RESULT-1.md", (lane / "prompt-final-b.md").read_text())
                self.assertIn("final-" + first + ".md requested changes", log.read_text())
                self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
                self.assertEqual(log.read_text().count("requested changes"), 1)
                self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", log.read_text())
                self.assertEqual(self.states(lane)["execute-2"], "completed")

    def test_inconclusive_planner_retries_before_execution(self):
        lane = self.lane_folder(self.REVISE % 2 + """
if [ "$STAGE" = plan-fable-2 ]; then echo 'I cannot diagnose this failure'; exit 0; fi""")
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertNotIn("execute-2", self.states(lane))
        marker = "Diagnoses: plan-astra-2-retry.md plan-fable-2-retry.md"
        log = (lane / "failures-1.txt").read_text()
        self.assertEqual(log.count("Diagnoses:"), 1)
        self.assertIn(marker, log)
        self.assertIn(marker, (lane / "prompt-execute-2-retry.md").read_text())

    def test_partial_stale_or_empty_diagnosis_never_authorizes_repair(self):
        for edit in ('s/"revision": "/&stale/', 's/2:final-/9:final-/', 's/guard empty input/ /',
                     's/guard empty input/I cannot diagnose this failure/'):
            with self.subTest(edit=edit):
                lane = self.lane_folder(self.REVISE % 2 + """
case "$STAGE" in plan-astra-2*) diagnose | sed '%s'; exit 0 ;; esac""" % edit)
                self.assertEqual(self.launch(lane), 1, self.output)
                self.assertIn("plan-astra-2-retry", self.states(lane))
                self.assertFalse(any(stage.startswith("execute-2") for stage in self.states(lane)))
                self.assertNotIn("Diagnoses:", (lane / "failures-1.txt").read_text())
                self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="b"), 1)
                self.assertNotIn("execute-2-b", self.states(lane))

    def test_saved_diagnoses_bind_both_plans_and_all_failures_on_resume(self):
        lane = self.lane_folder(self.REVISE % 2 + """
if [ "$STAGE" = execute-2 ]; then exit 1; fi""")
        self.assertEqual(self.launch(lane), 1)
        for name in ("plan-fable-2.md", "failures-1.txt"):
            path = lane / name
            original = path.read_text()
            path.write_text(original.replace("guard empty input", "different fix").replace("requested changes", "new finding"))
            for stage in ("execute", "review"):
                self.assertEqual(self.launch(lane, ROUND="2", START=stage, TRY="b"), 1, self.output)
                self.assertIn("both saved diagnoses", self.output)
                if name == "plan-fable-2.md":
                    self.assertIn("changed result " + name, self.output)
            path.write_text(original)
        self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c"), 0, self.output)

    def test_repair_retry_checks_earlier_starts_baseline_and_newly_found_rejections(self):
        lane = self.lane_folder(self.REVISE % 2 + """
case "$STAGE" in plan-astra-2) exit 1 ;; execute-2-b) exit 1 ;; esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, ROUND="2", START="plan", TRY="b"), 1, self.output)
        self.assertIn("execute-2-b", self.states(lane))
        earlier = lane / "plan-astra-2.started"
        baseline = lane / "start-2.revision"
        for path, invalid in ((earlier, "2000-01-01T00:00:00+0000\n"), (baseline, "a" * 40 + "\n")):
            saved = path.read_bytes()
            path.write_text(invalid)
            self.assertEqual(self.launch(lane, ROUND="2", START="plan", TRY="c"), 1, self.output)
            self.assertNotIn("plan-astra-2-c", self.states(lane))
            self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c"), 1, self.output)
            self.assertNotIn("execute-2-c", self.states(lane))
            path.write_bytes(saved)
        late = lane / "final-fable-older-try.md"
        late.write_bytes((lane / "final-fable.md").read_bytes())
        self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="c"), 1, self.output)
        self.assertNotIn("execute-2-c", self.states(lane))
        late.rename(lane / "unrelated.md")
        self.assertEqual(self.launch(lane, ROUND="2", START="execute", TRY="d"), 0, self.output)

    def test_missing_reviewer_and_clean_retry_cannot_bypass_a_failed_diagnosis(self):
        lane = self.lane_folder("""
case "$STAGE" in
  final-astra) echo "Revision: $revision. Verdict: revise"; exit 0 ;;
  final-fable|plan-fable-2) exit 1 ;;
  final-astra-b) echo unclear; exit 0 ;;
esac""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertNotIn("plan-astra-2", self.states(lane))
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 1, self.output)
        self.assertIn("ROUND=2 START=plan", self.output)
        self.assertNotIn("execute-2", self.states(lane))
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="d"), 1, self.output)
        self.assertEqual(self.launch(lane, ROUND="2", START="plan", TRY="e"), 0, self.output)
        self.assertIn("final-astra.md", (lane / "failures-1.txt").read_text())

    # A check that fails the first time and passes after that, without any change in between.
    FLAKY = 'test -e "$HOME/ran" || { touch "$HOME/ran"; exit 5; }'

    def test_lost_or_partial_failure_log_blocks_clean_review_until_restored(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1',
                                checks="""probe() { test -n "$known$suffix"; }
  check first probe
  check second probe""")
        self.assertEqual(self.launch(lane), 1, self.output)
        log = lane / "failures-1.txt"
        original = log.read_text()
        first, second = original.splitlines(keepends=True)
        for damaged in (None, "", first, first * 2, first + second[:-5]):
            with self.subTest(damaged=damaged):
                if damaged is None:
                    log.rename(lane / "saved-log")
                else:
                    log.write_text(damaged)
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                self.assertFalse((lane / "checks-b.txt").exists())
        log.write_text(original)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", log.read_text())

    def test_executor_failure_snapshot_and_receipt_must_agree_on_resume(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo edit > added.txt
  bash "$LANE_DIR/lane.sh" check
  echo done > "$folder/$report"
  exit 0
fi
[ "$STAGE" != final-fable ] || exit 1""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 1, self.output)
        log = lane / "failures-1.txt"
        snapshot = lane / "failed-1.diff"
        receipt = next(p for p in lane.glob("*.receipt") if "exited 5" in p.read_text())
        for path in (log, snapshot, receipt, receipt.with_suffix(""), lane / "checks-execute.txt"):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.rename(lane / ("saved-" + path.name))
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                path.write_bytes(original + b"conflict")
                self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
                path.write_bytes(original)
        # A snapshot alone is still evidence, even without a pin or receipt.
        for path in (log, receipt, receipt.with_suffix(".batch"), lane / "checks-execute.txt"):
            path.rename(lane / ("lost-" + path.name))
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 1, self.output)
        self.assertIn("failure snapshot", self.output)
        (lane / "review-1.revision").rename(lane / "lost-pin")
        for stage in ("plan", "execute", "review"):
            self.assertEqual(self.launch(lane, START=stage, TRY="c"), 1, self.output)
        self.assertFalse((lane / "checks-c.txt").exists())

    def test_failure_evidence_is_rechecked_after_reviews_and_before_diagnosis(self):
        lane = self.lane_folder("""
if [ "$STAGE" = final-astra ]; then
  mv "$LANE_DIR/failures-1.txt" "$LANE_DIR/backup"
fi""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertNotIn("astra accept, fable accept", self.output)
        (lane / "backup").rename(lane / "failures-1.txt")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        receipt = next(p for p in lane.glob("*.receipt") if "exited 5" in p.read_text())
        receipt.write_text(receipt.read_text().replace("exited 5", "exited 0"))
        self.assertEqual(self.launch(lane, ROUND="2", START="review", TRY="c"), 1, self.output)
        self.assertFalse((lane / "checks-2-c.txt").exists())

    def test_lost_interrupted_record_cannot_be_cleared_by_retry(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        raw = lane / "check-interrupted.abc12345"
        raw.write_text("")
        Path(str(raw) + ".diff").write_bytes((lane / "change.diff").read_bytes())
        revision = (lane / "review-1.revision").read_text().strip()
        Path(str(raw) + ".incomplete").write_text(f"{revision}: {raw.name} checks.txt\n")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "checks-b.txt").exists())

    def test_legacy_receipt_counts_even_if_check_output_looks_like_a_log(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1', check=r"""
    printf 'check other (check-other.abcdefgh)\nexit code 5 for revision fake\n\377'
    test -n "$known$suffix"
""")
        self.assertEqual(self.launch(lane), 1, self.output)
        receipt = next(p for p in lane.glob("*.receipt") if "exited 1" in p.read_text())
        rows = receipt.read_text().splitlines(keepends=True)
        self.assertEqual(len(rows), 3)
        receipt.write_text("".join(rows[:2]))
        log = lane / "failures-1.txt"
        saved = log.read_text()
        log.write_text("")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "checks-b.txt").exists())
        log.write_text(saved)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", log.read_text())

    def test_pending_check_cannot_borrow_another_round_or_a_completed_receipt(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        receipt = next(lane.glob("*.receipt"))
        pending = lane / "failures-1.txt.pending"
        pending.write_bytes(receipt.read_bytes())
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertTrue(pending.exists())
        self.assertFalse((lane / "failures-1.txt").exists())
        raw = lane / "check-interrupted.abc12345"
        raw.write_text("")
        Path(str(raw) + ".diff").write_bytes((lane / "change.diff").read_bytes())
        revision = (lane / "review-1.revision").read_text().strip()
        pending.write_text(f"{revision}: {raw.name} checks-execute-2-b.txt\n")
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 1, self.output)
        self.assertTrue(pending.exists())
        self.assertFalse((lane / "failures-1.txt").exists())

    def test_interrupted_exit_still_needs_its_raw_file_before_retry(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1',
                                checks="check required true\n  check interrupted true")
        self.assertEqual(self.launch(lane), 1, self.output)
        revision = (lane / "review-1.revision").read_text().strip()
        raw = lane / "check-interrupted.abc12345"
        Path(str(raw) + ".diff").write_bytes((lane / "change.diff").read_bytes())
        rows = f"{revision}: {raw.name} checks.txt\n{revision}: checks.txt exited 5 ({raw.name})\n"
        Path(str(raw) + ".incomplete").write_text(rows)
        (lane / "failures-1.txt").write_text(rows + f"Incomplete recording. Inspect {raw.name} and {raw.name}.diff before repair.\n")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "checks-b.txt").exists())
        raw.write_text("failure\n")
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertIn("Diagnoses:", (lane / "failures-1.txt").read_text())
        attempts = json.loads((lane / "review-checks-c.json").read_text())["attempts"]
        self.assertEqual([(a["exit"], a["output"]) for a in attempts if a["incomplete"]], [(5, "failure\n")])

    def test_pending_recovery_never_appends_through_a_link(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        receipt = next(lane.glob("*.receipt"))
        (lane / "failures-1.txt.pending").write_bytes(receipt.read_bytes())
        target = lane / "original"
        target.write_text("keep this\n")
        (lane / "failures-1.txt").symlink_to(target)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertIn("cannot preserve", self.output)
        self.assertEqual(target.read_text(), "keep this\n")

    def test_recorder_error_cannot_erase_failure_on_clean_retry(self):
        for stage, fault in (("launcher", "fingerprint"), ("executor", "raw"), ("executor", "fingerprint")):
            with self.subTest(stage=stage, fault=fault):
                special = """
if [ "$STAGE" = execute ]; then
  echo change >> added.txt
  bash "$LANE_DIR/lane.sh" check
  echo "code $?" > "$LANE_DIR/$report"
  exit 0
fi""" if stage == "executor" else ""
                lane = self.lane_folder(special, check=('test -n "$known" || ' if stage == "launcher" else "") + self.FLAKY)
                wrapper = lane.parent / "bin" / "git"
                wrapper.write_text("""#!/bin/sh
case "$FAULT:$1:$2:$3" in
  fingerprint:hash-object:--stdin:|raw:hash-object:--no-filters:*/check-*)
    case "$3" in *.diff) ;; *) exit 9 ;; esac ;;
esac
exec "$REAL_GIT" "$@"
""")
                wrapper.chmod(0o755)
                env = dict(REAL_GIT=shutil.which("git", path=os.defpath), FAULT=fault)
                self.assertEqual(self.launch(lane, **env), 1, self.output)
                self.assertNotIn("final-astra", self.states(lane))
                failures = lane / "failures-1.txt"
                self.assertIn("exited 5", failures.read_text())
                self.assertIn("Incomplete recording", failures.read_text())
                self.assertEqual(self.launch(lane, START="execute", TRY="a", **env), 1, self.output)
                self.assertEqual(self.launch(lane, START="review", TRY="b", **env), 0, self.output)
                self.assertIn("exit code 0", (lane / "checks-b.txt").read_text())
                self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", failures.read_text())
                self.assertIn("execute-2", self.states(lane))

    def test_incomplete_batch_stops_even_if_executor_reports_success(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo change >> added.txt
  bash "$LANE_DIR/lane.sh" check
  echo finished > "$LANE_DIR/$report"
  exit 0
fi""", checks="""check unit true
  if [ -n "$known" ] && [ "$STAGE" = execute ]; then check unit true; fi""")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("could not run the checks", self.output)
        self.assertNotIn("final-astra", self.states(lane))
        self.assertTrue((lane / "checks-execute.txt.running").exists())
        self.assertEqual(self.launch(lane, START="execute", TRY="retry"), 0, self.output)
        self.assertFalse((lane / "checks-retry.txt.running").exists())

    def test_pending_check_must_match_saved_diff(self):
        lane = self.lane_folder()
        raw = lane / "check-required.abcdefgh"
        raw.write_text("output")
        Path(str(raw) + ".diff").write_text("different input")
        (lane / "failures-1.txt.pending").write_text("a" * 40 + ": " + raw.name + " checks.txt\n")
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("cannot preserve", self.output)
        self.assertFalse(self.states(lane))

    def test_damaged_pending_check_blocks_review_and_execution(self):
        lane = self.lane_folder('if [ "$STAGE" = execute ]; then echo broken > "$CHECK_FAILURES.pending"; fi')
        self.assertEqual(self.launch(lane), 1, self.output)
        for stage in ("review", "execute"):
            self.assertEqual(self.launch(lane, START=stage, TRY="b"), 1, self.output)
            self.assertIn("cannot preserve", self.output)
        self.assertEqual(set(self.states(lane)), set(self.ROUND[:3]))

    def test_both_reviewers_receive_every_frozen_attempt_without_peer_verdicts(self):
        lane = self.lane_folder(r"""
case "$STAGE" in
  execute)
    bash "$LANE_DIR/lane.sh" check
    echo change > added.txt
    bash "$LANE_DIR/lane.sh" check
    bash "$LANE_DIR/lane.sh" check
    echo "all passed" > "$folder/$report"
    exit 0 ;;
  final-*)
    file=$(printf '%s\n' "$input" | sed -n '1s/.*Check output: \([^ ]*\)\. Worktree:.*/\1/p')
    cat "$LANE_DIR/$file" > "$HOME/$STAGE.seen" || exit 1
    case "$STAGE" in
      final-astra) echo "Revision: $revision. Verdict: revise"; echo private-finding; exit 0 ;;
      final-fable) exit 1 ;;
    esac ;;
esac""", check="""
    if [ ! -f added.txt ]; then echo unrelated; return 0; fi
    if [ -n "$known" ]; then
      if [ -f "$HOME/ran" ]; then echo retried; return 0; fi
      touch "$HOME/ran"; echo executor-failed; return 5
    fi
    if [ -z "$suffix" ]; then echo coordinator-failed; return 7; fi
    echo passed
""", owner_rounds=1)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 4, self.output)
        self.assertIn("requested changes", (lane / "failures-1.txt").read_text())
        expected = [("checks-execute.txt", 5, "executor-failed"), ("checks-execute.txt", 0, "retried"),
                    ("checks.txt", 7, "coordinator-failed"), ("checks-b.txt", 0, "passed")]
        for suffix, count in (("", 3), ("-b", 4)):
            path = lane / ("review-checks" + suffix + ".json")
            revision = (lane / "review-1.revision").read_text().strip()
            for engine in ("astra", "fable"):
                seen = (lane.parent / ("final-" + engine + suffix + ".seen")).read_text()
                self.assertEqual(seen, path.read_text())
                for private in ("private-finding", "Verdict:", "requested changes", "unrelated", "all passed"):
                    self.assertNotIn(private, seen)
                data = json.loads(seen)
                self.assertEqual(data["revision"], revision)
                self.assertEqual([(a["log"], a["exit"], a["output"].strip()) for a in data["attempts"]], expected[:count])
        path.write_text("{}")
        gate = load("lane_diagnoses", SKILL / "scripts/diagnoses.py")
        with self.assertRaisesRegex(OSError, "review-checks"):
            gate.reviewed(lane, 1)

    def test_changed_reviewer_input_blocks_finish_and_a_clean_retry_rebuilds_it(self):
        lane = self.lane_folder('if [ "$STAGE" = final-astra ]; then echo edited >> "$LANE_DIR/review-checks.json"; fi')
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("review-checks.json", self.output)
        self.assertNotIn("every check passed", self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        self.assertEqual(len(json.loads((lane / "review-checks-b.json").read_text())["attempts"]), 3)

    def test_a_failed_executor_check_is_diagnosed_even_after_a_clean_retry(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo change >> added.txt
  for attempt in 1 2; do bash "$LANE_DIR/lane.sh" check >> "$HOME/seen"; echo "code $?" >> "$HOME/seen"; done
  echo "every check passed" > "$LANE_DIR/$report"
  exit 0
fi""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertEqual(self.states(lane), {name + n: "completed" for n in ("", "-2") for name in self.ROUND})
        self.assertIn("round 1 | revision", (lane / "STATUS.md").read_text())
        self.assertIn("checks exit 0, astra accept, fable accept", (lane / "STATUS.md").read_text())
        failures = (lane / "failures-1.txt").read_text()
        self.assertIn("checks-execute.txt exited 5", failures)
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", failures)
        self.assertIn("failures-1.txt", (lane / "prompt-plan-2.md").read_text())
        log = (lane / "checks-execute.txt").read_text()
        self.assertRegex(log, r"exit code 5 for revision [0-9a-f]{40}\ncheck required \(check-required\.[a-zA-Z0-9]{8}\)\nexit code 0 for revision [0-9a-f]{40}\n")
        seen = (lane.parent / "seen").read_text()
        self.assertIn("exit code 5", seen)
        self.assertEqual([line for line in seen.splitlines() if line.startswith("code")], ["code 5", "code 0"])

    def test_an_executor_failure_survives_an_executor_that_did_not_finish(self):
        lane = self.lane_folder("""
echo "$STAGE" >> "$HOME/order"
case "$STAGE" in
  execute) echo change >> added.txt; bash "$LANE_DIR/lane.sh" check; exit 1 ;;
  final-*-b) test "$(cat "$WORKTREE/added.txt")" = change || exit 1 ;;
esac""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertIn("START=review", self.output)
        failed = (lane / "review-1.revision").read_text().strip()
        self.assertIn(failed + ": checks-execute.txt exited 5", (lane / "failures-1.txt").read_text())
        for stage in ("execute", "plan"):
            self.assertEqual(self.launch(lane, START=stage, TRY="a"), 1, self.output)
            self.assertIn("START=review", self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        stages = (lane.parent / "order").read_text().splitlines()
        self.assertEqual(len(stages), 10)
        self.assertEqual(stages[2], "execute")
        self.assertCountEqual(stages[3:5], ["final-astra-b", "final-fable-b"])
        self.assertCountEqual(stages[5:7], ["plan-astra-2", "plan-fable-2"])
        self.assertEqual(stages[7], "execute-2")
        for reviewer in stages[3:5]:
            self.assertIn(failed, (lane / (reviewer + ".md")).read_text())
        self.assertEqual(self.states(lane)["plan-fable-2"], "completed")
        self.assertIn("checks-execute.txt exited 5", (lane / "failures-1.txt").read_text())
        self.assertIn("Diagnoses: plan-astra-2.md plan-fable-2.md", (lane / "failures-1.txt").read_text())

    def test_failed_check_freezes_the_checked_bytes_even_if_the_executor_keeps_writing(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  echo failed > added.txt
  bash "$LANE_DIR/lane.sh" check
  echo later >> added.txt
  exit 1
fi""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "checks-b.txt").exists())
        (lane.parent / "tree" / "added.txt").write_text("failed\n")
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertEqual((lane / "change-c.diff").read_bytes(), (lane / "failed-1.diff").read_bytes())

    def test_failure_without_an_edit_goes_to_review_before_the_next_writer(self):
        lane = self.lane_folder("""
if [ "$STAGE" = execute ]; then
  bash "$LANE_DIR/lane.sh" check
  echo failed > "$folder/$report"
  exit 0
fi""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertEqual((lane / "change.diff").read_bytes(), b"")
        self.assertEqual(self.states(lane), {name + n: "completed" for n in ("", "-2") for name in self.ROUND})

    def test_a_check_that_changes_the_tree_cannot_send_stale_evidence_to_review(self):
        lane = self.lane_folder(check='test -n "$known" || echo late >> added.txt')
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertNotIn("final-astra", self.states(lane))
        self.assertIn("START=review", self.output)

    def test_the_first_failure_on_an_unfinished_change_counts_on_resume(self):
        """The resumed executor starts at a revision that nobody diagnosed, so its first failure is new."""
        lane = self.lane_folder("""
case "$STAGE" in
  execute) echo change >> added.txt; exit 1 ;;
  execute-b) bash "$LANE_DIR/lane.sh" check; bash "$LANE_DIR/lane.sh" check ;;
esac""", check=self.FLAKY)
        self.assertEqual(self.launch(lane), 1, self.output)
        self.assertEqual(self.launch(lane, START="execute", TRY="b"), 0, self.output)
        self.assertIn("checks-execute-b.txt exited 5", (lane / "failures-1.txt").read_text())
        self.assertEqual(self.states(lane)["plan-astra-2"], "completed")

    def test_reproducing_a_known_failure_does_not_open_another_round(self):
        lane = self.lane_folder("""
case "$STAGE" in execute*) bash "$LANE_DIR/lane.sh" check; echo "reproduced $?" >> "$HOME/seen" ;; esac""",
                                # The coordinator alone sees the new post-edit failure.
                                check='if [ "$STAGE" = execute-2 ] && [ -f added.txt ]; then return 0; fi; test "$(wc -l < added.txt)" -ge 2')
        self.assertEqual(self.launch(lane), 0, self.output)
        # A pre-edit failure freezes the empty tree. After diagnosis it can be reproduced
        # and the first edit made. That different revision fails with a different code.
        self.assertEqual((lane.parent / "seen").read_text(), "reproduced 2\nreproduced 2\nreproduced 1\n")
        self.assertEqual(self.states(lane), {name + n: "completed" for n in ("", "-2", "-3") for name in self.ROUND})
        self.assertIn("checks-execute.txt exited 2", (lane / "failures-1.txt").read_text())
        self.assertIn("checks-2.txt exited 1", (lane / "failures-2.txt").read_text())
        for n in (2, 3):
            self.assertIn("reproduced |", (lane / f"checks-execute-{n}.txt").read_text())
        self.assertNotIn("checks-execute-", (lane / "failures-2.txt").read_text())
        self.assertFalse((lane / "failures-3.txt").exists())

    def test_a_first_check_failure_at_the_start_of_a_later_round_is_new(self):
        """Round 1 ended on a review finding with a passing check, so nobody has diagnosed a failed check yet."""
        lane = self.lane_folder("""
case "$STAGE" in execute-2) touch "$HOME/fail"; bash "$LANE_DIR/lane.sh" check; rm "$HOME/fail" ;; esac
""" + self.REVISE % 2, check='test ! -e "$HOME/fail"')
        self.assertEqual(self.launch(lane), 0, self.output)
        self.assertIn("checks-execute-2.txt exited 1", (lane / "failures-2.txt").read_text())
        attempts = json.loads((lane / "review-checks-2.json").read_text())["attempts"]
        self.assertEqual([item["log"] for item in attempts],
                         ["checks-execute.txt", "checks.txt", "checks-execute-2.txt", "checks-2.txt"])
        self.assertEqual(len(json.loads((lane / "review-checks-3.json").read_text())["attempts"]), 2)
        self.assertEqual(self.states(lane)["plan-fable-3"], "completed")

    def test_the_recorder_is_the_only_command_the_executor_may_run(self):
        lane = self.lane_folder('case "$STAGE" in execute) printf "%s\\n" "$@" > "$HOME/arguments" ;; esac', check="true # the-check")
        self.assertEqual(self.launch(lane), 0, self.output)
        tools = [line for line in (lane.parent / "arguments").read_text().splitlines() if "Bash" in line]
        self.assertEqual(tools, ["Read,Edit,Write,Glob,Grep,Bash(bash %s/lane.sh check)" % lane])
        self.assertIn("lane.sh check", (lane / "prompt-execute.md").read_text())

    def test_reviewers_are_told_to_leave_every_file_with_a_verdict_alone(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1')
        self.assertEqual(self.launch(lane), 1, self.output)
        # The first review is still in the lane when both reviewers judge the same revision again.
        self.assertIn("astra accept", (lane / "STATUS.md").read_text())
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 0, self.output)
        lines = (lane / "prompt-final-b.md").read_text().splitlines()
        allowed = next(line for line in lines if line.startswith("In the lane folder, read only"))
        self.assertIn("BRIEF.md, CONTEXT.md, that diff and that check output, and the named executor report last", allowed)
        rule = next(line for line in lines if line.startswith("Do not read any other file"))
        for name in ("HANDOFF.md", "final-*", "failures-*.txt", "STATUS.md", "plan-*", "execute-*"):
            self.assertIn(name, rule)
        # Error streams and events of the other reviewer also stay in the lane, so a rule for .md files is not enough.
        self.assertTrue((lane / "final-astra.err").exists())
        plan = (lane / "prompt-plan.md").read_text()
        self.assertIn("any plan-* file of the other planner", plan)

    def test_a_lane_inside_the_worktree_starts_nothing(self):
        lane = self.lane_folder()
        inside = lane.parent / "tree" / "lane"
        shutil.copytree(lane, inside)
        script = inside / "lane.sh"
        script.write_text(script.read_text().replace("lane=%s\n" % lane, "lane=%s\n" % inside))
        run = subprocess.run(["bash", str(script)], capture_output=True, text=True, timeout=60,
                             env={**self.env, "PATH": "%s:%s" % (lane.parent / "bin", os.defpath)})
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        self.assertIn("outside the worktree", run.stdout)
        self.assertFalse((inside / "STATUS.md").exists())

    def test_the_state_table_agrees_with_the_progress_reader(self):
        """The table once called every record with exit code 0 and text completed."""
        text = (SKILL / "references" / "coordination-protocol.md").read_text()
        rows = dict(re.findall(r"^\| `(running|completed|failed|unknown)` \| (.*?) \|", text, re.M))
        self.assertIn("`status: completed`, exit code 0 and a result with text", rows["completed"])
        self.assertIn("`status: failed` with any exit code, also 0", rows["failed"])
        self.assertIn("`status: completed` with another exit code", rows["unknown"])

    def test_review_retry_rejects_a_different_revision(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || exit 1', check='test -n "$known$suffix"')
        self.assertEqual(self.launch(lane), 1, self.output)
        changed = lane.parent / "tree" / "added.txt"
        old = changed.read_bytes()
        changed.write_text("different\n")
        self.assertEqual(self.launch(lane, START="review", TRY="b"), 1, self.output)
        self.assertFalse((lane / "checks-b.txt").exists())
        changed.write_bytes(old)
        self.assertEqual(self.launch(lane, START="review", TRY="c"), 0, self.output)
        self.assertIn("plan-fable-2", self.states(lane))

    def test_emphasis_and_empty_lines_do_not_hide_a_clear_verdict(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || { printf \'\\n\\n**Revision: `%s`. Verdict: accept.**\\n\\nThe verdict is based on both files.\\n\' "$revision"; exit 0; }')
        self.assertEqual(self.launch(lane), 0, self.output)

    def test_a_worktree_that_changes_during_the_review_is_not_reported(self):
        lane = self.lane_folder('[ "$STAGE" != final-fable ] || echo late >> "$WORKTREE/added.txt"')
        self.assertEqual(self.launch(lane), 1)
        self.assertIn("the worktree changed", self.output)

    def test_a_check_that_cannot_start_is_not_a_failed_check(self):
        lane = self.lane_folder(checks='if [ -n "$known" ]; then check required true; else check required no-such-command-here; fi')
        self.assertEqual(self.launch(lane), 1)
        self.assertEqual(len(self.states(lane)), 3)
        self.assertIn("the check command could not start", self.output)

    def test_ending_the_terminal_session_stops_active_engines(self):
        lane = self.lane_folder('case "$STAGE" in plan-*) echo $$ > "$LANE_DIR/up-$STAGE"; exec sleep 30 ;; esac')
        run = self.start(lane)
        wait_until = time.monotonic() + 20
        while len(list(lane.glob("up-*"))) < 2 and time.monotonic() < wait_until:
            time.sleep(0.05)
        os.killpg(run.pid, signal.SIGHUP)
        run.communicate(timeout=20)
        while len(list(lane.glob("*.run.json"))) < 2 and time.monotonic() < wait_until:
            time.sleep(0.05)
        self.assertEqual(self.states(lane), {"plan-astra": "failed", "plan-fable": "failed"})
        # The record says "failed", and the engine itself has to be gone too.
        for path in lane.glob("up-*"):
            with self.assertRaises(ProcessLookupError, msg=path.name):
                for _ in range(100):
                    os.kill(int(path.read_text()), 0)
                    time.sleep(0.05)

    def hangup_with_parent_sighup(self, ignore=False, block=False):
        previous = signal.getsignal(signal.SIGHUP)
        previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
        try:
            if ignore:
                signal.signal(signal.SIGHUP, signal.SIG_IGN)
            if block:
                signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGHUP})
            self.test_ending_the_terminal_session_stops_active_engines()
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
            signal.signal(signal.SIGHUP, previous)

    def test_hangup_stops_engines_when_the_parent_ignores_sighup(self):
        self.hangup_with_parent_sighup(ignore=True)

    def test_hangup_stops_engines_when_the_parent_blocks_sighup(self):
        self.hangup_with_parent_sighup(block=True)

    def test_brief_template_and_example_brief_pass_the_worker_brief_lint(self):
        for path in (SKILL / "references" / "lane-templates.md", SKILL / "examples" / "three-engine-lane.md"):
            blocks = re.findall(r"^```markdown\n(.*?)^```", path.read_text(), re.S | re.M)
            briefs = [b for b in blocks if re.search(r"^## Job$", b, re.M)]
            self.assertTrue(briefs, path.name)
            for brief in briefs:
                self.assertEqual(lint_brief.lint(brief), [], path.name)
                self.assertRegex(brief.split("## Why")[0], r"(?m)^Tracking tickets: .+", path.name)


if __name__ == "__main__":
    unittest.main()
