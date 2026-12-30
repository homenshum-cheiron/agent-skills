---
name: narrated-story-clip
description: "Use when a short narrated clip must show a page or feature one step at a time: keep the story as a data file, make the page report its own step timings, fit each spoken line to its step, and check the finished clip by transcribing it before you say it works."
---

# Narrated story clip

A reviewer has two minutes. A screen recording with a voice explains a flow faster than a page of text. The usual failures are quiet ones: the voice runs ahead of the screen, a caption says something different from the voice, or the last line is cut off. Nobody notices until the reviewer does.

This skill gives the order of work and four checks. It ships no recorder, speech engine, transcriber or encoder. Use the ones you have.

## Steps

1. **Write the story as a file.** One [story file](references/story-file.md) holds the title, the steps in order, the exact text to say at each step, and the key phrases a listener must hear. One step is one thing on screen and 40 words or fewer. The page and the voice both read this file, so they cannot drift apart. Run `shape`.
2. **Make the page report itself.** The page under record exposes three things: a way to start the story, a flag that says it finished, and the time at which each step started. It shows each step's text as its caption. Do not guess timings from outside the page.
3. **Record once, headless.** Drive the page with a browser tool that records video. Use a fixed window size. Wait for the done flag, then save what the page reported as `page-steps.json`. Run `captions`.
4. **Speak each line.** Make one audio file for each step. Use a stock synthetic voice for a draft. Measure each file's length in milliseconds.
5. **Fit.** Run `fits`. A line that is longer than its step's slot would talk over the next step. Hold that step longer or shorten the line, then record again. Do not speed up the audio to hide the overrun.
6. **Join.** Place each line at its step's start time. Mix to one audio track and attach it to the video. Keep the video's own length.
7. **Check the finished clip.** Transcribe the final file with timestamps on. Run `heard`. Then pull one frame shortly after each step's start and look at it: is the caption for that step on screen?
8. **Claim only what you checked.** Say which checks ran, the share of words heard, and which key phrase is missing, if any.

## Commands

```sh
python3 skills/narrated-story-clip/scripts/check_story.py shape skills/narrated-story-clip/examples/story.json
python3 skills/narrated-story-clip/scripts/check_story.py captions skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/page-steps.json
python3 skills/narrated-story-clip/scripts/check_story.py fits skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/page-steps.json skills/narrated-story-clip/examples/durations.json
python3 skills/narrated-story-clip/scripts/check_story.py heard skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/transcript.txt
```

`heard` passes when 90% or more of the expected words appear in the transcript in order, and at most one key phrase is missing. A transcriber spells some words in its own way, so an exact match is the wrong test. Exit 0 is a pass, exit 1 lists findings, exit 2 means an input could not be read or has an entry of the wrong type.

See the [worked example](examples/worked.md).

## Voices and consent

- A stock synthetic voice needs no one's permission. Use it by default.
- A cloned voice needs the speaker's consent for this use, recorded with their name and the date. The `shape` check refuses a cloned voice without it.
- The reference recording of a person's voice is personal data. It stays outside the work folder and outside every repository. The story file never names it.
- Say in the clip's description that the voice is synthetic.
- For how an AI voiceover should sound, see [natural voice](references/natural-voice.md).

## Story shape and pacing

- Open with a layered hook: the topic, then a confident claim, then the payoff for the viewer, then a number, then credibility. The claim and every number must be true and checked.
- Lead with the result, and tell a short story: the problem, what was done, and the result.
- Pace the clip like a loading bar: a fast start with the result, a slower middle for the detail and evidence, and a fast finish with a quick recap.
- Talk like a person, use simple words, open on a strong visual, and keep the visuals changing.
- An edited narrated clip explains a result. It cannot replace a required live recording or a missing check. Show the payoff within two or three seconds, keep explanatory slides apart from unframed product footage, and never present separate examples as one live run. If `proof-before-review` is loaded, follow its evidence loop.

## Limits

- The checks read text and numbers. They do not look at the video. The frame check in step 7 is a person's job.
- No check covers the join of sound and picture. `heard` drops the transcript's timestamps, so a line that is spoken over the wrong step still passes. Compare the transcript times with the step starts by eye.
- A transcript can pass while the voice sounds wrong: flat, clipped or mispronounced. Listen to it once.
- A clip shows one path through a page. It is a demonstration, not a test of the feature.
- Nothing here publishes or sends the clip. Sharing it is a separate decision.
