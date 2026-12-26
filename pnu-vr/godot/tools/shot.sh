#!/bin/bash
# tools/shot.sh <장면> <출력폴더> <카메라...>
cd "$(dirname "$0")/.." && xvfb-run -a -s "-screen 0 1280x800x24" godot --rendering-driver opengl3 --xr-mode off --audio-driver Dummy --path . --script res://tools/shot.gd -- "$@" 2>&1 | grep -vE '^Godot|^$|OpenGL API|^   +at:'
