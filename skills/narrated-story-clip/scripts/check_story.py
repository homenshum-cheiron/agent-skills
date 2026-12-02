#!/usr/bin/env python3
"""Checks for a narrated story clip. Reads local JSON and text files only.

  check_story.py shape STORY.json
  check_story.py captions STORY.json PAGE_STEPS.json
  check_story.py fits STORY.json PAGE_STEPS.json DURATIONS.json
  check_story.py heard STORY.json TRANSCRIPT.txt [--min-share 0.9]

Exit 0: passed. Exit 1: findings, one per line. Exit 2: usage, unreadable input, or an entry of the wrong type.
It does not record, speak, transcribe or encode anything.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAX_WORDS = 40
AUDIO = re.compile(r"\.(wav|mp3|m4a|flac|ogg|aiff?)$", re.I)


def words(text):
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", text.lower())


def lcs(a, b):
    """Length of the longest common subsequence: expected words heard, in order."""
    row = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], prev + 1 if x == y else max(row[j], row[j - 1])
    return row[-1]


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def steps_of(story):
    steps = story.get("steps") if isinstance(story, dict) else None
    return steps if isinstance(steps, list) else []


def shape(story):
    issues, steps = [], steps_of(story)
    if not isinstance(story, dict) or not str(story.get("title", "")).strip():
        issues.append("story: needs a title")
    if not steps:
        return issues + ["story: needs a nonempty list of steps"]
    ids = [s.get("id") if isinstance(s, dict) else None for s in steps]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        issues.append("step: every step needs its own id")
    for s in steps:
        say = s.get("say") if isinstance(s, dict) else None
        if not isinstance(say, str) or not words(say):
            issues.append(f"step: {s.get('id') if isinstance(s, dict) else '?'} needs the text to say")
        elif len(words(say)) > MAX_WORDS:
            issues.append(f"step: {s.get('id')} says {len(words(say))} words (limit {MAX_WORDS}); split the step")
    spoken = " ".join(words(" ".join(s.get("say", "") for s in steps if isinstance(s, dict) and isinstance(s.get("say"), str))))
    phrases = story.get("key_phrases", []) if isinstance(story, dict) else []
    if not isinstance(phrases, list) or not phrases:
        issues.append("key-phrase: name one key phrase or more that a listener must hear")
    else:
        for phrase in phrases:
            if not isinstance(phrase, str) or " ".join(words(phrase)) not in spoken:
                issues.append(f"key-phrase: '{phrase}' is not in any step's text")
    voice = story.get("voice") if isinstance(story, dict) else None
    kind = voice.get("kind") if isinstance(voice, dict) else None
    if kind not in ("stock", "cloned"):
        issues.append("voice: kind must be 'stock' or 'cloned'")
    elif kind == "cloned":
        consent = voice.get("consent")
        if not (isinstance(consent, dict) and str(consent.get("speaker", "")).strip()
                and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(consent.get("date", "")))):
            issues.append("voice: a cloned voice needs consent with the speaker and a date (YYYY-MM-DD)")
    if any(AUDIO.search(s.strip()) for s in strings(story)):
        issues.append("voice: do not name a recording in the story file; a reference recording stays outside the work folder")
    return issues


def captions(story, page):
    issues, steps = [], steps_of(story)
    shown = page.get("steps") if isinstance(page, dict) else None
    if not isinstance(page, dict) or page.get("done") is not True:
        issues.append("page: the done flag is not true, so the recording may have stopped early")
    if not isinstance(shown, list) or not all(isinstance(s, dict) for s in shown + steps):
        return issues + ["page: needs the list of steps it showed, and each step must be an object"]
    if [s.get("id") for s in shown] != [s.get("id") for s in steps]:
        return issues + ["page: the steps shown are not the story's steps in the same order"]
    last = -1
    for want, got in zip(steps, shown):
        if " ".join(str(got.get("caption", "")).split()) != " ".join(str(want.get("say", "")).split()):
            issues.append(f"caption: {want['id']} shows text that differs from the story")
        start = got.get("start_ms")
        if isinstance(start, bool) or not isinstance(start, (int, float)) or start <= last:
            issues.append(f"timing: {want['id']} needs a start_ms after the step before it")
        else:
            last = start
    return issues


def fits(story, page, durations):
    issues = captions(story, page)
    if issues:
        return issues
    shown, end = page["steps"], page.get("end_ms")
    if isinstance(end, bool) or not isinstance(end, (int, float)) or end <= shown[-1]["start_ms"]:
        return ["timing: the page needs end_ms after the last step starts"]
    bounds = [s["start_ms"] for s in shown] + [end]
    for i, step in enumerate(shown):
        length = durations.get(step["id"]) if isinstance(durations, dict) else None
        slot = bounds[i + 1] - bounds[i]
        if isinstance(length, bool) or not isinstance(length, (int, float)) or length <= 0:
            issues.append(f"fit: no speech length for {step['id']}")
        elif length > slot:
            issues.append(f"fit: {step['id']} speaks for {length:g} ms in a {slot:g} ms slot; "
                          f"hold the step {length - slot:g} ms longer or shorten the line")
    return issues


def heard(story, transcript, min_share=0.9):
    expected = [w for s in steps_of(story) for w in words(s.get("say", ""))]
    got = words(re.sub(r"\[[^\]\n]*\]", " ", transcript))      # drop [start -> end] timestamps
    if not expected:
        return ["story: nothing to hear"], 0.0, []
    share = lcs(expected, got) / len(expected)
    said = " " + " ".join(got) + " "
    missing = [p for p in story.get("key_phrases", []) if " " + " ".join(words(p)) + " " not in said]
    issues = []
    if share < min_share:
        issues.append(f"heard: {share:.1%} of the expected words were heard in order (need {min_share:.0%})")
    if len(missing) > 1:
        issues.append("heard: more than one key phrase is missing: " + "; ".join(missing))
    return issues, share, missing


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv):
    try:
        command, args = argv[1], argv[2:]
        if command == "shape" and len(args) == 1:
            issues = shape(load(args[0]))
        elif command == "captions" and len(args) == 2:
            issues = captions(load(args[0]), load(args[1]))
        elif command == "fits" and len(args) == 3:
            issues = fits(load(args[0]), load(args[1]), load(args[2]))
        elif command == "heard" and len(args) in (2, 4) and (len(args) == 2 or args[2] == "--min-share"):
            share_needed = float(args[3]) if len(args) == 4 else 0.9
            issues, share, missing = heard(load(args[0]), Path(args[1]).read_text(encoding="utf-8"), share_needed)
            print(f"heard {share:.1%} of expected words in order; key phrases missing: {', '.join(missing) or 'none'}")
        else:
            raise IndexError
    except IndexError:
        print(__doc__.strip())
        return 2
    except (OSError, UnicodeError, ValueError) as error:
        print(f"cannot read input: {error}")
        return 2
    except (AttributeError, TypeError, KeyError) as error:
        print(f"malformed input: an entry has the wrong type: {error}")
        return 2
    for issue in issues:
        print(issue)
    print(f"{len(issues)} finding(s)" if issues else "ok")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
