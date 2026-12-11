#!/usr/bin/env python3
"""Example prompt hook: remind the agent which skill runs first. Read before you copy.

A draft, not an installed hook. Nothing in this repository wires it into a host.
It reads one hook event as JSON on stdin, looks at the `prompt` field, and prints
JSON with `hookSpecificOutput.additionalContext` when a routed skill applies.

What it guarantees: on a host that injects that field, the reminder text is in
the model's context for that turn. What it does not guarantee: that the model
then runs the skill. It never blocks: every path exits 0, and bad input prints
nothing.

    echo '{"prompt": "How do other teams rotate API keys?"}' | python3 route_prompt.py
    python3 route_prompt.py --eval routing_cases.json
"""
import json
import re
import sys

# Routes in precedence order: record the owner's decision, pick the evidence
# source, frame the choice, set up the run, then the forecast method.
INTERNAL = re.compile(
    r"\b(this|our|my|the) (repo|repository|code|codebase|branch|diff|pr|pull request|test|tests|"
    r"function|file|script|commit|build|ci|log|logs|trace|config|schema|page|doc|document|draft|"
    r"table|chart|report|summary|answer|plan|notes?|transcript|meeting|run|eval|pipeline|brief|message|spec)\b"
    r"|\b[\w/-]+\.(py|ts|tsx|js|go|rs|md|json|ya?ml|toml|sh|sql|html|css)\b"
    r"|\b(traceback|stack trace|merge conflict|failing test|lint|type-?check|it|this|that)\b",
    re.I,
)
EXTERNAL = re.compile(
    r"\b(how do (other|most|people|teams|companies|engineers|firms|they)\b|in practice|real[- ]world|"
    r"industry|best practices?|standard(s| practice)?|regulat\w+|guidelines?|guidance|compliance|"
    r"vendors?|competitors?|state of the art|literature|papers?|what do(es)? (the )?(law|standard|spec)|"
    r"commonly|typically|usually|elsewhere|other (teams|companies|tools)|official docs?)\b",
    re.I,
)
# A polite request ("can you fix...") is a task, not an open question.
POLITE = re.compile(r"^\s*((please|can you|could you|would you|will you),?\s+)+", re.I)
ASKS = re.compile(r"^(how|what|why|which|who|when|where|does|is|are|should|(explain|describe|tell me) (how|what|why))\b", re.I)


def is_question(prompt):
    rest = POLITE.sub("", prompt)
    return bool(ASKS.search(rest)) or (rest == prompt and prompt.rstrip().endswith("?"))

ROUTES = [
    (
        "encode-corrections",
        re.compile(
            r"\b(from now on|going forward|actually,? (it|that|the|we)|correction:|that(’|')?s wrong|"
            r"not \w+,? (it(’|')?s|but)|rename \w+ to|call it|the (cap|limit|budget) is now|"
            r"i(’|')?ve decided|we decided|decision:|is now owned by|owner is now)",
            re.I,
        ),
        "append the owner's decision or correction to the durable record before you act on it",
    ),
    ("external-research-first", None, "search the public web first, then internal material; label each claim external, internal or inferred. Skip only if just the internal system can answer"),
    (
        "criteria-before-choice",
        re.compile(
            r"\b(which (\w+ ){0,3}(should|do) (we|i)|should (we|i) (use|pick|choose|switch|adopt|buy)|"
            r"\w+ (vs\.?|versus) \w+|compare (the )?(options|tools|models|libraries|vendors)|"
            r"recommend (a|an|the|one)|pick (a|one|between)|choose between)\b",
            re.I,
        ),
        "write the non-negotiable criteria before scoring any option",
    ),
    (
        "unattended-run-setup",
        re.compile(
            r"\b(overnight|while i(’|')?m (away|asleep|out|offline)|unattended|nobody (will be )?watching|"
            r"run (it|this) (until|till) (it(’|')?s )?done|keep going (until|without me)|leave it running)\b",
            re.I,
        ),
        "set the effort ceiling, a pass/fail done check and the pre-authorized places before launch",
    ),
    (
        "brief-and-forecast",
        re.compile(
            r"\b(how likely|what(’|')?s the (chance|probability|likelihood|odds)|what are the (chances|odds)|"
            r"forecast|predict|will (it|they|he|she|we|this|that) \w+|background on)\b",
            re.I,
        ),
        "claims first with quotes, then a counted base rate and the arithmetic",
    ),
]


def route(prompt):
    """Return [(skill, cue, action)] in precedence order. Empty list means no reminder."""
    hits = []
    for skill, pattern, action in ROUTES:
        if pattern is None:
            external = EXTERNAL.search(prompt)
            # shortcut: an unsure question routes to research, because the skill says
            # "unsure whether it applies, then it applies"; upgrade to a classifier
            # if the measured over-fire rate on real prompts is a problem.
            if external:
                hits.append((skill, external.group(0), action))
            elif is_question(prompt) and not INTERNAL.search(prompt):
                hits.append((skill, "open question, no internal anchor", action))
        else:
            match = pattern.search(prompt)
            if match:
                hits.append((skill, match.group(0), action))
    return hits


def reminder(hits):
    lines = ["Skill order for this prompt (a reminder, not a block). Apply in this order before answering:"]
    for number, (skill, cue, action) in enumerate(hits, 1):
        lines.append(f'{number}. {skill} (cue: "{cue.strip()}"): {action}.')
    return "\n".join(lines)


def evaluate(path):
    cases = json.loads(open(path, encoding="utf-8").read())["cases"]
    wrong = 0
    for case in cases:
        got = [skill for skill, _, _ in route(case["prompt"])]
        if "hook" in case and got != case["hook"]:
            wrong += 1
            print(f"MISMATCH {case['prompt']!r}: expected {case['hook']}, got {got}")
    checked = [case for case in cases if "hook" in case]
    other = [case for case in cases if "hook" not in case]
    fired = sum(1 for case in other if route(case["prompt"]))
    print(f"{len(checked)} hook cases checked; {wrong} mismatches")
    print(f"{fired} of {len(other)} prompts written for other skills also got a reminder")
    return 1 if wrong else 0


def main(argv):
    if len(argv) == 3 and argv[1] == "--eval":
        return evaluate(argv[2])
    try:
        event = json.load(sys.stdin)
        prompt = event["prompt"]
        if not isinstance(prompt, str):
            return 0
        hits = route(prompt)
    except Exception:  # fail open: a broken hook must never stop the prompt
        return 0
    if hits:
        name = event.get("hook_event_name")
        output = {"hookEventName": name if isinstance(name, str) else "UserPromptSubmit", "additionalContext": reminder(hits)}
        print(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
