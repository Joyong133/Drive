#!/bin/bash
# 야외 조명 전체 굽기: bakeext.sh <축소배율> <샘플>  -> 끝나면 라이트맵까지
P=/home/user/work/venv/bin/python; cd /home/user/Drive/pnu-vr/blender; S=${1:-1}; N=${2:-32}
$P bake_ext.py ground $S $N && $P lmpack.py ground && $P bake_ext.py roof $S $N && $P bake_ext.py wall $S $N && $P lmpack.py fac && $P plantexp.py && echo 야외 조명 끝
