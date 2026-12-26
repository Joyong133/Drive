"""대운동장. 지도의 잔디 도형(179.5 x 87.8 m)은 크기가 400 m 트랙의 바깥선과 같다: 표준 트랙(6레인)으로 다시 그리고,
서쪽(산 쪽)의 빈 자리에 콘크리트 관람석과 지붕 있는 본부석을 놓는다. 관람석·본부석·전광판의 모양과 자리는 추정."""
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
RI, HS, LANE, NL = 36.5, 42.195, 1.22, 6; RO = RI + LANE * NL                       # 안쪽 반지름, 직선 구간의 반, 레인 폭, 레인 수
SL, ROWS, TR, RS, V0, DK = 40., 9, .85, .42, RO + 2.6, 2.6; VB = V0 + ROWS * TR + DK      # 관람석: 길이의 반, 단 수, 디딤 깊이, 단 높이, 앞선 자리, 맨 위 통로 폭, 뒷벽 자리
AISLE = (-28.5, -10.6, 10.6, 28.5); BOX = 9.                                         # 통로 자리, 본부석 폭의 반
def frame(g):
    """(가운데, 긴 축 u = 북쪽, 옆 v = 서쪽)"""
    r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e = r[1] - r[0], r[2] - r[1]; d = max(e, key=lambda q: np.hypot(*q)); u = d / np.hypot(*d); u = u if u[1] > 0 else -u; return r.mean(0), u, np.array([-u[1], u[0]])
def at(F, a, b): c, u, v = F; return c + u * a + v * b
def oval(F, r): return LineString([at(F, -HS, 0), at(F, HS, 0)]).buffer(r, quad_segs=24)
def rect(F, a0, a1, b0, b1): return Polygon([at(F, a, b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
def regions(F, S):
    """잔디, 트랙, 포장, 둘레 풀밭"""
    inn, out = oval(F, RI), oval(F, RO); way = [rect(F, -1.8, 1.8, VB, 96), rect(F, -2.2, 2.2, -72, -RO), LineString([at(F, 98.9, 14.7), at(F, HS + RO - 2, 9)]).buffer(1.8, cap_style=2)]          # 서쪽 주차장, 동쪽 길, 북쪽 막다른 길에서 들어오는 길
    pav = unary_union([oval(F, RO + 2.4), rect(F, -SL - 7, SL + 7, 0, VB + 4.5)]).intersection(S).union(unary_union(way)).difference(out); return inn, out.difference(inn), pav, S.difference(unary_union([out, pav]))
def trees():
    """관람석 뒤 나무 줄: (긴 축 자리, 옆 자리)"""
    r = np.random.RandomState(17); return [(a + r.uniform(-1, 1), 67.5 + r.uniform(-1.2, 1.6)) for a in np.arange(-56, 50, 8.6)]
