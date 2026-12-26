#!/bin/bash
# ground.py 다음 단계 전부(조명은 그대로): gridz -> porch -> export -> oplace -> nav -> lod -> 엔진
cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python
($P gridz.py; $P porch.py; $P export_ground.py; $P oplace.py; $P nav.py; $P lod.py) 2>&1 | grep -i "rror\|trace\|^ground"
cd ../godot; (tools/run.sh mesh ground mark oprop fac & tools/run.sh inst & tools/run.sh nav & tools/run.sh oplace & tools/run.sh plants & wait) 2>&1 | grep -i "rror" | grep -v cpu-note | sort | uniq -c; echo 바닥 넣기 끝
