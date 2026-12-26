#!/bin/bash
# 빛 계산이 끝난 뒤 합치기: 외벽 -> 방 묶음 -> 배치 -> 이동 자료 -> 거리별 단순 메시
P=/home/user/work/venv/bin/python; cd /home/user/Drive/pnu-vr/blender; L=/home/user/work/cache; T=$SECONDS
($P facade.py > $L/a_fac.log 2>&1 || echo 실패 facade) & ($P roombake.py pack > $L/a_pack.log 2>&1 || echo 실패 pack) & wait
$P inter.py > $L/a_inter.log 2>&1 || echo 실패 inter; ls /home/user/work/export/int/l_*.bin > /dev/null 2>&1 || $P leaf.py > $L/a_leaf.log 2>&1 || echo 실패 leaf
($P nav.py > $L/a_nav.log 2>&1 || echo 실패 nav) & ($P ui.py > $L/a_ui.log 2>&1 || echo 실패 ui) & wait
$P lod.py > $L/a_lod.log 2>&1 || echo 실패 lod
echo 합치기 끝 $((SECONDS-T)) s; tail -n 2 $L/a_*.log | cut -c1-260
