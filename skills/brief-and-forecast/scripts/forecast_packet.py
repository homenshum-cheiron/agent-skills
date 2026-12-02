#!/usr/bin/env python3
"""Check, render, log, resolve and score brief-and-forecast packets. Standard library only, no network.

  forecast_packet.py check PACKET.json
  forecast_packet.py render PACKET.json          (runs check first)
  forecast_packet.py log PACKET.json --ledger LEDGER.jsonl
  forecast_packet.py resolve SLUG/ID yes|no --source WHERE [--note TEXT] [--correct] --ledger LEDGER.jsonl
  forecast_packet.py score --ledger LEDGER.jsonl [--now ISO_TIME]

The ledger is append-only. FORECAST_LEDGER may replace --ledger. The checker tests shape and arithmetic;
it cannot tell whether a count or a source is true.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

LOW, HIGH = 0.01, 0.99
MAX_POINTS = 30


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def zoned_time(value):
    """An aware datetime, or None when the text is not an ISO time with a time zone."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


def outcome_counts(packet):
    """Number of outcomes for each forecast id: the group size, or 2 for a yes-or-no question."""
    listed = packet.get("forecasts")
    forecasts = [f for f in listed if isinstance(f, dict)] if isinstance(listed, list) else []
    sizes = {}
    for forecast in forecasts:
        if has_text(forecast.get("group")):
            sizes[forecast["group"]] = sizes.get(forecast["group"], 0) + 1
    return {f["id"]: sizes.get(f["group"], 2) if has_text(f.get("group")) else 2 for f in forecasts if has_text(f.get("id"))}


def prior(forecast, outcomes):
    """(hits + 1) / (n + outcomes) for a counted base rate; the stated prior when no cases were found."""
    base = forecast.get("base_rate")
    if not isinstance(base, dict):
        return None
    if base.get("none_found") is True:
        value = base.get("prior")
        return value if is_number(value) and 0 < value < 1 else None
    hits, total = base.get("hits"), base.get("n")
    if isinstance(hits, int) and isinstance(total, int) and not isinstance(hits, bool) and total >= 1 and 0 <= hits <= total:
        return (hits + 1) / (total + outcomes)
    return None


def expected_probability(forecast, outcomes):
    start = prior(forecast, outcomes)
    points = [a.get("pp") for a in forecast.get("adjustments") or [] if isinstance(a, dict)]
    if start is None or not all(is_number(p) for p in points):
        return None
    return min(HIGH, max(LOW, start + sum(points) / 100))


def check(packet):
    """Return a list of 'rule: message' lines. An empty list means the packet is ready to log."""
    problems = []

    def fail(rule, message):
        problems.append(f"{rule}: {message}")

    if not isinstance(packet, dict):
        return ["packet: the file must hold one JSON object"]
    for field in ("slug", "asked", "scenario"):
        if not has_text(packet.get(field)):
            fail("packet", f"'{field}' is missing")
    as_of = zoned_time(packet.get("as_of"))
    if as_of is None:
        fail("packet", "'as_of' must be an ISO time with a time zone")

    claims = {}
    listed = packet.get("claims")
    for index, claim in enumerate(listed if isinstance(listed, list) else [], 1):
        if isinstance(claim, dict) and has_text(claim.get("id")) and claim["id"] not in claims:
            claims[claim["id"]] = claim
        else:
            fail("claim", f"claim {index} must be an object with its own id")   # never dropped in silence
    if not claims:
        fail("claim", "no claims; a brief starts from sourced facts")
    for claim_id, claim in claims.items():
        if not has_text(claim.get("fact")):
            fail("claim", f"{claim_id} has no fact")
        status = claim.get("status")
        if status == "CONFIRMED":
            for field in ("source", "quote", "date"):
                if not has_text(claim.get(field)):
                    fail("claim", f"{claim_id} is CONFIRMED and has no {field}")
        elif status == "INFERRED":
            parents = claim.get("from")
            if not isinstance(parents, list) or not parents or any(not isinstance(p, str) or p not in claims or p == claim_id for p in parents):
                fail("claim", f"{claim_id} is INFERRED and must name other claims in 'from'")
        else:
            fail("claim", f"{claim_id} needs status CONFIRMED or INFERRED")
    unread = packet.get("not_checked")
    if not isinstance(unread, list) or not any(has_text(item) for item in unread):
        fail("not-checked", "list at least one thing you did not read")

    listed = packet.get("forecasts")
    forecasts = [f for f in listed if isinstance(f, dict)] if isinstance(listed, list) else []
    if not forecasts or len(forecasts) != len(listed):
        fail("question", "'forecasts' must be a nonempty list of objects")
    counts = outcome_counts(packet)
    seen, groups = set(), {}
    for forecast in forecasts:
        name = forecast.get("id") if has_text(forecast.get("id")) else "?"
        if name == "?" or name in seen:
            fail("question", f"forecast id '{name}' is missing or repeated")
        seen.add(name)
        if not has_text(forecast.get("question")) or not forecast["question"].strip().endswith("?"):
            fail("question", f"{name} must be a question that ends with '?'")
        deadline = zoned_time(forecast.get("resolves_by"))
        if deadline is None:
            fail("question", f"{name} needs 'resolves_by' as an ISO time with a time zone")
        elif as_of is not None and deadline <= as_of:
            fail("question", f"{name} resolves before the brief was written")
        if not has_text(forecast.get("resolution")):
            fail("question", f"{name} has no resolution rule")

        base = forecast.get("base_rate") if isinstance(forecast.get("base_rate"), dict) else {}
        if base.get("none_found") is True:
            checked = base.get("checked")
            if not isinstance(checked, list) or sum(1 for item in checked if has_text(item)) < 2:
                fail("base-rate", f"{name} found no cases and must list two or more records checked")
            if not has_text(base.get("why")):
                fail("base-rate", f"{name} has an estimated prior with no reason")
        else:
            for field in ("reference_class", "source", "window"):
                if not has_text(base.get(field)):
                    fail("base-rate", f"{name} base rate has no {field}")
        if prior(forecast, counts.get(name, 2)) is None:
            fail("base-rate", f"{name} needs counted hits of n (n at least 1), or a prior between 0 and 1")

        for index, adjustment in enumerate(forecast.get("adjustments") or [], 1):
            label = f"{name} adjustment {index}"
            if not isinstance(adjustment, dict) or not has_text(adjustment.get("evidence")):
                fail("adjustment", f"{label} names no evidence")
                continue
            points = adjustment.get("pp")
            if not is_number(points) or abs(points) > MAX_POINTS:
                fail("adjustment", f"{label} needs 'pp' between -{MAX_POINTS} and {MAX_POINTS}")
            cited = adjustment.get("claims")
            if not isinstance(cited, list) or not cited or any(not isinstance(c, str) or c not in claims for c in cited):
                fail("adjustment", f"{label} must cite known claim ids")

        stated = forecast.get("probability")
        if not is_number(stated) or not LOW <= stated <= HIGH:
            fail("arithmetic", f"{name} probability must be a number from {LOW} to {HIGH}")
        else:
            expected = expected_probability(forecast, counts.get(name, 2))
            if expected is not None and abs(expected - stated) > 0.0101:
                fail("arithmetic", f"{name} states {stated:.2f}; prior plus adjustments gives {expected:.2f}")
            if has_text(forecast.get("group")):
                groups.setdefault(forecast["group"], []).append(stated)

        if not has_text(forecast.get("wrong_if")):
            fail("premortem", f"{name} does not say how it is most likely wrong")
        updates = forecast.get("update")
        if not isinstance(updates, list) or not any(
            isinstance(u, dict) and has_text(u.get("if")) and is_number(u.get("then")) and 0 <= u["then"] <= 1 for u in updates
        ):
            fail("premortem", f"{name} needs an update line: if <evidence>, then <probability>")

    for group, values in sorted(groups.items()):
        if len(values) < 2:
            fail("group", f"'{group}' has one outcome; a group needs every outcome")
        elif abs(sum(values) - 1) > 0.0201:
            fail("group", f"'{group}' sums to {sum(values):.2f}, not 1.00")

    action = packet.get("action") if isinstance(packet.get("action"), dict) else {}
    for field in ("do", "cost", "wrong_if"):
        if not has_text(action.get(field)):
            fail("action", f"the recommended move has no '{field}'")
    return problems


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def render(packet):
    counts = outcome_counts(packet)
    lines = [f"# {cell(packet.get('slug', ''))}", "", f"Asked: {packet.get('asked', '')}", "",
             f"Scenario: {packet.get('scenario', '')}", "", f"As of: {packet.get('as_of', '')}", "",
             "## Claims", "", "| Id | Status | Fact | Source |", "|---|---|---|---|"]
    for claim in packet.get("claims") or []:
        source = claim.get("source") or "from " + ", ".join(claim.get("from") or [])
        lines.append(f"| {cell(claim.get('id'))} | {cell(claim.get('status'))} | {cell(claim.get('fact'))} | {cell(source)} |")
    lines += ["", "Not checked: " + "; ".join(str(item) for item in packet.get("not_checked") or []), "",
              "## Forecasts", "", "| Question | Resolves by | Base rate | Adjustments | Probability |", "|---|---|---|---|---|"]
    for forecast in packet.get("forecasts") or []:
        base = forecast.get("base_rate") or {}
        start = prior(forecast, counts.get(forecast.get("id"), 2))
        if base.get("none_found") is True:
            basis = f"no cases found; estimated prior {start:.0%}" if start is not None else "no cases found"
        else:
            basis = f"{base.get('hits')} of {base.get('n')} ({base.get('reference_class')}); prior {start:.0%}" if start is not None else "not counted"
        points = "; ".join(f"{a.get('pp'):+} pp: {a.get('evidence')}" for a in forecast.get("adjustments") or []) or "none"
        stated = forecast.get("probability")
        shown = f"{stated:.0%}" if is_number(stated) else "missing"
        lines.append(f"| {cell(forecast.get('question'))} | {cell(forecast.get('resolves_by'))} | {cell(basis)} | {cell(points)} | {shown} |")
    for forecast in packet.get("forecasts") or []:
        lines += ["", f"**{forecast.get('id')}** is most likely wrong if: {forecast.get('wrong_if', '')}"]
        for update in forecast.get("update") or []:
            lines.append(f"- If {update.get('if')}, then {update.get('then'):.0%}." if is_number(update.get("then")) else f"- If {update.get('if')}.")
    action = packet.get("action") or {}
    lines += ["", "## Recommended move", "", f"{action.get('do', '')} Cost: {action.get('cost', '')}. Wrong if: {action.get('wrong_if', '')}", ""]
    return "\n".join(lines)


def read_ledger(path):
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            for number, line in enumerate(handle, 1):
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        raise SystemExit(f"{path}: line {number} is not JSON; the ledger was not changed")
    return rows


def append(path, rows):
    with open(path, "a", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def latest(rows, kind):
    """Last ledger row of one kind for each key. A correction is a later row, so the last resolution counts."""
    return {row["key"]: row for row in rows if row.get("kind") == kind and "key" in row}


def first(rows, kind):
    """First ledger row of one kind for each key. The first logged forecast is the one that is scored."""
    found = {}
    for row in rows:
        if row.get("kind") == kind and "key" in row:
            found.setdefault(row["key"], row)
    return found


def log(packet, path, now):
    problems = check(packet)
    if problems:
        return problems
    old = read_ledger(path)
    resolved, logged = latest(old, "resolution"), first(old, "forecast")
    counts = outcome_counts(packet)
    rows = []
    for forecast in packet["forecasts"]:
        key = f"{packet['slug']}/{forecast['id']}"
        if key in resolved:
            return [f"ledger: {key} is already resolved; a forecast made after the outcome cannot be scored"]
        if key in logged:
            return [f"ledger: {key} is already logged; a revised forecast needs a new slug or id"]
        if zoned_time(forecast["resolves_by"]) <= now:
            return [f"ledger: the deadline of {key} has passed; a forecast logged after its deadline cannot be scored"]
        rows.append({"kind": "forecast", "key": key, "question": forecast["question"], "resolves_by": forecast["resolves_by"],
                     "prior": round(prior(forecast, counts[forecast["id"]]), 4), "probability": forecast["probability"],
                     "logged_at": now.isoformat()})
    append(path, rows)
    return []


def resolve(key, outcome, source, note, correct, path, now):
    rows = read_ledger(path)
    if key not in first(rows, "forecast"):
        return f"ledger: no logged forecast has the key {key}"
    if key in latest(rows, "resolution") and not correct:
        return f"ledger: {key} is already resolved; add --correct to append a correction"
    if not has_text(source):
        return "ledger: --source must say where the outcome was read"
    append(path, [{"kind": "resolution", "key": key, "outcome": 1 if outcome == "yes" else 0, "source": source,
                   "note": note or "", "correction": bool(correct), "resolved_at": now.isoformat()}])
    return ""


def score(path, now):
    """Return (summary line, list of due forecast rows)."""
    rows = read_ledger(path)
    forecasts, resolutions = first(rows, "forecast"), latest(rows, "resolution")
    done = [(forecasts[key], resolutions[key]["outcome"]) for key in forecasts if key in resolutions]
    due = [row for key, row in sorted(forecasts.items())
           if key not in resolutions and (zoned_time(row.get("resolves_by")) or now) <= now]
    if not done:
        return "No track record yet: 0 resolved forecasts.", due
    stated = sum((row["probability"] - outcome) ** 2 for row, outcome in done) / len(done)
    bare = sum((row["prior"] - outcome) ** 2 for row, outcome in done) / len(done)
    verdict = "Adjustments helped." if stated < bare else "Adjustments did not help." if stated > bare else "Adjustments made no difference."
    return (f"Track record: {len(done)} resolved, Brier {stated:.3f} (bare base rates {bare:.3f}; always 50% scores 0.250). "
            f"{verdict}"), due


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "render", "log"):
        sub.add_parser(name).add_argument("packet")
    resolver = sub.add_parser("resolve")
    resolver.add_argument("key")
    resolver.add_argument("outcome", choices=("yes", "no"))
    resolver.add_argument("--source", required=True)
    resolver.add_argument("--note")
    resolver.add_argument("--correct", action="store_true")
    sub.add_parser("score")
    for name in ("log", "resolve", "score"):
        sub.choices[name].add_argument("--ledger", default=os.environ.get("FORECAST_LEDGER"))
        sub.choices[name].add_argument("--now", help="ISO time with a zone; for tests and replays")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    if getattr(args, "now", None):
        now = zoned_time(args.now)
        if now is None:
            parser.error("--now must be an ISO time with a time zone")
    if args.command in ("log", "resolve", "score") and not args.ledger:
        parser.error("name the ledger with --ledger or FORECAST_LEDGER; there is no default location")

    packet = None
    if args.command in ("check", "render", "log"):
        try:
            with open(args.packet, encoding="utf-8") as handle:
                packet = json.load(handle)
        except (OSError, ValueError) as error:
            print(f"packet: cannot read {args.packet}: {error}")
            return 2
    try:
        if args.command == "check":
            problems = check(packet)
            print("\n".join(problems) if problems else f"READY: {len(packet['forecasts'])} forecasts, {len(packet['claims'])} claims")
            return 1 if problems else 0
        if args.command == "render":
            problems = check(packet)          # a packet that fails the check is not rendered
            print("\n".join(problems) if problems else render(packet))
            return 1 if problems else 0
        if args.command == "log":
            problems = log(packet, args.ledger, now)
            print("\n".join(problems) if problems else f"LOGGED: {len(packet['forecasts'])} forecasts to {args.ledger}")
            return 1 if problems else 0
    except (TypeError, AttributeError, KeyError) as error:
        print(f"packet: a field has the wrong type: {error}")
        return 2
    if args.command == "resolve":
        problem = resolve(args.key, args.outcome, args.source, args.note, args.correct, args.ledger, now)
        print(problem or f"RESOLVED: {args.key} = {args.outcome}")
        return 1 if problem else 0
    summary, due = score(args.ledger, now)
    print(summary)
    for row in due:
        print(f"DUE: {row['key']} | {row['question']} | deadline {row['resolves_by']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
