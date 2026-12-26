#!/bin/bash
# bakeq.sh <spp> : 아직 없는(또는 FORCE=1 이면 전부) 모듈/부품을 4개 작업으로 나눠 굽는다
cd /home/user/Drive/pnu-vr/blender; P=/home/user/work/venv/bin/python; L=/home/user/work/cache/rb
$P - "$1" <<'PY'
import sys, os; sys.path.insert(0,'.'); import roombake as r
h=r.hspec(); F=os.environ.get('FORCE'); L=r.RB; S=[]
for n in r.allnames():
    if F or not os.path.exists(f'{L}/{n}.npz'): s=r.build(n); S.append((sum(a*b*q*q for a,b,q in s.charts)+s.fu.tris*3+60000+len(getattr(s,'pl',[]))*200,n))
S.sort(reverse=True); B=[[0,[]] for _ in range(4)]
for a,n in S: b=min(B,key=lambda x:x[0]); b[0]+=a; b[1].append(n)
P=[q for q in h['m'].PR if F or not os.path.exists(f'{L}/P_{q}.npz')]
for i,b in enumerate(B): open(f'{L}/q{i}','w').write(' '.join(b[1])); open(f'{L}/qp{i}','w').write(' '.join(P[i::4]))
print(len(S),'modules',len(P),'props')
PY
for i in 0 1 2 3; do (export RBT=1 SPP=$1; [ -s $L/qp$i ] && nice -n 10 $P roombake.py props $(cat $L/qp$i); [ -s $L/q$i ] && nice -n 10 $P roombake.py bake $(cat $L/q$i)) > $L/log$i 2>&1 & done; wait; echo done > $L/finished
