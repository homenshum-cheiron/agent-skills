#!/usr/bin/env bash
# Sourced by lane.sh. The caller defines required_checks, current_diff, dispatch and stopped.
# Each command reserves its input before it runs. A recorder error leaves the
# reservation or batch open, so the launcher cannot claim a clean result.
# Match saved_revision in diagnoses.py before dispatch, including on a retry.
read_revision() {
  local value
  single_files "$1" && IFS= read -r value < "$1" &&
    [[ "$value" =~ ^[0-9a-f]{40}([0-9a-f]{24})?$ ]] &&
    printf '%s\n' "$value" | cmp -s "$1" - && printf '%s\n' "$value"
}
run_checks() (
  : "${failures:?}" "${lane:?}" "${run:?}" "${pin:?}" "${snapshot:?}"
  local pending="$failures.pending" log=$1 output known=${2-} number status=0 unavailable=0 ids=" "
  number=${failures##*/failures-}
  number=${number%.txt}
  # The executor may report success even when the recorder could not start.
  # Reserve the batch first. Only a complete batch clears this marker.
  [ ! -L "$log" ] && [ ! -L "$failures" ] && [ ! -L "$pin" ] && [ ! -L "$pending" ] || exit 126
  # An earlier attempt may still need the command list for recovery.
  [ ! -e "$log.running" ] && [ ! -L "$log.running" ] && (set -C; : > "$log.running") || exit 126
  if [ -n "$known" ]; then
    [ "$known" = "$(read_revision "$lane/start-$number.revision")" ] || exit 126
  fi
  # shellcheck source=/dev/null
  source "${run%/*}/clear-credentials.sh" || exit 126
  cd "$WORKTREE" || exit 126
  local boundary=checks
  [ -z "$known" ] || boundary=execute
  # A refused command never ran. Preserve its reservation separately so
  # recovery cannot mistake it for an interrupted command.
  # shellcheck disable=SC2329
  run_one() {
    trap - EXIT
    # A shell function or builtin has started even if it returns 126/127.
    # For an external program only a failed exec establishes a launch error.
    case "$(type -t -- "$1")" in
      builtin|function)
        ( "$@" ) >| "$output" 2>&1
        code=$? ;;
      *)
        local outcome
        outcome=$(python3 -I -B -c '
import subprocess, sys
with open(sys.argv[1], "wb") as output:
    try:
        child = subprocess.Popen(sys.argv[2:], stdout=output, stderr=subprocess.STDOUT)
    except OSError as error:
        output.write((str(error) + "\n").encode(errors="replace"))
        print(127 if isinstance(error, FileNotFoundError) else 126, "launch-failed")
    else:
        status = child.wait()
        print(status if status >= 0 else 128 - status)
' "$output" "$@") || exit 126
        [[ "$outcome" =~ ^[0-9]+(\ launch-failed)?$ ]] || exit 126
        code=${outcome%% *}
        launch=${outcome#"$code"} ;;
    esac
  }
  # The required_checks callback in lane.sh invokes check.
  # shellcheck disable=SC2329
  check() {
    local id=$1 checked code command_hash launch=
    shift
    [[ "$id" =~ ^[a-zA-Z0-9_-]+$ && "$ids" != *" $id "* && $# -gt 0 ]] || exit 126
    ids="$ids$id "
    may_start "$boundary"
    output=$(mktemp "$lane/check-$id.XXXXXXXX") || exit 126
    # Capture the input before the command runs. Never reconstruct it from a later worktree.
    current_diff > "$output.diff" &&
      checked=$(git hash-object --no-filters "$output.diff") || exit 126
    if [ -e "$pin" ] || [ -L "$pin" ]; then
      [ "$checked" = "$(read_revision "$pin")" ] || exit 126
    fi
    # Bind the exact argument vector to both records before dispatch.
    command_hash=$(printf '%s\0' "$@" | git -C "$WORKTREE" hash-object --stdin) &&
      [[ "$command_hash" =~ ^[0-9a-f]+$ && ${#command_hash} -eq ${#checked} ]] &&
      printf '%s %s\n' "${output##*/}" "$command_hash" >> "$log.running" || exit 126
    # Publish whole versions of the reservation. Never expose a torn line.
    [ ! -e "$pending" ] && [ ! -L "$pending" ] &&
      printf '%s: %s %s %s\n' "$checked" "${output##*/}" "${log##*/}" "$command_hash" > "$output.start" &&
      mv -n "$output.start" "$pending" && [ ! -e "$output.start" ] || exit 126
    trap 'mv -n "$pending" "$output.unstarted"' EXIT
    dispatch "$boundary" run_one "$@"
    add_row "$output.exit" "$checked: ${log##*/} exited $code (${output##*/})$launch"
    if [ "$code" -ne 0 ]; then record_failure "$@"; fi
    python3 -I -B "${run%/*}/diagnoses.py" "$lane" "$number" record "${output##*/}" || exit 126
  }
  # shellcheck disable=SC2329
  add_row() {
    { cat "$pending" && echo "$2"; } > "$1" && mv "$1" "$pending" || exit 126
  }
  # Called only by the check callback above.
  # shellcheck disable=SC2329
  record_failure() { # check's locals still identify this command and its input
    local digest raw
    # Keep the first failure. A command that could not start takes precedence.
    [ "$status" -ne 0 ] || status=$code
    [ -z "$launch" ] || unavailable=$code
    # Stable case labels from unittest, pytest or a check that prints FAIL: case-name.
    # Keep timing, tracebacks and other incidental output out of the key.
    digest=$( {
      printf '%s\0' "$@" &&
      LC_ALL=C sed -En '/^(FAIL: |ERROR: |FAILED |ERROR |AssertionError: |E +assert )/p' "$output" |
        sed -E 's/0x[[:xdigit:]]{6,}/[address]/g; s@/[^ ]*/tmp[^ /]*@[temporary]@g' | LC_ALL=C sort
    } | git hash-object --stdin) || exit 126
    raw=$(git hash-object --no-filters "$output") || exit 126
    add_row "$output.key" "| $checked $id $code $digest | $raw"
  }
  required_checks || exit 126
  [ "$ids" != " " ] || exit 126
  [ "$unavailable" -eq 0 ] || exit "$unavailable"
  single_files "$log.running" && mv -n "$log.running" "$output.batch" &&
    [ ! -e "$log.running" ] && single_files "$output.batch" || exit 126
  exit "$status"
)
recover_check() {
  : "${round:?}"
  [ -e "$failures.pending" ] || [ -L "$failures.pending" ] || return 0
  python3 -I -B "${run%/*}/diagnoses.py" "$lane" "$round" recover "" ||
    stopped review "cannot preserve the interrupted check"
}
