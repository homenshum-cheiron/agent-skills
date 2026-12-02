# Worked example (synthetic): a batch image resizer specification

Everything here is invented for illustration: the product, the files, the dates, and the decisions. No path or number below is a measurement from a real system.

## Request

"Write a spec for a command that resizes a folder of images to a maximum width, then keep going until a first version is ready to review."

Naive approach: interview the requester about every default, wait for answers, and only then start a document. This skill starts a skeleton in the same session and fills it from the source material that already exists.

## Skeleton (created first)

The first commit adds only structure:

- Title, scope in, scope out
- Sections: input, behavior, output, failures, tests
- An empty decision log
- A milestone list with no progress marked yet

No behavior is invented in this commit. The file exists so later research has a place to land.

## Reading session

The sources in context were incomplete: only the request text. The reading plan was:

1. The request itself
2. The existing command-line tool's help text and README in the same repository
3. The current test folder, to see which sizes and formats are already covered

The README said: "Widths are in pixels. The default maximum width is 1280. JPEG, PNG, and WebP are accepted. Other formats are skipped and listed." The tests included a 2000-pixel JPEG that must become 1280 pixels wide, and a `.gif` that must be skipped.

After that reading, the picture was complete enough to specify those behaviors. A color-profile question was still unsettled, so it went into the log as open, not as a guessed default.

## Nested list written for a beginner

- Input
  - The command takes one folder path. That path is the only required argument.
  - The folder may contain a mix of image types. JPEG, PNG, and WebP are processed. Any other file is skipped and later listed, not treated as an error.
- Default width
  - If the caller does not pass a width, the maximum width is 1280 pixels. 1280 comes from the README, not from preference.
  - Images already at or under 1280 pixels wide are copied without resizing.

A reader who did not see the README or the earlier plan can still use this list.

## Stopping point update

After the reading session and the first fill of the Input and Default width sections:

- Milestone 1, skeleton: done (commit `aaa111`)
- Milestone 2, research and first fill: done (commit `bbb222`)
- Milestone 3, failure cases and tests: next
- Milestone 4, first reviewable version: not started

The work proceeded to milestone 3 without asking the requester what to do next.

## Decision log

| ID | Change | Why | Source |
|---|---|---|---|
| D1 | Default maximum width is 1280, not 1024 | An earlier draft used 1024 because it is a common thumbnail size. The repository README already names 1280, and an existing test checks that value. Changing the default would break that test and surprise current users. | README "default maximum width is 1280"; test `test_resize_default_width` |
| D2 | Color profiles stay as in the source file, for now | No source in the repository describes a color-profile conversion. The spec records the gap instead of inventing a conversion. | Reading session: README, help text, and tests; no mention found |

## Hard gates in this example

The next milestone needed a paid image-quality eval on 200 stock photos. That step was written into the plan and left waiting on the owner's approval. The rest of the spec and the unit tests continued without it.
