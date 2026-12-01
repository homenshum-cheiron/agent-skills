# Worked example (synthetic)

The page, the neighbour and every number are invented. No clip, audio or recording is included. The files are the kind that each step would leave behind: [story.json](story.json), [page-steps.json](page-steps.json), [durations.json](durations.json) and [transcript.txt](transcript.txt).

## The request

A street shares one bike repair stand. Someone built a booking page and wants a 15-second clip for the street's newsletter that shows how a booking works.

## The weak result

A screen recording is made by hand, and a voice track is laid over it afterwards. The voice starts its third line while the second step is still on screen. The page's caption says "10:00" and the voice says "ten o'clock". Nobody checks the finished file.

## The story file first

Three steps, one sentence each, and three key phrases: "repair stand", "ten o'clock" and "turns grey".

```text
$ python3 skills/narrated-story-clip/scripts/check_story.py shape skills/narrated-story-clip/examples/story.json
ok
```

## After the recording

The page reported that it finished, and when each step started: 0, 6200 and 10400 ms, ending at 15600 ms.

```text
$ python3 skills/narrated-story-clip/scripts/check_story.py captions skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/page-steps.json
ok
```

## Fit

The three audio files were 5600, 3900 and 4700 ms long. The slots are 6200, 4200 and 5200 ms, so each line fits.

In an earlier take the second line was 4900 ms long. The check said:

```text
fit: s2 speaks for 4900 ms in a 4200 ms slot; hold the step 700 ms longer or shorten the line
```

The line was shortened by three words and spoken again. The audio was not sped up.

## The finished clip

The transcriber wrote "neighbor" and "gray" where the story has "neighbour" and "grey".

```text
$ python3 skills/narrated-story-clip/scripts/check_story.py heard skills/narrated-story-clip/examples/story.json skills/narrated-story-clip/examples/transcript.txt
heard 95.0% of expected words in order; key phrases missing: turns grey
ok
```

That passes: 38 of 40 words, and one key phrase missing. The missing phrase is a spelling difference, which a person confirmed by listening.

A clip whose last line was cut off would read differently. With only the first two lines in the transcript, the check prints "heard 65.0% of expected words in order" and exits 1.

## What was claimed

"The clip passed shape, captions, fit and heard (95% of words; 'turns grey' was transcribed as 'turns gray'). One frame was checked for each step. The voice is a stock synthetic voice." Nothing was said about how the page behaves outside this one path.
