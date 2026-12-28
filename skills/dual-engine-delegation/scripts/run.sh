#!/usr/bin/env bash
# Run one stage of a file-based lane and record how it ended.
#
#   run.sh --lane DIR --stage NAME [--prompt FILE] [--result FILE] [--apply] -- COMMAND [ARG...]
#
# Without --apply it only prints the plan. It contains no engine command, sets no
# permission mode, schedules nothing and starts only the COMMAND you give it.
#
# Files it writes in DIR, in this order:
#   NAME.started    claim; a second start of the same stage is refused
#   NAME.partial    output while the command runs (may stay empty for minutes)
#   NAME.err        error stream
#   NAME.md         the output, renamed from NAME.partial only on success
#   NAME.run.json   written last; its presence means the stage has ended
#
# --prompt FILE  is given to the command on standard input (default: empty input).
# --result FILE  a file name in DIR that the worker writes itself, such as RESULT-1.md.
#                Standard output is then kept as an event stream in NAME.events.jsonl.
#
# Exit: 0 completed, 1 failed or not recorded, 2 bad usage, 3 an earlier stage file exists, 4 owner stop.
set -u
engine_umask="$(umask)"
umask 077

die() { echo "run.sh: $1" >&2; exit "${2:-2}"; }

lane="" stage="" prompt="/dev/null" result="" apply=0
while [ $# -gt 0 ]; do
  case "$1" in
    --lane|--stage|--prompt|--result)
      [ $# -ge 2 ] || die "$1 needs a value"
      case "$1" in
        --lane) lane="$2" ;;
        --stage) stage="$2" ;;
        --prompt) prompt="$2" ;;
        --result) result="$2" ;;
      esac
      shift 2 ;;
    --apply) apply=1; shift ;;
    --) shift; break ;;
    -h|--help) awk 'NR > 1 { if (!/^#/) exit; sub(/^# ?/, ""); print }' "$0"; exit 0 ;;
    *) die "unknown option: $1 (put the command after --)" ;;
  esac
done

[ $# -gt 0 ] || die "no command after --"
[ -d "$lane" ] || die "lane folder not found: ${lane:-<none>}"
# grep checks each line, so a name with a line break would pass on its first line.
case "$stage$result" in *$'\n'*) die "a name must be one line" ;; esac
printf '%s' "$stage" | LC_ALL=C grep -Eqx '[a-z0-9][a-z0-9-]*' || die "stage must be lowercase letters, digits and hyphens"
[ -r "$prompt" ] || die "prompt file not readable: $prompt"
scripts=$(dirname "$0")
read -r -a stage_files < "$scripts/stage-files.txt" || die "cannot read the stage file list"
if [ -n "$result" ]; then
  printf '%s' "$result" | LC_ALL=C grep -Eqx '[A-Za-z0-9][A-Za-z0-9._-]*' || die "result must be a plain file name in the lane folder"
  # Reserve the same names on case-sensitive and case-insensitive volumes.
  folded=$(printf '%s' "$result" | LC_ALL=C tr '[:upper:]' '[:lower:]') || die "cannot check result name"
  case "$folded" in
    "$stage".*|stop) die "result must not replace a reserved file" ;;
  esac
  for suffix in "${stage_files[@]}"; do
    if [ "$suffix" != md ]; then
      case "$folded" in *."$suffix") die "result must not replace a stage record" ;; esac
      # A missing start file does not release an earlier stage's output.
      if [[ "$folded" = *.md ]]; then
        other="$lane/${result%.*}.$suffix"
        [ ! -e "$other" ] && [ ! -L "$other" ] || die "another stage owns $result" 3
      fi
    fi
  done
fi
lane="$(cd "$lane" && pwd)" || die "cannot open the lane folder"
case "$prompt" in /*) ;; *) prompt="$PWD/$prompt" ;; esac

# shellcheck source=/dev/null
source "$scripts/dispatch.sh" || die "could not load dispatch"
# Remove keys and cloud routes inherited from this shell, so that the CLI falls back to its own login.
# This cannot prove which account is billed.
# The helper is checked separately because the runner can start in any directory.
# shellcheck source=/dev/null
source "$scripts/clear-credentials.sh" || die "could not clear credentials"
# These select a login that somebody chose. They are kept, and only the name is shown.
login=""
for name in CLAUDE_CONFIG_DIR CODEX_HOME; do [ -z "${!name:-}" ] || login="$login $name"; done
login_note="the default of the command"; [ -z "$login" ] || login_note="chosen with$login"

out="$lane/$stage.md"; stream="$lane/$stage.partial"
if [ -n "$result" ]; then out="$lane/$result"; stream="$lane/$stage.events.jsonl"; fi
absent() { [ ! -e "$1" ] && [ ! -L "$1" ]; }
for suffix in "${stage_files[@]}"; do
  [ "$suffix" != md ] || [ -n "$result" ] || continue
  absent "$lane/$stage.$suffix" || die "$stage.$suffix already exists; use a new stage name" 3
done
[ ! -L "$out" ] || die "$(basename "$out") is a link; the result must be a file in the lane folder"
# A named result can update a file in place. It must not alias another
# stage's evidence or point to a directory, device or pipe.
if [ -n "$result" ] && [ -e "$out" ]; then
  single_files "$out" || die "result must be a single regular file" 3
fi
# A stage called "brief" would replace BRIEF.md on a disk that ignores case.
[ -n "$result" ] || [ ! -e "$out" ] || die "$stage.md already exists; use a new stage name" 3

echo "lane:    $lane"
echo "stage:   $stage"
echo "result:  $(basename "$out")"
echo "cleared:${cleared:- nothing was set}"
echo "login:   $login_note"
if [ "$apply" -eq 0 ]; then
  printf 'command:'; printf ' %q' "$@"; echo
  echo "Dry run. Nothing was started. Add --apply to run it."
  exit 0
fi

now() { date '+%Y-%m-%dT%H:%M:%S%z'; }
fingerprint() { if [ -f "$out" ]; then cksum < "$out"; else echo none; fi; }

# Until the command runs, a signal is only noted. Without this, one that arrives between the claim
# and the start would leave a stage with no record, or an engine that nobody stops.
early=0
trap 'early=1' HUP INT TERM

started="$(now)"
# Protect every redirect, including the atomic claim when two starts race.
set -C
( echo "$started" > "$lane/$stage.started" ) 2>/dev/null \
  || die "stage $stage was already started; read its state before you start another" 3

publish() {
  # mv -n can exit zero when it skipped the rename.
  [ -f "$1" ] && [ ! -L "$1" ] && absent "$2" &&
    mv -n "$1" "$2" && absent "$1" && [ -f "$2" ] && [ ! -L "$2" ]
}

finish() { # exit code, status, reason
  local digest=""
  if [ "$2" = completed ]; then
    digest=$(python3 -I -B -c 'import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest())' < "$out") ||
      die "cannot fingerprint the result of $stage" 1
  fi
  if ! { absent "$lane/$stage.run.json.tmp" &&
         printf '{"stage": "%s", "status": "%s", "exit_code": %s, "reason": "%s", "result": "%s", "started": "%s", "finished": "%s", "sha256": "%s"}\n' \
           "$stage" "$2" "$1" "$3" "$(basename "$out")" "$started" "$(now)" "$digest" > "$lane/$stage.run.json.tmp" &&
         publish "$lane/$stage.run.json.tmp" "$lane/$stage.run.json"; }; then
    die "the run record of $stage could not be written; the stage does not count as completed" 1
  fi
  echo "$stage: $2 (exit $1${3:+, $3})"
}

child=""
# To the process group of the command, or to the command alone if the system gave it no group.
send() { kill -"$1" -- "-$child" 2>/dev/null || kill -"$1" "$child" 2>/dev/null; }
stop_group() { # TERM, up to 5 seconds to end cleanly, then KILL; 0 when no process is left
  send TERM
  for tick in {1..60}; do
    send 0 || return 0
    # One TERM misses a process that the command was forking at that moment, so what outlives the command gets it again.
    kill -0 "$child" 2>/dev/null || send TERM
    [ "$tick" -ne 50 ] || send KILL
    sleep 0.1
  done
  return 1
}
interrupted() {
  trap '' HUP INT TERM
  reason="interrupted"
  [ -z "$child" ] || stop_group || reason="interrupted, and a process of this stage may still run"
  finish 143 failed "$reason"
  exit 1
}

# The launcher already checked before calling us. Setup and fingerprinting
# can take time. Check again just before forking, after claiming this stage.
owner_deadline=${LANE_DEADLINE:-0}
may_start() {
  if ! owner_allows_start "$lane" "$owner_deadline"; then
    finish 4 failed "owner limit reached before launch"
    exit 4
  fi
}
start_child() {
  ( set +C; umask "$engine_umask"; exec "$@" ) < "$prompt" > "$stream" 2> "$lane/$stage.err" &
  child=$!
}
before="$(fingerprint)"
export LANE_DIR="$lane" STAGE="$stage"
# shortcut: no time limit here, add one in COMMAND when a stage may hang unattended.
# set -m gives the command its own process group, so an interruption also stops what it started.
[ "$early" -eq 0 ] || interrupted
set -m
dispatch "$stage" start_child "$@"
set +m
trap interrupted HUP INT TERM
[ "$early" -eq 0 ] || interrupted
wait "$child"; code=$?
trap '' HUP INT TERM

if [ "$code" -ne 0 ]; then
  finish "$code" failed "command failed"; exit 1
fi
# A successful result cannot repair a missing, shared or rewritten claim.
claim="$lane/$stage.started"
unused="$lane/$stage.events.jsonl"
[ -z "$result" ] || unused="$lane/$stage.partial"
if ! absent "$unused" || ! single_files "$claim" "$stream" "$lane/$stage.err" || ! printf '%s\n' "$started" | cmp -s "$claim" -; then
  finish 0 failed "start record or stream missing, linked or changed"; exit 1
fi
if [ -z "$result" ]; then
  if ! grep -q '[^[:space:]]' "$stream"; then
    finish 0 failed "no result text"; exit 1
  fi
  if ! publish "$stream" "$out"; then
    finish 0 failed "result could not be published"; exit 1
  fi
fi
# The worker can create a new alias after the initial checks.
if ! single_files "$out" || ! grep -q '[^[:space:]]' "$out" 2>/dev/null; then
  finish 0 failed "no result text"; exit 1
fi
if [ -n "$result" ] && [ "$(fingerprint)" = "$before" ]; then
  finish 0 failed "result file was not changed by this stage"; exit 1
fi
finish 0 completed ""
