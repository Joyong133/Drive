"""재질 라이브러리. 텍스처 배열의 레이어 번호 = 등록 순서.
각 재질: (원본 텍스처, 타일 크기 m, 틴트(선형 곱), 대비/채도 보정, 거칠기 보정, 금속)"""
from common import *
# name: src, size(m), dict(opts)
#  tint: 최종 평균 선형 알베도(None=원본 유지)  sat: 채도 배율  con: 대비 배율  rough:(min,max)  metal
GROUND = [
 ('asphalt',      'asphalt_02',            3.2, dict(tint=(.085,.087,.09), sat=.4, con=.8, rough=(.78,1.))),
 ('asphalt_new',  'clean_asphalt',         2.6, dict(tint=(.075,.077,.08), sat=.6, rough=(.72,.95))),
 ('paver_i',      'concrete_pavers',       2.0, dict(tint=(.27,.255,.235), sat=.7, rough=(.7,.95))),
 ('paver_grey',   'brick_pavement_03',     2.4, dict(tint=(.25,.245,.235), sat=.8, rough=(.7,.95))),
 ('paver_sq',     'concrete_pavement_02',  2.4, dict(tint=(.34,.32,.30), sat=.8, rough=(.6,.9))),
 ('paver_red',    'herringbone_brick',     1.8, dict(tint=(.24,.115,.08), sat=.9, rough=(.7,.95))),
 ('granite',      'granite_tile_04',       2.4, dict(tint=(.36,.345,.325), sat=.6, rough=(.45,.8))),
 ('grass',        'leafy_grass',           2.2, dict(tint=(.085,.135,.035), sat=1.35, con=1.1, rough=(.8,1.))),
 ('grass_dry',    'grass_ground',          2.6, dict(tint=(.13,.135,.055), sat=1.1, rough=(.85,1.))),
 ('forest',       'forest_leaves_02',      2.6, dict(tint=(.105,.078,.042), sat=.75, rough=(.85,1.))),
 ('dirt',         'park_dirt',             2.4, dict(tint=(.17,.125,.08), sat=.7, rough=(.85,1.))),
 ('turf',         'leafy_grass',           1.2, dict(tint=(.045,.15,.04), sat=.35, con=.55, rough=(.75,.95))),
 ('track',        'rubberized_track',      2.0, dict(tint=(.26,.062,.04), rough=(.75,.95))),
 ('concrete',     'granular_concrete',     2.0, dict(tint=(.33,.32,.30), sat=.7, rough=(.7,.95))),
 ('stonewall',    'japanese_stone_wall',   2.6, dict(tint=(.27,.26,.24), sat=.9, rough=(.7,.95))),
 ('rubble',       'stone_wall_04',         2.6, dict(tint=(.28,.255,.22), sat=.9, rough=(.75,1.))),
]
FACADE = [
 ('white_paint',  'painted_plaster_wall',  4.0, dict(tint=(.72,.71,.68), sat=.4, con=.42, rough=(.55,.85))),
 ('stucco',       'white_stucco',          3.0, dict(tint=(.70,.69,.66), rough=(.7,.95))),
 ('brick_red',    'red_brick',             1.6, dict(tint=(.27,.105,.065), sat=1.0, rough=(.7,.95))),
 ('brick_brown',  'red_brick_03',          1.3, dict(tint=(.17,.085,.06), sat=.95, rough=(.65,.9))),
 ('brick_beige',  'yellow_brick',          1.7, dict(tint=(.42,.31,.20), sat=.8, rough=(.7,.95))),
 ('brick_grey',   'brick_wall_13',         1.5, dict(tint=(.31,.30,.285), sat=.8, rough=(.7,.95))),
 ('granite_wall', 'stone_tile_wall',       2.6, dict(tint=(.50,.49,.47), sat=.5, con=.9, rough=(.45,.75))),
 ('granite_dark', 'stone_tile_wall',       2.6, dict(tint=(.17,.165,.16), sat=.5, con=.9, rough=(.3,.6))),
 ('tile_white',   'long_white_tiles',      2.0, dict(tint=(.66,.65,.61), sat=.6, rough=(.25,.6))),
 ('tile_brown',   'rounded_square_tiled_wall',1.6, dict(tint=(.26,.19,.14), sat=.8, rough=(.35,.65))),
 ('concrete_wall','concrete_wall_008',     3.0, dict(tint=(.40,.39,.36), sat=.6, rough=(.65,.9))),
 ('panel_alu',    'exterior_wall_cladding_03', 2.4, dict(tint=(.58,.59,.60), sat=.2, con=.7, rough=(.25,.45), metal=.55)),
 ('panel_dark',   'exterior_wall_cladding_03', 2.4, dict(tint=(.09,.095,.105), sat=.2, con=.7, rough=(.25,.45), metal=.5)),
 ('corrugated',   'box_profile_metal_sheet',2.4, dict(tint=(.42,.45,.48), sat=.0, con=.7, rough=(.3,.55), metal=.6)),
 ('roof_green',   'painted_concrete',      4.0, dict(tint=(.075,.17,.105), sat=.6, con=.35, rough=(.45,.75))),
 ('roof_grey',    'plastered_wall_04',     4.0, dict(tint=(.30,.30,.295), sat=.4, rough=(.6,.9))),
 ('metal_paint',  'plastered_wall_04',     2.0, dict(tint=(.55,.55,.55), sat=.0, con=.15, rough=(.3,.45), metal=.0)),
 ('wood_ext',     'wood_floor_deck',       2.0, dict(tint=(.26,.14,.07), sat=.8, rough=(.6,.9))),
 ('roof_tile',    'grey_roof_tiles',       2.4, dict(tint=(.075,.08,.09), sat=.5, rough=(.5,.8))),
]
INTERIOR = [
 ('wall',         'painted_plaster_wall',  3.0, dict(tint=(.80,.79,.76), sat=.25, con=.45, rough=(.55,.8))),
 ('terrazzo',     'terrazzo_tiles',        2.4, dict(tint=(.42,.40,.37), sat=.25, con=1.0, rough=(.16,.34))),
 ('vinyl',        'grey_tiles',            2.4, dict(tint=(.40,.40,.39), sat=.3, con=.8, rough=(.22,.42))),
 ('laminate',     'laminate_floor_02',     2.4, dict(tint=(.36,.25,.155), sat=.95, rough=(.28,.5))),
 ('gymwood',      'wooden_floor_01',       2.4, dict(tint=(.47,.30,.15), sat=.9, rough=(.14,.3))),
 ('tile_wall_w',  'long_white_tiles',      1.8, dict(tint=(.70,.70,.68), sat=.3, rough=(.12,.35))),
 ('tile_floor',   'large_floor_tiles_02',  2.4, dict(tint=(.25,.255,.26), sat=.5, con=.8, rough=(.2,.45))),
 ('granite_floor','granite_tile_04',       2.4, dict(tint=(.45,.43,.40), sat=.5, con=.8, rough=(.1,.25))),
 ('ceiling',      '@office_ceiling',       1.2, dict(tint=(.80,.80,.78), rough=(.9,1.))),
 ('carpet',       'dirty_carpet',          2.0, dict(tint=(.085,.095,.12), sat=.3, con=.7, rough=(.95,1.))),
 ('veneer',       'white_oak_veneer',      1.6, dict(tint=(.50,.36,.22), sat=.9, rough=(.35,.55))),
 ('veneer_dark',  'oak_veneer_01',         1.6, dict(tint=(.20,.11,.06), sat=.9, rough=(.3,.5))),
 ('plywood',      'plywood',               1.8, dict(tint=(.47,.33,.20), sat=.9, rough=(.5,.75))),
 ('metal',        'plastered_wall_04',     1.5, dict(tint=(.56,.57,.58), sat=.0, con=.2, rough=(.25,.4), metal=.8)),
 ('plastic',      'plastered_wall_04',     1.5, dict(tint=(.62,.62,.62), sat=.0, con=.08, rough=(.35,.5))),
 ('fabric',       'hessian_230',           1.0, dict(tint=(.5,.5,.5), sat=.0, con=.8, rough=(.95,1.))),
 ('leather',      'brown_leather',         1.0, dict(tint=(.5,.5,.5), sat=.0, con=.6, rough=(.35,.6))),
 ('marble',       'marble_01',             2.4, dict(tint=(.62,.58,.52), sat=.6, rough=(.08,.2))),
 ('concrete_in',  'concrete_wall_008',     3.0, dict(tint=(.42,.41,.39), sat=.5, rough=(.6,.9))),
 ('cork',         '@cork',                 1.0, dict(tint=(.40,.24,.12), rough=(.9,1.))),
]
SETS = dict(ground=GROUND, facade=FACADE, interior=INTERIOR)
IDX = {s: {m[0]: i for i, m in enumerate(L)} for s, L in SETS.items()}
SIZE = {s: {m[0]: m[2] for m in L} for s, L in SETS.items()}
ALB = {s: {m[0]: m[3]['tint'] for m in L} for s, L in SETS.items()}
# 페인트 팔레트(곱하기 색, 선형). 0 = 흰색(원본)
PALETTE = [(1,1,1)]
PNAME = {'none': 0}
def pal(nm, rgb):
    if nm not in PNAME: PNAME[nm] = len(PALETTE); PALETTE.append(tuple(rgb))
    return PNAME[nm]
for n_, c_ in dict(white=(1.18,1.18,1.18), offwhite=(1.1,1.07,.98), ivory=(1.08,1.0,.82), cream=(1.05,.93,.7), beige=(.86,.72,.5), grey=(.6,.6,.6), dgrey=(.25,.25,.26), black=(.06,.06,.065),
    navy=(.06,.12,.32), pnublue=(.0,.13,.42), sky=(.42,.62,.85), green=(.12,.42,.2), dgreen=(.05,.2,.1), mint=(.55,.85,.7), red=(.75,.08,.06), maroon=(.32,.05,.06), orange=(1.1,.42,.08), yellow=(1.15,.8,.08),
    brown=(.35,.2,.1), wood=(.8,.5,.26), teal=(.08,.4,.42), purple=(.35,.18,.5), pink=(1.0,.6,.62), silver=(1.0,1.02,1.05), gold=(1.0,.72,.3), rust=(.5,.22,.1), warm=(1.05,.98,.88), cool=(.92,.97,1.05), dark=(.42,.42,.42)).items(): pal(n_, c_)
