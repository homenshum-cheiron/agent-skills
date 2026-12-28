"""Verify the evidence before each stage of the documented two-reviewer lane."""
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from typing import NamedTuple, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from progress import CHANGED_RESULT, classify, linked, timestamp, unique


def required_bytes(path):
    if linked(path) or not path.is_file():
        raise OSError("missing or linked " + path.name)
    return path.read_bytes()


def required(path):
    return required_bytes(path).decode("utf-8")


DISPROVED = "Finding disproved"
REPAIRED = "Environment repaired"


def no_result(attempt):
    # An interrupted recorder can still preserve a real failing exit.
    return ((attempt.get("launch_failed") is True and attempt["exit"] in (126, 127))
            or (attempt["incomplete"] and attempt["exit"] in (None, 0)))


def abstains(value, *, recommendation=True):
    """Reject explicit non-answers, without grading the reasoning."""
    text = " ".join(value.lower().replace("’", "'").split())
    if (not re.search(r"\w", text)
            or re.fullmatch(r"\W*(?:unknown|none|tbd|n/a|pending|inconclusive|blocked|abstain|<.*>)\W*", text)
            or re.search(r"\b(?:cannot|can't|unable to) (?:diagnose|recommend|identify|determine)\b", text)):
        return True
    if not recommendation:
        return False
    subject = r"(?:(?:i|we)(?: am| are| have)? |i'm |we're |this is )?"
    missing = r"(?:not enough|insufficient) (?:data|evidence|information|context)"
    refusal = (r"(?:cannot|can't|can not|unable to|won't|decline to|do not|don't) "
               r"(?:diagnose|recommend|identify|determine|choose|decide|propose|know|proceed|"
               r"(?:have|give|make|offer|provide) (?:a |any )?(?:plan|recommendation))")
    return bool(re.match(rf"\W*{subject}(?:blocked|inconclusive|abstain(?:ing)?|undecided|not sure|unsure|"
                         rf"no (?:usable |clear |actionable )?(?:plan|recommendation|answer|decision)|{missing})\b", text)
                or re.search(rf"\b{refusal}\b", text))


def initial_plan(text):
    """Check the recommendation, not later caveats or alternatives."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for index, line in enumerate(lines):
        if line.startswith("#") and index + 1 < len(lines) and abstains(lines[index + 1]):
            break
        line = line.translate(str.maketrans("", "", "*`")).strip()
        line = re.sub(r"^[#>+ -]*(?:1[.)] +)?", "", line).strip()
        line = re.sub(r"^(?:(?:my|our) )?(?:top |initial )?(?:recommendation|plan)\b(?: is\b)?\s*[:.\-–—]*\s*",
                      "", line, flags=re.I)
        if not line:
            continue
        if (abstains(line) or re.match(r"(?:2[.)]|evidence\b|status:|\{|\[)", line, re.I)
                or not re.search(r"[^\W\d_]", line) or len(re.findall(r"\w+", line)) < 2):
            break
        return
    raise ValueError("missing or inconclusive initial recommendation")


def check_plan(text, revision, cases):
    plan = json.loads(text, object_pairs_hook=unique)
    if not isinstance(plan, dict) or plan.get("revision") != revision or set(plan) - {"revision", "failures", "notes"}:
        raise ValueError("wrong revision or fields")
    answers = plan.get("failures")
    if not isinstance(answers, dict) or answers.keys() != set(cases):
        raise ValueError("expected one diagnosis per failure line and file")
    for key, answer in answers.items():
        if not isinstance(answer, dict) or set(answer) != {"case", "cause", "fix"}:
            raise ValueError("each diagnosis needs a case, cause and fix")
        for field, value in answer.items():
            if not isinstance(value, str) or abstains(value, recommendation=field == "fix"):
                raise ValueError("missing or inconclusive diagnosis")
        if answer["fix"] in (DISPROVED, REPAIRED) and answer["fix"] != cases[key]:
            raise ValueError("a check failure or finding needs its own kind of diagnosis")
    return bool(answers) and all(answer["fix"] == cases[key] for key, answer in answers.items())


ENGINES = ("astra", "fable")


def digest(*values):
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def append(path, line):
    if linked(path):
        raise OSError("linked record " + path.name)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def checked_stage(lane, stage, result=None):
    """Preserve a verified digest mismatch before callers handle other unknown states."""
    state, reason, record = classify(lane, stage)
    name = result or stage + ".md"
    # A failed run can supply its own reason. Only trust the classifier's mismatch.
    if state == "unknown" and reason == CHANGED_RESULT and record.get("result") == name:
        raise OSError(CHANGED_RESULT + " " + name)
    return state, record


def completed_record(lane, stage, result=None):
    name = result or stage + ".md"
    state, record = checked_stage(lane, stage, name)
    if state != "completed" or record.get("result") != name:
        raise OSError("missing completed stage for " + name)
    text = required(lane / name)
    # Verify the exact text we consume even if the file changed after classification.
    if record.get("sha256") != hashlib.sha256(text.encode()).hexdigest():
        raise OSError(CHANGED_RESULT + " " + name)
    return text, record


def completed(lane, stage, result=None):
    return completed_record(lane, stage, result)[0]


def tag(number):
    return "" if number == 1 else "-%d" % number


def verdict(text, revision):
    text = text.translate(str.maketrans("", "", "*`\r"))
    if len(re.findall(r"verdict *:", text, re.I)) == 1:
        first = next((line for line in text.splitlines() if line.strip()), "")
        for answer in ("accept", "revise"):
            if first.rstrip(" .") == "Revision: %s. Verdict: %s" % (revision, answer):
                return answer
    return "unclear"


def rejection(revision, name, text):
    return "%s: %s requested changes %s" % (revision, name, digest(text))


HASH = r"[0-9a-f]{40}(?:[0-9a-f]{24})?"
RAW = r"check-([a-zA-Z0-9_-]+)\.[a-zA-Z0-9]+"
LOG = r"checks(-execute)?(?:-([1-9][0-9]*))?(?:-[a-z-]+)?\.txt"
HEADER = re.compile(rb"check [\w-]+ \((check-[\w-]+\.\w+)\)\n")


def saved_revision(path):
    value = required(path)
    if not re.fullmatch(HASH + r"\n", value):
        raise OSError("invalid revision in " + path.name)
    return value[:-1]


def blob(data, revision):
    """Match git hash-object --no-filters for either repository format."""
    algorithm = "sha256" if len(revision) == 64 else "sha1"
    return hashlib.new(algorithm, b"blob %d\0" % len(data) + data).hexdigest()


class Check(NamedTuple):
    log: str
    checked: str
    code: Optional[str]
    executor: bool
    key: Optional[str]
    incomplete: bool
    command: Optional[str]
    launch_failed: bool


def parse_check(text, raw, incomplete=False):
    rows = text.splitlines()
    header = rows and re.fullmatch(rf"({HASH}): ({RAW}) ({LOG})(?: ({HASH}))?", rows[0])
    if not header or not text.endswith("\n") or (raw and header[2] != raw):
        raise OSError("damaged check record")
    checked, raw, _, log, executor, index, command = header.groups()
    if command and len(command) != len(checked):
        raise OSError("invalid command digest " + raw)
    launch_failed = False
    code = key = None
    if len(rows) != 1 or not incomplete:
        prefix = "%s: %s exited " % (checked, log)
        result = re.fullmatch(re.escape(prefix) + r"(0|[1-9][0-9]{0,2}) " + re.escape("(" + raw + ")") + r"( launch-failed)?",
                              rows[1] if len(rows) > 1 else "")
        if not result or int(result[1]) > 255 or len(rows) > 3 or (result[1] == "0" and len(rows) > 2):
            raise OSError("damaged check exit " + raw)
        code = result[1]
        launch_failed = bool(result[2])
        if launch_failed and (code not in ("126", "127") or not command):
            raise OSError("invalid launch failure " + raw)
        key = rows[2] if len(rows) == 3 else None
        if key == "":
            raise OSError("empty failure key " + raw)
    return int(index or 1), raw, Check(log, checked, code, bool(executor), key, incomplete, command, launch_failed)


def block(raw, checked, code, output, launch_failed=False):
    name = re.fullmatch(RAW, raw)[1]
    return (("check %s (%s)\n" % (name, raw)).encode() + output
            + (b"launch-failed\n" if launch_failed else b"")
            + ("exit code %s for revision %s\n" % (code, checked)).encode())


def failure_key(raw, checked, code, output):
    name = re.fullmatch(RAW, raw)[1]
    return rf"\| {checked} {name} {code} {HASH} \| {blob(output, checked)}"


def materialize(path, data, *, extend=False):
    """One recorder owns the lane. A retry can see only the old or new view."""
    if path.exists() or path.is_symlink():
        old = required_bytes(path)
        if old == data or (extend and old.endswith(data)):
            return old
        if not extend:
            raise OSError("conflicting " + path.name)
        data = old + data
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)
    return data


def check_reservation(lane, raw, log, command):
    """Check the pre-dispatch command against the open batch, even on replay."""
    running = lane / (log + ".running")
    if not command and not running.exists() and not running.is_symlink():
        return  # Older receipts may have no batch at all.
    text = required(running)
    rows = [row for row in text.splitlines() if row.split()[:1] == [raw]]
    if not command and not rows:
        return  # Old markers can be empty. Never borrow a modern digest.
    expected = raw + " " + command if command else raw
    if not text.endswith("\n") or rows != [expected]:
        raise OSError("missing or conflicting command reservation " + raw)


def pending_failure(lane, number, saved, log, data, prefix, pattern, raw):
    """An older launcher could publish a failure before pinning or saving its key."""
    if not saved:
        return ""
    rows = saved.splitlines()
    last = rows[-1]
    match = re.fullmatch(re.escape(prefix) + "(" + pattern + ")(?: " + re.escape("(" + raw + ")") + ")?", last)
    if not match or not required_bytes(lane / log).endswith(data):
        return ""
    if last.endswith("(%s)" % raw):
        return last
    # Legacy lines lack a raw filename. Do not borrow an identical earlier failure.
    count = rows.count(last)
    for other, record in check_records(lane, number, Counter()).items():
        source, revision, code, _, key, incomplete, _, _ = record
        if source != log or incomplete or prefix != "%s: %s exited %s " % (revision, source, code):
            continue
        if key == match[1] or (not key and re.fullmatch(failure_key(other, revision, code, required_bytes(lane / other)), match[1])):
            count -= 1
    return last if count == 1 else ""


def publish_check(lane, number, expected):
    """Replay the pending receipt before renaming it. Only a live recorder can certify success."""
    failures = lane / ("failures-%d.txt" % number)
    pending = failures.with_suffix(".txt.pending")
    text = required(pending)
    index, raw, record = parse_check(text, expected, not expected)
    log, checked, code, executor, key, incomplete, _, launch_failed = record
    output = required_bytes(lane / raw)
    diff = required_bytes(lane / (raw + ".diff"))
    if index != number or blob(diff, checked) != checked:
        raise OSError("wrong round or input for " + raw)

    def ensure_available():
        for suffix in (".receipt", ".incomplete", ".batch", ".unstarted"):
            path = lane / (raw + suffix)
            if path.exists() or path.is_symlink():
                raise OSError("already recorded " + raw)

    ensure_available()
    check_reservation(lane, raw, record.log, record.command)
    # Both add_row writes use a temporary file. Replay exactly one complete
    # next row. Preserve the pending evidence on a torn or conflicting write.
    for suffix in (".exit", ".key"):
        staged = lane / (raw + suffix)
        if not staged.exists() and not staged.is_symlink():
            continue
        saved = required(staged)
        if expected or not saved.startswith(text) or saved[len(text):].count("\n") != 1:
            raise OSError("conflicting staged record " + raw)
        _, _, result = parse_check(saved, raw)
        if suffix == ".exit":
            if code is not None or result.key or (lane / (raw + ".key")).exists():
                raise OSError("damaged staged exit " + raw)
        elif not code or not result.key or not re.fullmatch(failure_key(raw, checked, code, output), result.key):
            raise OSError("damaged staged key " + raw)
        staged.replace(pending)
        return publish_check(lane, number, expected)
    views = {pending: text.encode(), lane / raw: output, lane / (raw + ".diff"): diff}
    saved = required(failures) if failures.exists() or failures.is_symlink() else ""
    if "Reviews complete\n" in saved or (saved and not saved.endswith("\n")):
        raise OSError("closed or damaged failure log")
    pin = lane / ("review-%d.revision" % number)
    if pin.exists() or pin.is_symlink():
        if saved_revision(pin) != checked:
            raise OSError("wrong revision for " + raw)
        views[pin] = (checked + "\n").encode()
    entry = ""
    if code is not None:
        data = block(raw, checked, code, output, launch_failed)
        if code != "0":
            prefix = "%s: %s exited %s " % (checked, log, code)
            if launch_failed:
                prefix += "launch-failed "
            pattern = failure_key(raw, checked, code, output)
            if key and not re.fullmatch(pattern, key):
                raise OSError("changed failure key " + raw)
            if not expected:
                last = pending_failure(lane, number, saved, log, data, prefix, pattern, raw)
                if last:
                    previous = last[len(prefix):].removesuffix(" (%s)" % raw)
                    if key and previous != key:
                        raise OSError("conflicting failure key")
                    key = previous
                    entry = last + "\n"
            if expected and not key:
                raise OSError("missing diagnostic key")
            if key:
                marker = reproduction_marker(lane, number, checked, code, key) if executor and not launch_failed else None
                if marker and not entry:
                    data += marker
                else:
                    incomplete = False
                    entry = entry or "%s%s (%s)\n" % (prefix, key, raw)
                    if executor:
                        snapshot = lane / ("failed-%d.diff" % number)
                        views[snapshot] = materialize(snapshot, diff)
                        views[pin] = materialize(pin, (checked + "\n").encode())
        views[lane / log] = materialize(lane / log, data, extend=True)
    if incomplete:
        entry = "\n".join(text.splitlines()[:2]) + "\nIncomplete recording. Inspect %s and %s.diff before repair.\n" % (raw, raw)
    if entry:
        views[failures] = materialize(failures, entry.encode(), extend=True)
    # Check all published views as well as their inputs before releasing the reservation.
    if any(required_bytes(path) != expected_bytes for path, expected_bytes in views.items()):
        raise OSError("changed check evidence " + raw)
    ensure_available()
    pending.rename(lane / (raw + (".incomplete" if incomplete else ".receipt")))


def check_records(lane, number, lines, view=None):
    """Index completed and interrupted checks by their unique raw file names."""
    records = {}
    seen = set()
    for path in lane.glob("check-*.*"):
        if path.suffix == ".batch" and not path.with_suffix(".receipt").is_file():
            raise OSError("missing last receipt for " + path.name)
        if path.suffix not in (".receipt", ".incomplete"):
            continue
        text = required(path)
        incomplete = path.suffix == ".incomplete"
        index, raw, record = parse_check(text, path.stem, incomplete)
        checked = record.checked
        # Receipt names are unique across the lane, not just within a round.
        if raw in seen:
            raise OSError("conflicting receipts for " + raw)
        seen.add(raw)
        refused = lane / (raw + ".unstarted")
        if refused.exists() or refused.is_symlink():
            raise OSError("receipt for unstarted check " + raw)
        if any((lane / (raw + suffix)).exists() or (lane / (raw + suffix)).is_symlink()
               for suffix in (".exit", ".key")):
            raise OSError("staged evidence beside receipt " + raw)
        if index != number:
            if view and index < number and record.log in view.reviewed_logs:
                view.required.add((re.fullmatch(RAW, raw)[1], record.command))
            if view and index < number and checked == view.revision:
                view.earlier.add(index)
            continue
        if blob(required_bytes(lane / (raw + ".diff")), checked) != checked:
            raise OSError("changed check input " + raw)
        if incomplete:
            required_bytes(lane / raw)
            for row in text.splitlines()[:2]:
                lines[row] -= 1
            lines["Incomplete recording. Inspect %s and %s.diff before repair." % (raw, raw)] -= 1
        if incomplete or record.launch_failed:
            check_reservation(lane, raw, record.log, record.command)
        records[raw] = record
    return records


def reproduction_marker(lane, number, checked, code, key):
    """Only the previous round's diagnosed case can exempt a pre-edit failure."""
    if number <= 1 or checked != saved_revision(lane / ("start-%d.revision" % number)):
        return None
    prior = required(lane / ("failures-%d.txt" % (number - 1)))
    # A tool that never started cannot be a reproduced test failure.
    failures = [line for line in prior.splitlines() if " exited " + code + " | " in line]
    if "\nDiagnoses: " not in prior or not any(key.rsplit(" ", 1)[0] in line for line in failures):
        return None
    label = "reproduced" if any(key in line for line in failures) else "reproduced, output differs"
    return ("%s %s\n" % (label, key)).encode()


def review_log(suffix):
    # A first-round TRY=execute must not reuse the executor's own log.
    return "checks-1-execute.txt" if suffix == "-execute" else "checks%s.txt" % suffix


class ReviewChecks:
    """Collect only check data. Failure logs and engine records can expose peer verdicts."""

    def __init__(self, revision):
        self.revision = revision
        self.earlier = set()
        self.attempts = []
        self.reviewed_logs = set()
        self.required = set()
        self.by_log = {}

    def add(self, raw, record, output):
        log, checked, code, _, _, incomplete, command, launch_failed = record
        check = re.fullmatch(RAW, raw)[1]
        self.by_log.setdefault(log, []).append((check, command))
        if checked != self.revision:
            return
        entry = {"log": log, "raw": raw, "check": check,
                 "exit": int(code) if code is not None else None, "incomplete": incomplete}
        if command:
            entry.update(command_digest=command, launch_failed=launch_failed)
        try:
            entry["output"] = output.decode("utf-8")
        except UnicodeDecodeError:
            entry["output_base64"] = base64.b64encode(output).decode("ascii")
        self.attempts.append(entry)


def batch_commands(path, batch):
    """Read ordered command digests. Older markers held only names or no text."""
    text = required(path)
    if not text or text == "".join(raw + "\n" for raw, _, _ in batch):
        return [None] * len(batch)
    rows = text.splitlines()
    if len(rows) != len(batch) or not text.endswith("\n"):
        raise OSError("damaged batch " + path.name)
    commands = []
    for row, (raw, _, _) in zip(rows, batch):
        match = re.fullmatch(re.escape(raw) + " (" + HASH + ")", row)
        if not match:
            raise OSError("damaged batch " + path.name)
        commands.append(match[1])
    return commands


def check_evidence(lane, number, failures, suffix=None, view=None):
    """Match each exit to its log and count each failure once, even on a clean retry."""
    pin = lane / ("review-%d.revision" % number)
    revision = saved_revision(pin) if pin.exists() or pin.is_symlink() else None
    if suffix is not None and revision is None:
        raise OSError("invalid review revision")
    if failures and not failures.endswith("\n"):
        raise OSError("truncated failure log")
    pending = lane / ("failures-%d.txt.pending" % number)
    if pending.exists() or pending.is_symlink():
        raise OSError("unfinished check recording")
    lines = Counter(line for line in failures.splitlines() if " requested changes " not in line)
    records = check_records(lane, number, lines, view)
    snapshot = lane / ("failed-%d.diff" % number)
    frozen = False
    batches = {}
    # An interruption can precede the log block. Check its input here even
    # when there is no exit to match below. It counts as a frozen failure.
    failed = set()
    for record in records.values():
        if record.incomplete:
            if revision is not None and record.checked != revision:
                raise OSError("interrupted check belongs to another revision")
            if record.executor:
                failed.add(record.log)
    current = review_log(suffix) if suffix is not None else None
    # Keep each log in command order and put the current coordinator batch last.
    logs = sorted(lane.glob("checks*.txt"), key=lambda p: (p.name == current, not p.name.startswith("checks-execute"), p.name))
    for path in logs:
        log = re.fullmatch(LOG, path.name)
        if not log or int(log[2] or 1) != number:
            continue
        data = required_bytes(path)
        # A published log always has a whole block, even for empty output.
        if not data and any(r.log == path.name and r.code is not None for r in records.values()):
            raise OSError("empty check log and saved exits disagree")
        offset, raw = 0, None
        batch = []
        while offset < len(data):
            header = HEADER.match(data, offset)
            if not header or header[1].decode() not in records:
                raise OSError("missing receipt or damaged log " + path.name)
            raw = header[1].decode()
            record = records.pop(raw)
            source, checked, code, executor, saved_key, incomplete, command, launch_failed = record
            if source != path.name or (not executor and revision != checked):
                raise OSError("wrong check log or revision " + raw)
            # Command output can be binary or contain apparent headers and exits.
            output = required_bytes(lane / raw)
            chunk = block(raw, checked, code, output, launch_failed)
            if code is None or not data.startswith(chunk, offset):
                raise OSError("check log conflicts with receipt " + raw)
            if view:
                view.add(raw, record, output)
            offset += len(chunk)
            batch.append((raw, checked, code, command))
            end = lane / (raw + ".batch")
            if end.exists() or end.is_symlink():
                if incomplete:
                    raise OSError("damaged batch " + raw)
                commands = batch_commands(end, [item[:3] for item in batch])
                if [item[3] for item in batch] != commands:
                    raise OSError("batch conflicts with command receipt " + raw)
                batches[source] = [(*item[:3], cmd) for item, cmd in zip(batch, commands)]
                batch = []
            if code == "0" or (incomplete and not saved_key):
                continue
            key = failure_key(raw, checked, code, output)
            if saved_key:
                if not re.fullmatch(key, saved_key):
                    raise OSError("changed failure key " + raw)
                key = re.escape(saved_key)
            if executor and not launch_failed and data.startswith(b"reproduced", offset):
                marker = re.compile(rb"reproduced(?:, output differs)? (" + key.encode() + rb")\n").match(data, offset)
                if not marker or reproduction_marker(lane, number, checked, code, marker[1].decode()) != marker[0]:
                    raise OSError("unverified reproduction")
                offset = marker.end()
                continue
            prefix = "%s: %s exited %s " % (checked, source, code)
            if launch_failed:
                prefix += "launch-failed "
            failure = re.escape(prefix) + key + r"(?: " + re.escape("(" + raw + ")") + r")?"
            match = next((line for line in lines if lines[line] > 0 and re.fullmatch(failure, line)), None)
            if not match or checked != revision:
                raise OSError("missing or changed failure for " + raw)
            lines[match] -= 1
            if executor:
                frozen = True
                failed.add(source)
        if batch:
            batches.pop(path.name, None)
            if (lane / (path.name + ".running")).exists():
                for item, _, _, command in batch:
                    check_reservation(lane, item, path.name, command)
        if path.name == current and raw:
            running = lane / (current + ".running")
            if running.exists() or running.is_symlink() or current not in batches:
                raise OSError("unfinished review checks")
            current = None
    # Legacy interruptions may precede the log block, even with a saved
    # exit. They still need the raw bytes, input and failure entries above.
    missing = any(not r.incomplete or r.key or (r.command and r.code is not None) for r in records.values())
    if current or missing or any(lines.values()):
        raise OSError("check logs, receipts and failures disagree")
    if view:
        for raw, record in sorted(records.items()):
            view.add(raw, record, required_bytes(lane / raw))
    if frozen or snapshot.exists() or snapshot.is_symlink():
        if not frozen or blob(required_bytes(snapshot), revision) != revision:
            raise OSError("missing or conflicting failure snapshot")
    if suffix is not None and blob(required_bytes(lane / ("change%s.diff" % suffix)), revision) != revision:
        raise OSError("changed review diff")
    return batches, failed


def revision_checks(lane, number, revision, failures, suffix=None, *, cleared=None, entry="review"):
    """Apply the same acceptance rule before pinning, at review and on resume."""
    baseline = saved_revision(lane / ("start-%d.revision" % number))
    if failures and not failures.startswith(revision + ": "):
        raise OSError("restore the failed revision before review")
    view = ReviewChecks(revision)
    # Each prior receipt verified the sealed coordinator batch. Its check
    # identities survive a change of revision, but its output stays private.
    for earlier in range(1, number):
        seal = required(lane / ("failures-%d.txt" % earlier)).partition("Reviews complete\n")[2]
        view.reviewed_logs.add(review_log(review_suffix(seal.splitlines())))
        # Include matching pins even if the corresponding receipt is missing.
        if saved_revision(lane / ("review-%d.revision" % earlier)) == revision:
            view.earlier.add(earlier)
    evidence = check_evidence(lane, number, failures, suffix, view)
    cleared = cleared or {}
    recovered = {}
    current = view.attempts
    view.attempts = []
    for earlier in sorted(view.earlier):
        history, _, seal = required(lane / ("failures-%d.txt" % earlier)).partition("Reviews complete\n")
        batches, _ = check_evidence(lane, earlier, history, view=view)
        if cleared.get(earlier) == REPAIRED:
            # The reviewed batch also binds the other required commands.
            # It can never supply a missing original digest.
            reviewed_log = review_log(review_suffix(seal.splitlines()))
            if reviewed_log not in batches:
                raise OSError("missing reviewed batch")
            recovered[earlier] = batches[reviewed_log]
    view.attempts.extend(current)
    # A fresh failure still needs both reviews and diagnoses. Only a round
    # with no failure record could otherwise turn a retry into acceptance.
    rechecks = []
    if not failures:
        for attempt in view.attempts:
            if not attempt["incomplete"] and attempt["exit"] == 0:
                continue
            prior = int(re.fullmatch(LOG, attempt["log"])[2] or 1)
            if not no_result(attempt) or prior not in recovered:
                raise ExecutorChecksError("checks previously failed or interrupted on this revision without a verified recovery")
            rechecks.append(attempt)
    # A retry that omitted or replaced a required check cannot add its
    # substitute to the contract. A complete attempt can add new checks.
    for writer in required(lane / ("attempts-%d.txt" % number)).splitlines():
        if not writer.startswith("execute"):
            continue
        recorded = view.by_log.get("checks-" + writer + ".txt", ())
        if view.required.issubset(recorded):
            original = {}
            for check, command in recorded:
                original.setdefault(check, command)
            view.required.update(original.items())
    # Even a failed attempt without a batch or executor report binds
    # the other checks in its log. Legacy interruptions may lack a digest.
    for attempt in current:
        if attempt["incomplete"] or attempt["exit"] != 0:
            view.required.update(view.by_log[attempt["log"]])
    name = verify_execution(lane, number, suffix, evidence, revision, rechecks, recovered.values(),
                            contract=view.required)
    reason = cleared.get(number - 1)
    unchanged = reason == REPAIRED or (reason == DISPROVED and entry == "review")
    # An unavailable tool before the first edit cannot turn a no-op into a repair.
    no_edit = rechecks and revision == saved_revision(lane / "start-1.revision")
    if not failures and (no_edit or (revision == baseline and not unchanged)):
        raise ExecutorChecksError("the executor changed nothing in the worktree; read " + name + " and any BLOCKED line in STATUS.md")
    return name, view.attempts


def review_input(lane, number, failures, suffix, *, create=False, cleared=None):
    """Rebuild the reviewers' exact input at finish, close and diagnosis."""
    revision = saved_revision(lane / ("review-%d.revision" % number))
    name, attempts = revision_checks(lane, number, revision, failures, suffix, cleared=cleared)
    data = (json.dumps({"revision": revision, "attempts": attempts}, indent=2) + "\n").encode()
    path = lane / ("review-checks%s.json" % suffix)
    if create:
        materialize(path, data)
    elif required_bytes(path) != data:
        raise OSError("changed " + path.name)
    return name, hashlib.sha256(data).hexdigest(), attempts


def verify_attempt(lane, stage, result=None):
    """A recorded attempt either published its own result or failed."""
    name = result or stage + ".md"
    state, record = checked_stage(lane, stage, name)
    if state == "completed":
        completed(lane, stage, name)
    elif (state != "failed" or record.get("status") != "failed"
          or record.get("result", name) != name):
        raise OSError("damaged stage record " + stage + ".run.json")


def recover(lane, number, revision, failures, *, sealed=False):
    """Recover interrupted rejections. Legacy answers can block, never authorize."""
    pattern = r"final-(?:astra|fable)" + tag(number) + r"(?:-[a-z-]+)?"
    saved = set()
    for path in lane.glob("final-*"):
        stage = path.name.split(".")[0]
        if not re.fullmatch(pattern, stage):
            continue
        if path.name == stage + ".run.json":
            verify_attempt(lane, stage)
        elif path.name == stage + ".md":
            text = required(path)
            if verdict(text, revision) == "revise":
                saved.add(rejection(revision, path.name, text))
    entries = [line for line in failures.splitlines() if " requested changes" in line]
    known = set(entries)
    if len(known) != len(entries) or not known <= saved or (sealed and known != saved):
        raise OSError("missing or changed rejection")
    for line in sorted(saved - known):
        append(lane / ("failures-%d.txt" % number), line)


def review_suffix(rows):
    if not rows or not rows[0].startswith("Reviews: final-astra"):
        raise OSError("finish both reviews of this round first")
    return rows[0].split()[1][len("final-astra"):-3]


def reviewed(lane, number, suffix=None):
    """Seal the completed pair and all earlier rejections before either planner starts."""
    revision = saved_revision(lane / ("review-%d.revision" % number))
    path = lane / ("failures-%d.txt" % number)
    failures, complete, tail = required(path).partition("Reviews complete\n")
    # A rejection recovered after sealing invalidates the old pair. Do not
    # silently append to a round whose diagnoses might already have started.
    recover(lane, number, revision, failures, sealed=True)
    rows = tail.splitlines()
    if suffix is None:
        suffix = review_suffix(rows)
    if not re.fullmatch(tag(number) + r"(?:-[a-z]+)?", suffix):
        raise OSError("wrong review round")
    _, checks_digest, attempts = review_input(lane, number, failures, suffix)
    # The verified log can have two case lines for one interrupted receipt:
    # its raw name and a saved exit. Both must agree with the actual result.
    missing = {a["raw"] for a in attempts if no_result(a)}
    cases, evidence = {}, {}
    for index, line in enumerate(failures.splitlines(), 1):
        if line.startswith("Incomplete recording. Inspect "):
            continue
        if not line.startswith(revision + ": ") or len(line.split()) < 3:
            raise OSError("failure does not match the reviewed revision")
        name = line.split()[1]
        case = "%d:%s" % (index, name)
        # Resolve both rows through the verified receipt. A legacy exit
        # without a raw filename cannot establish a launch failure.
        ref = re.search(rf"\(({RAW})\)(?: launch-failed)?$", line)
        cases[case] = REPAIRED if name in missing or (ref and ref[1] in missing) else None
        if name.startswith("final-"):
            if not re.fullmatch(r"final-(astra|fable)" + tag(number) + r"(?:-[a-z-]+)?\.md", name):
                raise OSError("invalid review reference")
            text = required(lane / name)
            if verdict(text, revision) != "revise" or line != rejection(revision, name, text):
                raise OSError("changed rejection " + name)
            evidence[name] = text
            cases[case] = DISPROVED
    if not cases:
        raise OSError("empty failure log")
    finished = []
    for engine in ENGINES:
        stage = "final-" + engine + suffix
        text, record = completed_record(lane, stage)
        finished.append(timestamp(record["finished"]))
        answer = verdict(text, revision)
        if answer == "unclear" or (answer == "revise" and stage + ".md" not in evidence):
            raise OSError("invalid completed review " + stage)
        evidence[stage + ".md"] = text
    seal = "Reviews: final-astra%s.md %s" % (suffix, digest(failures, evidence, checks_digest))
    if not complete:
        append(path, "Reviews complete\n" + seal)
    elif not rows or rows[0] != seal or any(not row.startswith("Diagnoses: ") for row in rows[1:]):
        raise OSError("completed review evidence changed")
    return revision, cases, seal, rows[1:], max(finished)


def repair_input(lane, number):
    """Every recorded attempt must follow both reviews of the same baseline."""
    revision, cases, seal, rows, finished = reviewed(lane, number - 1)
    if saved_revision(lane / ("start-%d.revision" % number)) != revision:
        raise OSError("repair baseline differs from reviewed revision")
    stages = {p.name.split(".")[0] for p in lane.glob("plan-*")
              if re.fullmatch(r"plan-(?:astra|fable)-%d(?:-[a-z-]+)?\.(?:started|run\.json)" % number, p.name)}
    for stage in stages:
        claim = required(lane / (stage + ".started"))
        if not claim.endswith("\n"):
            raise OSError("truncated start for " + stage)
        if timestamp(claim[:-1]) < finished:
            raise OSError("planning started before both reviews finished")
        record = lane / (stage + ".run.json")
        if record.exists() or record.is_symlink():
            verify_attempt(lane, stage)
    return revision, cases, seal, rows


def receipt(lane, number, suffix=None):
    """A later repair still depends on every earlier pair and review seal."""
    cleared = {}
    for current in range(1, number + 1):
        marker, reason = round_receipt(lane, current, suffix if current == number else None)
        if reason:
            cleared[current - 1] = reason
    return marker, cleared


def round_receipt(lane, number, suffix=None):
    """Use exactly the most recent planning attempt, including on a review-only resume."""
    baseline = saved_revision(lane / ("start-%d.revision" % number)) + "\n"
    attempts = required(lane / ("attempts-%d.txt" % number))
    history = attempts.splitlines()
    if not attempts.endswith("\n") or any(
            not re.fullmatch(r"(?:plan|execute)" + tag(number) + r"(?:-[a-z]+)?", row) for row in history):
        raise OSError("damaged attempt history")
    latest = next((row[4:] for row in reversed(history) if row.startswith("plan")), None)
    if latest is None or history.count("plan" + latest) != 1 or suffix not in (None, latest):
        raise OSError("missing planning attempt")
    path = lane / "plans-1.txt"
    if number > 1:
        revision, cases, seal, rows = repair_input(lane, number)
        path = lane / ("failures-%d.txt" % (number - 1))
    else:
        seal = required(lane / "start.commit")
        rows = required(path).splitlines() if path.exists() else []
    stages = ["plan-" + e + latest for e in ENGINES]
    texts = [completed(lane, stage) for stage in stages]
    # Validate both plans even when the first recommends an edit.
    if number == 1:
        for text in texts:
            initial_plan(text)
        agreements = []
    else:
        agreements = [check_plan(text, revision, cases) for text in texts]
    label = "Plans:" if number == 1 else "Diagnoses:"
    marker = " ".join([label, *(stage + ".md" for stage in stages), digest(baseline, seal, texts)])
    if suffix is not None:
        append(path, marker)
    elif not rows or rows[-1] != marker:
        raise OSError("saved plans or failure evidence changed")
    if agreements and all(agreements):
        return marker, REPAIRED if REPAIRED in cases.values() else DISPROVED
    return marker, None


def report_name(number, writer):
    """A review retry reads the execution attempt, never the review retry's suffix."""
    attempt = re.fullmatch("execute" + tag(number) + r"(-[a-z]+)?", writer)
    if not attempt:
        raise OSError("no execution attempt after planning")
    return "RESULT-%d%s.md" % (number, attempt[1] or "")


class ExecutorChecksError(OSError):
    """A new execution can supply the missing verification before the round freezes."""


def commands(batch):
    return [(re.fullmatch(RAW, raw)[1], command) for raw, _, _, command in batch]


def require_contract(batch, required, *, allow_legacy=False):
    """Legacy interruptions bind the name alone until a changed revision."""
    rerun = dict(commands(batch))
    if len(rerun) != len(batch):
        raise OSError("duplicate check in batch")
    for check, command in required:
        if not rerun.get(check) or (rerun[check] != command and not (allow_legacy and command is None)):
            raise ExecutorChecksError("checks previously failed or interrupted: repeat the original command for " + check)


def require_commands(batch, attempts):
    require_contract(batch, ((a["check"], a.get("command_digest")) for a in attempts))


def verify_execution(lane, number, suffix, evidence, revision, rechecks=(), reviewed_batches=(), contract=()):
    """Only failure evidence from this writer can replace its report and passing batch."""
    batches, failed = evidence
    writer = required(lane / ("attempts-%d.txt" % number)).splitlines()[-1]
    name = report_name(number, writer)
    log = "checks-" + writer + ".txt"
    coordinator = batches.get(review_log(suffix)) if suffix is not None else None
    if failed:
        if failed != {log}:
            raise OSError("failure belongs to another execution")
        # A check may have failed before the executor published a report.
        # Missing evidence is allowed here, contradictory evidence is not.
        record = lane / (writer + ".run.json")
        if record.exists() or record.is_symlink():
            verify_attempt(lane, writer, name)
        if coordinator is not None:
            require_contract(coordinator, contract, allow_legacy=True)
        return name
    completed(lane, writer, name)
    running = lane / (log + ".running")
    if running.exists() or running.is_symlink():
        raise OSError("unfinished executor checks")
    batch = batches.get(log)
    if not batch or any(checked != revision or code != "0" for _, checked, code, _ in batch):
        raise ExecutorChecksError("missing or stale executor checks for " + writer)

    require_commands(batch, rechecks)
    passed = commands(batch)
    if rechecks and any(commands(prior) != passed for prior in reviewed_batches):
        raise ExecutorChecksError("checks previously failed or interrupted: repeat the full reviewed batch")
    if any(not command for _, command in passed):
        raise ExecutorChecksError("missing executor command identity")
    if coordinator is not None and passed != commands(coordinator):
        raise OSError("executor and coordinator checked different commands")
    require_contract(batch, contract, allow_legacy=True)
    return name


def gate(lane, number, stage, suffix, measured=None, entry=None):
    if stage in ("record", "recover"):
        return publish_check(lane, number, suffix)
    attempts = lane / ("attempts-%d.txt" % number)
    path = lane / ("failures-%d.txt" % number)
    failures = required(path) if path.exists() or path.is_symlink() else ""
    pin = lane / ("review-%d.revision" % number)
    if "Reviews complete\n" in failures:
        raise OSError("round already reviewed")
    if stage in ("plan", "save", "execute"):
        check_evidence(lane, number, failures)
    if stage in ("plan", "execute") and (failures or pin.exists() or pin.is_symlink()):
        raise OSError("finish the reviews of the saved revision first")
    if stage == "plan":
        if number > 1:
            receipt(lane, number - 1)
            repair_input(lane, number)
        append(attempts, "plan" + suffix)
        return
    marker, cleared = receipt(lane, number, suffix if stage == "save" else None)
    if stage == "save":
        return
    if stage == "execute":
        name = report_name(number, "execute" + suffix)
        for ending in (".txt", ".txt.running"):
            log = lane / ("checks-execute" + suffix + ending)
            if log.exists() or log.is_symlink():
                raise OSError("use a fresh execution name, already reserved: " + log.name)
        if (lane / name).exists() or (lane / name).is_symlink():
            raise OSError("use a fresh execution name, already reserved: " + name)
        append(attempts, "execute" + suffix)
        print(name)
        print(marker)
        return
    # All public starts converge here before pinning, review and acceptance.
    # Only the first check can precede a pin. Later stages must still agree
    # with the live diff the launcher measured, including on a review retry.
    revision = measured
    if stage != "checks" or pin.exists() or pin.is_symlink():
        revision = saved_revision(pin)
        if measured is not None and revision != measured:
            raise OSError("restore the saved review revision")
    if stage == "checks":
        if not re.fullmatch(HASH, revision or ""):
            raise OSError("missing measured revision")
        revision_checks(lane, number, revision, failures, cleared=cleared, entry=entry)
        return
    if stage == "close":
        return reviewed(lane, number, suffix)
    if stage not in ("final", "finish", "report"):
        raise OSError("unknown stage")
    name, _, _ = review_input(lane, number, failures, suffix, create=stage == "final", cleared=cleared)
    recover(lane, number, revision, failures)
    if stage == "final":
        print(name)
        return
    answers = []
    for engine in ENGINES:
        name = "final-" + engine + suffix
        if checked_stage(lane, name)[0] != "completed":
            answers.append("unclear")
        else:
            answers.append(verdict(completed(lane, name), revision))
    if stage == "report":
        if failures or ((path.exists() or path.is_symlink()) and required(path)):
            raise OSError("unresolved failures or rejections")
        if answers != ["accept", "accept"]:
            raise OSError("both reviewers must accept this revision")
    print(*answers)


if __name__ == "__main__":
    try:
        gate(Path(sys.argv[1]), int(sys.argv[2]), *sys.argv[3:])
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        if isinstance(error, ExecutorChecksError):
            sys.exit(2)
        sys.exit(3 if isinstance(error, ValueError) else 1)
