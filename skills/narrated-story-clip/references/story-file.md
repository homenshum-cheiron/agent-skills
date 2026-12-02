# Story file and the files beside it

Four small files carry a clip from story to check. Synthetic copies are in the examples folder.

## Story

[story.json](../examples/story.json) is written by hand, before anything is recorded.

| Field | Meaning |
|---|---|
| `title` | What the clip shows. |
| `page` | The page to record. The example names one; the page is not included. |
| `voice.kind` | `stock` or `cloned`. |
| `voice.consent` | Needed for `cloned`: `speaker` and `date` (YYYY-MM-DD). |
| `key_phrases` | Phrases a listener must hear. Each one appears in a step's text. |
| `steps` | In order. Each has an `id` and `say`, the exact text spoken and shown. |

Rules:

- One step is one thing on screen. Its text has 40 words or fewer.
- No field names an audio file. A reference recording stays outside the work folder.
- Change the text here and nowhere else. The page and the speech step both read this file.

## What the page reports

[page-steps.json](../examples/page-steps.json) is saved by the recorder after the page says it is done.

| Field | Meaning |
|---|---|
| `done` | `true` when the story reached its end. |
| `steps` | The steps the page showed, each with `id`, `caption` and `start_ms`. |
| `end_ms` | When the last step ended. |

The page needs three hooks for this: a function that starts the story, a flag that turns true at the end, and a list of step start times measured by the page's own clock. Times are milliseconds from the start of the recording.

## Speech lengths

[durations.json](../examples/durations.json) maps each step id to the length of its audio file in milliseconds. Measure the files. Do not estimate from the word count.

## Transcript

[transcript.txt](../examples/transcript.txt) is the text a transcriber heard in the finished clip. Timestamps in square brackets are ignored by the check, and they are worth keeping: they show where a line landed.

## What each check compares

| Check | Compares | Fails when |
|---|---|---|
| `shape` | The story with the rules above | A step has no text or too much, a key phrase is in no step, the voice has no kind, a cloned voice has no consent, a field names a recording |
| `captions` | Story with page report | The page did not finish, the steps differ, a caption differs from the story, a start time does not rise |
| `fits` | Speech lengths with step slots | A line is longer than the time before the next step, or a length is missing |
| `heard` | Story text with transcript | Fewer than 90% of the expected words are heard in order, or more than one key phrase is missing |

The share of words heard uses the longest run of expected words that appear in the transcript in the same order, with other words allowed between them. Case and punctuation are ignored.
