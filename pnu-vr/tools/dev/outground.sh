#!/bin/bash
# 바닥 쪽 형태만 다시(건물 외벽은 그대로): layout -> ground -> gridz -> 나무 높이 -> 현관 -> export -> 소품 -> 먼 풍경
cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; T=$SECONDS
for s in "layout.py" "ground.py" "gridz.py" "plant.py clear" "porch.py" "export_ground.py" "oplace.py"; do $P $s > /home/user/work/cache/o_${s%%.*}.log 2>&1 || { echo "실패 $s"; tail -5 /home/user/work/cache/o_${s%%.*}.log; exit 1; }; done
$P far.py > /home/user/work/cache/o_far.log 2>&1 || echo 실패 far
echo 바닥 형태 끝 $((SECONDS-T)) s; grep -h "참\|문 앞\|옮김\|먼 나무\|주차 칸\|관람석\|대운동장" /home/user/work/cache/o_*.log
