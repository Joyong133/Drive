"""Download CC0 PBR textures/skies from Poly Haven and grade them for the game."""
import json, os, sys, urllib.request, io, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
SRC = sys.argv[1]; OUT = '../game/assets/env'; os.makedirs(OUT, exist_ok=True); os.makedirs(SRC, exist_ok=True)
TEX = 'forrest_ground_01 mossy_cobblestone mossy_rock moss_wood rock_ground_02 gray_rocks rock_face_03 monastery_stone_floor marble_mosaic_tiles castle_brick_07 dark_wood aerial_grass_rock stone_pathway rock_face rusty_metal_02 mud_forest forest_leaves_03 rock_pitted_mossy snow_02 cobblestone_floor_08 castle_brick_02_white burned_ground_01 metal_plate dark_brick_wall rock_wall_10 sand_02 red_sandstone_pavement sandstone_blocks_05 cliff_side dark_wooden_planks velour_velvet dark_paneled_wood marble_01 patterned_slate_tiles marble_cliff_03 cobblestone_floor_04 medieval_wood clay_roof_tiles_02 plastered_wall_04'.split()
SKY = dict(b1='kloofendal_misty_morning_puresky', b2='qwantani_night_puresky', b3='qwantani_moonrise_puresky', b4='qwantani_late_afternoon_puresky', b5='qwantani_dusk_2_puresky', b6='kloofendal_overcast_puresky', b7='industrial_sunset_puresky', b8='syferfontein_0d_clear_puresky', b9='evening_road_01_puresky', hub='belfast_sunset_puresky')
def get(u, p):
    if os.path.exists(p) and os.path.getsize(p) > 1000: return p
    r = urllib.request.Request(u, headers={'User-Agent': 'game-asset-fetch/1.0'}); d = urllib.request.urlopen(r, timeout=60).read(); open(p, 'wb').write(d); return p
def tex(n):
    try:
        f = json.load(open(get(f'https://api.polyhaven.com/files/{n}', f'{SRC}/{n}.json')))
        dk = next(k for k in f if k.lower() in ('diffuse', 'diff', 'col_1', 'albedo', 'col_01', 'coll1', 'coll_1')); nk = next(k for k in f if k.lower() == 'nor_gl')
        a = get(f[dk]['1k']['jpg']['url'], f'{SRC}/{n}_d.jpg'); b = get(f[nk]['1k']['jpg']['url'], f'{SRC}/{n}_n.jpg')
        Image.open(a).convert('RGB').resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/{n}_d.jpg', quality=93); Image.open(b).convert('RGB').resize((512, 512), Image.LANCZOS).save(f'{OUT}/{n}_n.png'); return n, 'ok'
    except Exception as e: return n, repr(e)[:120]
def rgbe(p):
    d = open(p, 'rb').read(); i = d.index(b'\n\n')+2; j = d.index(b'\n', i); t = d[i:j].split(); h, w = int(t[1]), int(t[3]); b = np.frombuffer(d, np.uint8, offset=j+1); o = np.zeros((h, w, 4), np.uint8); k = 0; b = b.tobytes()
    for y in range(h):
        k += 4
        for c in range(4):
            x = 0; row = bytearray()
            while x < w:
                n = b[k]; k += 1
                if n > 128: row += bytes([b[k]])*(n-128); k += 1; x += n-128
                else: row += b[k:k+n]; k += n; x += n
            o[y, :, c] = np.frombuffer(bytes(row), np.uint8)
    return o[..., :3].astype(np.float32)*np.exp2(o[..., 3:].astype(np.float32)-136)
def sky(kv):
    k, n = kv
    try:
        f = json.load(open(get(f'https://api.polyhaven.com/files/{n}', f'{SRC}/{n}.json'))); p = get(f['hdri']['2k']['hdr']['url'], f'{SRC}/{n}.hdr'); h = rgbe(p); np.save(f'{SRC}/{k}.npy', h.astype(np.float16)); return k, 'ok', h.shape, float(np.median(h))
    except Exception as e: return k, repr(e)[:160]
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(tex, TEX): 
        if r[1] != 'ok': print(r)
    for r in ex.map(sky, SKY.items()): print(r)
