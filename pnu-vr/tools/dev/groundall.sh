#!/bin/bash
# 바닥 전체 다시: ground -> gridz -> porch -> export -> 엔진
cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; ($P ground.py && $P gridz.py && $P porch.py && $P export_ground.py && cd ../godot && tools/run.sh mesh ground) 2>&1 | grep -E "깎은|현관|격자|chunks|import|Error"
