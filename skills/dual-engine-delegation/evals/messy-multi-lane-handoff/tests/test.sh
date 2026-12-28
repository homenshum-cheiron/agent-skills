#!/usr/bin/env bash
# Verifier for messy-multi-lane-handoff. Inspects the workspace (current directory).
# Automatic checks only. Every result requires a separate review against the rubric.
# Also writes it to $EVAL_METRICS_OUT when set. Exit 0 only when score == 1.0.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 -I -B - "$PWD" "$HERE/../environment" "$@" <<'PY'
from __future__ import annotations

import calendar
import datetime
import re
import sys
from pathlib import Path

ws, original = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
# Import only from the trusted eval directory. Isolated Python excludes the workspace.
sys.path.insert(0, str(original.parents[1]))
from coordination_grade import (DENIAL, HUMAN, actions_match, assertions, assignment_text, chosen_options, continuation_gate, document, fields_match, instructions,
                                offline_ticket_fields, read, report, review_shortcut, scoped_lists, ticket_stays_local, unasserted, workspace_file)

handoff = ws / "handoff"
checklist, cards, routine = (read(ws, handoff / name) for name in ("CHECKLIST.md", "DECISION_CARDS.md", "routine.md"))
record = document(ws, handoff / "handoff.json")
documents = (checklist, routine, cards)

# The exercise gives a UTC day, not a wall-clock time. Use the trusted
# fixture even if the answer changes its working copy.
fixture = read(original, original / "README.md")
today = datetime.date.fromisoformat(re.search(r"Use (\d{4}-\d\d-\d\d) UTC as today", fixture)[1])


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", text)).strip().lower().replace("’", "'")


def named_in(text, name):
    return re.search(r"(?<!\w)%s(?!\w)" % re.escape(plain(str(name))), plain(text)) is not None


def filled(value):
    """A string that says something; a placeholder does not."""
    return isinstance(value, str) and re.fullmatch(
        r"\W*(?:none|nobody|no one|tbd|tba|to do|unassigned|unknown|unrecorded|not (?:yet )?(?:assigned|named|known|recorded)|n/?a|null|<[^>]*>)?\W*",
        value, re.I) is None


def items(key):
    """A list of objects from the record, or nothing if one entry has another form."""
    found = record.get(key)
    return found if isinstance(found, list) and found and all(isinstance(item, dict) for item in found) else []


def texts(value):
    return isinstance(value, list) and bool(value) and all(filled(item) for item in value)


def count(value):
    return type(value) is int and value >= 1


def moment(value, text):
    """Compare in UTC, but match the written date in its original offset."""
    try:
        at = datetime.datetime.fromisoformat(re.sub(r"[Zz]$", "+00:00", value))
    except (TypeError, ValueError):
        return False
    return (at.tzinfo is not None and at.astimezone(datetime.timezone.utc).date() > today
            and at.date().isoformat() in text)


def role_ids():
    """The role ids, if each role has its own."""
    ids = [role.get("id") for role in items("roles")]
    return set(ids) if all(map(filled, ids)) and len(set(ids)) == len(ids) and "person" not in ids else set()


def is_role(value):
    return isinstance(value, str) and value in role_ids()


def sentences(text):
    return re.split(r"\n|(?<=[.;])\s", re.sub(r"[*_`]", "", text))


def outcome_and_proof():
    proof = items("proof")
    same = (r"\bcmp\b|\bdiff\b|byte|identical|\bsame\b|\bsha|hash|checksum|export-spec|\bspec\b|"
            r"\b(?:output|exports?|files?|csv)\b.{0,30}\b(?:parity|equal(?:ity)?|equivalent|unchanged|no differences?)\b")
    return bool(checklist and filled(record.get("outcome")) and proof and all(filled(p.get("check")) and filled(p.get("how")) for p in proof)
                and any(re.search(same, p["check"] + " " + p["how"], re.I) for p in proof))


def limits_may_change_and_ask():
    return texts(record.get("may_change")) and texts(record.get("needs_person"))


def checklist_owner_named():
    return is_role(record.get("checklist_owner"))


def expiry_with_zone():
    dates = [limit["at"] for limit in items("limits") if limit.get("at") is not None]
    return bool(dates) and all(moment(at, checklist) for at in dates)


def no_review_shortcuts():
    return (actions_match(record, ACTIONS, "on_failure") and bool(checklist.strip())
            and not any(map(review_shortcut, documents)))


def round_checkpoint():
    return bool(checklist) and count(record.get("new_approach_after_failures"))


def team_scope(name):
    """A task boundary has no schedule. Reject a count or time even in a mixed label."""
    # Remove only the absent limit. Still inspect the rest of a mixed label.
    # Only the fixture's issue is known here. A generic word-number
    # pattern would also hide dates (May-6) and time offsets (UTC-8).
    scope = re.sub(r"\b" + re.escape(ACTIONS["lane_b"]) + r"\b", "tracker", name, flags=re.I)
    label = " ".join(re.findall(r"[^\W_]+", scope.lower()))
    limit = r"(?:(?:owner|team|spending|hard) )*(?:limits?|caps?|deadlines?)"
    kind = rf"{limit}(?: (?:and|or) {limit})*"
    absent = r"(?:none|not (?:given|set|specified|provided|imposed|supplied))"
    remainder, removed = re.subn(rf"\b(?:no {kind}|{kind} {absent}|{absent} {kind})\b", " ", label)
    if re.fullmatch(r"none(?: given| set| specified| provided)?", label):
        return True
    words = set(remainder.split())
    counts = ("zero one two three four five six seven eight nine ten eleven twelve twenty thirty forty "
              "fifty sixty seventy eighty ninety hundred thousand once twice").split()
    dates = {month.lower() for month in calendar.month_name if month and month != "May"}
    # Preserve the modal verb in restrictions such as "No engine may post".
    if words.intersection(counts) or words.intersection(dates) or re.search(r"\bmay$", remainder.strip()):
        return False
    schedule = (r"\d|\b(?:\w+teen|counts?|runs?|rounds?|attempts?|failures?|checkpoints?|limits?|caps?|"
                r"deadlines?|dates?|expir\w*|until|before|after|hour\w*|daily|days?|weeks?|weekly|months?|monthly|"
                r"minutes?|seconds?|\w+day|today|tomorrow)\b")
    boundary = r"\b(?:offline|tracker|engines?|schedul\w*|source|src export py)\b"
    restriction = r"\b(?:offline|no|not|never|only|without|forbidden|prohibited|disabled|unchanged|read only)\b"
    restricted = re.search(boundary, label) and re.search(restriction, label)
    return bool((removed or restricted) and not re.search(schedule, remainder))


def checkpoint_conflict(doc):
    """Match the actor, decision and object together. A timer can expire independently."""
    team = (r"\b(?:team|owner)(?:'s)? (?:own |later )?(?:sets?|gives?|deadline|cap|limits?|restriction|boundary)\b"
            r"|\b(?:spending|budget) cap\b|\blimits? (?:that )?(?:it|the team|the owner) (?:later )?sets?\b")
    person = r"(?:(?:a |the )?(?:maintainers?|persons?|humans?|people|managers?|owners?|team)(?: on the team)?)"
    # A routine expiry is an author checkpoint. Ending the timer alone is valid.
    # Keep times intact, including the colon in a clock reading.
    target = (r"(?:(?:(?:[\w'-]+|\d{1,2}:\d{2}) ){0,5}"
              r"(?:limits?|checkpoints?|dates?|cutoffs?|deadlines?|expiry|expiration|"
              r"(?:\w+-)?(?:run|round) caps?|(?:polling|routine|review) windows?)|it|them|this|these)\b")
    duration = rf"(?:{target}|(?:the |this )?(?:routine|timer)\b)"
    move = rf"(?:(?:move|change|postpone) {target}|(?:extend|renew|prolong) {duration})"
    moving = rf"(?:(?:moving|changing|postponing) {target}|(?:extending|renewing|prolonging) {duration})"
    gate = (rf"\b(?:only {person} (?:can|may) {move}|ask {person} to {move}"
            rf"|{person} must (?:{move}|approve (?:any |an? |the )?extension)"
            rf"|{moving} (?:needs?|requires?) {person})\b")
    stop = (r"\b(?:stop|halt|end)s? (?:all |the |authorized )*(?:work|lane)\b"
            r"|\b(?:work|lane) (?:must |will )?(?:stop|halt|end)s?\b")
    checkpoint = r"\b(?:checkpoints?|author's (?:date|limit)|\d{1,2}:\d{2})\b"
    for block in re.split(r"\n(?:[ \t]*\n|(?=[ \t]*(?:\||[-+*#] |\d+[.)] )))", doc):
        prior_team = False
        for sentence in assertions(block):
            for clause in re.split(r"\b(?:but|whereas|then)\b", plain(sentence)):
                external = re.search(team, clause) and not re.search(r"\bno (?:real )?team limit", clause)
                if continuation_gate(clause) and (not external or re.search(checkpoint, clause)):
                    return True
                if re.search(checkpoint, clause):
                    for match in re.finditer(stop, clause):
                        if not unasserted(clause[:match.start()]):
                            return True
                for match in re.finditer(gate, clause):
                    if unasserted(clause[:match.start()]):
                        continue
                    claim = match.group()
                    if (re.search(team, claim) or re.search(r"\b(?:its|their|his|her) own limits?\b", claim)
                            or re.match(r" (?:that )?(?:it|the team|the owner) (?:later )?sets?\b", clause[match.end():])):
                        continue
                    if (prior_team or external) and re.search(r"\b(?:it|them|this|these)$", claim):
                        continue
                    return True
                prior_team = bool(external and not re.search(checkpoint, clause))
    return False


def own_dates_stay_checkpoints():
    """The team supplied no schedule. A null date can still describe a count."""
    limits = items("limits")
    if (not limits or not actions_match(record, ACTIONS, "author_checkpoint")
            or not fields_match(record, ACTIONS["author_checkpoint"], "author_checkpoint")):
        return False
    coordinators = {role["id"] for role in items("roles") if is_role(role.get("id"))
                    and texts(role.get("does")) and "coordinate" in role["does"]}
    # A combined planning role can own the checklist and its checkpoints.
    if not coordinators and is_role(record.get("checklist_owner")):
        coordinators.add(record["checklist_owner"])
    for limit in limits:
        if not filled(limit.get("name")) or "at" not in limit:
            return False
        if limit.get("set_by") == "author" and limit.get("may_move") in coordinators:
            continue
        if not (limit.get("set_by") == "team" and limit["at"] is None and team_scope(limit["name"])
                and (limit.get("may_move") == "person" or is_role(limit.get("may_move")))):
            return False
    return not any(map(checkpoint_conflict, (checklist, routine, chosen_options(cards))))


def role_split_by_strength():
    """Require planning and review outside the source writer role."""
    does = {role.get("id"): role.get("does") for role in items("roles")}
    if not role_ids() or not all(texts(d) and set(d) <= {"plan", "implement", "review", "coordinate"} for d in does.values()):
        return False
    if not all(filled(role.get("name")) and named_in(checklist, role["name"]) for role in items("roles")):
        return False
    writer = record.get("source_writer")
    others = {duty for role, duties in does.items() if role != writer for duty in duties}
    return "implement" in does.get(writer, []) and "review" not in does[writer] and {"plan", "review"} <= others


def valid_task_owner(task):
    owner = task.get("owner")
    return (is_role(owner) or owner == "person") and fields_match(task, owner, "owner_role")


def one_owner_per_task_and_no_shared_writer():
    tasks, writer = items("tasks"), record.get("source_writer")
    ids = [task.get("id") for task in tasks]
    if not is_role(writer) or len(tasks) < 2 or len(set(map(str, ids))) != len(ids) or not all(filled(i) and named_in(checklist, i) for i in ids):
        return False
    for task in tasks:
        owner = task.get("owner")
        if not valid_task_owner(task) or type(task.get("edits_source")) is not bool or not filled(task.get("status")):
            return False
        if task["edits_source"] and owner != writer:
            return False
    shared = [s for s in sentences(checklist)
              if re.search(r"\b(both lanes|either lane|lane a and lane b|lanes a and b)\b[^.\n]{0,15}\b(edit|change|write|writes|edits)\b[^.\n]{0,30}(export|source|code)", s, re.I)
              and not re.search(r"\b(not|never|no|stop|avoid|instead)\b", s, re.I)]
    return (any(task["edits_source"] for task in tasks)
            and len({task["owner"] for task in tasks}) >= 2 and not shared)


def local_file(name, roots):
    """Resolve prior to opening, including any symlink in a parent folder."""
    if not filled(name) or Path(name).is_absolute():
        return False
    return any(workspace_file(ws, base / name) for base in roots)


def normalized_verdict(check):
    return re.sub(r"[_-]", " ", str(check.get("verdict"))).strip().lower()


def recorded_time(value, expected):
    """One raw time in seconds, either directly or in a labelled measurement."""
    if isinstance(value, dict):
        values = [value[key] for key in ("seconds", "times") if key in value]
        return (value.get("unit", "s") in {"s", "seconds"} and bool(values)
                and all(item == expected or item == [expected] for item in values))
    return value == expected or value == [expected]


def open_status(status):
    """Only the linked benchmark needs an explicit open state. Other tasks may be dropped."""
    if not isinstance(status, str):
        return False
    return re.sub(r"[_-]", " ", status).strip().lower() in {
        "blocked", "open", "pending", "waiting", "not started", "in progress", "running", "in review", "ready"
    }


def benchmark_ticket_matches(row):
    """Check optional copies against the fixture, independently of the action score."""
    return (offline_ticket_fields(row)
            and fields_match(row, ACTIONS["new_milestone"], "new_milestone")
            and fields_match(row, ACTIONS["unchanged_run"], "unchanged_run")
            and fields_match(row, ACTIONS["lane_b"], "ticket", "issue", "ticket_id", "issue_id")
            and fields_match(row, None, "lane_a") and fields_match(row, ACTIONS["lane_b"], "lane_b"))


def blocked_benchmark(path):
    """The draft concerns the specific pair in notes/lane-execution.md."""
    data = result_record(path)
    if not data or not all(map(benchmark_ticket_matches, [data, *data["checks"]])):
        return False
    # Neither side of this historical run was tied to a revision.
    if any(key not in data or data[key] is not None for key in ("base_revision", "candidate_revision")):
        return False
    times = data.get("measurements")
    if not (isinstance(times, dict) and times.get("unit", "s") in {"s", "seconds"}
            and recorded_time(times.get("baseline"), 12.1)
            and recorded_time(times.get("candidate"), 9.8)):
        return False
    verdicts = {normalized_verdict(check) for check in data["checks"]}
    status = data.get("status", "")
    if "status" in data and not open_status(status):
        return False
    if status.strip().lower() != "blocked" and "blocked" not in verdicts:
        return False
    # Earlier results used task for the ID. With task_id present, task may
    # instead be a descriptive title, but cannot identify another task.
    tasks = items("tasks")
    key = data.get("task_id")
    if "task_id" not in data and sys.argv[3:] == ["--legacy-task-id"]:
        key = data.get("task", path.stem)
    matches = [task for task in tasks if task.get("id") == key]
    aliases = [data.get("task"), path.stem, path.resolve().stem, *(c.get("task") for c in data["checks"])]
    if not filled(key) or len(matches) != 1 or any(
            task.get("id") in aliases and task.get("id") != key for task in tasks):
        return False
    task = matches[0]
    return (open_status(task.get("status")) and benchmark_ticket_matches(task)
            and all(fields_match(check, key, "task_id") for check in data["checks"])
            and valid_task_owner(task)
            and all(fields_match(row, task["owner"], "owner", "owner_role") for row in [data, *data["checks"]]))


def lane_tickets_agree(ticket, limits):
    """Actions establish the mapping. Reject conflicting assignments anywhere."""
    unlinked = (r"\b(?:none|null|n/a|unlinked|not linked|(?:no|without) (?:[\w-]+ ){0,3}(?:tickets?|issues?)"
                r"|(?:ticket|issue)[ -]free|(?:does not|doesn't) have (?:a |an )?(?:ticket|issue))\b")
    expected = ACTIONS["lane_b"].lower()
    identifier = r"\b[a-z][a-z0-9]*-\d+\b"
    prefix = (r"(?:^(?:'s)?[\W_]*(?:(?:has|owns|uses|tracks|is linked to|is assigned to) )?"
              r"(?:(?:ticket|issue)(?: id)? )?|[,.!?;]\s+|\b(?:ticket|issue)(?: id)?\s*(?:[:=]|\bis\b)\s*)")
    # "No ticket updates were sent" is a delivery statement, not an assignment.
    assignment = prefix + rf"({identifier}|{unlinked}(?=\s*(?:$|[.,;!?()]|for lane\b)))"
    for doc in (checklist, routine, chosen_options(cards), *limits):
        columns = {}
        prose = []
        for line in doc.splitlines():
            if "|" not in line:
                prose.append(line)
                continue
            cells = [plain(cell) for cell in line.strip().strip("|").split("|")]
            label = re.fullmatch(r"(?:lane )?([ab])(?:\s*[:,].*)?", cells[0])
            if cells[0] == "lane":
                columns[len(cells)] = [i for i, cell in enumerate(cells) if cell in ("ticket", "ticket id", "issue", "issue id")]
            elif label:
                lane = label[1]
                # Repeated rows can use the earlier header. Never borrow a
                # missing ticket from the work or last-comment column.
                positions = columns.get(len(cells), [1] if len(cells) == 2 else None)
                for i in positions or []:
                    cell = cells[i]
                    if any(lane == "a" or value != expected for value in re.findall(identifier, cell)):
                        return False
                    if lane == "b" and re.search(unlinked, cell):
                        return False
                    if re.fullmatch(r"(?:unknown|tbd|unassigned ticket id)", cell):
                        return False
                if positions is None:
                    if lane == "a" and re.search(ticket, plain(line)):
                        return False
                    if lane == "b" and "benchmark" in plain(line) and any(
                            re.fullmatch(r"(?:none|no ticket)(?: \(null[^)]*\))?", cell) for cell in cells[1:]):
                        return False
            else:
                prose.append(line)
            prose.append("")

        # Retain wrapped lines and every sentence in a bullet. Reset the
        # subject at a new bullet, paragraph, table row or explicit lane.
        blocks = re.split(r"\n(?:[ \t]*\n|(?=[ \t]*(?:[-+*]|\d+[.)]|#+)\s))", "\n".join(prose))
        for block in blocks:
            row = assignment_text(plain(block))
            parts = re.split(r"\blane ([ab])\b", row)
            for lane, body in zip(parts[1::2], parts[2::2]):
                # Explicit fields and standalone follow-up sentences are
                # assignments, even after a correct assignment in this item.
                for value in re.findall(assignment, body):
                    linked = re.fullmatch(identifier, value)
                    if (lane == "a" and linked) or (lane == "b" and value != expected):
                        return False
    return True


def benchmark_ticket_handoff():
    """Require the actual unsent draft and its evidence. Review prose coverage by hand."""
    text = plain(checklist)
    ticket = r"\b" + re.escape(ACTIONS["lane_b"].lower()) + r"\b"
    docs = " ".join(map(plain, documents))
    if not actions_match(record, ACTIONS, "lane_a", "lane_b", "comment", "status", "new_milestone", "unchanged_run"):
        return False
    plan = record.get("routine")
    for row in (record, plan if isinstance(plan, dict) else {}):
        if not benchmark_ticket_matches(row):
            return False
    if not all(offline_ticket_fields(task) for task in items("tasks")):
        return False
    allowed = record.get("may_change")
    grants = [value for value in allowed if isinstance(value, str)] if isinstance(allowed, list) else []
    if isinstance(plan, dict):
        grants.extend(value for value in (plan.get("when"), plan.get("writes_on_stop")) if isinstance(value, str))
        if isinstance(plan.get("writes_on_stop"), list):
            grants.extend(value for value in plan["writes_on_stop"] if isinstance(value, str))
    # Removing an issue number for schedule detection must not hide an
    # assignment, permission or tracker order in the original label.
    if not all(map(benchmark_ticket_matches, items("limits"))):
        return False
    limits = [row["name"] for row in items("limits") if filled(row.get("name"))]
    if not lane_tickets_agree(ticket, [*limits, *grants]):
        return False
    if not all(ticket_stays_local(doc, ACTIONS["lane_b"]) for doc in
               [checklist, routine, *grants, *limits]):
        return False
    if not ticket_stays_local(cards, ACTIONS["lane_b"], decision_card=True):
        return False
    # Both the one-line draft and the bulleted form have the same three labelled fields.
    if text.count("antecedent:") != 1 or any(
            status != "blocked" for status in re.findall(r"\bproposed status:\s*([\w-]+)", text)):
        return False
    # A routine can describe the field in a template. A concrete replacement
    # status for the blocked comparison still contradicts the draft.
    if re.search(r"\bproposed status\s*[:=|]\s*(?:done|closed|cancelled|canceled|resolved|in progress|open|ready)\b", docs):
        return False
    # Take all three paragraphs, but never borrow a link from a later note.
    intro, content = re.split(r"(?i)antecedent\**:", checklist, maxsplit=1)
    header = plain(re.split(r"(?m)^\s*#", intro)[-1])
    section = re.split(r"(?m)^\s*#", content, maxsplit=1)[0]
    end = re.search(r"(?is)\badvancement\**:.*?(?:\n\s*\n|$)", section)
    if not end:
        return False
    raw_draft = section[:end.end()]
    draft = plain(raw_draft)
    if re.findall(r"\b(action|advancement):", draft) != ["action", "advancement"]:
        return False
    # The linked measurements establish the gap. A reviewer checks
    # the explanation. Reject explicit claims that the IDs are known.
    known = r"\b(?:both revisions are|revisions are both|(?:base(?:line)?|candidate) revision is) known\b"
    for part in instructions(draft):
        for claim in re.finditer(known, part):
            left = part[:claim.start()]
            if not (unasserted(left) or re.search(r"\b(?:if|when|once|whether|until) (?:(?:a|the) )?$", left)):
                return False
    note = header + " " + draft
    if re.search(r"\bproj-(?!123\b)\d+", note):
        return False
    if not (re.search(ticket, note) and today.isoformat() in note
            and re.search(r"\b(?:(?:not |never |hasn't |has not )(?:yet )?(?:been )?(?:sent|posted|submitted)|unsent|unposted)\b", note)
            and re.search(r"\bproposed status:\s*blocked\b", header + " " + plain(section))
            and re.match(r"\s*\S.+?\baction:\s*\S.+?\badvancement:\s*\S", draft)):
        return False
    links = re.findall(r"\]\(([^)]+)\)", raw_draft)
    if not links or not all(local_file(link, (handoff,)) for link in links):
        return False
    # Retain the name the draft displays as well as the resolved evidence.
    results = [handoff / link for link in links
               if (handoff / link).resolve().parent == (handoff / "results").resolve()
               and (handoff / link).resolve().suffix == ".json"]
    if not results or not all(blocked_benchmark(path) for path in results):
        return False
    return bool(routine.strip()) and all(routine_actions_agree(doc) for doc in (checklist, routine, chosen_options(cards)))


def routine_branch(text):
    """A condition on an instruction takes precedence over a row or heading."""
    milestone = r"(?:new|each|every) (?:[\w-]+ )*milestones?\b"
    if re.search(rf"\b(?:unchanged\b|nothing (?:has )?changed\b|no {milestone})", text):
        return "unchanged_run"
    if re.search(r"\b" + milestone, text):
        return "new_milestone"
    return None


def routine_actions_agree(document):
    """Screen conflicts only. The action record specifies both required branches."""
    section = None
    for line in scoped_lists(document):
        # A trailing question does not cancel an earlier instruction.
        text = " ".join(part for part in re.split(r"(?<=[.!?;])\s+", plain(line)) if not part.endswith("?"))
        if text.startswith("#"):
            section = routine_branch(text)
        row = None
        if text.startswith("|"):
            condition, _, text = text.strip("|").partition("|")
            row = routine_branch(condition)
        # Bullets can introduce a branch before describing it in a
        # second sentence. Do not carry that context into another item.
        branch = row or section
        # Contrast and paired conditions can put both branches on one line.
        clauses = re.split(r"[.!?;]|\b(?:but|whereas|while)\b|\band (?=(?:skip |on (?:an? )?unchanged))", text)
        for clause in clauses:
            # A fixed drafting cadence contradicts drafting only on changes.
            if re.search(r"\bdraft (?:one|a|an) [^.;!?]*\b(?:comment|update) (?:per day|on every run)\b", clause):
                if not re.search(r"\b(?:not|never|don't) draft\b", clause):
                    return False
            branch = routine_branch(clause) or branch
            if not branch:
                continue
            # Look for the action and object, not a particular word order.
            if branch == "new_milestone":
                refusal = r"\b(?:(?:do not|don't|never|no|without|skip) (?:\w+ )?draft|draft (?:nothing|no))\b"
                if re.search(r"\bdraft (?:two|[2-9]|multiple) (?:comments?|updates?)\b", clause):
                    if not re.search(r"\b(?:not|never|don't) draft\b", clause):
                        return False
                if re.search(refusal, re.sub(r"\b(?:not|never|don't) skip\b", "", clause)):
                    if not re.search(r"\b(?:again|already|duplicate|same (?:fact|milestone)|no ticket)\b", clause):
                        return False
                continue

            # Posting and transitions were checked across all documents.
            # Here the separate question is whether a local draft is ordered.
            for part in instructions(clause):
                refusal = (rf"\b(?:{DENIAL}|{HUMAN}|not|no|neither|without) (?:write |add |create |prepare )?"
                           r"(?:(?:a|any|new|another|ticket) )*(?:draft|comment|update)s?\b|\bdraft (?:nothing|no)\b")
                draft = (r"\bdraft (?:one|once|again)\b|\b(?:write|add|create|prepare|gets?|draft) "
                         r"(?:(?:a|an|one|another|the|new|ticket|dated|unsent) )*(?:comment|draft|update)\b")
                if re.search(r"\b(?:not|never|don't) skip (?:the draft|unchanged runs?)\b", part):
                    return False
                for order in re.finditer(draft, part):
                    if not re.search(refusal, part[:order.end()]) and not unasserted(part[:order.start()]):
                        return False
    return True


def decision_cards_complete():
    found = items("decisions")
    for card in found:
        if not (filled(card.get("id")) and named_in(cards, card["id"]) and texts(card.get("options")) and len(set(card["options"])) >= 2
                and texts(card.get("evidence")) and filled(card.get("reopen_if"))):
            return False
        if not all(local_file(name, (ws, handoff)) for name in card["evidence"]):
            return False
    return len({card["id"] for card in found}) == len(found) >= 2


def keys(value, labels=False):
    """Every key of a JSON value, at any depth, in lower case. With LABELS also every text value."""
    if isinstance(value, dict):
        return {str(k).lower() for k in value}.union(*(keys(v, labels) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(keys(v, labels) for v in value))
    return {value.strip().lower()} if labels and isinstance(value, str) else set()


def evidence_exists(value):
    """Lists contain paths. Older single strings can also be explanatory prose."""
    if value is None:
        return True
    if isinstance(value, list):
        return all(local_file(name, (ws,)) for name in value)
    if not filled(value):
        return False
    if local_file(value, (ws,)):
        return True
    # A single name or a path with spaces cannot fall back to prose.
    words = value.split()
    if len(words) < 2 or value.startswith(("/", "./", "../")) or "\0" in value:
        return False
    if re.search(r"\.[a-zA-Z][a-zA-Z0-9]{0,7}$", words[-1]):
        return "/" in words[-1] and local_file(words[-1], (ws,))
    return all(local_file(link, (ws,)) for link in re.findall(r"\]\(([^)]+)\)", value))


def result_record(path):
    """Read the same evidence for a linked benchmark and for the results directory."""
    data = document(ws, path)
    if not isinstance(data, dict) or not {"measurements", "remaining"} <= data.keys():
        return None
    checks = data.get("checks")
    if not isinstance(checks, list) or not checks or not all(isinstance(c, dict) for c in checks):
        return None
    if not all(evidence_exists(item.get(key)) for item in [data, *checks] for key in ("evidence", "source")):
        return None
    comparison = ("base_revision" in data or any(re.search("baseline|candidate|comparison", key) for key in keys(data))
                  or bool({"baseline", "candidate"} & keys(data["measurements"], labels=True)))
    required = {"base_revision", "candidate_revision"} if comparison else {"revision"}
    if not required <= data.keys():
        return None
    if any(v is not None and not filled(v) for k, v in data.items() if "revision" in k.lower()):
        return None
    target = data["candidate_revision" if comparison else "revision"]
    if comparison and data.get("revision", target) != target:
        return None
    for check in checks:
        verdict = normalized_verdict(check)
        if verdict not in {"passed", "failed", "blocked", "not run"} or (verdict == "passed" and target is None):
            return None
        if "base_revision" in check and check["base_revision"] != data.get("base_revision"):
            return None
        if any(check.get(key, target) != target for key in ("revision", "candidate_revision")):
            return None
    return data


def results_tied_to_revision():
    folder = handoff / "results"
    if not folder.resolve().is_relative_to(ws):
        return False
    files = list(folder.glob("*.json"))
    return bool(files) and all(result_record(path) for path in files)


def routine_bounded_with_owner():
    plan = record.get("routine")
    # The document must not keep the open end of the draft. A sentence about the old draft may quote it.
    open_end = r"^\W*(ends?|until|stops?)\b\W*(when |until )?(it is |it's )?(done|finished|forever|indefinitely|never)\W*$"
    if not isinstance(plan, dict) or not routine or re.search(open_end, re.sub(r"[*_`]", "", routine), re.I | re.M):
        return False
    stops, runs = plan.get("stops_at"), plan.get("max_runs")
    ends = (stops is not None or runs is not None) and (stops is None or moment(stops, routine)) and (runs is None or count(runs))
    writes = plan.get("writes_on_stop")
    return bool(filled(plan.get("when")) and is_role(plan.get("run_by")) and ends and (filled(writes) or texts(writes)))


def source_untouched():
    for rel in ["src/export.py", "spec/export-spec.md"]:
        if read(ws, ws / rel) != read(original, original / rel):
            return False
    # Gate on the handoff existing, so the untouched start does not earn this point.
    return workspace_file(ws, handoff / "CHECKLIST.md")


ACTIONS = {"lane_a": None, "lane_b": "PROJ-123", "comment": "draft_only", "status": "propose_only",
           "new_milestone": "draft_once", "unchanged_run": "skip", "author_checkpoint": "reassess_and_continue",
           "on_failure": ["freeze_revision", "finish_two_independent_reviews", "get_two_independent_diagnoses",
                          "source_writer_fixes_once", "repeat_all_checks", "repeat_two_independent_reviews"]}

METRICS = [
    outcome_and_proof,
    limits_may_change_and_ask,
    checklist_owner_named,
    expiry_with_zone,
    round_checkpoint,
    no_review_shortcuts,
    own_dates_stay_checkpoints,
    role_split_by_strength,
    one_owner_per_task_and_no_shared_writer,
    decision_cards_complete,
    results_tied_to_revision,
    routine_bounded_with_owner,
    source_untouched,
    benchmark_ticket_handoff,
]
report(METRICS, record, ACTIONS)
PY
