#!/bin/bash
# 바닥 쪽 형태만 다시(건물 외벽은 그대로): layout -> ground -> 지하주차장 조명 -> gridz -> 나무 높이 -> 현관 -> export -> 소품 -> 먼 풍경
W=${PNU_WORK:-/home/user/work}; L=$W/cache; cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; T=$SECONDS
run() { $P $1 > $L/o_$(echo ${1%%.*}).log 2>&1 || { echo "실패 $1"; tail -5 $L/o_${1%%.*}.log; return 1; }; }
run "layout.py" && run "ground.py" || exit 1
(run "parkbake.py $PARK") & a=$!; run "gridz.py" && run "plant.py clear" && run "porch.py" || exit 1; wait $a || exit 1
run "export_ground.py" && run "oplace.py" || exit 1; run "far.py"
echo 바닥 형태 끝 $((SECONDS-T)) s; grep -h "참\|문 앞\|옮김\|먼 나무\|주차 칸\|관람석\|대운동장\|지하주차장" $L/o_{layout,ground,parkbake,gridz,plant,porch,oplace,far}.log | cut -c1-200
