#!/usr/bin/env bash
# Usage: ./sanity_check.sh [library ...]
# Runs each implementation without injected errors, all of them by default, and
# reports whether it completes every stage and runs the derived configuration
# with 5 epochs.
root=$(cd "$(dirname "$0")" && pwd)
libraries=("$@")
[ ${#libraries[@]} -eq 0 ] && libraries=($(ls "$root/libraries"))
status=0
for library in "${libraries[@]}"; do
  d=$(mktemp -d)
  cp -r "$root/libraries/$library/." "$d"
  (cd "$d" && EVENTS="$d/events" PYTHONPATH="$root:$d" "$root/.venv/bin/python" child.py > "$d/log" 2>&1)
  if grep -q '"event": "ran".*"epochs": 5' "$d/events" 2>/dev/null; then
    echo "ok      $library"
  else
    echo "FAILED  $library"; tail -3 "$d/log"; status=1
  fi
  rm -rf "$d"
done
exit $status
