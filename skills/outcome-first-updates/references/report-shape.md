# Report shape and validation

The shapes and validation checks below are for a saved report, page or long write-up, not for a chat reply or a short status. The short-form reporting section at the end has its own scope.

## Source and attribution

The four document shapes below follow Notion Labs' `research-documentation` skill in [makenotion/claude-code-notion-plugin](https://github.com/makenotion/claude-code-notion-plugin/tree/016c74ffc568920a385186fb9d2d9d2801e0be09/skills/notion/research-documentation), read at commit `016c74f` on 12 Nov 2026. Its `plugin.json` declares the MIT license; the repository had no separate license file at that commit. This page is an original summary. It does not copy the templates. Read them at the link.

## Pick one shape by purpose

- **Quick brief.** A direct answer or a status. A few sentences, key points, actions, a short source list.
- **Research summary.** The default. A short summary, three to five findings with their evidence, analysis, conclusions and next steps, sources.
- **Comparison.** What is compared, a matrix on shared criteria, pros and cons per option, a recommendation with its reason, sources.
- **Comprehensive report.** Summary, background, method, findings, evidence, implications, ranked recommendations, appendix.

Whatever the shape, keep these apart: the summary first; what is decided and what is only proposed (and who decides); the detail; evidence and sources apart from illustrative examples; open questions and placeholders with owners; next steps; grouped sources with links at the end. Leave out a section that would be empty or repeat another. There is no minimum length.

## Validate an existing report

Read it first and do not edit while checking. Mark each check pass, fail or not applicable, with the heading or line behind each fail.

0. Which shape fits its purpose? Judge the rest against that shape.
1. The shape's sections are present and in order.
2. The first screen states the answer, status or decision in plain words.
3. Decided and proposed items sit in separate, labelled places.
4. Measured or sourced facts are apart from illustrative examples, and illustrative values are labelled.
5. Material claims cite their source next to the text.
6. A grouped source list exists with links a reader can open. Local file paths alone fail.
7. Each placeholder or open question names an owner.
8. Next steps name an owner or a done-when.
9. Terms, acronyms and code names are explained on first use or linked.
10. The page says when it was last checked, and later updates are reflected in the summary. A summary contradicted by an appended log fails.

Report a table of check, result and reason, then the top three fixes in priority order. Fix only when you are allowed to edit; otherwise hand the list to the owner.

## Short-form reporting

Use this for reports, decks, artifacts and videos that report on work. A chat reply or a short status keeps its own shape: the thread's own format, the succinct status shape, or the work-reply format.

- **Open with a layered hook.** Build the opening line in layers: the topic, then a confident claim, then the payoff for the reader, then a number (for example "three things"), then credibility (synthetic example: "after checking 1,200 entries"). The claim and every number must be true and checked. Drop a layer rather than invent one.
- **Lead with the result.** Put the outcome in the first line or the first screen, before the background.
- **Tell a short story.** Say what the problem was, what was done, and what the result is, in plain words and with some feeling.
- **Pace it like a loading bar.** Start fast with the result, slow down in the middle for the detail and the evidence, and finish fast with a quick recap.
- **Keep it human.** Talk like a person, use simple words, and keep any visuals changing.
- **Natural voice for narrated videos.** An AI voiceover on a clip, update video or walkthrough sounds like a person recording on a phone: built-in phone mic 25 to 40 cm away, short room reflections, mild auto-gain pumping with a gentle swell on emphasis, natural breaths and pacing, small mouth sounds, steady ambience 20 to 25 dB below the voice, no music or studio polish, never normalized or denoised. Skip handling sounds on screen recordings, always label an AI voice as AI, and paid voice generation needs the owner's approval and stays within a recorded spend cap.
