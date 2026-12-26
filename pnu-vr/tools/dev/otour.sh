#!/bin/bash
# otour.sh <seed> <count> <procs> : 야외 길 위 무작위 자리 사진 (o_*.jpg, scratchpad/otour.json)
S=/tmp/claude-0/s/083576543665/scratchpad; cd /home/user/Drive/pnu-vr/blender
/home/user/work/venv/bin/python - $1 $2 $3 <<'PY'
import sys, json, random, numpy as np
seed, n, pr = [int(v) for v in sys.argv[1:4]]; sys.argv=['x']; sys.path.insert(0,'.')
import layout, shapely
from shapely.geometry import Point
L=layout.get(); r=random.Random(seed); G=[(g,c) for g,c,sc,w,fl,nm in L['segs'] if g.length>6 and L['D'].intersects(g) and 'is_tunnel' not in fl]; W=np.array([g.length*(1. if c not in layout.CAR else .7) for g,c in G]); W/=W.sum(); T=[]; rs=np.random.RandomState(seed)
B=L.get('wings')
import pickle; bs=pickle.load(open('/home/user/work/cache/bld.pkl','rb')); U=shapely.unary_union([b.gpoly for b in bs.values()]).buffer(1.)
while len(T)<n:
    g,c=G[rs.choice(len(G),p=W)]; s=rs.uniform(1,g.length-1); a,b=g.interpolate(s),g.interpolate(min(g.length,s+1.)); 
    if not L['D'].contains(a) or U.contains(a): continue
    d=np.array([b.x-a.x,b.y-a.y]); 
    if np.hypot(*d)<.3: continue
    if rs.rand()<.5: d=-d
    yaw=(np.degrees(np.arctan2(d[0],d[1]))+rs.uniform(-35,35))%360; T.append([f'o{len(T):02d}',c,'',round(a.x,2),round(a.y,2),0,round(float(yaw),1)])
S='/tmp/claude-0/s/083576543665/scratchpad'; json.dump(T,open(f'{S}/otour.json','w'),ensure_ascii=False)
for p in range(pr): open(f'{S}/ot{p}.txt','w').write(';'.join(f'goto {t[3]} {t[4]};face {t[6]:.0f};wait 1;shot o_{t[0]}' for t in T[p::pr]))
PY
for p in $(seq 0 $(($3-1))); do (RES=760x480 /home/user/work/sim.sh "$(cat $S/ot$p.txt)" 2>&1 | grep "rror" | grep -v cpu-note) & done; wait
