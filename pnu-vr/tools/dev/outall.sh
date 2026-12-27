#!/bin/bash
# 야외 형태 전부 다시(조명 굽기 직전까지). 광장 높이 -> 구획 -> 건물 -> 땅 -> 지하주차장 조명 -> 나무 -> 현관 -> 소품 -> 먼 풍경
W=${PNU_WORK:-/home/user/work}; cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; T=$SECONDS
run() { local t=$SECONDS; $P $1 > $W/cache/o_$(echo ${1%%.*}).log 2>&1 || { echo "실패 $1"; tail -5 $W/cache/o_${1%%.*}.log; exit 1; }; echo "$1 $((SECONDS-t)) s"; }
for s in "plaza.py solve" "layout.py"; do run "$s"; done
for s in "kit.py" "facade.py" "ground.py" "parkbake.py $PARK" "gridz.py" "plant.py clear" "porch.py"; do run "$s"; done
(run "export_ground.py") & a=$!; (run "oplace.py") & b=$!; wait $a || exit 1; wait $b || exit 1
run "far.py"; echo 야외 형태 끝 $((SECONDS-T)) s
