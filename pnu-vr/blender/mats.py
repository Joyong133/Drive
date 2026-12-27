"""재질 라이브러리. 텍스처 배열의 레이어 번호 = 등록 순서.
각 재질: (원본 텍스처, 타일 크기 m, 틴트(선형 곱), 대비/채도 보정, 거칠기 보정, 금속)"""
from common import *
# name: src, size(m), dict(opts)
#  tint: 최종 평균 선형 알베도(None=원본 유지)  sat: 채도 배율  con: 대비 배율  rough:(min,max)  metal
GROUND = [
 ('asphalt',      'asphalt_02',            3.2, dict(tint=(.088,.088,.088), sat=.4, con=.75, floor=.86, rough=(.78,1.))),
 ('asphalt_new',  'clean_asphalt',         2.6, dict(tint=(.075,.077,.08), sat=.6, rough=(.72,.95))),
 ('grassblock',   '@grassblock',           2.4, dict(tint=(.20,.215,.15), rough=(.75,1.))),
 ('paver_grey',   'brick_pavement_03',     2.4, dict(tint=(.25,.245,.235), sat=.8, rough=(.7,.95))),
 ('paver_sq',     'concrete_pavement_02',  2.4, dict(tint=(.34,.32,.30), sat=.8, rough=(.6,.9))),
 ('paver_red',    'herringbone_brick',     1.8, dict(tint=(.24,.115,.08), sat=.9, rough=(.7,.95))),
 ('granite',      'granite_tile_04',       2.4, dict(tint=(.36,.345,.325), sat=.6, rough=(.45,.8))),
 ('grass',        'leafy_grass',           2.2, dict(tint=(.088,.116,.043), sat=.72, con=1.0, rough=(.8,1.))),
 ('grass_dry',    'grass_ground',          2.6, dict(tint=(.125,.128,.062), sat=.9, rough=(.85,1.))),
 ('forest',       'forest_leaves_02',      2.6, dict(tint=(.105,.078,.042), sat=.75, rough=(.85,1.))),
 ('dirt',         'park_dirt',             2.4, dict(tint=(.17,.125,.08), sat=.7, rough=(.85,1.))),
 ('turf',         'leafy_grass',           1.2, dict(tint=(.063,.101,.036), sat=.35, con=.6, rough=(.75,.95))),
 ('track',        'rubberized_track',      2.0, dict(tint=(.26,.062,.04), rough=(.75,.95))),
 ('concrete',     'granular_concrete',     2.0, dict(tint=(.33,.32,.30), sat=.7, rough=(.7,.95))),
 ('stonewall',    'japanese_stone_wall',   2.6, dict(tint=(.27,.26,.24), sat=.9, rough=(.7,.95))),
 ('rubble',       'stone_wall_04',         2.6, dict(tint=(.28,.255,.22), sat=.9, rough=(.75,1.))),
 ('rock',         'rock_boulder_dry',      2.0, dict(tint=(.33,.315,.29), sat=.85, con=1.0, rough=(.72,.98))),
]
FACADE = [
 ('white_paint',  'painted_plaster_wall',  4.0, dict(tint=(.72,.71,.68), sat=.4, con=.42, rough=(.55,.85))),
 ('stucco',       'white_stucco',          3.0, dict(slim='flat', tint=(.70,.69,.66), rough=(.7,.95))),
 ('brick_red',    'red_brick',             1.6, dict(tint=(.27,.105,.065), sat=1.0, rough=(.7,.95))),
 ('brick_brown',  'red_brick_03',          1.3, dict(tint=(.17,.085,.06), sat=.95, rough=(.65,.9))),
 ('brick_beige',  'yellow_brick',          1.7, dict(tint=(.42,.31,.20), sat=.8, rough=(.7,.95))),
 ('brick_grey',   'brick_wall_13',         1.5, dict(slim='flat', tint=(.31,.30,.285), sat=.8, rough=(.7,.95))),
 ('granite_wall', 'stone_tile_wall',       2.6, dict(tint=(.50,.49,.47), sat=.5, con=.9, rough=(.45,.75))),
 ('granite_dark', 'stone_tile_wall',       2.6, dict(tint=(.17,.165,.16), sat=.5, con=.9, rough=(.3,.6))),
 ('tile_white',   'long_white_tiles',      2.0, dict(tint=(.66,.65,.61), sat=.6, rough=(.25,.6))),
 ('rubble',       'stone_wall_04',         2.0, dict(tint=(.205,.18,.145), sat=.9, con=.72, rough=(.75,1.))),
 ('concrete_wall','concrete_wall_008',     3.0, dict(tint=(.40,.39,.36), sat=.6, rough=(.65,.9))),
 ('panel_alu',    '@alupanel',             2.4, dict(tint=(.56,.57,.58), sat=.2, con=1., rough=(.25,.45), metal=.55)),
 ('panel_dark',   '@alupanel',             2.4, dict(tint=(.09,.095,.105), sat=.2, con=.8, rough=(.25,.45), metal=.5)),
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
 ('metal',        'plastered_wall_04',     1.5, dict(slim='tile', tint=(.56,.57,.58), sat=.0, con=.2, rough=(.25,.4), metal=.8)),
 ('plastic',      'plastered_wall_04',     1.5, dict(slim='tile', tint=(.62,.62,.62), sat=.0, con=.08, rough=(.35,.5))),
 ('fabric',       'hessian_230',           1.0, dict(tint=(.5,.5,.5), sat=.0, con=.8, rough=(.95,1.))),
 ('leather',      'brown_leather',         1.0, dict(tint=(.5,.5,.5), sat=.0, con=.6, rough=(.35,.6))),
 ('marble',       'marble_01',             2.4, dict(tint=(.62,.58,.52), sat=.6, rough=(.08,.2))),
 ('concrete_in',  'concrete_wall_008',     3.0, dict(tint=(.42,.41,.39), sat=.5, rough=(.6,.9))),
 ('cork',         '@cork',                 1.0, dict(tint=(.40,.24,.12), rough=(.9,1.))),
]
SETS = dict(ground=GROUND, facade=FACADE, interior=INTERIOR)
IDX = {s: {m[0]: i for i, m in enumerate(L)} for s, L in SETS.items()}
SIZE = {s: {m[0]: m[2] for m in L} for s, L in SETS.items()}
for _i, _n in enumerate(('sign0', 'sign1')): IDX['facade'][_n] = len(FACADE) + _i; SIZE['facade'][_n] = 1.      # 동네 간판(signs.py 가 그린다)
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

# 실내 가구/설비용 추가 색
for n_, c_ in dict(steel=(.95,.98,1.02), putty=(1.02,.97,.86), deskgrey=(1.0,1.0,.97), frame=(.42,.43,.45), seatblue=(.10,.20,.42), seatgreen=(.12,.32,.24), seatgrey=(.30,.31,.33), char=(.12,.12,.13), rubber=(.045,.045,.05), skin=(1.,.78,.6), oakl=(1.25,1.12,.95),
    walnut=(.55,.40,.30), blackboard=(.035,.10,.065), screen=(.012,.013,.016), lampw=(1.6,1.6,1.6), exit=(.02,.55,.22), hydrant=(.80,.05,.04), blanket=(.42,.50,.66), sheet=(1.25,1.25,1.22), curtain=(1.05,1.0,.88), brass=(1.0,.70,.30), copper=(.9,.42,.24), bluegrey=(.36,.45,.55),
    lime=(.55,.78,.12), aqua=(.25,.72,.78), leaf=(.10,.30,.06), leaf2=(.18,.40,.09), soil=(.12,.08,.05), pipe_g=(.10,.38,.24), pipe_y=(.95,.68,.10), pipe_b=(.12,.30,.62), pnugreen=(.0,.30,.20),
    blue=(.02,.12,.48)).items(): pal(n_, c_)
# 학교 건물 외벽 색(사진을 보고 맞춤)
for n_, c_ in dict(ivory2=(1.02,.95,.80), lav=(1.02,1.03,1.15), bright=(1.42,1.40,1.35), slate=(.40,.46,.60), mgrey=(.50,.52,.55), bbeige=(1.02,1.18,1.45), dkbr=(.55,.46,.42), dbrown=(.20,.13,.095), sand=(.98,.84,.62), ochre=(.95,.60,.27), mustard=(1.45,1.12,.60), peach=(1.25,.86,.56), tan=(.80,.42,.26), tan2=(.66,.33,.19), pbeige=(1.02,.83,.70),
    pinkst=(1.22,.96,.90), greige=(.86,.83,.76), obrick=(1.55,1.45,1.05), dimbr=(.74,.98,.78), ochst=(1.75,1.40,.95), gtile=(.75,2.,1.75), rbrown=(.30,.13,.08), rbrown2=(.60,.52,.70), umber=(.80,.62,.48), mauve=(.36,.25,.25), redst=(.62,.13,.10), redp=(.62,.36,.36),
    lgrey=(.80,.82,.86), sgrey=(.40,.45,.55), navy2=(.50,.62,1.05), turq=(.03,.62,.92), blue2=(.05,.30,.85), orange2=(1.25,.45,.08), blue3=(.12,.36,.75), dsteel=(.10,.17,.18), awning=(.10,.45,.95), greenf=(.10,.38,.28), bpanel=(.36,.25,.19), teal2=(.12,.42,.40), bteal=(.03,.19,.32), bsteel0=(.84,.93,1.12), bsteel=(.60,.68,.88), bsteel2=(.40,.47,.63), pinkst2=(1.04,.64,.54), apric=(1.16,.86,.70)).items(): pal(n_, c_)
# 넉넉한터 바닥(사진을 보고 맞춤): 붉은 벽돌, 짙은 띠, 살구색 띠, 코트 우레탄, 흰 옹벽, 짙은 화강석, 정문 돌바닥
for n_, c_ in dict(pzbrick=(1.52,1.20,1.08), pzband=(.52,.56,.66), salmon=(1.10,.84,.68), acgreen=(.185,.50,.30), ackey=(.075,.33,.24), pzwall=(1.72,1.74,1.76), dgran=(.36,.36,.38), sett=(1.14,1.03,.84), settd=(.42,.41,.42), pzblue=(.70,.84,1.0), grate=(.17,.18,.19), bronze=(.20,.165,.12), ctan=(.86,.76,.63), lmint=(1.02,1.22,1.14), gstone=(.74,.70,.62), dgreen2=(.21,.235,.215), gstone2=(.33,.35,.32), gteal=(.14,.40,.36), lgran=(1.74,1.72,1.68), mgran=(1.02,.95,.84), rockc=(.92,.88,.80), patina=(.10,.15,.125), sandc=(1.56,.92,.63), lslab=(1.55,1.46,1.28), pebc=(1.02,.95,.82), inlay=(.86,.56,.46), cblue=(.10,.36,1.02), cgreen=(.52,.68,.42), clayc=(1.62,.90,.44), epgreen=(.235,.31,.27), epred=(.235,.085,.07), epwhite=(.76,.77,.75), epyel=(.80,.56,.05), eporg=(.78,.17,.035), epdado=(.40,.47,.44), deck=(.50,.53,.53)).items(): pal(n_, c_)
# 200번대: 건물 마감/방마다 달라지는 자리. pal.json 의 줄(row) = 마감 0..3 + 4*변형 0..3
SLOT = dict(v_chair=200, v_fab=201, v_blanket=202, v_book=203, f_corr=210, f_room=211, f_dado=212, f_door=213, f_wall=214, f_base=215, f_lab=216, f_frame=217)
PNAME.update(SLOT); PNAME['carpaint'] = 220                             # 220 = 인스턴스마다 다른 차 색(야외 소품)
# 자리: 줄별 (색, 재질 이름|None)
def slotval(nm, fin, var):
    if nm == 'v_chair': return [(.12,.20,.40), (.32,.33,.35), (.10,.30,.22), (.55,.20,.10)][var], None
    if nm == 'v_fab': return [(.30,.33,.40), (.42,.36,.28), (.20,.26,.24), (.36,.20,.16)][var], None
    if nm == 'v_blanket': return [(.42,.50,.66), (.75,.62,.55), (.40,.52,.42), (.62,.62,.66)][var], None
    if nm == 'v_book': return [(1,1,1), (.9,.95,1.05), (1.05,.95,.85), (.95,1.02,.95)][var], None
    if nm == 'f_corr': return [((1,1,1),'terrazzo'), ((1.05,1.03,1.0),'vinyl'), ((1,1,1),'granite_floor'), ((1.02,1.0,.95),'vinyl')][fin]
    if nm == 'f_room': return [((1,.99,.96),'terrazzo') if var % 2 else ((1.08,1.02,.92),'vinyl'), ((1.1,1.08,1.04),'vinyl') if var % 2 else ((1.15,1.12,1.06),'laminate'), ((1,1,1),'laminate') if var % 2 else ((1.15,1.15,1.15),'carpet'), ((1.12,1.08,1.0),'laminate')][fin]
    if nm == 'f_lab': return [((.92,.98,.94),'vinyl'), ((1.05,1.05,1.05),'tile_floor'), ((1.2,1.2,1.2),'tile_floor'), ((1,1,1),'vinyl')][fin]
    if nm == 'f_dado': return [[(.62,.70,.62), (.78,.70,.55), (.56,.64,.72), (.70,.66,.60)][var], [(.96,.95,.92), (.86,.88,.90), (.96,.95,.92), (.90,.86,.78)][var], (1.0,1.0,1.0), (.88,.80,.66)][fin], None
    if nm == 'f_door': return [([(.34,.44,.54), (.62,.60,.52), (.30,.42,.38), (.46,.44,.42)][var],'plastic'), ((1.0,.92,.8),'veneer'), ([(1.0,1.0,1.0), (1.2,1.15,1.1)][var % 2],'veneer_dark'), ((1.05,.96,.82),'veneer')][fin]
    if nm == 'f_wall': return (1.02,1.01,.98), None
    if nm == 'f_base': return [(.25,.24,.23), (.35,.35,.36), (.28,.28,.29), (.45,.36,.26)][fin], None
    if nm == 'f_frame': return [(.55,.57,.58), (.35,.35,.36), (.16,.16,.17), (.62,.56,.46)][fin], None
def paltable():
    """16줄 x 256칸: r,g,b,재질번호+1(0=그대로)"""
    T = []
    for row in range(16):
        L = [[*PALETTE[k], 0] if k < len(PALETTE) else [1, 1, 1, 0] for k in range(256)]
        for nm, i in SLOT.items(): c, l = slotval(nm, row % 4, row // 4); L[i] = [*c, IDX['interior'][l] + 1 if l else 0]
        T.append(L)
    return T
