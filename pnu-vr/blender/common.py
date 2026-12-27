"""공통 유틸: 좌표 변환, 데이터 로드."""
import json, os, warnings
import numpy as np, shapely
from shapely.geometry import shape, Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from pyproj import Transformer, CRS
warnings.filterwarnings('ignore')
LON0, LAT0 = 129.0795, 35.2335
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WORK = os.environ.get('PNU_WORK', '/home/user/work')
LMW, LMH, LMC = 4096, 4096, 16                          # 외벽 라이트맵: 가로, 세로, 칸 하나(4 m x 한 층)의 점 수. fac_core.gdshaderinc 의 LMS 와 같아야 한다
DATA = os.path.join(WORK, 'data'); OUT = os.path.join(WORK, 'out'); CACHE = os.path.join(WORK, 'cache')
for _d in (DATA, OUT, CACHE): os.makedirs(_d, exist_ok=True)
_crs = CRS.from_proj4(f'+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m')
_fw = Transformer.from_crs(4326, _crs, always_xy=True); _bw = Transformer.from_crs(_crs, 4326, always_xy=True)
def ll2xy(lon, lat): return _fw.transform(lon, lat)
def xy2ll(x, y): return _bw.transform(x, y)
def tolocal(g): return shapely.transform(shape(g) if isinstance(g, dict) else g, lambda c: np.column_stack(_fw.transform(c[:, 0], c[:, 1])))
def load(typ):
    """[(geometry(local m), props)]"""
    fs = json.load(open(f'{DATA}/ov_{typ}.geojson'))['features']
    r = [(tolocal(f['geometry']), f['properties']) for f in fs]
    if typ == 'segment': r = [q for x in r for q in parts(*x)]
    if typ == 'building' and os.path.exists(f'{DATA}/infill.json'): r += infill()      # 뒤에 붙이므로 기존 번호는 그대로
    if typ == 'building': import changes; r = changes.apply(r)
    return r
def parts(g, p):
    """다리/터널 같은 표시는 길의 일부 구간(between)에만 붙는다. 구간마다 잘라 따로 돌려준다"""
    from shapely.ops import substring
    R = [(tuple(r.get('between') or (0., 1.)), r['values']) for r in p.get('road_flags') or []]; c = sorted({0., 1.} | {v for b, _ in R for v in b}); c = [v for i, v in enumerate(c) if i == 0 or (v - c[i - 1]) * g.length > .3 or v == 1.]
    if len(c) < 3: return [(g, p)]
    return [(substring(g, a, b, normalized=True), {**p, 'road_flags': [dict(values=v) for (u, w), v in R if u < (a + b) / 2 < w] or None}) for a, b in zip(c[:-1], c[1:])]
def infill(): return [(Polygon(q['c']), dict(num_floors=q['n'], infill=True)) for q in json.load(open(f'{DATA}/infill.json'))]
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    if hasattr(g, 'geoms'): return [p for q in g.geoms for p in polys(q)]
    return []
def lines(g):
    if g is None or g.is_empty: return []
    if g.geom_type in ('LineString', 'LinearRing'): return [g]
    if hasattr(g, 'geoms'): return [p for q in g.geoms for p in lines(q)]
    return []
def name(p): return ((p.get('names') or {}) or {}).get('primary')
X0, X1, Y0, Y1 = -560.0, 560.0, -440.0, 560.0   # 상세 지형 범위
def flags(p):
    s = set()
    for r in p.get('road_flags') or []: s |= set(r.get('values') or [])
    if p.get('id') == 'ac205336-911a-4a1e-a430-9a73eae6bf9f': s.discard('is_bridge')          # 자료에는 다리지만 땅에서 한 번도 떨어지지 않는 길(-257, -130): 난간이 본길을 막아 그냥 길로 만든다
    return s
def level(p):
    v = [r.get('value') for r in p.get('level_rules') or [] if r.get('value') is not None]
    return v[0] if v else 0
