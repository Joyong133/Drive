#!/bin/bash
# 바닥 조명만 다시: bakeg.sh <축소배율> <샘플>
P=/home/user/work/venv/bin/python; cd /home/user/Drive/pnu-vr/blender
$P bake_ext.py ground ${1:-1} ${2:-32} && $P lmpack.py ground && $P plantexp.py && echo 바닥 조명 끝
