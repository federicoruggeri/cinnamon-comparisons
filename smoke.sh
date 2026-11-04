#!/usr/bin/env bash
# Usage: ./smoke.sh <framework>  -- run one implementation unmodified.
root=$(cd "$(dirname "$0")" && pwd)
d=$(mktemp -d) && cp -r "$root/frameworks/$1/." "$d" && cd "$d" &&
EVENTS="$d/events" PYTHONPATH="$root:$d" "$root/.venv/bin/python" child.py "${@:2}" 2>&1 | tail -4
cat "$d/events" 2>/dev/null
