#!/bin/bash
# 모든 건물 정문 사진: tour.sh <동시에 몇 개>  -> shots/sim/d_<건물>.jpg
S=/tmp/claude-0/s/083576543665/scratchpad; N=${1:-3}; rm -f $S/shots/sim/d_*.jpg
python3 - $N <<'P'
import json,sys
S='/tmp/claude-0/s/083576543665/scratchpad'; D=json.load(open(S+'/doors.json')); n=int(sys.argv[1])
for i in range(n): open(f'{S}/tour{i}.txt','w').write(';'.join(f'goto {d[3]:.2f} {d[4]:.2f};face {d[5]:.0f};shot d_{d[0]}' for d in D[i::n]))
P
for i in $(seq 0 $((N-1))); do RES=800x500 /home/user/work/sim.sh "$(cat $S/tour$i.txt)" > $S/tour$i.log 2>&1 & done; wait; ls $S/shots/sim/d_*.jpg | wc -l; grep -h "rror" $S/tour*.log | sort | uniq -c | head
