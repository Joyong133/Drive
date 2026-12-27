"""넉넉한터와 정문 진입로. 2016년 옥상 사진 두 장을 지도 좌표로 펴서 잰 값(오차 1~3 m)과 2026년 학교 지도로 다시 만든 광장.
좌표틀 둘: P(a,b) = 운동장 북서쪽 모서리에서 남쪽으로 a, 동쪽으로 b / Q(s,t) = 지하차도 옹벽에서 정문 쪽으로 s, 북쪽으로 t."""
from common import *
ZP, ZL = 35.02, 27.12                                         # 광장 땅(포장 윗면은 +.13), 진입로 바닥
A0 = np.array([232.7, -129.8]); UA = np.array([-.3213, -.947]); UA = UA / np.hypot(*UA); VB = np.array([-UA[1], UA[0]])
O0 = np.array([339.4, -190.5]); DL = np.array([.9727, -.2319]); DL = DL / np.hypot(*DL); NL = np.array([-DL[1], DL[0]])
def P(a, b): return A0 + UA * a + VB * b
def Q(s, t): return O0 + DL * s + NL * t
def ab(p): r = np.atleast_2d(p)[:, :2] - A0; return r @ UA, r @ VB
def st(p): r = np.atleast_2d(p)[:, :2] - O0; return r @ DL, r @ NL
def qab(a0, a1, b0, b1): return Polygon([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)])
def qst(s0, s1, t0, t1): return Polygon([Q(s0, t0), Q(s1, t0), Q(s1, t1), Q(s0, t1)])
def ln(p, w, cap=2): return LineString(p).buffer(w / 2, cap_style=cap, join_style=2)
def off(P_, d):
    """꺾은선을 왼쪽으로 d 만큼 옮긴다(점마다 다른 값도 된다)"""
    P_ = np.asarray(P_, float); e = np.diff(P_, axis=0); e /= np.hypot(*e.T)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = np.concatenate([n[:1], (n[:-1] + n[1:]) / 2, n[-1:]]); m /= (m * m).sum(1)[:, None]; return P_ + m * np.broadcast_to(np.asarray(d, float), len(P_))[:, None]
def every(P_, st_=1.):
    l = LineString(P_); n = int(l.length // st_); return np.array([l.interpolate(i * st_).coords[0][:2] for i in range(n + 1)])
# ---------------------------------------------------------------- 치수
K = np.array([332.4, -226.2]); KR = 10.4                      # 옛 원형 화단 = 새 시계탑 자리
HW, WT, SE = 8.45, .40, 87.8                                   # 진입로 반폭, 옹벽 두께, 옹벽 끝(문주 앞)
MA = (3.5, 4.2, 5.7, 2.5)                                      # 옹벽의 지하차도 입구: 가운데 t, 반폭, 높이, 안으로 들어간 깊이
FL, FW = 76.9, 46.1                                            # 운동장
WS = [(9.6, 49.5), (63.3, 80.2)]; WR, WD, WH = 8, .80, .57    # 서쪽 관람석: 두 토막, 단 수, 디딤 깊이, 단 높이
WB0 = -2.5; WB1 = WB0 - WR * WD                               # 앞선, 뒷벽 앞면
SA0, SR, SD, SH = 80.2, 6, .72, .525; SA1 = SA0 + SR * SD; SB = (-2.5, 44.)       # 남쪽 관람석
BS = (49.9, 62.9, WB0 - .3, -18.6)                             # 두 관람석 사이 넓은 계단: a0, a1, 아래 b, 위 b
# 지하차도: 동쪽 입구(진입로 옹벽), 북쪽 입구(205·106 사이), 주차장 경사로(굽은 흰 벽)
TA = Q(-MA[3], MA[0]); TC = np.array([295.4, -233.7]); DC = np.array([.972, -.235]); DC = DC / np.hypot(*DC)
RC = every([TC, TC + DC * 3., (303.2, -235.9), (306.6, -237.3), (309.7, -239.2), (312.3, -241.6), (314.6, -244.6), (316.4, -247.7), (317.8, -251.0)]); RCW = np.interp(np.arange(len(RC)), [0, 2, 5, 20, 24, 28], [3.3, 3.3, 3.8, 3.8, 4.2, 4.7])
RB = np.array([(337.6, -153.0), (340.0, -145.9), (343.9, -133.6), (347.8, -121.1)]); DB = np.array([.319, .948])
RAMPS = [np.c_[every(RB), np.full(len(every(RB)), 3.3)], np.c_[RC, RCW]]
TUN = [np.array([RB[0], (336.0, -157.6), (335.1, -160.6), (334.0, -168.5), (331.9, -175.4), (331.7, -180.2), (333.2, -183.9), Q(-MA[3] - 3.2, MA[0]), TA]),
       np.array([(331.9, -175.4), (326.8, -174.6), (307.0, -171.6), (298.2, -191.9), (288.8, -214.0), (285.6, -222.6), (285.8, -228.0), (288.4, -231.4), TC - DC * 3.4, TC])]
BO = np.array([292.4, -240.4]); BD = np.array([.936, -.351]); BD = BD / np.hypot(*BD)        # 지하주차장 계단실(남쪽): 가운데, 긴 방향(앞이 +)
BN = np.array([315.3, -157.6]); BE = np.array([.3213, .947]) / np.hypot(.3213, .947)          # 북쪽 계단실: 긴 방향은 코트 옆선, 앞은 동쪽
SLP = np.array([(326.6, -235.4), (336.3, -236.2), (334.2, -253.2), (325.2, -252.4)])                                     # 줄무늬 비탈: 위왼, 위오, 아래오, 아래왼
CORN = [SLP[3] + [-1.6, -.4], SLP[2] + [1.3, .2], (334.6, -256.6), (331.6, -258.4), (327.6, -257.4), (324.4, -255.)]        # 돌말뚝이 선 모퉁이
_R = None; BEDS = {}                                            # 화단 이름 -> 도형(심을 것을 정할 때)
COURTS = [(-.5, 17., 49.8, 78.7), (18.9, 35.4, 49.8, 78.7)]          # 농구 코트 둘(a0, a1, b0, b1)
def tidy(g): return unary_union([p for p in polys(shapely.make_valid(g)) if p.area > .3])
def regions():
    """[(구획 이름, 도형)] 앞의 것이 먼저 차지한다. pz_wall = 바닥을 비우고 직접 만드는 자리"""
    global _R
    if _R is not None: return _R
    R = []; add = lambda k, g: R.append((k, g)); U = unary_union; ring = Point(K).buffer(KR, quad_segs=16)
    wall = [qst(-WT, 0, -HW - WT, HW + WT), qst(0, SE, -HW - WT, -HW), qst(0, SE, HW, HW + WT)]
    stw = [qab(a0, a1, WB1 - .32, WB0) for a0, a1 in WS]; stair = qab(BS[0], BS[1], BS[3], BS[2]); fr = [qab(WS[0][1], BS[0], WB1 - .32, WB0), qab(BS[1], WS[1][0], WB1 - .32, WB0)]; sts = qab(SA0, SA1 + .32, *SB); side = qab(SA0, SA1 + 1.7, SB[1], SB[1] + 2.2)
    lift = [qab(.4, 8.4, -7.2, -1.4), qab(SA0, SA1 + .32, -8.6, -2.5)]; ns = [LineString(p).buffer(w / 2 + .28, cap_style=2) for p, w in NST]
    add('pz_wall', U(wall + stw + [stair, sts, side] + fr + lift + ns + [boxo(BO, BD, 4.4, 2.4), boxo(BN, BE, 1.9, 3.7)]))
    add('ramp', U([Polygon([*off(r[:, :2], r[:, 2] + .35), *off(r[:, :2], -r[:, 2] - .35)[::-1]]).buffer(0) for r in RAMPS]))
    # 운동장, 코트
    add('pz_field', qab(0, FL, 0, FW)); ct = qab(-.7, 36., 49.5, 79.); add('pz_key', qab(5.85, 10.75, 50.3, 56.1)); add('pz_court', ct)
    # 진입로: 차도, 가운데 섬, 보도, 정문 앞 돌바닥
    isl = LineString([Q(17., 0), Q(68., 0)]).buffer(.95, quad_segs=6); add('grass', isl); arcs = [ring_(Q(68., 0), r, r + .55) for r in (9.2, 13.4, 17.6)]; gate = qst(72., 89.6, -HW - .02, HW + .02); add('pz_settd', U([a.intersection(gate) for a in arcs])); add('pz_sett', gate)
    add('walk', U([qst(0, 72, -HW, -HW + 2.0), qst(12., 72, HW - 1.2, HW)])); add('road', qst(0, 72, -HW, HW))
    # 옹벽 위 화단, 나무 자리
    add('grass', U([qst(-5.6, -WT, -8.3, 8.3), qst(0., 60., -HW - WT - 2.0, -HW - WT), qst(4., 58., HW + WT, HW + WT + 1.6)])); add('grass', U([Polygon([np.array(c) + UA * x + VB * y for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))]) for c, w, _ in PITS]))
    # 화강석: 시계탑 둘레, 동쪽 마당, 가로지르는 길, 정문 쪽 비탈길, 줄무늬 비탈
    lerp = lambda i, j, t: SLP[i] + (SLP[j] - SLP[i]) * t; slope = Polygon(SLP); band = U([Polygon([lerp(0, 3, a), lerp(1, 2, a), lerp(1, 2, b), lerp(0, 3, b)]) for a, b in ((.10, .15), (.24, .33), (.40, .45), (.54, .60), (.68, .72), (.80, .86), (.93, .97))])
    add('pz_gd', ring_(K, KR - .55, KR)); add('pz_gr', ring); add('pz_gd', band); path = ln([(263.6, -188.8), (337., -202.8)], 5.7); arm = Polygon(ARM); east = Polygon([(329.9, -203.4), (334., -200.6), Q(-WT - .02, -8.3), Q(2., -HW - WT), Q(20, -HW - WT), Q(20., -33.), (350.4, -227.6), K + [8, -8], K, (328.8, -217.)]); gran = U([path, arm, east, slope]); add('pz_ge', Polygon(CORN))
    bands = [ln([Q(s, -9), Q(s, -40)], 1.05) for s in np.arange(5.5, 88., 7.)] + [ln([P(a - 4, b), P(a + 4, b)], .62) for a, b in zip(np.interp(np.arange(12) * -5.5 + 118., [57, 118], [47.4, 37.6]), np.arange(12) * -5.5 + 118.)] + [Polygon([P(37.2, 125.4), P(43.8, 125.4), P(43.8, 129.), P(37.2, 129.)])]; add('pz_gd', U(bands).intersection(gran)); add('pz_gr', gran)
    # 산울타리·소나무 둔덕, 진달래 둔덕
    n_, s_ = off(RC, RCW + .36), off(RC, -RCW - .36); bank = Polygon([TC + [.3, 4.4], (292.4, -222.9), (300., -223.0), (308.1, -223.6), (314.8, -225.3), (318.3, -228.6), (322.6, -233.4), (326.4, -237.2), SLP[3] + [-.1, 0], SLP[3] + [-1.4, -.2], *n_[::-1]]); mound = Polygon([SLP[1], K + [5.2, -9.4], K + [10.6, -4.6], (350.6, -227.4), (357., -229.0), (353.6, -236.6), (345.4, -238.3), (336.4, -247.4), (335.2, -250.6)])
    back = Polygon([(271.5, -235.0), (278.2, -227.8), (290.6, -224.4), (294.6, -226.), TC + [0., 3.2], TC, *s_[1:-2], (308.4, -247.6), (296., -244.4), (284.2, -239.0)]); add('pz_br', boxo(BO + BD * 6.2, BD, 1.9, 1.9).difference(Polygon([*n_, *s_[::-1]]).buffer(.4))); add('pz_br', ln([BO + BD * 6.4, BO + BD * 6.4 + [-.8, -3.4]], 2.4)); add('grass', U([bank.buffer(0), mound.buffer(0), back.buffer(0)])); BEDS.update(bank=bank.buffer(0), mound=mound.buffer(0), back=back.buffer(0), isl=isl, top=qst(-5.6, -WT, -8.3, 8.3), sbed=qst(0., 60., -HW - WT - 2.0, -HW - WT), nbed=qst(4., 58., HW + WT, HW + WT + 1.6), slope=qst(4., 84., 16.2, 22.4), arm=Polygon(ARMB))
    m_ = RC[-1]; d_ = RC[-1] - RC[-2]; d_ /= np.hypot(*d_); r_ = np.array([d_[1], -d_[0]]) * (RCW[-1] + .34); add('road', Polygon([m_ + r_ - d_ * .3, m_ - r_ - d_ * .3, (309.3, -252.), (321.6, -257.4)]).convex_hull.difference(Polygon(SLP)).difference(Polygon(CORN)))                    # 주차장 입구 앞
    add('pz_gb', Polygon(GBL).buffer(-3).buffer(3))
    # 물길, 벽돌 띠, 밝은 띠, 벽돌
    hull = Polygon(HULL); add('pz_gd', U([ln([(326.2, -186.5), (322.7, -200.4)], .5), ln([(323.6, -205.4), (317.5, -224.6)], .5)])); add('pz_wt', ln([(317.4, -225.2), (320.2, -229.), (324.4, -233.9), (327.2, -236.4)], 1.2)); add('pz_sl', qab(-3.1, SA0, WB0, 49.5))
    big = [ln([P(a, 82.5), P(a, 125)], 1.35) for a in (17.6, 7.4, -3.)] + [ln([P(a, 82.5), P(a, 125)], .55) for a in (28.2, 38.4, 48.6, 58.8, 69.)] + [ln([P(-14, b), P(80, b)], .5) for b in (92.4, 103.4, 114.3)]; add('pz_bd', U(big).intersection(hull)); pe = [ln([P(-6, 81.2), P(36.5, 81.2)], 1.1), ln([P(47., 86.4), P(70., 86.4)], 1.3), ln([P(-8.6, 4.), P(-8.6, 78.)], .6)]; add('pz_pe', U(pe).intersection(hull)); add('pz_br', hull)
    # 진입로 북쪽: 건물 앞 비탈길과 둔덕
    add('pz_bd', U([ln([Q(s, 10.4), Q(s, 16.2)], .6) for s in np.arange(9., 86., 9.4)])); add('pz_br', qst(0, 86.4, HW + WT, 16.2)); add('grass', qst(4., 84., 16.2, 22.4)); add('grass', Polygon(ARMB)); add('road', ln([(309.3, -252.), (317., -254.6), (321.6, -257.4), (326.8, -259.8)], 5.6))
    A = Polygon(); out = []
    for k, g in R: g = tidy(g.difference(A)); out.append((k, g)); A = U([A, g])
    _R = out; return out
def ring_(c, r0, r1): return Point(c).buffer(r1, quad_segs=16).difference(Point(c).buffer(r0, quad_segs=16))
def boxo(c, d, hx, hy): d = np.asarray(d, float); n = np.array([-d[1], d[0]]); return Polygon([np.asarray(c, float) + d * x + n * y for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])
GBL = [(267.6, -192.0), (296.8, -199.4), (289.4, -219.8), (285.6, -223.6), (278.0, -222.8), (259.4, -217.0)]
ARM = [Q(2., -HW - WT), Q(SE + 1., -HW - WT), Q(SE + 1., -17.4), Q(58., -20.5), Q(38., -25.5), Q(18., -33.), Q(12., -33.)]
ARMB = [Q(SE + 1., -17.4), Q(SE + .5, -18.6), Q(77.5, -19.8), Q(53.5, -28.9), Q(49., -34.7), Q(20., -36.4), Q(18., -33.), Q(38., -25.5), Q(58., -20.5)]
HULL = [P(-8.4, 6.6), P(-10., 34.), P(-10.2, 58.), P(-10.6, 76.), (318.0, -147.2), (330.5, -149.6), RB[0] + [-3.4, 1.6], RB[0] + [3.4, -1.], (349.0, -157.5), (352.2, -161.), Q(5.2, 21.9), Q(5.2, 16.), Q(0, 16.), Q(0, HW + WT), Q(-WT, 0), Q(-WT, -HW - WT), (334., -200.4), (329.9, -204.), (328.8, -217.), (327.2, -236.4), (326.4, -237.2), (322.6, -233.4), (318.3, -228.6), (314.8, -225.3), (308.1, -223.6), (300., -223.), (292.4, -222.9), (278.2, -227.8), (271.5, -235.), (268.0, -233.4), (273.6, -224.6), P(SA0, 49.4), P(-3.1, 49.4), P(-3.1, 6.6)]
NST = [([(223.4, -119.6), (240.6, -126.5)], 3.4)]                                                                      # 북쪽 계단(큰길 -> 광장)
# 나무 자리: (자리, 화단 반크기, 종류) 종류 b = 돌의자 둘레
PITS = [((304.4, -216.3), .95, ''), ((307.4, -201.9), .95, ''), ((316.4, -217.9), .95, ''), ((319.4, -204.2), .95, ''), ((331.6, -206.2), .95, ''), ((345.4, -210.6), .95, ''), ((344.6, -222.6), .95, ''), ((308.1, -191.2), .95, 'b'), ((318.4, -193.4), .95, 'b'), ((320.3, -186.0), .95, 'b'), ((309.4, -183.4), .95, 'b'), ((313.0, -166.6), .95, ''),
        *[(tuple(Q(s, -14.6)), .95, '') for s in (24., 42., 60., 76.)], *[(tuple(P(-6.4, b)), .9, '') for b in (56., 66., 77.5)]]
TREES = [c for c, _, _ in PITS] + [tuple(P(a, b)) for a, b in ((60.5, 57.5), (66.5, 66.), (54.5, 69.), (62.5, 76.5))]
PINES = [(294.6, -225.0), (299.4, -224.8), (304.4, -225.4), (308.6, -226.4), (312.6, -228.2), (316.4, -231.2), (319.6, -235.4), (322.0, -240.0), (339.8, -236.8), (343.4, -234.0), (347.6, -231.6), (338.0, -242.0), (282.0, -229.4), (277.6, -231.6)]
def zone():
    """새로 만든 바닥 전체"""
    return tidy(unary_union([g for _, g in regions()]).buffer(.25, join_style=2).buffer(-.25, join_style=2))
# ---------------------------------------------------------------- 높이: 0.5 m 격자에 정한 곳(광장·비탈)과 원래 지형 사이를 고르게 이어 붙인다
WX0, WX1, WY0, WY1, WS_ = 184., 444., -276., -108., .5; _Z = None; ZC = 33.35      # ZC: 줄무늬 비탈 아래 모퉁이
def fall(s): return ZP - (ZP - ZL) * np.clip((np.asarray(s, float) - 1.5) / 83., 0, 1)                 # 정문으로 내려가는 비탈
LANE = qst(-.05, 95., -HW - .12, HW + .12)
def solve():
    import terrain, scipy.sparse as sp, scipy.sparse.linalg as spl
    xs, ys = np.arange(WX0, WX1 + .01, WS_), np.arange(WY0, WY1 + .01, WS_); X, Y = np.meshgrid(xs, ys); z0 = terrain.base(X, Y); p = np.c_[X.ravel(), Y.ravel()]; con = lambda g: shapely.contains_xy(g, p[:, 0], p[:, 1]).reshape(X.shape); s, t = [v.reshape(X.shape) for v in st(p)]; a_, b_ = [v.reshape(X.shape) for v in ab(p)]
    free = con(unary_union([zone().buffer(3.5), Polygon(CORN).centroid.buffer(17.), qab(-9, SA1 + 2, -20, 0), ln(RB, 9.)])); fix = ~free; z = z0.copy()
    lev = con(unary_union([qab(-9.5, SA0, WB0 - .1, 50.), qab(-9.5, 30, 45, 100), Polygon(HULL), Point(K).buffer(KR), Polygon(GBL), qst(-6, 1.5, -30, 9.2), LineString([TC, TC + [0, 4.]]).buffer(3.)]).difference(unary_union([Polygon([(268, -240), (290.8, -223.6), (286, -236), (272, -238)]), qst(5.4, 40, 8, 40)]))); z[lev] = ZP; fix |= lev
    for g in (Polygon(ARM), qst(0, 88., HW, 16.4)): m = con(g.buffer(.3)); z[m] = fall(s)[m]; fix |= m
    c0, c1 = SLP[:2].mean(0), SLP[2:].mean(0); d = c1 - c0; L = np.hypot(*d); d /= L; q = np.clip(((p - c0) @ d).reshape(X.shape) / L, 0, 1); m = con(Polygon(SLP).buffer(.4)); z[m] = (ZP + (ZC - ZP) * q)[m]; fix |= m; m = con(Polygon(CORN).buffer(.5)) & ~m; z[m] = ZC; fix |= m
    for a0, a1 in WS: m = con(qab(a0 - (1 if a0 < 20 else 0), a1 + (5. if a1 > 70 else 0), WB1 - 2.2, WB1 - .2)); z[m] = topw(a_)[m] - .35; fix |= m                                    # 관람석 뒷벽 바로 뒤 땅
    m = con(qab(SA1 + .2, SA1 + 1.5, -2.4, 43.6)); z[m] = tops(b_)[m] - .5; fix |= m
    n = X.size; idx = np.arange(n).reshape(X.shape); r, c, v = [], [], []; un = ~fix; un[0] = un[-1] = False; un[:, 0] = un[:, -1] = False; i = idx[un]; m = len(i); num = np.full(n, -1); num[i] = np.arange(m); rhs = np.zeros(m); zf = z.ravel(); w_ = X.shape[1]
    for o in (-1, 1, -w_, w_): j = i + o; k = num[j]; g = k >= 0; r.append(np.arange(m)[g]); c.append(k[g]); v.append(-np.ones(g.sum())); rhs[~g] += zf[j[~g]]
    M = sp.csc_matrix((np.concatenate(v + [np.full(m, 4.)]), (np.concatenate(r + [np.arange(m)]), np.concatenate(c + [np.arange(m)]))), (m, m)); zf[i] = spl.spsolve(M, rhs); z = zf.reshape(X.shape)
    np.savez_compressed(f'{CACHE}/plaza.npz', z=z.astype('f4')); print('광장 높이', z.shape, '푼 칸', m, '원래와 차이', round(float((z - z0).min()), 2), round(float((z - z0).max()), 2)); return z
def grid():
    global _Z
    if _Z is None: f = f'{CACHE}/plaza.npz'; _Z = np.load(f)['z'].astype(float) if os.path.exists(f) else solve()
    return _Z
def layer(x, y): return shapely.contains_xy(LANE, np.asarray(x, float), np.asarray(y, float))         # 옹벽 아래 진입로인가
def fix(x, y, z, lay=None):
    """terrain.height 의 뒤처리: 광장 창 안에서는 새 높이"""
    x, y = np.asarray(x, float), np.asarray(y, float); k = (x > WX0) & (x < WX1) & (y > WY0) & (y < WY1)
    if not k.any(): return z
    from scipy.ndimage import map_coordinates
    xx, yy = np.atleast_1d(x), np.atleast_1d(y); k = np.atleast_1d(k); z = np.atleast_1d(np.array(z, float)); q = map_coordinates(grid(), [(yy[k] - WY0) / WS_, (xx[k] - WX0) / WS_], order=1, mode='nearest'); l = layer(xx[k], yy[k]) if lay is None else np.atleast_1d(lay)[k]
    if l.any(): s = st(np.c_[xx[k], yy[k]])[0]; w = np.clip((s - 86.) / 7., 0, 1); q = np.where(l, ZL * (1 - w) + q * w, q)
    z[k] = q; return z.reshape(x.shape)
def keep(g):
    """새로 만든 바닥 밖에 남는 길 토막"""
    return [l for l in lines(g.difference(zone().buffer(.4))) if l.length > 1.5]
def recess():
    """옹벽 굴 입구 안쪽 벽(지하 층의 충돌선)"""
    from layout import RW
    c, h, _, d = MA; q = lambda s0, t0, s1, t1: (*Q(s0, t0), *Q(s1, t1)); return [q(0, c - h, -d, c - h), q(-d, c - h, -d, c - RW), q(-d, c + RW, -d, c + h), q(-d, c + h, 0, c + h)]
def topw(a): return np.interp(a, [9., 30., 49.5, 63.3, 80.2, 86.], [40.4, 40.0, 39.95, 40.3, 41.0, 41.4])               # 서쪽 관람석 뒷벽 윗면
def tops(b): return np.interp(b, [-2.5, 20., 44.], [41.4, 39.9, 38.75])                                               # 남쪽 관람석 뒷벽 윗면
def build(met):
    """옹벽, 관람석, 계단을 met['ramps'](밟는 면)과 ['rampx'](난간)에 넣는다. 돌려주는 값: 부딪히는 선과 기둥"""
    from ground import col, rail, GS, TH; from layout import RW; from meshlib import MB; from mats import PNAME; import terrain
    mb, mx = met.setdefault('ramps', MB()), met.setdefault('rampx', MB()); H = lambda p: float(terrain.height(np.array([p[0]]), np.array([p[1]]))[0]); T0 = ZP + .13; up = (0, 0, 1.); R_ = []; po = []; n0 = mb.tris
    WL, CO, GR, DK, SC, AS, YE = col('concrete', t=PNAME['pzwall']), col('concrete'), col('granite', t=PNAME['bright']), col('concrete', t=PNAME['char']), col('concrete', t=PNAME['greige']), col('asphalt'), col('concrete', t=PNAME['yellow'])
    def wall(C_, w, zt, zl, zr, mat=WL, top=GR, us=.5, ends=True):
        """가운데 선을 따라 선 담. zt 윗면, zl·zr 왼쪽·오른쪽 면의 아래 높이(점마다)"""
        C_ = np.asarray(C_, float); n = len(C_); A, B = off(C_, w / 2), off(C_, -w / 2); zt, zl, zr = [np.broadcast_to(np.asarray(v, float), n) for v in (zt, zl, zr)]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(C_, axis=0).T))] * us
        for i in range(n - 1):
            j = i + 1; d = C_[j] - C_[i]; l = np.r_[-d[1], d[0], 0]
            for E, z, o in ((A, zl, l), (B, zr, -l)): mb.face([(*E[i], z[i]), (*E[j], z[j]), (*E[j], zt[j]), (*E[i], zt[i])], mat, o, [(u[i], z[i] * us), (u[j], z[j] * us), (u[j], zt[j] * us), (u[i], zt[i] * us)])
            mb.face([(*A[i], zt[i]), (*A[j], zt[j]), (*B[j], zt[j]), (*B[i], zt[i])], top, up, [(u[i], 0), (u[j], 0), (u[j], w * us), (u[i], w * us)])
        if ends:
            for i, k in ((0, -1), (n - 1, 1)): d = C_[min(i + 1, n - 1)] - C_[max(i - 1, 0)]; z = min(zl[i], zr[i]); mb.face([(*A[i], z), (*B[i], z), (*B[i], zt[i]), (*A[i], zt[i])], mat, (*(d * k), 0), [(0, z * us), (w * us, z * us), (w * us, zt[i] * us), (0, zt[i] * us)])
    def steps(p0, p1, W, z0, z1, nf=1, land=1.5, mat=GR, us=1 / 2.4):
        """p0(아래 가운데) -> p1(위 가운데). 참을 두고 nf 번에 나눠 오른다. 돌려주는 값: 경사를 따라가는 (거리, 높이) 꺾은선"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.hypot(*(p1 - p0)); d = (p1 - p0) / L; n = np.array([-d[1], d[0]]); N = max(nf, int(round((z1 - z0) / .156))); tr = (L - (nf - 1) * land) / N; rs = (z1 - z0) / N; q = lambda s, o, z: (*(p0 + d * s + n * o), z); s, z = 0., z0; k = 0; G = [(0., z0)]; F, UV = [], []; h = W / 2; u = W * us
        for f in range(nf):
            m = N // nf + (f < N % nf)
            for i in range(m):
                e = tr + (land if i == m - 1 and f < nf - 1 else 0) + (.02 if k == N - 1 else 0); F += [[q(s, h, z - (.25 if not k else 0)), q(s, -h, z - (.25 if not k else 0)), q(s, -h, z + rs), q(s, h, z + rs)], [q(s, h, z + rs), q(s, -h, z + rs), q(s + e, -h, z + rs), q(s + e, h, z + rs)]]; v = k * .37; UV += [[(0, v), (u, v), (u, v + rs * us), (0, v + rs * us)], [(0, v + rs * us), (u, v + rs * us), (u, v + (rs + e) * us), (0, v + (rs + e) * us)]]; s += tr; z += rs; k += 1
            G.append((s, z)); s += land if f < nf - 1 else 0; G.append((s, z))
        F, UV = np.array(F), np.array(UV); mb.quads(F[1::2], TR, UV[1::2]); mb.quads(F[0::2], RI, UV[0::2]); return np.array(G)
    def cheek(p0, p1, o, w, G, dz, zg, r=True):
        """계단 옆벽: 왼쪽으로 o 만큼 옮긴 자리, 계단 선보다 dz 높게(땅보다 낮아지지 않게)"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.hypot(*(p1 - p0)); d = (p1 - p0) / L; n = np.array([-d[1], d[0]]); s = np.unique(np.r_[G[:, 0], np.linspace(0, G[-1, 0], int(L / 2.) + 2)]); c = p0 + d * s[:, None] + n * o; z = np.interp(s, G[:, 0], G[:, 1]); g = np.array([zg(p, x) for p, x in zip(c, s)]); t = np.maximum(z + dz, g); wall(c, w, t, z - .6, z - .6, WL if dz < 1 else WL); R_.append(c.tolist())
        if r: rail(mx, np.c_[c, t], .72, post=2.)
        return c, t
    # 진입로 양쪽 옹벽: 윗면은 옆 비탈길보다 30 cm 높고 난간이 선다
    s = np.linspace(0, SE, 23)
    for g in (1, -1):
        c = np.array([Q(v, g * (HW + WT / 2)) for v in s]); zt = fall(s) + .13 + .30; o = fall(s) - .4; i = ZL - .1; wall(c, WT, zt, o if g > 0 else i, i if g > 0 else o); R_.append(c.tolist())          # 위의 유리 난간은 monuset.py 가 세운다
        for v in np.arange(8., SE - 8., 8.): p, q = Q(v, g * (HW - .006)), Q(v + .025, g * (HW - .006)); z1 = fall(v) + .4; mb.face([(*p, ZL), (*q, ZL), (*q, z1), (*p, z1)], DK, (*(-NL * g), 0))
    # 굴 입구 옹벽
    c, h, mh, dp = MA; zt = T0 + .34; zs = ZL + mh; zb = ZL + TH + .25; us = .5; e = (*DL, 0.); tl = lambda v: mb.L[-1].__setitem__(slice(None), (v, 0.))
    pf = lambda t0, t1, z0, z1, m=WL, s_=0., o=e: mb.face([(*Q(s_, t0), z0), (*Q(s_, t1), z0), (*Q(s_, t1), z1), (*Q(s_, t0), z1)], m, o, [(t0 * us, z0 * us), (t1 * us, z0 * us), (t1 * us, z1 * us), (t0 * us, z1 * us)])
    pf(-HW, c - h, ZL - .1, zt); pf(c + h, HW, ZL - .1, zt); pf(c - h, c + h, zs, zt); pf(-HW - WT, HW + WT, ZP - .3, zt, s_=-WT, o=(*-DL, 0)); a, b = HW + WT, -HW - WT; mb.face([(*Q(0, a), zt), (*Q(-WT, a), zt), (*Q(-WT, b), zt), (*Q(0, b), zt)], GR, up); [mb.face([(*Q(0, t), ZP - .3), (*Q(-WT, t), ZP - .3), (*Q(-WT, t), zt), (*Q(0, t), zt)], WL, (*(NL * np.sign(t)), 0)) for t in (a, b)]
    pf(c - h - .62, c - h - .32, ZL, zt - .02, DK, .012); rail(mx, [(*Q(-WT / 2, t), zt) for t in (b + .2, 0, a - .2)], .95, post=2.); R_ += [[Q(0, -HW).tolist(), Q(0, c - h).tolist()], [Q(0, c + h).tolist(), Q(0, HW).tolist()]]
    for t, g in ((c - h, 1), (c + h, -1)): mb.face([(*Q(0, t), ZL - .1), (*Q(-dp, t), ZL - .1), (*Q(-dp, t), zb), (*Q(0, t), zs)], WL, (*(NL * g), 0), [(0, 0), (dp * us, 0), (dp * us, (zb - ZL) * us), (0, mh * us)]); mb.L[-1][:, 0] = [.42, .16, .12, .30] if np.allclose(mb.P[-1][0, :2], Q(0, t)) and mb.P[-1][1, 2] < ZL + 1 else .24
    mb.face([(*Q(0, c - h), zs), (*Q(0, c + h), zs), (*Q(-dp, c + h), zb), (*Q(-dp, c - h), zb)], CO, (0, 0, -1.)); tl(.13)
    for t0, t1, z0, z1 in ((c - h, c - RW, ZL - .1, zb), (c + RW, c + h, ZL - .1, zb), (c - RW, c + RW, ZL + TH, zb)): pf(t0, t1, z0, z1, WL, -dp); tl(.17)
    mb.face([(*Q(0, c - h), ZL), (*Q(0, c + h), ZL), (*Q(-dp, c + h), ZL), (*Q(-dp, c - h), ZL)], AS, up, [(0, 0), (2 * h / 3.2, 0), (2 * h / 3.2, dp / 3.2), (0, dp / 3.2)]); tl(.34)
    # 관람석: 앞으로 4 cm 내민 단코, 그 밑의 그늘 줄, 물때 낀 앞면
    RI, TR, SH_ = col('concrete', t=PNAME['ctan']), col('concrete', t=PNAME['offwhite']), col('concrete', t=PNAME['dgrey']); lo = T0 - .4
    def tier(o, x, y, L, n, D, Hh, ais=()):
        """o: 앞줄 왼쪽 아래(평면), x: 줄 방향, y: 앞(보는 쪽)"""
        F, C_, UV = [], [], []; p = lambda a, b, z: (*(o + x * a + y * b), z)
        def add(q, uv, m): F.append([p(*v) for v in q]); C_.append(m); UV.append(np.array(uv) * .5)
        for i in range(n):
            f, z0, z1 = -i * D, T0 + i * Hh, T0 + (i + 1) * Hh; a = lo if not i else z0 - .02; v = i * 1.7
            for q0, q1, m in ((a, z1 - .10, RI), (z1 - .10, z1 - .055, SH_)): add([(0, f, q0), (L, f, q0), (L, f, q1), (0, f, q1)], [(0, q0 + v), (L, q0 + v), (L, q1 + v), (0, q1 + v)], m)
            add([(0, f + .04, z1 - .055), (L, f + .04, z1 - .055), (L, f + .04, z1), (0, f + .04, z1)], [(0, v), (L, v), (L, v + .06), (0, v + .06)], TR); add([(0, f, z1 - .055), (0, f + .04, z1 - .055), (L, f + .04, z1 - .055), (L, f, z1 - .055)][::-1], [(0, 0), (0, .04), (L, .04), (L, 0)][::-1], SH_)
            for b0, b1, m in ((f - D + .09, f + .04, TR), (f - D, f - D + .09, RI)): add([(0, b1, z1), (L, b1, z1), (L, b0, z1), (0, b0, z1)], [(0, -b1), (L, -b1), (L, -b0), (0, -b0)], m)
            for e, g in ((0., 1), (L, -1)): q = [(e, f - D, lo), (e, f, lo), (e, f, z1), (e, f - D, z1)]; add(q[::g], [(-f + D, lo), (-f, lo), (-f, z1), (-f + D, z1)][::g], RI)
            for c in ais:                                       # 반 단짜리 오름길
                c0, c1, zm, zb_ = c - .62, c + .62, z0 + Hh / 2, z0 - (.3 if not i else .01); e = f + D / 2
                add([(c0, e, zb_), (c1, e, zb_), (c1, e, zm), (c0, e, zm)], [(c0, zb_), (c1, zb_), (c1, zm), (c0, zm)], RI); add([(c0, e, zm), (c1, e, zm), (c1, f, zm), (c0, f, zm)], [(c0, -e), (c1, -e), (c1, -f), (c0, -f)], TR)
                for u, g in ((c0, 1), (c1, -1)): q = [(u, f, zb_), (u, e, zb_), (u, e, zm), (u, f, zm)]; add(q[::g], [(-f, zb_), (-e, zb_), (-e, zm), (-f, zm)][::g], RI)
        F, UV = np.array(F), np.array(UV)
        for m in {id(c): c for c in C_}.values(): k = [j for j, c in enumerate(C_) if c is m]; mb.quads(F[k], m, UV[k])
    M = np.eye(4); M[:2, 0] = UA; M[:2, 1] = VB; M[:2, 3] = A0; bx = lambda lo, hi, C=SC, skip='z': mb.box(lo, hi, C, skip, .5, M=M)
    for (a0, a1), ais in zip(WS, ((39.2,), (.9,))):
        tier(P(a0, WB0), UA, VB, a1 - a0, WR, WD, WH, ais); q = np.linspace(a0, a1, 9); c = np.array([P(v, WB1 - .16) for v in q]); wall(c, .32, topw(q), T0 + WR * WH - .1, topw(q) - 1.2, SC); R_.append(c.tolist())
    tier(P(SA0, SB[0]), VB, -UA, SB[1] - SB[0], SR, SD, SH, (9., 38.)); q = np.linspace(SB[1], SB[0], 13); c = np.array([P(SA1 + .16, v) for v in q]); wall(c, .32, tops(q), tops(q) - 1.4, T0 + SR * SH - .1, SC); R_.append(c.tolist())
    # 넓은 계단(가운데 난간), 큰길로 오르는 북쪽 계단, 관람석 끝 작은 계단
    am = (BS[0] + BS[1]) / 2; hw = (BS[1] - BS[0]) / 2; p0, p1 = P(am, BS[2]), P(am, BS[3]); z1 = H(P(am, BS[3] - .5)) + .13; G = steps(p0, p1, 2 * hw, T0, z1, 3); L = np.hypot(*(p1 - p0)); st_ = lambda p, x: T0 + .55 + (x + BS[2] - WB0 + .3) / WD * WH if x < WB0 - WB1 + .3 else H(p + (p - (p0 + (p1 - p0) * x / L)) / hw * 1.2) + .3
    for g in (1, -1): cheek(p0, p1, g * (hw + .2), .4, G, .4, st_, False)
    cheek(p0, p1, 0., .36, G, .30, lambda p, x: 0.)
    for (p0, p1), w in NST:
        p0, p1 = np.array(p1), np.array(p0); z1 = H(p1 + (p1 - p0) / np.hypot(*(p1 - p0)) * .4) + .13; G = steps(p0, p1, w, T0, z1, 3)
        for g in (1, -1): cheek(p0, p1, g * (w / 2 + .14), .28, G, .34, lambda p, x: H(p) + .2)
    p0, p1 = P(SA0, SB[1] + 1.1), P(SA1 + 1.7, SB[1] + 1.1); z1 = H(P(SA1 + 2.1, SB[1] + 1.1)) + .15; G = steps(p0, p1, 2.2, T0, z1); cheek(p0, p1, 1.1 - .14 if (P(0, 1) - P(0, 0)) @ np.array([-(p1 - p0)[1], (p1 - p0)[0]]) > 0 else -.96, .28, G, .34, lambda p, x: 0.)
    # 북쪽 승강기 탑 위층에서 뒷길로 나가는 구름다리와 계단
    z1 = T0 + LTZ; a0, a1 = DECK[0]; b0, b1, b2 = DECK[1]; am = (a0 + a1) / 2; bx((a0, b1, z1 - .26), (a1, b0, z1), GR, ''); bx((a0 + .5, b1 + .2, lo), (a1 - .5, b1 + .55, z1 - .26), SC, 'zZ'); z0 = H(P(am, b2 - .4)) + .13; G = steps(P(am, b2), P(am, b1), a1 - a0, z0, z1); mb.face([(*P(a0, b1), z0 - .6), (*P(a1, b1), z0 - .6), (*P(a1, b1), z1 - .26), (*P(a0, b1), z1 - .26)], SC, (*VB, 0))
    for a, g in ((a0 - .10, 1), (a1 + .10, -1)): c = np.array([P(a, b2), P(a, b1)]); wall(c, .20, [z0 + .12, z1 + .10], z0 - .9, z0 - .9, WL); wall(np.array([P(a, b1), P(a, b0)]), .20, z1 + .10, z1 - .30, z1 - .30, WL); mb.face([(*P(a - .1, b1), z1 - .30), (*P(a + .1, b1), z1 - .30), (*P(a + .1, b0), z1 - .30), (*P(a - .1, b0), z1 - .30)], WL, (0, 0, -1.)); rail(mx, [(*P(a, b2), z0 + .12), (*P(a, b1), z1 + .10), (*P(a, b0), z1 + .10)], .95, post=1.2, bars=True); R_.append([P(a, b2).tolist(), P(a, b0).tolist()])
    # 승강기 탑 밑바닥
    bx((.4, -7.2, lo - .6), (8.4, -1.4, T0 + .01), GR); bx((SA0, -8.6, lo - .6), (SA1 + .32, -2.5, ZB), WL)
    print('광장 옹벽·관람석 삼각형', mb.tris - n0); return dict(rails=R_, posts=po)
LTZ = 5.85; DECK = ((2.95, 5.05), (-7.18, -11.9, -13.75))          # 북쪽 승강기 탑: 위층 높이, 구름다리의 a 범위와 b(탑, 다리 끝, 계단 끝)
ZS, ZB = 41.45, 38.0                                           # 남쪽 승강기 탑: 위 바닥(큰길 높이), 흰 밑동 윗면
if __name__ == '__main__':
    import sys
    solve() if 'solve' in sys.argv else print({k: round(sum(g.area for q, g in regions() if q == k)) for k in dict(regions())}, round(zone().area))
