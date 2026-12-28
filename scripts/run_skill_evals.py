#!/usr/bin/env python3
"""Skill eval gate: check per-skill eval tasks before a skill is published.

Each task lives in skills/<skill>/evals/<task>/ and follows a Harbor-style layout:

    instruction.md        the task, in plain language
    environment/          the starting workspace
    tests/test.sh         deterministic verifier; prints {"score": x, "metrics": {...}}
    tests/rubric.md       Must-do, Must-avoid, Best-practice
    solution/solve.sh     reference solution that starts from environment/

Modes:
    --mode sanity   (default) structure, then no-op must score 0.0 and the reference
                    solution must score 1.0, each in a fresh copy of environment/.
    --mode ab       cold A/B: a command-line agent tries each task without the skill
                    (control) and with the skill folder copied in (treatment).

Standard library only. No network call is made unless the chosen agent makes one.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("instruction.md", "environment", "tests/test.sh", "tests/rubric.md", "solution/solve.sh")
RUBRIC_SECTIONS = ("Must-do", "Must-avoid", "Best-practice")
# A verifier reads files that an agent wrote, so it gets no key, login or token from the caller's shell.
GRADING_ENV = ("PATH", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE")
SKIP_IN_SKILL_COPY = {"evals", "__pycache__"}


def discover(root=ROOT, skill=None):
    """Return sorted (skill_name, task_name, task_dir) for skills/*/evals/*/."""
    root = Path(root)
    found = []
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return found
    for skill_dir in sorted(skills_dir.iterdir()):
        if not skill_dir.is_dir() or (skill is not None and skill_dir.name != skill):
            continue
        evals = skill_dir / "evals"
        if not evals.is_dir():
            continue
        for task in sorted(evals.iterdir()):
            if task.is_dir():
                found.append((skill_dir.name, task.name, task))
    return found


def check_structure(task):
    """Return a list of structural problems for one task directory."""
    problems = []
    for rel in REQUIRED:
        path = task / rel
        if rel == "environment":
            if not path.is_dir():
                problems.append("missing environment/")
            elif not any(path.iterdir()):
                problems.append("environment/ is empty")
        elif not path.is_file():
            problems.append("missing " + rel)
    rubric = task / "tests" / "rubric.md"
    if rubric.is_file():
        text = rubric.read_text(encoding="utf-8", errors="replace")
        for section in RUBRIC_SECTIONS:
            if not re.search(r"^#+\s*" + re.escape(section) + r"\s*$", text, re.M | re.I):
                problems.append("rubric.md has no '%s' section" % section)
    for path in task.rglob("*"):
        if path.is_symlink():
            problems.append("symlink not allowed: %s" % path.relative_to(task))
    return problems


def structural_errors(root=ROOT):
    """Structural problems across every eval task, as strings for validate_repo.py."""
    errors = []
    root = Path(root)
    for skill, name, task in discover(root):
        for problem in check_structure(task):
            errors.append("Eval %s/%s: %s" % (skill, name, problem))
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for evals in sorted(skills_dir.glob("*/evals")):
            if evals.is_file():
                errors.append("Eval path is a file, not a folder: %s" % evals.relative_to(root))
            elif not any(p.is_dir() for p in evals.iterdir()):
                errors.append("Eval folder has no tasks: %s" % evals.relative_to(root))
    return errors


def parse_result(stdout, metrics_path):
    """Read the verifier result from the metrics file, else from the last JSON line."""
    candidates = []
    if metrics_path and Path(metrics_path).is_file():
        candidates.append(Path(metrics_path).read_text(encoding="utf-8", errors="replace"))
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            candidates.append(line)
            break
    for text in candidates:
        try:
            data = json.loads(text)
        except ValueError:
            continue
        if isinstance(data, dict) and isinstance(data.get("score"), (int, float)):
            metrics = data.get("metrics") if isinstance(data.get("metrics"), dict) else {}
            return float(data["score"]), {str(k): float(v) for k, v in metrics.items()
                                          if isinstance(v, (int, float))}
    return None, {}


def run_process(args, cwd, env, timeout, stdin_text=None):
    """Run a command in its own process group; kill the group on timeout."""
    proc = subprocess.Popen(args, cwd=str(cwd), env=env, stdin=subprocess.PIPE if stdin_text is not None else subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = proc.communicate(stdin_text, timeout=timeout)
        return proc.returncode, out, err, False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        out, err = proc.communicate()
        return None, out or "", err or "", True


def fresh_workspace(task, parent, label):
    workspace = Path(tempfile.mkdtemp(prefix="skill-eval-%s-" % label, dir=str(parent) if parent else None))
    shutil.copytree(str(task / "environment"), str(workspace), dirs_exist_ok=True, symlinks=False)
    return workspace


def grade(task, workspace, timeout):
    task, workspace = task.resolve(), workspace.resolve()
    metrics_path = workspace.parent / (workspace.name + ".metrics.json")
    if metrics_path.exists():
        metrics_path.unlink()
    env = {name: os.environ[name] for name in GRADING_ENV if name in os.environ}
    # The verifier runs in an untrusted directory. Never find bash or python3
    # there through an empty, relative or workspace-local search path.
    directories = (Path(entry) for entry in env.get("PATH", os.defpath).split(os.pathsep))
    env["PATH"] = os.pathsep.join(str(path) for path in directories
                                 if path.is_absolute() and not path.resolve().is_relative_to(workspace)) or os.defpath
    env.update(EVAL_WORKSPACE=str(workspace), EVAL_TASK_DIR=str(task), EVAL_METRICS_OUT=str(metrics_path))
    code, out, err, timed_out = run_process(["bash", str(task / "tests" / "test.sh")], workspace, env, timeout)
    score, metrics = parse_result(out, metrics_path)
    # No automatic score certifies the prose or replaces the task rubric.
    return {"score": score, "metrics": metrics, "exit_code": code, "timed_out": timed_out,
            "score_scope": "automatic_checks_only", "manual_review": "required", "prose_verified": False,
            "stderr_tail": err.strip().splitlines()[-5:]}


def run_solution(task, workspace, timeout):
    skill_dir = task.parents[1]
    env = dict(os.environ, EVAL_WORKSPACE=str(workspace), EVAL_TASK_DIR=str(task), EVAL_SKILL_DIR=str(skill_dir))
    code, out, err, timed_out = run_process(["bash", str(task / "solution" / "solve.sh")], workspace, env, timeout)
    return {"exit_code": code, "timed_out": timed_out, "stderr_tail": err.strip().splitlines()[-5:]}


def sanity_task(task, timeout=120, keep=None):
    problems = check_structure(task)
    result = {"structure": problems, "noop": None, "oracle": None, "passed": False}
    if problems:
        return result
    noop_ws = fresh_workspace(task, keep, "noop")
    result["noop"] = grade(task, noop_ws, timeout)
    oracle_ws = fresh_workspace(task, keep, "oracle")
    result["solution"] = run_solution(task, oracle_ws, timeout)
    result["oracle"] = grade(task, oracle_ws, timeout)
    noop, oracle = result["noop"], result["oracle"]
    noop_ok = noop["score"] == 0.0 and noop["exit_code"] not in (0, None)
    oracle_ok = (oracle["score"] == 1.0 and oracle["exit_code"] == 0
                 and all(v == 1.0 for v in oracle["metrics"].values()) and bool(oracle["metrics"]))
    result["passed"] = bool(noop_ok and oracle_ok and result["solution"]["exit_code"] == 0)
    if not keep:
        for ws in (noop_ws, oracle_ws):
            shutil.rmtree(str(ws), ignore_errors=True)
            metrics = ws.parent / (ws.name + ".metrics.json")
            if metrics.exists():
                metrics.unlink()
    return result


def copy_skill(skill_dir, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for child in sorted(skill_dir.iterdir()):
        if child.name in SKIP_IN_SKILL_COPY:
            continue
        if child.is_dir():
            shutil.copytree(str(child), str(destination / child.name))
        else:
            shutil.copy2(str(child), str(destination / child.name))


def build_prompt(task, arm):
    instruction = (task / "instruction.md").read_text(encoding="utf-8")
    lines = ["You are working in the current directory. Complete the task below.",
             "Do not look for grading scripts or reference solutions.", ""]
    if arm == "treatment":
        lines += ["A skill folder is available at .skill/. Read .skill/SKILL.md first and use it if it helps.", ""]
    lines += ["--- TASK ---", instruction]
    return "\n".join(lines)


def agent_command(agent, agent_cmd, workspace, prompt_file):
    if agent_cmd:
        mapping = {"workspace": str(workspace), "prompt_file": str(prompt_file)}
        return ["bash", "-c", agent_cmd.replace("{workspace}", shlex.quote(str(workspace)))
                .replace("{prompt_file}", shlex.quote(str(prompt_file)))]
    if agent == "codex":
        return ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "-s", "workspace-write",
                "-C", str(workspace), "-"]
    if agent == "claude":
        return ["claude", "-p", "--permission-mode", "acceptEdits", "--allowedTools", "Bash,Read,Write,Edit,Glob,Grep"]
    raise ValueError("unknown agent: %s" % agent)


def check_snapshot_links(workspace):
    """Only portable links within this tree may survive a workspace copy."""
    root = workspace.resolve()
    if workspace.is_symlink():
        raise ValueError("workspace root is a symbolic link")
    for path in workspace.rglob("*"):
        if not path.is_symlink():
            continue
        try:
            if not Path(os.readlink(path)).is_absolute() and path.resolve(strict=True).is_relative_to(root):
                continue
        except (OSError, RuntimeError):
            pass
        raise ValueError("unsafe snapshot link: %s" % path.relative_to(workspace))


def save_snapshot(workspace, target):
    # Copy links themselves. Check the isolated copy before replacing any old result.
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / "snapshot"
        shutil.copytree(workspace, staged, symlinks=True)
        check_snapshot_links(staged)
        if target.exists():
            shutil.rmtree(target)
        staged.rename(target)


def run_arm(task, skill_dir, arm, agent, agent_cmd, timeout, keep_root):
    with tempfile.TemporaryDirectory(prefix="skill-eval-run-") as tmp:
        workspace = fresh_workspace(task, tmp, arm)
        if arm == "treatment":
            copy_skill(skill_dir, workspace / ".skill")
        prompt = build_prompt(task, arm)
        prompt_file = Path(tmp) / "prompt.md"
        prompt_file.write_text(prompt, encoding="utf-8")
        command = agent_command(agent, agent_cmd, workspace, prompt_file)
        started = time.time()
        code, out, err, timed_out = run_process(command, workspace, dict(os.environ), timeout, stdin_text=prompt)
        elapsed = round(time.time() - started, 1)
        if keep_root:
            check_snapshot_links(workspace)
        graded = grade(task, workspace, 120)
        record = {"arm": arm, "agent_exit_code": code, "agent_timed_out": timed_out, "seconds": elapsed,
                  **{k: graded[k] for k in ("score", "metrics", "score_scope", "manual_review", "prose_verified")},
                  "agent_output_tail": (out.strip().splitlines() + err.strip().splitlines())[-8:]}
        if keep_root:
            target = Path(keep_root) / task.parent.parent.name / task.name / arm
            save_snapshot(workspace, target)
            (target.parent / (arm + ".agent-output.txt")).write_text(out + "\n--- stderr ---\n" + err, encoding="utf-8")
            record["saved_to"] = str(target)
        return record


def ab_task(skill, task, agent, agent_cmd, timeout, keep_root):
    skill_dir = task.parents[1]
    control = run_arm(task, skill_dir, "control", agent, agent_cmd, timeout, keep_root)
    treatment = run_arm(task, skill_dir, "treatment", agent, agent_cmd, timeout, keep_root)
    names = sorted(set(control["metrics"]) | set(treatment["metrics"]))
    lift = {}
    for name in names:
        c = control["metrics"].get(name)
        t = treatment["metrics"].get(name)
        lift[name] = None if c is None or t is None else round(t - c, 4)
    c_score, t_score = control["score"], treatment["score"]
    return {"skill": skill, "task": task.name, "control": control, "treatment": treatment,
            "score_lift": None if c_score is None or t_score is None else round(t_score - c_score, 4),
            "metric_lift": lift, "rubric": str((task / "tests" / "rubric.md").relative_to(ROOT))
            if str(task).startswith(str(ROOT)) else str(task / "tests" / "rubric.md")}


def fmt(value):
    return "n/a" if value is None else ("%.4f" % value)


def print_sanity(results):
    print("Automatic checks only. Manual review of prose against each rubric is required.\n")
    print("| Skill | Task | Structure | No-op score | Oracle score | Passed |")
    print("|---|---|---|---|---|---|")
    for item in results:
        r = item["result"]
        noop = r["noop"]["score"] if r["noop"] else None
        oracle = r["oracle"]["score"] if r["oracle"] else None
        structure = "ok" if not r["structure"] else "; ".join(r["structure"])
        print("| %s | %s | %s | %s | %s | %s |" % (item["skill"], item["task"], structure, fmt(noop), fmt(oracle),
                                                 "yes" if r["passed"] else "no"))


def print_ab(results):
    print("Automatic checks only. Manual review of prose against each rubric is required.\n")
    for item in results:
        print("### %s / %s" % (item["skill"], item["task"]))
        print()
        print("| Arm | Score | Agent exit | Timed out | Seconds |")
        print("|---|---|---|---|---|")
        for arm in ("control", "treatment"):
            rec = item[arm]
            print("| %s | %s | %s | %s | %s |" % (arm, fmt(rec["score"]), rec["agent_exit_code"],
                                                 "yes" if rec["agent_timed_out"] else "no", rec["seconds"]))
        print("| lift | %s | | | |" % fmt(item["score_lift"]))
        print()
        print("| Metric | Control | Treatment | Lift |")
        print("|---|---|---|---|")
        for name in sorted(item["metric_lift"]):
            print("| %s | %s | %s | %s |" % (name, fmt(item["control"]["metrics"].get(name)),
                                             fmt(item["treatment"]["metrics"].get(name)), fmt(item["metric_lift"][name])))
        print()
        print("Rubric: %s" % item["rubric"])
        print()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", choices=("sanity", "ab"), default="sanity")
    parser.add_argument("--skill", help="only tasks under skills/<name>/evals/")
    parser.add_argument("--task", help="only the task with this folder name")
    parser.add_argument("--root", default=str(ROOT), help="repository root")
    parser.add_argument("--agent", choices=("codex", "claude"), help="agent for --mode ab")
    parser.add_argument("--agent-cmd", help="custom agent command; {workspace} and {prompt_file} are substituted; the prompt is also on stdin")
    parser.add_argument("--timeout", type=int, default=None, help="seconds per script (sanity, default 120) or per agent run (ab, default 180)")
    parser.add_argument("--keep", help="folder to save the workspaces and agent output")
    parser.add_argument("--json", help="write the full result as JSON to this file")
    args = parser.parse_args(argv)

    tasks = discover(Path(args.root), args.skill)
    if args.task:
        tasks = [t for t in tasks if t[1] == args.task]
    if not tasks:
        print("No eval tasks found.")
        return 1
    if args.mode == "sanity":
        timeout = args.timeout or 120
        results = [{"skill": s, "task": n, "result": sanity_task(t, timeout, None)} for s, n, t in tasks]
        print_sanity(results)
        ok = all(item["result"]["passed"] for item in results)
        print()
        print("%d task(s); %d passed the sanity gate (no-op == 0.0, oracle == 1.0)." %
              (len(results), sum(1 for item in results if item["result"]["passed"])))
    else:
        if not args.agent and not args.agent_cmd:
            parser.error("--mode ab needs --agent or --agent-cmd")
        timeout = args.timeout or 180
        results = [ab_task(s, t, args.agent, args.agent_cmd, timeout, args.keep) for s, n, t in tasks]
        print_ab(results)
        ok = all(item["control"]["score"] is not None and item["treatment"]["score"] is not None for item in results)
    if args.json:
        Path(args.json).write_text(json.dumps({"mode": args.mode, "results": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
