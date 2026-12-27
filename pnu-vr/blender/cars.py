"""차 네 가지. 반쪽 틀(단면 10 x 8점)을 블렌더의 세분화 표면으로 매끈하게 만들고, 창·등·바퀴 자리는 투영한 윤곽으로 도려낸다.
앞 = -y, 오른쪽 = +x, 원점 = 바닥 가운데. 특정 회사 차가 아니고 상표도 없다. 그림은 odec 10번째 장(carsheet)."""
from furn import *
from glyphs import tri
import shapely
from shapely.geometry import LineString, Point, box as rbox
from shapely.ops import unary_union
OCAR = 10
def se(v, e): return np.sign(v) * np.abs(v) ** e
# 단면의 8점: 아랫단, 아랫문, 옆 중간, 어깨, 창 밑, 지붕선(보닛 주름 - 앞 기둥 - 지붕 옆 - 뒤 기둥), 중간, 가운데. 값 = (x, y, z)
def side(x, y, z): return [(x[i], y if np.ndim(y) == 0 else y[i], z[i]) for i in range(3)]
def _sedan():
    X = (.86, .90, .905); Z = (.17, .36, .60); S_ = [
        [(.74, -2.10, .17), (.80, -2.14, .34), (.82, -2.13, .53), (.78, -2.06, .715), (.73, -2.06, .74), (.57, -2.13, .745), (.29, -2.20, .75), (0, -2.23, .755)],
        side((.84, .885, .90), -1.80, (.17, .35, .57)) + [(.865, -1.80, .815), (.825, -1.80, .845), (.64, -1.82, .855), (.33, -1.85, .875), (0, -1.86, .88)],
        side(X, -1.42, (.17, .36, .60)) + [(.88, -1.42, .875), (.845, -1.42, .90), (.67, -1.42, .91), (.34, -1.45, .93), (0, -1.46, .935)],
        side(X, -.95, Z) + [(.89, -.95, .915), (.86, -.95, .94), (.76, -.99, .945), (.43, -1.12, .955), (0, -1.17, .96)],
        side(X, -.20, Z) + [(.895, -.20, .93), (.87, -.20, .965), (.585, -.20, 1.335), (.32, -.28, 1.38), (0, -.30, 1.39)],
        side(X, .45, Z) + [(.895, .45, .94), (.87, .45, .975), (.585, .45, 1.385), (.32, .45, 1.43), (0, .45, 1.445)],
        side(X, 1.08, Z) + [(.89, 1.08, .955), (.865, 1.08, .99), (.56, 1.06, 1.335), (.31, 1.10, 1.38), (0, 1.12, 1.39)],
        side(X, 1.64, (.18, .37, .61)) + [(.88, 1.66, .97), (.845, 1.66, 1.0), (.665, 1.74, 1.025), (.38, 1.85, 1.035), (0, 1.89, 1.04)],
        side((.84, .885, .89), 2.03, (.20, .38, .62)) + [(.85, 2.02, .955), (.81, 2.04, .99), (.66, 2.10, 1.02), (.36, 2.16, 1.03), (0, 2.18, 1.033)],
        [(.74, 2.12, .22), (.80, 2.17, .38), (.82, 2.16, .62), (.785, 2.12, .885), (.74, 2.16, .94), (.60, 2.23, .985), (.32, 2.28, 1.0), (0, 2.295, 1.005)]]
    F = [[(.76, -2.18, .17), (.58, -2.24, .17), (.30, -2.27, .17), (0, -2.28, .17)], [(.76, -2.22, .34), (.58, -2.30, .34), (.30, -2.345, .34), (0, -2.355, .34)], [(.77, -2.20, .53), (.58, -2.285, .53), (.30, -2.335, .53), (0, -2.35, .53)]]
    R = [[(.75, 2.19, .22), (.59, 2.24, .22), (.31, 2.27, .22), (0, 2.28, .22)], [(.755, 2.25, .38), (.59, 2.31, .38), (.31, 2.345, .38), (0, 2.355, .38)], [(.765, 2.235, .62), (.59, 2.30, .62), (.31, 2.335, .62), (0, 2.345, .62)]]
    return S_, F, R
def _suv():
    X = (.88, .925, .93); Z = (.22, .43, .69); S_ = [
        [(.76, -2.06, .22), (.83, -2.11, .42), (.85, -2.10, .64), (.82, -2.03, .91), (.77, -2.03, .94), (.61, -2.09, .95), (.31, -2.15, .96), (0, -2.17, .965)],
        side((.86, .915, .93), -1.78, (.22, .42, .67)) + [(.905, -1.78, 1.0), (.865, -1.78, 1.03), (.68, -1.80, 1.035), (.35, -1.82, 1.05), (0, -1.83, 1.055)],
        side(X, -1.38, Z) + [(.915, -1.38, 1.035), (.88, -1.38, 1.065), (.70, -1.38, 1.07), (.36, -1.41, 1.085), (0, -1.42, 1.09)],
        side(X, -.95, Z) + [(.92, -.95, 1.06), (.89, -.95, 1.09), (.78, -1.0, 1.095), (.45, -1.13, 1.105), (0, -1.18, 1.11)],
        side(X, -.32, Z) + [(.922, -.32, 1.075), (.895, -.32, 1.11), (.655, -.32, 1.565), (.36, -.41, 1.615), (0, -.44, 1.63)],
        side(X, .45, Z) + [(.922, .45, 1.085), (.895, .45, 1.12), (.66, .45, 1.62), (.36, .45, 1.67), (0, .45, 1.685)],
        side(X, 1.62, (.23, .44, .70)) + [(.915, 1.62, 1.105), (.885, 1.62, 1.14), (.625, 1.80, 1.555), (.34, 1.90, 1.61), (0, 1.93, 1.625)],
        side((.87, .915, .92), 1.94, (.24, .45, .71)) + [(.895, 1.94, 1.09), (.845, 1.99, 1.12), (.68, 2.10, 1.13), (.37, 2.17, 1.135), (0, 2.19, 1.135)],
        side((.85, .90, .905), 2.0, (.25, .45, .71)) + [(.875, 2.0, 1.02), (.825, 2.06, 1.045), (.675, 2.155, 1.05), (.365, 2.215, 1.055), (0, 2.23, 1.055)],
        [(.78, 2.06, .26), (.83, 2.10, .45), (.85, 2.10, .71), (.83, 2.07, .92), (.78, 2.13, .935), (.64, 2.20, .94), (.34, 2.245, .945), (0, 2.26, .945)]]
    F = [[(.78, -2.13, .22), (.60, -2.19, .22), (.31, -2.225, .22), (0, -2.235, .22)], [(.785, -2.19, .42), (.60, -2.26, .42), (.31, -2.295, .42), (0, -2.305, .42)], [(.79, -2.18, .64), (.60, -2.25, .64), (.31, -2.29, .64), (0, -2.30, .64)]]
    R = [[(.79, 2.13, .26), (.62, 2.18, .26), (.33, 2.21, .26), (0, 2.22, .26)], [(.79, 2.19, .45), (.62, 2.255, .45), (.33, 2.29, .45), (0, 2.30, .45)], [(.795, 2.17, .71), (.62, 2.235, .71), (.33, 2.275, .71), (0, 2.285, .71)]]
    return S_, F, R
def _mini():
    X = (.755, .795, .80); Z = (.17, .35, .58); S_ = [
        [(.66, -1.60, .17), (.72, -1.64, .34), (.735, -1.63, .54), (.70, -1.55, .775), (.655, -1.55, .805), (.52, -1.61, .815), (.27, -1.66, .825), (0, -1.68, .83)],
        side((.74, .785, .80), -1.40, (.17, .35, .57)) + [(.775, -1.40, .87), (.74, -1.40, .90), (.58, -1.41, .91), (.30, -1.43, .925), (0, -1.44, .93)],
        side(X, -1.18, Z) + [(.785, -1.18, .915), (.755, -1.18, .945), (.61, -1.19, .95), (.32, -1.22, .965), (0, -1.23, .97)],
        side(X, -.88, Z) + [(.79, -.88, .94), (.765, -.88, .97), (.67, -.93, .975), (.38, -1.05, .985), (0, -1.09, .99)],
        side(X, -.34, Z) + [(.792, -.34, .955), (.77, -.34, .99), (.56, -.34, 1.39), (.31, -.42, 1.44), (0, -.44, 1.45)],
        side(X, .30, Z) + [(.792, .30, .965), (.77, .30, 1.0), (.565, .30, 1.44), (.31, .30, 1.49), (0, .30, 1.505)],
        side(X, 1.26, (.18, .36, .59)) + [(.785, 1.26, .985), (.76, 1.26, 1.02), (.535, 1.34, 1.37), (.295, 1.42, 1.425), (0, 1.445, 1.44)],
        side((.745, .785, .79), 1.47, (.19, .36, .59)) + [(.765, 1.47, .965), (.72, 1.51, .995), (.575, 1.61, 1.005), (.315, 1.665, 1.01), (0, 1.68, 1.01)],
        side((.735, .775, .78), 1.52, (.20, .37, .59)) + [(.75, 1.52, .89), (.705, 1.57, .915), (.575, 1.665, .92), (.315, 1.71, .925), (0, 1.725, .925)],
        [(.68, 1.58, .21), (.725, 1.62, .37), (.74, 1.62, .58), (.72, 1.585, .79), (.675, 1.645, .805), (.55, 1.705, .81), (.29, 1.745, .815), (0, 1.755, .815)]]
    F = [[(.67, -1.655, .17), (.52, -1.70, .17), (.27, -1.73, .17), (0, -1.74, .17)], [(.675, -1.70, .34), (.52, -1.76, .34), (.27, -1.795, .34), (0, -1.805, .34)], [(.68, -1.69, .54), (.52, -1.75, .54), (.27, -1.785, .54), (0, -1.795, .54)]]
    R = [[(.68, 1.65, .21), (.54, 1.70, .21), (.28, 1.73, .21), (0, 1.74, .21)], [(.685, 1.70, .37), (.54, 1.755, .37), (.28, 1.79, .37), (0, 1.80, .37)], [(.69, 1.69, .58), (.54, 1.74, .58), (.28, 1.775, .58), (0, 1.785, .58)]]
    return S_, F, R
def _van():
    X = (.94, .985, .99); Z = (.21, .43, .70); S_ = [
        [(.82, -2.32, .21), (.89, -2.36, .42), (.905, -2.35, .66), (.87, -2.27, .93), (.82, -2.27, .965), (.65, -2.34, .975), (.34, -2.40, .985), (0, -2.42, .99)],
        side((.93, .975, .985), -2.10, (.21, .43, .70)) + [(.955, -2.10, 1.07), (.915, -2.10, 1.10), (.74, -2.12, 1.11), (.39, -2.16, 1.125), (0, -2.17, 1.13)],
        side(X, -1.90, Z) + [(.965, -1.90, 1.12), (.93, -1.90, 1.15), (.78, -1.93, 1.16), (.42, -1.99, 1.175), (0, -2.01, 1.18)],
        side(X, -1.66, Z) + [(.972, -1.66, 1.145), (.945, -1.66, 1.175), (.85, -1.74, 1.18), (.50, -1.89, 1.19), (0, -1.95, 1.195)],
        side(X, -.92, Z) + [(.98, -.92, 1.16), (.955, -.92, 1.195), (.755, -.92, 1.81), (.41, -1.04, 1.88), (0, -1.07, 1.90)],
        side(X, .40, Z) + [(.98, .40, 1.17), (.955, .40, 1.205), (.765, .40, 1.88), (.41, .40, 1.94), (0, .40, 1.955)],
        side(X, 2.0, (.22, .44, .71)) + [(.97, 2.0, 1.18), (.94, 2.0, 1.215), (.745, 2.18, 1.82), (.40, 2.28, 1.885), (0, 2.30, 1.90)],
        side((.925, .97, .975), 2.24, (.23, .45, .71)) + [(.945, 2.24, 1.15), (.90, 2.30, 1.18), (.745, 2.41, 1.19), (.41, 2.46, 1.195), (0, 2.47, 1.195)],
        side((.91, .96, .965), 2.28, (.24, .45, .71)) + [(.93, 2.28, 1.02), (.88, 2.35, 1.045), (.74, 2.44, 1.05), (.40, 2.485, 1.055), (0, 2.495, 1.055)],
        [(.84, 2.32, .25), (.90, 2.36, .45), (.915, 2.36, .71), (.89, 2.32, .92), (.84, 2.39, .935), (.70, 2.455, .94), (.38, 2.50, .945), (0, 2.51, .945)]]
    F = [[(.83, -2.38, .21), (.65, -2.435, .21), (.34, -2.47, .21), (0, -2.48, .21)], [(.84, -2.44, .42), (.65, -2.505, .42), (.34, -2.54, .42), (0, -2.55, .42)], [(.845, -2.43, .66), (.65, -2.50, .66), (.34, -2.535, .66), (0, -2.545, .66)]]
    R = [[(.85, 2.41, .25), (.68, 2.455, .25), (.36, 2.485, .25), (0, 2.495, .25)], [(.85, 2.455, .45), (.68, 2.51, .45), (.36, 2.545, .45), (0, 2.555, .45)], [(.855, 2.445, .71), (.68, 2.50, .71), (.36, 2.535, .71), (0, 2.545, .71)]]
    return S_, F, R
def _bus():
    """25인승 순환버스. 보닛이 없어서 앞 네 단면은 앞유리 밑의 좁은 띠"""
    lo = lambda y, z: [(1.03, y, z[0]), (1.05, y, z[1]), (1.05, y, z[2])]; Z = (.36, .62, .92); S_ = [
        [(.95, -3.36, .36), (1.0, -3.42, .62), (1.01, -3.43, .92), (1.0, -3.42, 1.12), (.96, -3.455, 1.13), (.80, -3.485, 1.135), (.42, -3.51, 1.14), (0, -3.515, 1.14)],
        lo(-3.15, Z) + [(1.025, -3.36, 1.17), (.98, -3.445, 1.18), (.81, -3.485, 1.185), (.42, -3.51, 1.19), (0, -3.515, 1.19)],
        lo(-2.75, Z) + [(1.035, -3.30, 1.21), (1.0, -3.42, 1.22), (.82, -3.48, 1.23), (.42, -3.51, 1.235), (0, -3.515, 1.235)],
        lo(-2.25, Z) + [(1.045, -3.10, 1.25), (1.035, -3.25, 1.27), (.87, -3.455, 1.28), (.44, -3.505, 1.285), (0, -3.515, 1.285)],
        lo(-1.40, Z) + [(1.05, -2.10, 1.26), (1.045, -2.30, 1.30), (.965, -3.16, 2.60), (.54, -3.27, 2.70), (0, -3.30, 2.715)],
        lo(0., Z) + [(1.05, 0, 1.26), (1.045, 0, 1.30), (.985, 0, 2.67), (.55, 0, 2.75), (0, 0, 2.765)],
        lo(2.05, Z) + [(1.05, 2.60, 1.26), (1.04, 2.75, 1.30), (.965, 3.24, 2.60), (.54, 3.33, 2.69), (0, 3.35, 2.70)],
        lo(2.75, Z) + [(1.03, 3.15, 1.25), (1.0, 3.33, 1.30), (.86, 3.45, 1.32), (.46, 3.485, 1.32), (0, 3.49, 1.32)],
        lo(3.12, Z) + [(1.02, 3.32, 1.19), (.985, 3.39, 1.21), (.85, 3.46, 1.215), (.455, 3.49, 1.215), (0, 3.495, 1.215)],
        [(.95, 3.36, .38), (1.0, 3.42, .64), (1.01, 3.43, .92), (1.0, 3.41, 1.10), (.96, 3.45, 1.11), (.82, 3.475, 1.11), (.44, 3.50, 1.11), (0, 3.505, 1.11)]]
    F = [[(.97, y0, z), (.80, y1, z), (.42, y2, z), (0, y3, z)] for z, y0, y1, y2, y3 in ((.36, -3.41, -3.44, -3.46, -3.465), (.62, -3.465, -3.495, -3.515, -3.52), (.92, -3.465, -3.495, -3.515, -3.52))]
    R = [[(.97, y0, z), (.82, y1, z), (.44, y2, z), (0, y3, z)] for z, y0, y1, y2, y3 in ((.38, 3.40, 3.43, 3.45, 3.455), (.64, 3.46, 3.485, 3.505, 3.51), (.92, 3.46, 3.485, 3.505, 3.51))]
    return S_, F, R
# L 길이, W 반폭, H 높이, wh 앞뒤 바퀴 자리, r 바퀴 반지름, z0 바닥 틈. glass = 옆창 뒤끝(밑 y, 위 y), pil = 창 사이 기둥 (y, 폭), door = 문 가르는 선
SP = dict(
    sedan=dict(L=4.7, W=.90, H=1.44, wh=(-1.42, 1.40), r=.325, z0=.17, cage=_sedan, gl=(1.50, 1.12), pil=((.36, .085), (1.13, .035)), doors=(-.66, .36, 1.02), k=0, rear='top', clad=0., hz=.835),
    suv=dict(L=4.6, W=.93, H=1.68, wh=(-1.38, 1.36), r=.355, z0=.22, cage=_suv, gl=(1.86, 1.62), pil=((.30, .09), (1.10, .085)), doors=(-.66, .30, .98), k=1, rear='back', clad=.055, hz=.945),
    mini=dict(L=3.6, W=.80, H=1.50, wh=(-1.18, 1.20), r=.285, z0=.17, cage=_mini, gl=(1.30, 1.20), pil=((.24, .085),), doors=(-.62, .24, .86), k=2, rear='back', clad=0., hz=.84),
    van=dict(L=5.1, W=.99, H=1.95, wh=(-1.62, 1.55), r=.34, z0=.21, cage=_van, gl=(2.13, 2.06), pil=((-.62, .10), (.62, .09)), doors=(-1.22, -.62, .66), k=3, rear='back', clad=0., hz=1.0),
    bus=dict(L=7.0, W=1.05, H=2.75, wh=(-2.25, 2.05), r=.40, z0=.36, cage=_bus, gl=(3.02, 3.0), pil=((-2.42, .09), (-1.46, .07), (-.42, .07), (.62, .07), (1.66, .07)), doors=(-2.80, -2.1, 2.5), k=3, rear='back', clad=0., hz=1.0, paint='seatgreen'))
SM_ = {}
def smooth(kind, lv):
    """틀 -> 세분화한 면. (점, 법선, 삼각형, 삼각형 꼭짓점마다 (단면 번호, 줄 번호))"""
    if (kind, lv) in SM_: return SM_[(kind, lv)]
    import bpy
    S_, F, R = SP[kind]['cage'](); S_ = np.array(S_, float); n = len(S_); V = {}; P = []; Q = []; U = []
    def v(p):
        k = tuple(np.round(p, 5))
        if k not in V: V[k] = len(P); P.append(k)
        return V[k]
    def grid(G, par):                                          # G (a, b, 3): 앞에서 뒤로, 아래에서 위로. 오른쪽 반은 이 순서가 바깥을 본다
        G = np.array(G, float)
        for m in (1, -1):
            for i in range(G.shape[0] - 1):
                for j in range(G.shape[1] - 1):
                    c4 = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; c4 = c4 if m > 0 else c4[::-1]; Q.append([v(G[a, b] * [m, 1, 1]) for a, b in c4]); U.append([par(a, b) for a, b in c4])
    grid(S_, lambda a, b: (a, b)); f = np.concatenate([np.array(F, float), S_[0][None, 4:]]); f = np.concatenate([S_[0][:4, None], f], 1); r = np.concatenate([np.array(R, float), S_[-1][None, 4:]]); r = np.concatenate([S_[-1][:4, None], r], 1)
    grid(np.swapaxes(f, 0, 1)[::-1], lambda a, b: (a - 4, b)); grid(np.swapaxes(r, 0, 1), lambda a, b: (n - 1 + a, b))
    me = bpy.data.meshes.new('cage'); me.from_pydata(P, [], Q); uv = me.uv_layers.new(name='p'); uv.data.foreach_set('uv', np.array(U, float).ravel())
    cr = np.zeros(len(me.edges), 'f4'); par = {}
    for q, u in zip(Q, U):
        for a in range(4): par[tuple(sorted((q[a], q[(a + 1) % 4])))] = (u[a], u[(a + 1) % 4])
    for i, e in enumerate(me.edges):
        (s0, t0), (s1, t1) = par[tuple(sorted(e.vertices))]
        if t0 == t1 == 5 and 3 <= min(s0, s1) and max(s0, s1) <= 7: cr[i] = .30          # 기둥과 지붕 옆선
        elif t0 == t1 == 4 and 3 <= min(s0, s1) and max(s0, s1) <= 7: cr[i] = .45        # 창 밑선
        elif t0 == t1 == 2 and 1 <= min(s0, s1) and max(s0, s1) <= n - 2: cr[i] = .22      # 옆구리 주름
        elif t0 == t1 == 3 and (max(s0, s1) <= 0 or min(s0, s1) >= n - 1): cr[i] = .45     # 보닛 앞끝, 트렁크 뒤끝
        elif s0 == s1 == 3 and min(t0, t1) >= 5: cr[i] = .55                              # 앞유리 밑
        elif s0 == s1 == 7 and min(t0, t1) >= 5: cr[i] = .55
        elif s0 == s1 == 6 and min(t0, t1) >= 5 and SP[kind]['rear'] == 'back': cr[i] = .5
    at = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); at.data.foreach_set('value', cr); ob = bpy.data.objects.new('cage', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = lv; m.uv_smooth = 'NONE'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); N_ = len(e.vertices); p = np.empty(N_ * 3, 'f4'); e.vertices.foreach_get('co', p); p = p.reshape(-1, 3).astype(float); nr = np.empty(N_ * 3, 'f4'); e.vertex_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3).astype(float); m_ = len(e.loop_triangles); I = np.empty(m_ * 3, 'i4'); e.loop_triangles.foreach_get('vertices', I); L = np.empty(m_ * 3, 'i4'); e.loop_triangles.foreach_get('loops', L); w = np.empty(len(e.loops) * 2, 'f4'); e.uv_layers[0].data.foreach_get('uv', w); w = w.reshape(-1, 2)[L].reshape(-1, 3, 2).astype(float); I = I.reshape(-1, 3)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); sp = SP[kind]; lo, hi = p.min(0), p.max(0); k = np.array([sp['W'] / hi[0], sp['L'] / (hi[1] - lo[1]), 1.]); c0 = np.array([0, (lo[1] + hi[1]) / 2, 0]); zt = hi[2]; zb = .95; p = (p - c0) * k; p[:, 2] = np.where(p[:, 2] > zb, zb + (p[:, 2] - zb) * (sp['H'] - zb) / (zt - zb), p[:, 2]); nr = nr / k; nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    SM_[(kind, lv)] = (p, nr, I, w); return SM_[(kind, lv)]
class Skin:
    """삼각형 묶음(오른쪽 반). P, N (n,3,3), w (n,3,2) 줄 번호, m 재질"""
    def __init__(s, P, N, w): s.P, s.N, s.w, s.m = P, N, w, np.zeros(len(P), int)
    def cut(s, sel, uv, poly, mat, only=None):
        """sel 로 고른 삼각형에서 투영(uv) 다각형 안쪽을 재질 mat 로. 걸치는 삼각형은 나눈다"""
        if poly.is_empty: return
        k = np.nonzero(sel & (np.isin(s.m, only) if only is not None else True))[0]; q = uv(s.P[k].reshape(-1, 3)).reshape(-1, 3, 2); shapely.prepare(poly); T_ = shapely.polygons(q); hit = shapely.intersects(poly, T_); ins = shapely.contains(poly, T_); s.m[k[ins]] = mat; c_ = np.nonzero(hit & ~ins)[0]; dead = []; NP, NN, NW, NM = [], [], [], []
        for i in c_:
            t, a = T_[i], q[i]; d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[1, 1] - a[0, 1]) * (a[2, 0] - a[0, 0])
            if abs(d) < 1e-9: continue
            A = t.intersection(poly); B = t.difference(poly); j = k[i]
            if A.area < 1e-8: continue
            if B.area < 1e-8: s.m[j] = mat; continue
            dead.append(j)
            for G_, mt in ((A, mat), (B, s.m[j])):
                for g in getattr(G_, 'geoms', [G_]):
                    if g.geom_type != 'Polygon' or g.area < 1e-8: continue
                    v, I = tri(g.simplify(1e-6)); l1 = ((v[:, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (v[:, 1] - a[0, 1]) * (a[2, 0] - a[0, 0])) / d; l2 = ((a[1, 0] - a[0, 0]) * (v[:, 1] - a[0, 1]) - (a[1, 1] - a[0, 1]) * (v[:, 0] - a[0, 0])) / d; b = np.stack([1 - l1 - l2, l1, l2], 1); I = I if d > 0 else I[:, ::-1]; NP.append((b @ s.P[j])[I]); NN.append((b @ s.N[j])[I]); NW.append((b @ s.w[j])[I]); NM.append(np.full(len(I), mt))
        if dead: h = np.ones(len(s.P), bool); h[dead] = False; s.P = np.concatenate([s.P[h], *NP]); s.N = np.concatenate([s.N[h], *NN]); s.w = np.concatenate([s.w[h], *NW]); s.m = np.concatenate([s.m[h], *NM])
    def drop(s, mat): h = s.m != mat; s.P, s.N, s.w, s.m = s.P[h], s.N[h], s.w[h], s.m[h]
SIDE = lambda p: p[:, 1:3]
TOP = lambda p: p[:, :2]
BACK = lambda p: p[:, [0, 2]]
def sm(P, r): return P.buffer(-r, quad_segs=3).buffer(r, quad_segs=3)
def sheetuv(i, u, v): """그림 칸 i 안의 (u, v)"""; x0, y0, w, h = CELLS[i]; return np.stack([(x0 + 1.5 + np.clip(u, 0, 1) * (w - 3)) / 1024, 1 - (y0 + 1.5 + (1 - np.clip(v, 0, 1)) * (h - 3)) / 1024], -1)
CELLS = {**{f'w{i}': (i * 320, 0, 320, 320) for i in range(3)}, **{f'h{i}': (i * 256, 320, 256, 128) for i in range(4)}, **{f't{i}': (i * 256, 448, 256, 128) for i in range(4)}, **{f'g{i}': (i * 256, 576, 256, 256) for i in range(4)}}
def build(kind, lod=0):
    sp = SP[kind]; h = sp['L'] / 2; W, r, z0, K = sp['W'], sp['r'], sp['z0'], sp['k']; lv = 3 if lod == 0 else 2; p, nr, I, w = smooth(kind, lv); P = p[I]; h_ = P[:, :, 0].mean(1) > 0; sk = Skin(P[h_], nr[I][h_], w[h_]); full = Skin(sk.P.copy(), sk.N.copy(), sk.w.copy())
    FQ = lambda q: np.stack([np.abs(q[:, 0]) + .9 * np.maximum(0, q[:, 1] + h), q[:, 2]], 1); RQ = lambda q: np.stack([np.abs(q[:, 0]) + .9 * np.maximum(0, h - q[:, 1]), q[:, 2]], 1)
    def line(j, v, lo, hi, nrm=False):                                    # 줄(또는 단면) 번호가 v 인 모서리의 점들
        a = full.w.reshape(-1, 2); b = full.P.reshape(-1, 3); k = (np.abs(a[:, j] - v) < 1e-3) & (a[:, 1 - j] > lo - 1e-3) & (a[:, 1 - j] < hi + 1e-3); q = np.unique(np.round(np.c_[a[k][:, 1 - j], b[k], full.N.reshape(-1, 3)[k]], 4), axis=0); return q[:, 1:] if nrm else q[:, 1:4]
    S = lambda: sk.w[:, :, 0]; T_ = lambda: sk.w[:, :, 1]; G_ = 1e-3
    # 옆창: 창 밑선과 지붕선 사이
    lo, up = line(1, 4, 3, 7)[:, 1:], line(1, 5, 3, 7)[:, 1:]; R_ = Polygon(np.r_[lo, up[::-1]]).buffer(0); yb, yt = sp['gl']; zl, zh = lo[:, 1].min() - .1, up[:, 1].max() + .1; zb, zt = 1.0, sp['H'] - .10; f = lambda z: yb + (yt - yb) * (z - zb) / (zt - zb); R_ = R_.intersection(Polygon([(-9, zl), (f(zl), zl), (f(zh), zh), (-9, zh)])); fr = sm(R_.buffer(-.026, join_style=2), .05); gl = fr.buffer(-.016, quad_segs=2); fr = fr if fr.geom_type == 'Polygon' else max(fr.geoms, key=lambda g: g.area)
    for y, wd in sp['pil']: gl = gl.difference(Polygon([(y - wd / 2, zl), (y + wd / 2, zl), (y + wd / 2 - .02, zh), (y - wd / 2 - .02, zh)]))
    gl = unary_union([sm(g, .025) for g in getattr(gl, 'geoms', [gl])]); side_ = lambda: (T_().min(1) > 4 - G_) & (T_().max(1) < 5 + G_) & (S().min(1) > 3 - G_) & (S().max(1) < 7 + G_)
    sk.cut(side_(), SIDE, fr, 2, [0]); sk.cut(side_(), SIDE, gl, 1, [2])
    # 앞유리와 뒷유리(대칭 윤곽을 만들어 줄인다)
    for s0, s1, uv, mg in ((3, 4, TOP, .030), (6, 7, TOP if sp['rear'] == 'top' else BACK, .038)):
        e = uv(line(1, 5, s0, s1)); a, b = uv(line(0, s0, 5, 7)), uv(line(0, s1, 5, 7)); q = Polygon(np.r_[a[::-1], e, b]).buffer(0); q = unary_union([q.buffer(1e-4), shapely.affinity.scale(q, -1, 1, origin=(0, 0)).buffer(1e-4)]); o = sm(q.buffer(-mg, join_style=2), .05); g = sm(o.buffer(-.020), .03); sel = lambda: (T_().min(1) > 5 - G_) & (S().min(1) > s0 - G_) & (S().max(1) < s1 + G_); sk.cut(sel(), uv, o, 2, [0]); sk.cut(sel(), uv, g, 1, [2])
    # 앞뒤 등: 보닛(트렁크) 앞끝 선에서 재어 내려온다
    nose = lambda: (S().max(1) < 1.7) & (T_().max(1) < 3 + G_); tail = lambda: (S().min(1) > 7.2) & (T_().max(1) < 3 + G_); BOX = {}
    def lamp(sel, uv, s_, q0, q1, h0, h1, gap, mat, cl, slant=.03):
        e = np.concatenate([uv(line(1, 3, *v)) for v in s_]); e = e[np.argsort(e[:, 0])]; Q = np.linspace(q0, q1, 15); z = np.interp(Q, e[:, 0], e[:, 1]) - gap; t = (Q - q0) / (q1 - q0); d_ = h0 + (h1 - h0) * t; poly = Polygon(np.r_[np.c_[Q, z], np.c_[Q - slant * (1 - 2 * t), z - d_][::-1]]).buffer(0); BOX[mat] = (cl, Q, z, d_); sk.cut(sel(), uv, sm(poly, .018), mat, [0]); return poly
    LF = dict(sedan=(.40, 1.15, .070, .088, .014), suv=(.42, 1.10, .150, .165, .016), mini=(.36, .92, .135, .165, .020), van=(.46, 1.14, .110, .135, .018), bus=(.54, 1.02, .170, .170, .20))[kind]; LR = dict(sedan=(.14, 1.06, .085, .125, .035), suv=(.30, 1.02, .085, .150, .020), mini=(.44, .92, .165, .200, .020), van=(.62, 1.10, .200, .260, .020), bus=(.62, 1.02, .200, .200, .16))[kind]
    lamp(nose, FQ, ((-4, 0), (0, 2)), *LF, 4, f'h{K}'); lamp(tail, RQ, ((7, 9), (9, 13)), *LR, 5, f't{K}')
    # 그릴, 아랫단, 바퀴 둘레
    GR = dict(sedan=[(-.2, .615), (.385, .625), (.425, .585), (.33, .335), (-.2, .335)], suv=[(-.2, .870), (.395, .885), (.435, .80), (.37, .50), (-.2, .50)], mini=[(-.2, .47), (.40, .47), (.45, .41), (.36, .26), (-.2, .26)], van=[(-.2, .895), (.44, .905), (.50, .83), (.43, .52), (-.2, .52)], bus=[(-.2, .93), (.46, .93), (.46, .74), (-.2, .74)])[kind]; gp = sm(Polygon(GR), .02); BOX[6] = (f'g{K}', gp.bounds); sk.cut(nose(), FQ, gp, 6, [0])
    low = lambda: T_().max(1) < 3 + G_; sk.cut(nose(), FQ, rbox(-1, 0, .66 * W / .9, z0 + (.085 if K != 2 else .055)), 3, [0]); sk.cut(tail(), RQ, rbox(-1, 0, .74 * W / .9, z0 + .13), 3, [0])
    if K == 2: sk.cut(nose(), FQ, sm(Polygon([(-.2, .625), (.30, .640), (.335, .665), (.33, .700), (-.2, .700)]), .01), 2, [0])          # 경차: 등 사이의 가는 검은 띠
    for P_ in dict(sedan=[[(.70, .52), (.86, .54), (.80, .31), (.52, .30), (.54, .34), (.72, .36)]], suv=[[(.80, .63), (.90, .63), (.86, .40), (.56, .37), (.58, .43), (.78, .46)]], mini=[], van=[[(.58, .42), (.94, .45), (.97, .40), (.90, .34), (.58, .33)]], bus=[[(-.2, .64), (.80, .64), (.84, .54), (-.2, .54)]])[kind]: sk.cut(nose(), FQ, sm(Polygon(P_), .012), 2, [0])          # 앞 범퍼 양끝의 공기 구멍
    Ra = r * 1.135; ZC = r + .015; ar = [Point(y, ZC).buffer(Ra, quad_segs=10 if lod == 0 else 5) for y in sp['wh']]; sk.cut(low(), SIDE, rbox(-9, 0, 9, z0 + .075 + sp['clad']), 3, [0])
    if sp['clad']: [sk.cut(low(), SIDE, Point(y, ZC).buffer(Ra + sp['clad'], quad_segs=10), 3, [0]) for y in sp['wh']]
    for a in ar: sk.cut(low(), SIDE, a, 9)
    sk.drop(9)
    # 간단하게 줄이기(윤곽과 재질 경계는 지킨다)
    g = G(); PT = sp.get('paint', CARP_); C_ = {0: c('plastic', PT, 4 if 'paint' in sp else 1), 1: c('plastic', 'black', 5), 2: c('plastic', 'black', 4), 3: c('plastic', 'char'), 4: d(OCAR, 4), 5: d(OCAR, 4), 6: d(OCAR, 4)}; uvs = np.zeros((len(sk.P), 3, 2))
    for m, uvf in ((4, FQ), (5, RQ)):
        k = sk.m == m; q = uvf(sk.P[k].reshape(-1, 3)); cl, Q, z, d_ = BOX[m]; uvs[k] = sheetuv(cl, (q[:, 0] - Q[0]) / (Q[-1] - Q[0]), 1 - (np.interp(q[:, 0], Q, z) - q[:, 1]) / np.interp(q[:, 0], Q, d_)).reshape(-1, 3, 2)
    k = sk.m == 6; q = FQ(sk.P[k].reshape(-1, 3)); cl, bb = BOX[6]; uvs[k] = sheetuv(cl, q[:, 0] / bb[2], (q[:, 1] - bb[1]) / (bb[3] - bb[1])).reshape(-1, 3, 2)
    V, Nn, Uu, M_ = sk.P.reshape(-1, 3), sk.N.reshape(-1, 3), uvs.reshape(-1, 2), np.repeat(sk.m, 3); key = np.round(np.c_[V * 2e4, Uu * 4e3, M_[:, None]]).astype(np.int64); _, fi, iv = np.unique(key, axis=0, return_index=True, return_inverse=True); iv = iv.ravel(); V, Nn, Uu, M_ = V[fi], Nn[fi], Uu[fi], M_[fi]; F = iv.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; V[np.abs(V[:, 0]) < 2e-4, 0] = 0.; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
    import lod as LO; at = np.ascontiguousarray(np.c_[Nn * (.030 if lod == 0 else .05), Uu * .2], 'f4'); n0 = len(F); F = LO.simplify(F.astype(np.uint32).ravel(), np.ascontiguousarray(V, 'f4'), at, np.zeros(len(V), 'u1'), (2300 if lod == 0 else 620) * 3, .012 if lod == 0 else .03, LO.ABS)
    F = np.asarray(F).reshape(-1, 3).astype(int); C4 = np.array([C_[int(m)] for m in M_])
    def half(P_, N_, U_, C__, F_):                             # 오른쪽 반과 거울상
        g.add(P_, N_, U_, F_, C__); g.add(P_ * [-1, 1, 1], N_ * [-1, 1, 1], U_, F_[:, ::-1], C__)
    us = np.unique(F); mp = np.zeros(len(V), int); mp[us] = np.arange(len(us)); half(V[us], Nn[us], Uu[us], C4[us], mp[F]); nb = len(F) * 2
    # 옆면 위의 점 찾기
    sd = np.nonzero((full.w[:, :, 1].max(1) < 5 + G_) & (full.w[:, :, 0].min(1) > .2) & (full.w[:, :, 0].max(1) < 8.8))[0]; tr = shapely.STRtree(shapely.polygons(full.P[sd][:, :, 1:3]))
    def on(yz, pick=max):
        """옆에서 본 (y, z) -> (점, 법선)"""
        R = []
        for i in tr.query(Point(yz).buffer(.004), predicate='intersects'):
            j = sd[i]; a = full.P[j][:, 1:3]; e = np.linalg.solve(np.c_[a[1] - a[0], a[2] - a[0]] + np.eye(2) * 1e-9, np.asarray(yz) - a[0]); b = np.clip([1 - e.sum(), *e], 0, 1); b /= b.sum(); R.append((tuple(b @ full.P[j]), tuple(b @ full.N[j])))
        R = pick(R) if R else ((W, *yz), (1, 0, 0)); return np.array(R[0]), np.array(R[1]) / np.linalg.norm(R[1])
    bs_ = np.nonzero(full.P[:, :, 1].mean(1) > sp['wh'][1])[0]; tb = shapely.STRtree(shapely.polygons(full.P[bs_][:, :, [0, 2]]))
    def back(xz):
        """뒤에서 본 (x, z) -> (점, 법선)"""
        R = []
        for i in tb.query(Point(xz).buffer(.004), predicate='intersects'):
            j = bs_[i]; a = full.P[j][:, [0, 2]]; e = np.linalg.solve(np.c_[a[1] - a[0], a[2] - a[0]] + np.eye(2) * 1e-9, np.asarray(xz) - a[0]); b = np.clip([1 - e.sum(), *e], 0, 1); b /= b.sum(); R.append((tuple(b @ full.P[j]), tuple(b @ full.N[j])))
        assert R, ('뒤에서 안 보이는 점', kind, xz); R = max(R, key=lambda r: r[0][1]); return np.array(R[0]), np.array(R[1]) / np.linalg.norm(R[1])
    def ribbon(Q, wd=.0055, col=c('plastic', 'black'), off=.0016):
        A = np.array([q[0] for q in Q]); N = np.array([q[1] for q in Q]); D_ = np.gradient(A, axis=0); sdv = np.cross(N, D_); sdv /= np.linalg.norm(sdv, axis=1, keepdims=True) + 1e-9; A = A + N * off; a, b = A - sdv * wd / 2, A + sdv * wd / 2; n = len(A); F_ = np.array([t for i in range(n - 1) for t in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]); half(np.r_[a, b], np.r_[N, N], np.zeros((2 * n, 2)), np.tile(col, (2 * n, 1)), F_ if np.dot(np.cross(A[1] - A[0], b[0] - a[0]), N[0]) > 0 else F_[:, ::-1])
    # 바퀴집: 둥근 테의 턱과 안쪽 벽
    bk = c('plastic', 'black')
    for y, a in zip(sp['wh'], ar):
        zb = z0 + .02; t0 = math.asin(max(-1, (zb - ZC) / Ra)); t = np.linspace(t0, PI - t0, 21 if lod == 0 else 9); q = [on((y + Ra * math.cos(x), ZC + Ra * math.sin(x)))[0] for x in t]; o = np.array(q); i1 = o * [1, 1, 1] - [.035, 0, 0]; i2 = np.c_[np.full(len(t), W - .36), o[:, 1:]]; nn = np.c_[0 * t, -np.cos(t), -np.sin(t)]; n = len(t); F_ = np.array([v for i in range(n - 1) for v in ((i, n + i, n + i + 1), (i, n + i + 1, i + 1))])
        for u, v, col in ((o, i1, c('plastic', 'char') if sp['clad'] else c('plastic', PT)), (i1, i2, bk)): X = np.r_[u, v]; ok = np.dot(np.cross(X[F_[0, 1]] - X[F_[0, 0]], X[F_[0, 2]] - X[F_[0, 0]]), nn[0]) > 0; half(X, np.r_[nn, nn], np.zeros((2 * n, 2)), np.tile(col, (2 * n, 1)), F_ if ok else F_[:, ::-1])
        X = np.r_[[(W - .36, y, ZC)], i2]; F_ = np.array([(0, i + 1, i + 2) for i in range(n - 1)]); ok = np.cross(X[1] - X[0], X[2] - X[0])[0] > 0; half(X, np.tile([1., 0, 0], (n + 1, 1)), np.zeros((n + 1, 2)), np.tile(bk, (n + 1, 1)), F_ if ok else F_[:, ::-1])
        wheel(g, sp, y, lod)
    g.b((-W + .32, -h + .34, z0 - .01), (W - .32, h - .34, z0 + .06), 'plastic', 'black', 'Z')
    yf, yr = full.P[:, :, 1].min(), full.P[:, :, 1].max(); pz = dict(sedan=(.405, .50), suv=(.545, .60), mini=(.30, .52), van=(.555, .52), bus=(.42, .52))[kind]          # 번호판: 앞은 그릴 밑, 뒤는 범퍼 위
    for q, (y, sg, z) in enumerate(((yf - .012, -1, pz[0]), (yr + .012, 1, pz[1]))):
        u0, v1 = .5, 1 - 342 / 1024          # 플래그 6: 앱은 차마다 다른 번호를 글자판(carsheet 맨 아래)으로 짜 맞춘다. 블렌더에서는 7번째 장의 번호판
        if lod == 0: g.b((-.272, y - sg * .003, z - .012), (.272, y - sg * .035, z + .127), 'plastic', 'black', 'y' if sg > 0 else 'Y')
        g.q((-sg * -.26, y), (-sg * .26, y), z, z + .115, d(OFLAG_, 6), uv=(u0 + .002, v1 - .061, u0 + .248, v1 - .001))
    # 거울
    if kind != 'bus': mirrors(half, line, lo, sp, on, g, PT, lod)
    if lod == 0 and kind != 'bus':
        zs = z0 + .09 + sp['clad']; zc = lambda y: float(np.interp(y, lo[:, 0], lo[:, 1])); d0, d1, d2 = sp['doors']; yw = sp['wh'][1] - Ra - .02
        ribbon([on((d0 + .03 * math.sin(PI * t), zc(d0) - .02 + (zs - zc(d0) + .02) * t)) for t in np.linspace(0, 1, 7)]); ribbon([on((d1, zc(d1) + .004 + (zs - zc(d1)) * t)) for t in np.linspace(0, 1, 7)])
        if K == 3: ribbon([on((d2, zc(d2) + .004 + (zs - zc(d2)) * t)) for t in np.linspace(0, 1, 7)]); ribbon([on((d2 + .02 + 1.30 * t, .86)) for t in np.linspace(0, 1, 7)], .016)
        else: ye = {1: 1.09}.get(K, sp['gl'][0] - .02); A = np.array([(ye, zc(ye) + .004), (ye - .06, zc(ye) - .14), (yw + .10, ZC + Ra * .92), (yw + .01, ZC + Ra * .42), (d2, zs + .10), (d2 - .02, zs)]); t = np.r_[0, np.hypot(*np.diff(A, axis=0).T).cumsum()]; u = np.linspace(0, t[-1], 13); B_ = np.c_[np.interp(u, t, A[:, 0]), np.interp(u, t, A[:, 1])]; B_[1:-1] = (B_[:-2] + 2 * B_[1:-1] + B_[2:]) / 4; ribbon([on(q) for q in B_])
        ribbon([on((y, zs)) for y in np.linspace(d0 + .0, d2 - .02 if K != 3 else d2, 9)])
        hd = line(1, 4, .3, 2.85, True); hd = hd[np.argsort(hd[:, 1])]; hd = hd[np.r_[True, np.diff(hd[:, 1]) > .004]][::2]; ribbon([(q[:3], q[3:]) for q in hd])          # 보닛 옆선
        for y in ([d1 - .20, d2 - .02 - (.20 if K != 3 else .0)] if K != 3 else [d1 - .18, d1 + .16]): q, nn = on((y, sp['hz'])); [g.rb((m * (q[0] - .012) if m > 0 else -q[0] - .030, y - .095, sp['hz'] - .013), (q[0] + .030 if m > 0 else -q[0] + .012, y + .095, sp['hz'] + .013), .010, 'plastic', PT) for m in (1, -1)]
        A = [(sp['wh'][1] + (.19 if K != 2 else .10) + .080 * se(math.cos(t), .6), sp['hz'] + .015 + .070 * se(math.sin(t), .6)) for t in np.linspace(0, 2 * PI, 17)]; Q = [on(a) for a in A]; ribbon(Q, .004) if K != 3 else None
        e = line(0, 3, 5, 7); e = e[np.argsort(e[:, 0])]
        for x0, x1 in ((-.52, .10), (.10, .66)): f = lambda x, dy: np.array([x, np.interp(abs(x), e[:, 0], e[:, 1]) + dy, np.interp(abs(x), e[:, 0], e[:, 2]) + .012 + dy * .50]); g.pipe([f(x0 * W / .9, .035), f((x0 + x1) / 2 * W / .9, .035), f(x1 * W / .9, .045)], .008, 'plastic', 'black', 4)
        # 트렁크 뚜껑과 뒷문, 범퍼 이음
        path = lambda A, n: (lambda A, t: np.stack([np.interp(np.linspace(0, t[-1], n), t, A[:, i]) for i in (0, 1)], 1))(np.array(A, float), np.r_[0, np.hypot(*np.diff(np.array(A, float), axis=0).T).cumsum()])
        if K == 0: q = line(1, 4, 7.2, 8.9, True); q = q[np.argsort(q[:, 1])]; q = q[np.r_[True, np.diff(q[:, 1]) > .004]][::2]; ribbon([(a[:3], a[3:]) for a in q]); ribbon([back(a) for a in path([(.56, .87), (.545, .70), (.50, .675), (.002, .665)], 12)])
        else: zg = {1: (1.50, 1.13, .90, .56), 2: (1.33, 1.0, .78, .47), 3: (1.76, 1.19, .92, .48)}[K]; X = np.interp(zg, [zg[3], zg[1], zg[0]], [W * .80, W * .77, W * .66]); ribbon([back(a) for a in path([(X[0], zg[0]), (X[1], zg[1]), (X[2], zg[2]), (X[3], zg[3] + .05), (X[3] - .05, zg[3]), (.002, zg[3])], 18)]); a, b = back((.004, zg[1] + .055))[0], back((W * .42, zg[1] + .10))[0] * [-1, 1, 1]; g.pipe([a + [0, .022, 0], b + [0, .020, 0]], .007, 'plastic', 'black', 4); z = (zg[1] + zg[2]) / 2 - .02; a = back((.004, z))[0]; g.b((-.30, a[1] - .02, z - .022), (.30, a[1] + .016, z + .022), 'plastic', PT, 'y')
        for y0, y1, z1 in ((sp['wh'][0] - Ra * .72, -h + .42, float(np.interp(-h + .42, *line(1, 3, 0, 2)[:, 1:3][np.argsort(line(1, 3, 0, 2)[:, 1])].T)) - .10), (sp['wh'][1] + Ra * .72, h - .30, sp['hz'] - .10)): ribbon([on(a) for a in path([(y0, ZC + Ra * .74), (y0 + (y1 - y0) * .35, ZC + Ra * .74 + .03), (y1, z1)], 6)])
        q = line(1, 7, 5, 6); q = q[np.argsort(q[:, 1])]; a = q[int(len(q) * .84)]; z = a[2] - .006; X = np.array([(-.012, a[1] - .10, z), (.012, a[1] - .10, z), (.015, a[1] + .05, z), (-.015, a[1] + .05, z), (0, a[1] + .030, z + .048)]); [g.add(X[list(t)], np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]]) / np.linalg.norm(np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])), (0, 0), [(0, 1, 2)], c('plastic', PT)) for t in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4))]
        if K == 1: [(g.pipe([(m * (a_[0] - .035), a_[1], a_[2] + .030) for a_ in line(1, 5, 4.3, 6)[::3]], .014, 'metal', 'silver', 6)) for m in (1, -1)]          # 지붕 짐받이 막대
    if kind == 'bus': busparts(g, on, lo, W, h, z0)
    for U, P_, C__ in zip(g.U, g.P, g.C): k = (np.round(C__[:, 1] * 255) == 1) & (C__[:, 0] < .39); U[k] = np.stack([P_[k, 0] + .7 * P_[k, 2], P_[k, 1] + .6 * P_[k, 2]], 1)          # 플라스틱과 고무의 결
    build.info = (kind, lod, n0, nb, g.tris); return g
def mirrors(half, line, lo, sp, on, g, PT, lod):
    yc = line(1, 5, 3, 4); yc = yc[np.argsort(yc[:, 1])]; zm = float(np.interp(sp['doors'][0] + .10, lo[:, 0], lo[:, 1])) + .055; ym = float(np.interp(zm + .02, yc[:, 2], yc[:, 1])) + .12; b0 = on((ym, zm - .05))[0]; mx = b0[0] + .115; m_, n_ = (8, 6) if lod == 0 else (5, 3); th = np.linspace(0, 2 * PI, m_ + 1); ph = np.linspace(-PI / 2, PI / 2, n_ + 1)
    X = np.array([[(mx + .105 * se(math.cos(b), .6) * se(math.cos(a), .7), ym + (.062 if math.sin(a) < 0 else .030) * se(math.cos(b), .6) * se(math.sin(a), .7), zm + .070 * se(math.sin(b), .8)) for a in th] for b in ph]); du, dv = np.gradient(X, axis=1), np.gradient(X, axis=0); nn = np.cross(du, dv); nn[0], nn[-1] = (0, 0, -1), (0, 0, 1); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9; i, j = np.meshgrid(np.arange(n_), np.arange(m_), indexing='ij'); a = (i * (m_ + 1) + j).ravel(); F_ = np.concatenate([np.stack([a, a + 1, a + m_ + 2], 1), np.stack([a, a + m_ + 2, a + m_ + 1], 1)]); half(X.reshape(-1, 3), nn.reshape(-1, 3), np.zeros((X.size // 3, 2)), np.tile(c('plastic', PT), (X.size // 3, 1)), F_)
    A = [(mx - .085, ym + .0315, zm - .048), (mx + .080, ym + .0315, zm - .048), (mx + .086, ym + .0315, zm + .050), (mx - .080, ym + .0315, zm + .050)]; half(np.array(A), np.tile([0, 1., 0], (4, 1)), np.zeros((4, 2)), np.tile(c('plastic', 'black', 5), (4, 1)), np.array([(0, 2, 1), (0, 3, 2)]))
    for m in (1, -1): g.b((m * (b0[0] - .02), ym - .035, zm - .066), (m * (mx - .03), ym + .015, zm - .035), 'plastic', 'black', f=4)
def busparts(g, on, lo, W, h, z0):
    """순환버스: 오른쪽 접이문, 흰 띠, 행선판, 큰 거울, 지붕 에어컨"""
    zb = float(np.interp(0, lo[:, 0], lo[:, 1])); a, b = -1.36, -.50; X = W + .004
    for m in (1, -1):
        for y0, y1 in ((-1.72, a - .03), (b + .03, 1.5), (2.58, 3.1)) if m > 0 else ((-1.72, 1.5), (2.58, 3.1)): g.b((m * X - .003, y0, 1.03), (m * X + .003, y1, 1.15), 'plastic', 'white', 'zZ', f=4)
        for y in (-1.95 if m < 0 else -1.80, .62, 1.52): g.b((m * X - .003, y - .003, z0 + .06), (m * X + .001, y + .003, 1.22), 'plastic', 'black', 'zZ')
        q = np.array([m * .92, -3.05, 2.50]); e = np.array([m * 1.26, -3.60, 2.30]); g.pipe([q, (m * 1.20, -3.45, 2.52), e], .014, 'metal', 'char', 6); g.rb((m * 1.26 - .10, -3.67, 1.92), (m * 1.26 + .10, -3.59, 2.30), .03, 'plastic', 'char'); g.b((m * 1.26 - .085, -3.592, 1.94), (m * 1.26 + .085, -3.586, 2.28), 'plastic', 'black', 'y', f=5)
    g.b((X - .01, a, z0 + .02), (X + .012, b, 2.42), 'plastic', 'black', 'x', f=4)
    for y0, y1 in ((a + .035, (a + b) / 2 - .015), ((a + b) / 2 + .015, b - .035)): g.b((X + .012, y0, .52), (X + .016, y1, 2.36), 'plastic', 'black', 'x', f=5); g.y((X + .035, (y0 + y1) / 2, .95), (X + .035, (y0 + y1) / 2, 1.55), .012, 'metal', 'silver', 6)
    g.rb((-.62, -.95, 2.70), (.62, .95, 2.90), .06, 'plastic', 'white'); g.b((-.55, -.97, 2.74), (.55, -.94, 2.86), 'plastic', 'char')
    g.b((-.60, -3.345, 2.44), (.60, -3.10, 2.68), 'plastic', 'black', 'Y', f=4); g.q((-.57, -3.347), (.57, -3.347), 2.465, 2.655, d(OCAR, 2), uv=(2 / 1024, 1 - 958 / 1024, 510 / 1024, 1 - 874 / 1024))
def wheel(g, sp, y, lod):
    """타이어와 알루미늄 바퀴. 바깥 면은 그림(w0-2)"""
    r, W = sp['r'], sp['W']; n = 26 if lod == 0 else 12; i = {0: 0, 1: 1, 2: 2, 3: 0}[sp['k']]; t = np.linspace(0, 2 * PI, n + 1); o = W - .115
    def rev(pr, col, uvf=None):
        A = np.array(pr, float); D_ = np.gradient(A, axis=0); nr = np.stack([-D_[:, 1], D_[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9          # (반지름, 바깥으로) -> 바깥쪽 법선
        if np.dot(nr[len(nr) // 2], (1, .6)) < 0: nr = -nr
        X = np.stack([np.repeat(o + A[:, 1:2], n + 1, 1), y + np.outer(A[:, 0], np.cos(t)), np.maximum(r + np.outer(A[:, 0], np.sin(t)), .0)], -1); N = np.stack([np.repeat(nr[:, 1:2], n + 1, 1), np.outer(nr[:, 0], np.cos(t)), np.outer(nr[:, 0], np.sin(t))], -1); m = len(A); a, b = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (a * (n + 1) + b).ravel(); F = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]); V = X.reshape(-1, 3); q = V[F]; ar_ = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); F = F[ar_ > 1e-7]; q = V[F]; nf = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = np.where(((nf * N.reshape(-1, 3)[F].mean(1)).sum(1) < 0)[:, None], F[:, ::-1], F)
        U = np.zeros((len(V), 2)) if uvf is None else sheetuv(uvf, .5 + .5 * np.outer(A[:, 0], np.cos(t)).ravel() / A[:, 0].max(), .5 + .5 * np.outer(A[:, 0], np.sin(t)).ravel() / A[:, 0].max()); [g.add(V * [m_, 1, 1], N.reshape(-1, 3) * [m_, 1, 1], U, F if m_ > 0 else F[:, ::-1], col) for m_ in (1, -1)]
    q = r * .70
    if lod == 0: rev([(q, .092), (r * .80, .112), (r * .93, .108), (r * .985, .085), (r, .045), (r, -.09)], c('plastic', 'char')); rev([(q * .945, .072), (q * .965, .096), (q, .092)], c('metal', 'silver', 4)); rev([(q * .945, .072), (q * .80, .060), (q * .30, .074), (.0, .076)], d(OCAR, 4), f'w{i}')
    else: rev([(q, .092), (r * .95, .105), (r, .05), (r, -.09)], c('plastic', 'char')); rev([(q, .092), (0, .085)], d(OCAR, 4), f'w{i}')
CARP_ = 'carpaint'; OFLAG_ = 7
# ---------------------------------------------------------------- 그림판
def carsheet():
    """바퀴 셋, 앞등 넷, 뒷등 넷(안쪽 끝이 왼쪽), 그릴 넷(가운데가 왼쪽인 오른쪽 반)"""
    from PIL import Image, ImageDraw
    from decal import F
    Q = 4; im = Image.new('RGB', (1024 * Q, 1024 * Q), (14, 14, 15)); dr = ImageDraw.Draw(im); g_ = lambda v: tuple(int(round(255 * max(0, min(1, x)) ** .5)) for x in (v if np.ndim(v) else (v, v, v)))
    def rot(cx, cy, pts, a): ca, sa = math.cos(a), math.sin(a); return [((cx + x * ca - y * sa) * Q, (cy + x * sa + y * ca) * Q) for x, y in pts]
    for i in range(3):                                         # 바퀴
        cx, cy = i * 320 + 160, 160; R = 158; dr.rectangle((i * 320 * Q, 0, (i + 1) * 320 * Q, 320 * Q), fill=g_(.02)); E = lambda r_, v: dr.ellipse(((cx - r_) * Q, (cy - r_) * Q, (cx + r_) * Q, (cy + r_) * Q), fill=g_(v)); E(R, .42); E(R - 7, .62); E(R - 12, .10); E(R - 15, .012)
        E(92, .05); E(88, .030); [dr.line(rot(cx, cy, [(0, 40), (0, 86)], a), fill=g_(.055), width=Q) for a in np.linspace(0, 2 * PI, 41)]          # 브레이크 원판
        n = (5, 5, 7)[i]
        for k in range(n):
            a = k * 2 * PI / n + (.0 if i != 1 else PI / 5)
            if i == 0:                                         # 갈라진 두 가닥
                for s in (-1, 1): dr.polygon(rot(cx, cy, [(s * 4, -30), (s * 19, -30), (s * 44, -(R - 12)), (s * 20, -(R - 9))], a), fill=g_(.12)); dr.polygon(rot(cx, cy, [(s * 6, -30), (s * 16, -32), (s * 40, -(R - 13)), (s * 24, -(R - 11))], a), fill=g_(.52 if s > 0 else .44))
            elif i == 1:                                       # 굵은 다섯 가닥 + 검은 홈
                dr.polygon(rot(cx, cy, [(-26, -24), (26, -24), (36, -(R - 12)), (-36, -(R - 12))], a), fill=g_(.06)); [dr.polygon(rot(cx, cy, [(s * 9, -26), (s * 23, -26), (s * 33, -(R - 12)), (s * 14, -(R - 10))], a), fill=g_(.56 if s > 0 else .47)) for s in (-1, 1)]
            else: dr.polygon(rot(cx, cy, [(-15, -20), (15, -20), (25, -(R - 13)), (-25, -(R - 13))], a), fill=g_(.30)); dr.polygon(rot(cx, cy, [(-12, -20), (12, -20), (21, -(R - 15)), (-21, -(R - 15))], a), fill=g_(.42))
        E(37, .20); E(34, .50); [dr.ellipse([v for p_ in ((cx + 23 * math.cos(a) - 4.2, cy + 23 * math.sin(a) - 4.2), (cx + 23 * math.cos(a) + 4.2, cy + 23 * math.sin(a) + 4.2)) for v in (p_[0] * Q, p_[1] * Q)], fill=g_(.05)) for a in np.linspace(.3, .3 + 2 * PI, 6)[:-1]]; E(13, .12); E(11, .34)
    def at(cell_): x0, y0, w, h = CELLS[cell_]; return lambda u, v: ((x0 + u * w) * Q, (y0 + (1 - v) * h) * Q)
    def poly(f, pts, v): dr.polygon([f(*p) for p in pts], fill=g_(v))
    def line(f, pts, v, wd): dr.line([f(*p) for p in pts], fill=g_(v), width=int(wd * Q), joint='curve')
    def lens(f, u, v, r_, ring=.34, glow=.10): x, y = f(u, v); R = r_ * Q; [dr.ellipse((x - R * k, y - R * k, x + R * k, y + R * k), fill=g_(c_)) for k, c_ in ((1.12, .16), (1., ring), (.86, .035), (.72, (.06, .07, .09)), (.45, (glow, glow * 1.05, glow * 1.2)), (.16, .5))]
    AM = (.55, .16, .012); WH = (.86, .88, .92)
    for i in range(4):                                         # 앞등
        f = at(f'h{i}'); poly(f, [(0, 0), (1, 0), (1, 1), (0, 1)], .022); [line(f, [(.02, v), (.98, v)], .045, 1) for v in np.linspace(.1, .9, 9)]
        if i == 0: [lens(f, u, .50, 25) for u in (.20, .43, .64)]; line(f, [(.03, .90), (.80, .90), (.95, .55), (.96, .14)], WH, 7); poly(f, [(.80, .20), (.90, .20), (.88, .55), (.80, .60)], AM)
        elif i == 1: line(f, [(.03, .88), (.97, .90)], WH, 9); line(f, [(.03, .77), (.97, .79)], .16, 3); [poly(f, [(u, .10), (u + .17, .10), (u + .19, .62), (u + .02, .62)], .10) for u in (.14, .38, .62)]; [lens(f, u, .36, 26) for u in (.235, .475, .715)]; poly(f, [(.87, .12), (.96, .12), (.96, .62), (.88, .62)], AM)
        elif i == 2: lens(f, .42, .48, 46, .55); line(f, [(.10, .10), (.08, .52), (.20, .88), (.62, .93), (.88, .72)], WH, 7); poly(f, [(.76, .14), (.92, .16), (.92, .55), (.78, .52)], AM)
        else: poly(f, [(.02, .06), (.98, .06), (.98, .56), (.02, .56)], .07); [lens(f, u, .30, 24, .45) for u in (.16, .36, .56)]; line(f, [(.03, .80), (.97, .84)], WH, 13); poly(f, [(.72, .12), (.95, .12), (.95, .50), (.72, .50)], AM)
    RD, RL, RB = (.17, .006, .008), (.62, .020, .016), (.30, .010, .012)
    for i in range(4):                                         # 뒷등
        f = at(f't{i}'); poly(f, [(0, 0), (1, 0), (1, 1), (0, 1)], RD); [line(f, [(u, 0), (u, 1)], (.13, .004, .006), 1) for u in np.linspace(.03, .97, 32)]
        if i == 0: line(f, [(.0, .72), (.70, .72), (.94, .80), (.96, .22), (.60, .24)], RL, 11); poly(f, [(.34, .10), (.56, .10), (.58, .40), (.34, .40)], .42); poly(f, [(.60, .34), (.88, .34), (.88, .60), (.60, .60)], RB)
        elif i == 1: line(f, [(.0, .80), (.95, .84)], RL, 10); [poly(f, [(u, .14), (u + .13, .14), (u + .16, .66), (u + .03, .66)], RL if k % 2 == 0 else RB) for k, u in enumerate((.42, .58, .74))]; poly(f, [(.20, .14), (.38, .14), (.41, .52), (.22, .52)], .42)
        elif i == 2: line(f, [(.14, .90), (.86, .90), (.88, .46), (.16, .46), (.14, .90)], RL, 10); poly(f, [(.14, .08), (.50, .08), (.50, .34), (.14, .34)], .45); poly(f, [(.54, .08), (.88, .08), (.88, .34), (.54, .34)], AM)
        else: [line(f, [(u, .10), (u, .92)], RL, 9) for u in (.62, .74, .86)]; poly(f, [(.10, .10), (.46, .10), (.46, .30), (.10, .30)], .45); poly(f, [(.10, .36), (.46, .36), (.46, .56), (.10, .56)], AM); poly(f, [(.10, .62), (.46, .62), (.46, .92), (.10, .92)], RB)
    for i in range(4):                                         # 그릴
        f = at(f'g{i}'); poly(f, [(0, 0), (1, 0), (1, 1), (0, 1)], .008)
        if i == 0: [poly(f, [((u + (k % 2) * .5) / 11 - .036, (k + .5) / 12), ((u + (k % 2) * .5) / 11, (k + .5) / 12 + .036), ((u + (k % 2) * .5) / 11 + .036, (k + .5) / 12), ((u + (k % 2) * .5) / 11, (k + .5) / 12 - .036)], .05 + .14 * (k / 12)) for k in range(12) for u in range(12)]
        elif i == 1: [(poly(f, [(0, v), (1, v), (1, v + .055), (0, v + .055)], .07), line(f, [(0, v + .052), (1, v + .052)], .30, 3)) for v in np.linspace(.06, .88, 7)]; [line(f, [(u, 0), (u, 1)], .018, 5) for u in np.linspace(.1, .95, 7)]
        elif i == 2: [line(f, [(u, 0), (u + .25, 1)], .06, 3) for u in np.linspace(-.25, 1, 16)]; [line(f, [(u + .25, 0), (u, 1)], .06, 3) for u in np.linspace(-.25, 1, 16)]
        else: [(poly(f, [(0, v), (1, v), (1, v + .07), (0, v + .07)], .22), line(f, [(0, v + .067), (1, v + .067)], .55, 3)) for v in np.linspace(.10, .82, 5)]
        if i != 2: line(f, [(0, .985), (.93, .985)], .50, 7); x, y = f(0, .80 if i != 3 else .72); dr.ellipse((x - 26 * Q, y - 17 * Q, x + 26 * Q, y + 17 * Q), fill=g_(.55)); dr.ellipse((x - 21 * Q, y - 12.5 * Q, x + 21 * Q, y + 12.5 * Q), fill=g_(.10))
    im = im.resize((1024, 1024), Image.LANCZOS); dr = ImageDraw.Draw(im); dr.rectangle((0, 872, 511, 959), fill=g_(.004)); [dr.text((x, 915), t, font=F(z), fill=g_((.95, .42, .02)), anchor='mm') for x, t, z in ((86, '순환', 58), (330, '부산대학교', 60))]; [dr.line((x, 872, x, 959), fill=g_(.004)) for x in range(0, 512, 4)]; [dr.line((0, y, 511, y), fill=g_(.004)) for y in range(872, 960, 4)]; dr.rectangle((0, 960, 1023, 1023), fill=g_(.80))          # 번호판 글자: 숫자 10, 한글 14 (칸 42 x 64)
    for i, ch in enumerate('0123456789가나다라마거너더러머두보소우'): f = F(62 if i < 10 else 46); b = f.getbbox(ch); t = Image.new('L', (b[2] - b[0] + 4, b[3] - b[1] + 4), 0); ImageDraw.Draw(t).text((2 - b[0], 2 - b[1]), ch, font=f, fill=255); t = t.resize((32 if i < 10 else 33, 54 if i < 10 else 46), Image.LANCZOS); im.paste(Image.new('RGB', t.size, g_(.012)), (i * 42 + 21 - t.size[0] // 2, 992 - t.size[1] // 2), t)
    return im
