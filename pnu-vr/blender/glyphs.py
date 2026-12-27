"""글자 윤곽을 삼각형 메시로. 간판 글자와 돌에 새긴 글자를 그림이 아니라 모양으로 만든다."""
from common import *
import triangle, glob, shapely.affinity
def tri(P):
    """다각형 -> (점, 반시계 삼각형)"""
    V, seg, hol = [], [], []
    for r in [P.exterior, *P.interiors]: c = np.array(r.coords)[:-1, :2]; n = len(V); V += c.tolist(); seg += [(n + i, n + (i + 1) % len(c)) for i in range(len(c))]
    for r in P.interiors: hol.append(list(Polygon(r).representative_point().coords[0]))
    d = dict(vertices=np.array(V), segments=np.array(seg)); d.update(dict(holes=np.array(hol)) if hol else {}); t = triangle.triangulate(d, 'p'); v, I = t['vertices'], t['triangles']; a = v[I]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); return v, np.where(cr[:, None] < 0, I[:, ::-1], I)
SQ, SERIF = 'NanumSquareB.ttf', 'NotoSerifCJK-Bold.ttc'; GL_ = {}; FT_ = {}; SH_ = {}
def _font(f):
    if f not in FT_:
        from fontTools.ttLib import TTFont, TTCollection; p = glob.glob(f'/usr/share/fonts/**/{f}', recursive=True)[0]
        t = next(q for q in TTCollection(p).fonts if 'KR' in q['name'].getDebugName(4)) if f.endswith('.ttc') else TTFont(p); FT_[f] = (t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm)
    return FT_[f]
def glyph(ch, font=SQ, tol=.006):
    """글자 하나의 윤곽을 삼각형으로. 반환 (점, 삼각형, 너비), 높이 1 = 대문자 높이쯤"""
    if (ch, font) in GL_: return GL_[(ch, font)]
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs, cm, em = _font(font); g = gs[cm.get(ord(ch), '.notdef')]; pen = DecomposingRecordingPen(gs); g.draw(pen); R, c = [], []
    for op, a in pen.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a); p0 = c[-1]; off = pts[:-1]; end = pts[-1]; Q = [((off[i][0] + off[i + 1][0]) / 2, (off[i][1] + off[i + 1][1]) / 2) for i in range(len(off) - 1)] + [end]
            for o, e in zip(off, Q):
                n = 3 if np.hypot(e[0] - p0[0], e[1] - p0[1]) > .12 * em else 2; c += [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(o) + t * t * np.array(e)) for t in np.linspace(0, 1, n + 1)[1:]]; p0 = e
        elif op == 'curveTo': p0 = c[-1]; c += [tuple((1 - t) ** 3 * np.array(p0) + 3 * t * (1 - t) ** 2 * np.array(a[0]) + 3 * t * t * (1 - t) * np.array(a[1]) + t ** 3 * np.array(a[2])) for t in np.linspace(0, 1, 4)[1:]]
        elif op in ('closePath', 'endPath') and len(c) > 2: R.append(Polygon(c).buffer(0)); c = []
    P = Polygon()
    for r in sorted(R, key=lambda r: -r.area): P = P.difference(r) if P.contains(r.representative_point()) else P.union(r)
    P = P.simplify(em * tol); V, I, n = [], [], 0; SH_[(ch, font)] = shapely.affinity.scale(P, 1 / em / .74, 1 / em / .74, origin=(0, 0))
    for q in polys(P): v, i = tri(q); V.append(v); I.append(i + n); n += len(v)
    GL_[(ch, font)] = (np.concatenate(V) / em / .74 if V else np.zeros((0, 2)), np.concatenate(I) if I else np.zeros((0, 3), int), g.width / em / .74); return GL_[(ch, font)]
def shape(ch, font=SQ): glyph(ch, font); return SH_[(ch, font)]
def text(g, t, o, x, z, h, C, al='c', gap=.06, vert=False, font=SQ, step=1.1, tol=.006, uvs=1.):
    """메시 g 에 글자를 붙인다. o: 기준점, x: 글자가 나아가는 방향, z: 글자의 위쪽 방향(단위 벡터). vert: 세로쓰기(o = 맨 윗글자의 위 가운데)"""
    o, x, z = (np.asarray(v, float) for v in (o, x, z)); n = np.cross(x, z); G = [glyph(c, font, tol) for c in t]; W = sum(q[2] * h + gap * h for q in G) - gap * h; a = 0. if al == 'l' or vert else -W if al == 'r' else -W / 2; b = 0.
    for c, (V, I, w) in zip(t, G):
        if len(V): v = V * h; q = o + np.outer(v[:, 0] + (-w * h / 2 if vert else a), x) + np.outer(v[:, 1] + (b - h if vert else b), z); g.add(q, n, v * uvs, I, C)
        a += (w + gap) * h; b -= h * (step if c != ' ' else .5) if vert else 0
    return W
