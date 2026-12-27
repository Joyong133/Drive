"""지하주차장 입구 다섯 곳(차 경사로 셋, 계단실 둘)을 지나는 길을 godot/tools/parkwalk.gd 가 읽을 목록으로 내보낸다: parkways.py <파일.json>"""
from common import *
import sys, park as K, plaza as PZ, gridz
def main(out):
    O = []; R = [np.asarray(r)[:, :2] for r in PZ.RAMPS]; hz = lambda p: float(np.ravel(gridz.hz(np.array([p[0]]), np.array([p[1]])))[0])
    for i, (c, e) in enumerate(K.CORR):
        c, e = np.asarray(c, float), np.asarray(e, float); u = (e - c) / np.hypot(*(e - c)); r = [q for q in R if min(np.hypot(*(q - c).T)) < 6]
        if r: q = r[0]; q = q if np.hypot(*(q[-1] - c)) < np.hypot(*(q[0] - c)) else q[::-1]; p = [v for v in q[::3] if (v - c) @ u < -.5]
        else: p = [c - u * 12, c - u * 6]
        p = [*p, c, (c + e) / 2, e, e + u * 3]; O.append(dict(n=f'경사로 {i}', p=np.round(p, 2).tolist(), shift=[0, -1.2, 1.2], z=hz(p[0])))
    for i, s in enumerate(K.ST): p = [s.p(.52, y) for y in (-3., -1., 1., *s.ys, s.end + 1.2)]; O.append(dict(n=f'계단실 {i}', p=np.round(p, 2).tolist(), shift=[0, -.35, .35], z=hz(p[0])))
    json.dump(O, open(out, 'w')); print('길', len(O))
if __name__ == '__main__': a = sys.argv[1]; sys.argv = ['x']; main(a)
