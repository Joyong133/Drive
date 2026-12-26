"""지도의 길과 계단을 godot/tools/outwalk.gd 가 읽을 목록으로 내보낸다: ways.py <파일.json>"""
from common import *
import sys, layout
def main(out):
    L = layout.get(); D = L['D'].buffer(-4); R = []; Q = [(g, c) for g, c, sc, w, f, n in L['segs'] if c != 'steps' and not {'is_tunnel', 'is_bridge'} & set(f)] + [(g, 'steps') for g, w in L['steps']]
    for g, c in Q: R += [dict(c=c, p=np.array(q.coords)[:, :2].round(2).tolist()) for q in lines(g.intersection(D)) if q.length > 2]
    json.dump(R, open(out, 'w')); print('길', len(R))
if __name__ == '__main__': main(sys.argv[1])
