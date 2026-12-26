"""문짝, 승강기 문/칸. 경첩 = x 0, 폭 +x, 두께 가운데 y = 0, -y 가 복도 쪽. *_p = 유리면만."""
from furn import *
from meshlib import *
EXP = f'{WORK}/export/int'
def lever(g, x, z=1.0, s=1):
    for q in (-1, 1): g.b((x - .022, q * .020, z - .10), (x + .022, q * .026, z + .10), 'metal', 'steel'); g.y((x, q * .02, z), (x, q * .062, z), .009, 'metal', 'steel', 6); g.y((x + .008, q * .058, z), (x - .115, q * .058, z), .010, 'metal', 'steel', 6)
def door_a(w=.95, h=2.08, big=False):
    g = G(); t = .020; x0, x1, z0, z1 = (w - .30, w - .14, 1.18, 1.86) if not big else (w * .5 - .16, w * .5 + .16, 1.0, 1.86)
    for y, sg in ((-t, -1), (t, 1)):                          # 앞/뒤 판: 창 구멍을 뺀 네 조각
        for a, b, c_, e in ((0, x0, 0, h), (x1, w, 0, h), (x0, x1, 0, z0), (x0, x1, z1, h)): g.face([(a, y, c_), (b, y, c_), (b, y, e), (a, y, e)], c('veneer', 'f_door'), (0, sg, 0), [(c_, a), (c_, b), (e, b), (e, a)])
        g.face([(x0, y * .3, z0), (x1, y * .3, z0), (x1, y * .3, z1), (x0, y * .3, z1)], c('plastic', 'char'), (0, sg, 0))
        for a, b in (((x0 - .02, z0 - .02), (x1 + .02, z0)), ((x0 - .02, z1), (x1 + .02, z1 + .02)), ((x0 - .02, z0), (x0, z1)), ((x1, z0), (x1 + .02, z1))): g.b((a[0], y, a[1]), (b[0], y + sg * .008, b[1]), 'metal', 'silver')
        g.face([(.03, y + sg * .001, .02), (w - .03, y + sg * .001, .02), (w - .03, y + sg * .001, .17), (.03, y + sg * .001, .17)], c('metal', 'steel'), (0, sg, 0))
    for x, n in ((0, -1), (w, 1)): g.face([(x, -t, 0), (x, t, 0), (x, t, h), (x, -t, h)], c('veneer', 'f_door'), (n, 0, 0))
    g.face([(0, -t, h), (w, -t, h), (w, t, h), (0, t, h)], c('veneer', 'f_door'), (0, 0, 1))
    lever(g, w - .07) if not big else [g.y((w - .07, q * .06, .82), (w - .07, q * .06, 1.22), .012, 'metal', 'steel', 8) for q in (-1, 1)] + [g.y((w - .07, q * .02, z), (w - .07, q * .06, z), .008, 'metal', 'steel', 5) for q in (-1, 1) for z in (.86, 1.18)]
    g.b((.10, t, h - .13), (.36, t + .055, h - .06), 'metal', 'grey'); g.pipe([(.23, t + .03, h - .05), (.44, t + .09, h - .02)], .008, 'metal', 'steel', 4); return g
def door_g(w=.80, h=2.08, bar=.055, p='silver', handle=True):
    g = G(); t = .022; [g.b(a, b, 'metal', p) for a, b in (((0, -t, 0), (bar, t, h)), ((w - bar, -t, 0), (w, t, h)), ((bar, -t, 0), (w - bar, t, .10)), ((bar, -t, h - bar), (w - bar, t, h)))]
    if handle:
        for q in (-1, 1): g.y((w - .10, q * .065, .75), (w - .10, q * .065, 1.35), .014, 'metal', 'steel', 8); [g.y((w - .10, q * .0, z), (w - .10, q * .065, z), .008, 'metal', 'steel', 5) for z in (.82, 1.28)]
    pn = MB(); [pn.face([(bar, y, .10), (w - bar, y, .10), (w - bar, y, h - bar), (bar, y, h - bar)], (0, 0, 0, 0), (0, sg, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]) for y, sg in ((-.004, -1), (.004, 1))]; return g, pn
def lift_leaf(w=.475, h=2.1): g = G(); g.b((0, -.012, 0), (w, .012, h), 'metal', 'steel'); return g
def cab(W=1.5, D=1.45, H=2.3):
    """승강기 칸. 앞(-y)이 문, 원점 = 문턱 가운데"""
    g = G(); x = W / 2; g.face([(-x, 0, 0), (x, 0, 0), (x, D, 0), (-x, D, 0)], c('marble', 'grey'), (0, 0, 1)); g.face([(-x, 0, H), (x, 0, H), (x, D, H), (-x, D, H)], c('metal', 'silver'), (0, 0, -1))
    for s in (-1, 1): g.face([(s * x, 0, 0), (s * x, D, 0), (s * x, D, H), (s * x, 0, H)], c('metal', 'steel'), (-s, 0, 0)); g.y((s * (x - .06), .15, .92), (s * (x - .06), D - .1, .92), .018, 'metal', 'steel', 8)
    g.face([(-x, D, 0), (x, D, 0), (x, D, H), (-x, D, H)], c('metal', 'steel'), (0, -1, 0)); g.y((-x + .1, D - .06, .92), (x - .1, D - .06, .92), .018, 'metal', 'steel', 8); g.face([(-x + .2, D - .004, 1.0), (x - .2, D - .004, 1.0), (x - .2, D - .004, 2.1), (-x + .2, D - .004, 2.1)], c('plastic', 'silver', 6), (0, -1, 0))
    for s in (-1, 1): g.b((s * .475, 0, 0), (s * x, .05, H), 'metal', 'steel', 'zZ')
    g.b((-.475, 0, 2.1), (.475, .05, H), 'metal', 'steel'); g.b((.52, .05, .85), (.70, .062, 1.75), 'metal', 'silver'); g.q((.70, .0625), (.52, .0625), .9, 1.2, d(DMISC, 3), uv=cell(9)); g.b((-.55, .3, H - .02), (.55, D - .3, H - .012), 'plastic', 'lampw', 'Z', f=2); return g
def export():
    os.makedirs(EXP, exist_ok=True); r = {}
    gg, gp = door_g(); xg, xp = door_g(.95, 2.30, .05, 'silver', False)
    for k, m in dict(a=door_a(), b=door_a(.80, 2.08, True), g=gg, x=xg, e=lift_leaf(), cab=cab(), g_p=gp, x_p=xp).items(): a = weld(m.arrays()); save(f'{EXP}/l_{k}.bin', a, {}); r[k] = len(a['idx'])
    print('leaf', r)
if __name__ == '__main__': export()
