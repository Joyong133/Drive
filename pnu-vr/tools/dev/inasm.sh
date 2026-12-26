#!/bin/bash
# 실내만 다시 합치기: 방 묶기 → 배치 → 문 → 걷기 자료 → 메뉴 → 먼 메시 → 앱에 넣기
P=/home/user/work/venv/bin/python; L=/home/user/work/cache; cd /home/user/Drive/pnu-vr/blender; set -e
$P roombake.py pack > $L/a_pack.log 2>&1 || { tail -3 $L/a_pack.log; exit 1; }
$P inter.py > $L/a_inter.log 2>&1 || { tail -3 $L/a_inter.log; exit 1; }
ls /home/user/work/export/int/l_*.bin > /dev/null 2>&1 || $P leaf.py > $L/a_leaf.log 2>&1
$P nav.py > $L/a_nav.log 2>&1 || { tail -3 $L/a_nav.log; exit 1; }
$P ui.py > $L/a_ui.log 2>&1; $P lod.py > $L/a_lod.log 2>&1 || { tail -3 $L/a_lod.log; exit 1; }
cd ../godot; tools/import_all.sh 2>&1 | grep -E "Error" | grep -v "tree/\|JSON" | tail -3 | cut -c1-200; echo 실내 합치기 끝
