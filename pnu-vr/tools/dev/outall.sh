#!/bin/bash
# 야외 형태 전부 다시(조명 굽기 직전까지). 나무 자리는 그대로 두고 높이만 맞춘다
cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; T=$SECONDS
for s in "layout.py" "facade.py" "ground.py" "gridz.py" "plant.py clear" "porch.py" "export_ground.py" "oplace.py"; do $P $s > /home/user/work/cache/o_${s%%.*}.log 2>&1 || { echo "실패 $s"; tail -5 /home/user/work/cache/o_${s%%.*}.log; exit 1; }; done
$P far.py > /home/user/work/cache/o_far.log 2>&1 || echo 실패 far
echo 야외 형태 끝 $((SECONDS-T)) s; grep -h "참\|문 앞\|옮김\|먼 나무\|주차 칸" /home/user/work/cache/o_*.log
