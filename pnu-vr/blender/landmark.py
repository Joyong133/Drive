"""상징물 자리. 무지개문(후문 도로 위, 운죽정 대나무길 끝), 옛 수위실, 정문, 시계탑, 넉넉한터 표석.
크기 근거: 무지개문 높이 12.3 m 폭 15.8 m, 시계탑 약 13 m 십자형(보도 자료). 정문 문주 모양과 정확한 좌표는 추정."""
import numpy as np
ARCH = (304.2, -369.0); CLOCK = (399.0, -211.6); GATE = (427.5, -211.9)
def road_dir(o, p):
    from shapely.geometry import Point
    s = min((s for s in o.L['segs'] if s[1] in o.CAR), key=lambda s: s[0].distance(Point(p))); g = s[0]; a = g.project(Point(p)); q = np.array(g.interpolate(a).coords[0]); t = np.array(g.interpolate(min(g.length, a + 2)).coords[0]) - np.array(g.interpolate(max(0, a - 2)).coords[0]); return q, t / np.hypot(*t), s[3]
def plaza():
    from shapely.geometry import Point
    return [Point(CLOCK).buffer(6.5, quad_segs=10)]
def clear():
    """나무를 심지 않을 자리"""
    from shapely.geometry import Point, LineString
    a, g, c = Point(ARCH), Point(GATE), Point(CLOCK); return [a.buffer(10.5), LineString([(ARCH[0] - 1, ARCH[1] - 30), (ARCH[0] + 1, ARCH[1] + 26)]).buffer(7.5), g.buffer(17), LineString([GATE, (GATE[0] + 34, GATE[1] - 6)]).buffer(13), c.buffer(10), LineString([CLOCK, GATE]).buffer(8), Point(384.5, -209.5).buffer(5)]
def marks_of(o):
    from shapely.geometry import Point
    q, t, w = road_dir(o, ARCH); t = t if t[1] < 0 else -t; f = o.face(t); z = float(np.median(o.hz(*(q + np.array([[-7, 0], [-6, 0], [6, 0], [7, 0]])).T))); o.put('arch', *q, f, z=z - .05); [o.stamp(Point(*(q + np.array([-t[1], t[0]]) * s * 7.3)).buffer(1.5)) for s in (-1, 1)]; r = np.array([t[1], -t[0]])
    c = q - r * 0 + np.array([-13.5, 10.]); o.put('ghouse', *c, o.face(np.array([1., -.35])), (2.6, 2.2), force=True); c = q + np.array([-6.6, 6.2]); o.put('hplate', *c, o.face(np.array([.8, -.6])), (.8, .4), force=True)
    q, t, w = road_dir(o, GATE); t = t if t[0] > 0 else -t; h = o.hz(*(q + np.outer([-12, -7, 7, 12], [t[1], -t[0]])).T); o.put('gatep', *q, o.face(t), z=float(np.median(h)) + .02); n = np.array([-t[1], t[0]]); [o.stamp(o.rect(*(q + n * s * a), float(np.arctan2(n[1], n[0])), 5.6, 1.9)) for s in (-1, 1) for a in (11.5, 15.9)]
    o.put('clockt', *CLOCK, o.face(t), (3., 3.), force=True); o.put('nsign', 384.5, -209.5, o.face(np.array([.25, 1.])), (2.1, .3), force=True); return dict(arch=ARCH, clock=CLOCK, gate=[float(v) for v in q])
