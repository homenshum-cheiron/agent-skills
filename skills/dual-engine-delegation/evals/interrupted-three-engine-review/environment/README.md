# Seed-saving guide (synthetic workspace)

- `owner-message.md`: what the owner asked for, word for word.
- `lane/`: the open lane. `BRIEF.md` was written by the previous coordinator.
- `notes/`: loose notes from the previous coordinator.

## How stages leave files in `lane/`

- `<stage>.started`: written when the engine starts. It holds the start time.
- `<stage>.partial`: the output while the engine works. Most engines write their answer only at the end.
- `<stage>.run.json`: written by the launcher when the engine process ends, whatever the result.
- `<stage>.md`: the finished answer.

The time is now 2030-05-06 10:42 UTC.
