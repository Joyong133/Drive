"""실내 사진 순회 목록: 건물마다 한 층을 골라 복도 한 장, 방 한 장. itour.py <씨앗> <개수> -> scratchpad/itour.json, 명령 파일"""
import json, math, random, sys, os
W = os.environ.get('PNU_WORK', '/home/user/work'); S = '/tmp/claude-0/s/083576543665/scratchpad'; J = json.load(open(W + '/export/int/inter.json')); I = json.load(open(W + '/export/fac/bld.json')); r = random.Random(int(sys.argv[1])); out = []; seen = {}
B = list(J); r.shuffle(B)
for b in B:
    v = J[b]; ks = list(v['floors']); k = r.choice(ks); F = v['floors'][k]; H = I[b]['H']; z = I[b]['z0'] + int(k) * H
    Q = [q for q in F['doors'] if q[8] != 3]
    if Q:
        q = r.choice(Q); x, y = q[0] - q[4] * 1.05, q[1] - q[5] * 1.05; ux, uy = q[2], q[3]; m = sum((w[0] - x) * ux + (w[1] - y) * uy for w in Q); g = 1 if m >= 0 else -1; out.append((f'c{b}_{k}', (I[b].get('name') or b) + f' {k}층 복도', '', x, y, z, math.degrees(math.atan2(ux * g, uy * g)) % 360))
    R = [q for q in F['rooms'] if q.get('O')]
    if R:
        R.sort(key=lambda q: seen.get(q['m'], 0) + r.random() * .5); q = R[0]; seen[q['m']] = seen.get(q['m'], 0) + 1; X, Y, O = q['X'], q['Y'], q['O']; p = [O[i] + X[i] * 1.25 + Y[i] * .75 for i in (0, 1)]; d = [X[i] * .55 + Y[i] for i in (0, 1)]; out.append((f'r{b}_{k}', (I[b].get('name') or b) + f' {k}층 {q["m"]}', '', p[0], p[1], z, math.degrees(math.atan2(d[0], d[1])) % 360))
out = out[:int(sys.argv[2])]; json.dump(out, open(S + '/itour.json', 'w')); print(len(out))
