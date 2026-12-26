#!/bin/bash
# 임포터 실행: tools/run.sh <작업> [인자...]
cd "$(dirname "$0")/.." && godot --headless --xr-mode off --path . --script res://tools/import.gd -- "$@" 2>&1 | grep -vE '^Godot|^$|OpenGL API|^   +at:'
