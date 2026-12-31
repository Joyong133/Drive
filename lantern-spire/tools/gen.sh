#!/bin/bash
# build monsters in parallel (2 at a time), import, render sheets:  gen.sh mode name...
cd "$(dirname "$0")"; M=$1; shift; SP=${SP:-/tmp/claude-0/s/823354691002/scratchpad}
printf '%s\n' "$@" | NUMBA_NUM_THREADS=2 xargs -P 3 -I{} python3 -W ignore build_monsters.py {} 2>&1 | grep -v "^$"
[ "$M" = none ] && exit 0
cd ../game; timeout 200 godot --headless --import --path . >/dev/null 2>&1
printf '%s\n' "$@" | xargs -P 4 -I{} timeout 40 gdx --path . res://dev/viewer.tscn -- {} $SP/%s_$M.png $M 2>&1 | grep -E "SCRIPT|ERROR"
true
