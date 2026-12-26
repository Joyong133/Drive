#!/bin/bash
# sim.sh "<명령들>"  -> scratchpad/shots/sim/
O=/tmp/claude-0/s/083576543665/scratchpad/shots/sim; mkdir -p $O; cd /home/user/Drive/pnu-vr/godot
xvfb-run -a -s "-screen 0 1400x900x24" godot --xr-mode off --path . --rendering-driver opengl3 --audio-driver Dummy --resolution ${RES:-1280x800} --script res://tools/sim.gd -- $O "$1" 2>&1 | grep -vE "^Godot|^$|OpenXR|openxr|loader|^ +at: (~Paged|clear|cleanup|unref)|OpenGL API|Pages in use|ObjectDB|resources still"
