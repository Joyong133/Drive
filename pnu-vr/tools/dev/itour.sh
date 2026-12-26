#!/bin/bash
# 실내 사진 순회: itour.sh <씨앗> <개수> <동시에>
S=/tmp/claude-0/s/083576543665/scratchpad; N=${3:-3}; python3 /home/user/work/itour.py $1 $2; rm -f $S/shots/sim/i_*.jpg
python3 - $N <<'P'
import json,sys
S='/tmp/claude-0/s/083576543665/scratchpad'; D=json.load(open(S+'/itour.json')); n=int(sys.argv[1])
for i in range(n): open(f'{S}/it{i}.txt','w').write(';'.join(f'goto {d[3]:.2f} {d[4]:.2f} {d[5]:.2f};face {d[6]:.0f};shot i_{d[0]}' for d in D[i::n]))
P
for i in $(seq 0 $((N-1))); do RES=800x500 /home/user/work/sim.sh "$(cat $S/it$i.txt)" > $S/it$i.log 2>&1 & done; wait; ls $S/shots/sim/i_*.jpg | wc -l; grep -h "rror" $S/it*.log | sort | uniq -c | head
