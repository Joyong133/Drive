"""Hand-written table of the hundred floors. name|subtitle|layout|objective|mood|guardian|guardian name|affixes|extra monsters"""
F = """
첫 이슬의 뜰|검을 처음 쥔 자들이 내려앉는 곳|line|hunt|dawn|mosshound|이슬이빨 '모로'||
덩굴 회랑|길은 자라고, 길은 잊는다|zigzag|hunt|noon|thornling|가시왕관 '쐐기'|thorns|
깨진 유리 정원|하늘이 떨어져 꽃 사이에 박혔다|fork|embers|noon|mosshound|유리등 '사금'|swift|
물방울 층계|천 년째 같은 물방울이 떨어진다|spiral|hunt|mist|thornling|물먹은 '두레'|giant|
이름 없는 온상|무엇을 심었는지 아무도 기억하지 못한다|cross|seal|dusk|mosshound|쌍둥이 '가람과 나루'|twin|
고사리 미궁|잎사귀가 등 뒤에서 닫힌다|ladder|hunt|mist|thornling|잎그림자 '수풀지기'|summon|
벌집 돔|윙윙거리던 것들은 오래전에 떠났다|ring|embers|noon|mosshound|꿀빛 갈기 '보리'|frenzy|
썩은 나무의 심장|그루터기가 아직도 뛴다|star|embers|dusk|thornling|심재 '옹이할멈'|thorns,summon|
정원사의 뒷마당|가위 소리가 가까워진다|canyon|defend|night|mosshound|가지치기당한 '반쪽'|frenzy,swift|
쇠가위 정원|모든 것을 가지런히, 모든 것을 조용히|arena|boss|dusk|gardener|쇠가위 정원사||
소금 입구|혀끝이 먼저 이 층을 안다|line|hunt|dim|saltcrab|문지기 '짠물'|shield|
눈먼 갱도|등불을 끈 광부만이 살아남았다|zigzag|hunt|dark|minerghoul|곡괭이 '더듬이'|swift|
수정 우물|들여다보면 누군가 먼저 보고 있다|cross|seal|glow|saltcrab|우물뚜껑 '백각'|quake|
무너진 궤도|수레는 비었는데 레일은 아직 따뜻하다|canyon|hunt|dim|minerghoul|궤도지기 '덜컹'|summon|thornling
소금꽃 동굴|피어나는 데 백 년, 부서지는 데 한 걸음|ring|embers|glow|saltcrab|소금꽃 '눈물샘'|volley|
메아리 갱|네 발소리가 너보다 먼저 도착한다|ladder|hunt|dark|minerghoul|메아리 '두 번 부르는 자'|blink|
짠 바람의 틈|바다가 없는데 바다 냄새가 난다|fork|hunt|dim|saltcrab|쌍집게 '밀물과 썰물'|twin|
천 개의 촛농|광부들은 돌아갈 길에 촛불을 심었다|star|embers|glow|minerghoul|촛농투성이 '마지막 교대조'|frenzy,summon|
왕의 광맥|벽이 숨을 쉰다|spiral|defend|dark|saltcrab|왕의 집게 '염관'|shield,quake|
결정왕의 옥좌|그는 자라는 것을 멈추지 못했다|arena|boss|glow|saltking|결정거인||
젖은 서가|책장을 넘기면 물이 흐른다|line|hunt|deep|inkeel|먹물 고리 '초고'|volley|
반납되지 않은 방|연체된 지 삼백 년|ladder|hunt|deep|pagewraith|독촉장 '붉은 도장'|swift|
색인의 회랑|네 이름도 여기 어딘가에 있다|canyon|seal|cold|inkeel|각주 '작은 글씨'|summon|
산호 열람실|산호가 책을 읽고 있다|ring|embers|coral|pagewraith|펼침면 '좌우'|twin|
금서 보관소|사슬은 책이 아니라 독자를 위한 것|cross|seal|cold|pagewraith|금서 '읽지 마시오'|blink,volley|saltcrab
잉크 폭포|문장이 쏟아져 웅덩이가 된다|spiral|hunt|deep|inkeel|폭포장어 '만연체'|giant,volley|
속삭이는 지하실|조용히 해 달라고 책들이 말한다|zigzag|hunt|cold|pagewraith|사서보 '쉿'|summon|minerghoul
마지막 장이 없는 책|결말을 찾는 자들이 여기 산다|fork|embers|coral|inkeel|미완 '…그리고'|regen,frenzy|
심해 대출대|종을 한 번만 울리시오|star|defend|deep|pagewraith|대출계 '세 권까지'|shield,blink|
가라앉은 천장|여덟 개의 팔로 모든 책을 안고|arena|boss|deep|archivist|심해 사서||
바람 없는 언덕|바람을 기다리는 날개들|line|hunt|dawn|rustraptor|녹깃 '새벽발'|swift|
태엽 풀밭|풀잎 사이에서 째깍거리는 소리|zigzag|hunt|noon|gearbeetle|큰태엽 '한 바퀴 반'|shield|
부러진 날개 풍차|그래도 하루에 한 번은 돈다|isles|embers|noon|rustraptor|바람흉내 '휘파람'|leaper|
기름 냄새 나는 들|들꽃마다 녹이 피었다|fork|hunt|dusk|gearbeetle|기름배 '윤활'|quake|
허수아비의 언덕|누군가 허수아비에게 검을 쥐여 주었다|cross|seal|dusk|rustraptor|쌍깃 '흉내와 메아리'|twin|minerghoul
먹구름 목장|구름을 몰던 개들은 어디로 갔을까|ring|hunt|storm|gearbeetle|천둥딱지 '우르릉'|storm|mosshound
톱니 다리|건널 때마다 이가 하나씩 빠진다|isles|defend|storm|rustraptor|톱니부리 '열두 이빨'|frenzy,swift|
바람개비 묘지|아이들의 이름이 적힌 바람개비들|star|embers|dusk|gearbeetle|묘지기 '멈춘 태엽'|regen,shield|
폭풍의 눈썹|머리카락이 서기 시작한다|canyon|hunt|storm|rustraptor|벼락깃 '마른하늘'|storm,swift|
폭풍 둥지|돛으로 지은 날개, 번개로 지은 알|arena|boss|storm|stormroc|돛날개 폭풍매||
포자 골목|숨을 얕게 쉴 것|line|hunt|dusk|sporeling|갓 '흥정꾼'|summon|
등불나방 거리|빛을 사고파는 시장|zigzag|embers|night|moth|은분 '가루장수'|volley|
우산버섯 광장|비가 오지 않아도 모두 우산을 쓴다|cross|hunt|dusk|sporeling|우산장수 '큰갓'|giant|
야광 저울|무게를 달 수 없는 것만 거래한다|fork|seal|night|moth|저울눈 '반 근'|swift,volley|
말린 별 가게|유리병 속에서 아직 깜박인다|ring|embers|night|sporeling|점원 '하나 더'|twin|pagewraith
뿌리 밑 여관|침대마다 뿌리가 이불을 덮고 있다|ladder|hunt|mist|moth|투숙객 '잠꼬대'|blink|
가격표 없는 진열장|값은 나중에 치르게 된다|spiral|hunt|night|sporeling|외상값 '이자까지'|frenzy,summon|gearbeetle
포자비 내리는 밤|비는 위로 내린다|star|defend|night|moth|밤비 '젖은 날개'|storm,volley|
여왕의 정찰병들|버섯이 고개를 돌린다|canyon|hunt|dusk|sporeling|근위대장 '균모'|shield,summon|
균사 궁정|한 송이의 여왕, 천 갈래의 신하|arena|boss|night|mycelqueen|균사 여왕||
첫눈 종루|종소리가 얼어서 떨어졌다|line|hunt|snow|frostknight|서리깃발 '무언'|shield|
고드름 회랑|고개를 들지 마시오|zigzag|hunt|cold|icespider|처마 밑 '거꾸로'|leaper|
얼어붙은 행렬|행진하던 모습 그대로|canyon|seal|snow|frostknight|행렬의 끝 '깃대잡이'|summon|
은빛 거미줄|얼음으로 짠 악보|ring|hunt|glow|icespider|현악기 '여덟 줄'|volley|
금 간 종|한 번 울리면 두 번 들린다|cross|defend|snow|frostknight|쌍종 '댕과 뎅'|twin|
눈보라 계단|올라온 만큼 내려가는 기분|spiral|hunt|storm|icespider|흰 독 '설맹'|frost,swift|rustraptor
수도사의 침묵|말하면 입김이 글씨가 된다|ladder|embers|cold|frostknight|묵언 '서약'|blink,shield|pagewraith
얼음 아래의 불빛|누가 아래에서 등불을 흔든다|star|embers|glow|icespider|얼음등 '속불'|frost,volley|
종지기의 계단|발밑이 울린다|fork|hunt|snow|frostknight|수문장 '삼백예순 계단'|quake,frenzy|
영원한 자정|열두 번째 종은 아직 울리지 않았다|arena|boss|snow|bellringer|종치기 거인||
식지 않은 문|손잡이를 잡지 말 것|line|hunt|ember|slagbrute|문고리 '달군 손'|fire|
쇳물 운하|강이 흐르는 대로 길이 바뀐다|isles|hunt|ember|emberdrake|운하지기 '불지느러미'|fire,leaper|
망치 소리의 방|대장장이는 없고 소리만 남았다|cross|seal|dark|slagbrute|모루가슴 '쉰두 번째'|quake|
재의 눈|따뜻한 눈이 내린다|zigzag|hunt|ash|emberdrake|재비늘 '식은 숨'|blink,fire|frostknight
풀무의 폐|벽이 들이쉬고 내쉰다|ring|embers|ember|slagbrute|쌍풀무 '들숨과 날숨'|twin,fire|
주형의 회랑|네 모습의 주형도 준비되어 있다|ladder|hunt|dark|emberdrake|주형 '실패작'|giant,regen|gearbeetle
용암 저수지|이곳의 물고기는 빛난다|star|embers|ember|slagbrute|저수지 '끓는 점'|fire,quake|
달군 사슬 다리|식을 때마다 비명을 지른다|isles|defend|ash|emberdrake|사슬비늘 '고리'|frenzy,volley|
용의 부스러기|비늘 하나가 방패만 하다|canyon|hunt|ember|slagbrute|비늘갑옷 '줍는 자'|shield,fire,frenzy|
용광로의 심장|불은 처음부터 그의 것이었다|arena|boss|ember|forgedragon|용광로 용||
신기루 문턱|발자국이 앞쪽으로 찍힌다|line|hunt|noon|glassscorpion|신기루 '두 번째 꼬리'|blink|
거울 사구|모래알마다 네가 비친다|zigzag|hunt|noon|mirrormask|웃는 '맞은편'|swift,blink|
유리비 유적|비가 그친 자리에 창문이 남았다|fork|seal|dusk|glassscorpion|유리독 '투명'|volley,thorns|
얼굴 없는 석상|마주 보면 네 얼굴을 빌려 간다|cross|hunt|dusk|mirrormask|빌린 얼굴 '아무개'|twin,blink|slagbrute
모래시계 협곡|위쪽의 모래가 얼마 남지 않았다|canyon|defend|noon|glassscorpion|모래시계 '삼 분'|frenzy,quake|
정오가 멈춘 곳|그림자가 사라진 지 오래|star|embers|noon|mirrormask|한낮 '그림자 없는 자'|fire,blink|
거꾸로 선 오아시스|물은 하늘에 있다|ring|embers|glow|glassscorpion|오아시스 '깊이 석 자'|regen,volley|inkeel
반사의 미로|왼쪽이 오른쪽이고 오른쪽은 너다|ladder|hunt|dusk|mirrormask|미로 '막다른 길'|summon,blink|
뱀이 벗어 둔 허물|이 협곡 전체가 허물이다|spiral|hunt|night|glassscorpion|허물지기 '속 빈 것'|shield,giant,thorns|
유리비늘 사구|모래 밑에서 거울이 움직인다|arena|boss|dusk|sandserpent|유리비늘 대사||
막이 오르는 층|객석은 언제나 만석이다|line|hunt|stage|marionette|개막 '첫 줄'|swift|
꼭두각시 분장실|누가 네 화장을 고쳐 주었다|ladder|hunt|stage|curtainbeast|분장사 '덧칠'|giant,regen|
끊어진 실의 복도|실이 없어도 춤은 끝나지 않는다|zigzag|seal|dark|marionette|끊긴 실 '혼자 추는 자'|frenzy,leaper|
텅 빈 객석의 박수|박수 소리가 점점 가까워진다|cross|hunt|stage|curtainbeast|박수부대 '앙코르'|summon,quake|sporeling
그림자 대기실|네 그림자가 먼저 입장했다|ring|embers|dark|marionette|쌍둥이 배역 '갑과 을'|twin,blink|
무대 아래|함정 문은 늘 웃으며 열린다|star|embers|dark|curtainbeast|함정문 '발밑'|quake,regen|mirrormask
세 번째 종이 울리면|늦은 관객은 돌아갈 수 없다|spiral|defend|stage|marionette|시계태엽 '제시간'|swift,storm,frenzy|gearbeetle
대본에 없는 장면|다음 줄이 비어 있다|fork|hunt|night|curtainbeast|삭제된 장면 '암전'|blink,shield,volley|
리허설의 밤|내일도 오늘과 같은 공연|canyon|hunt|stage|marionette|수석 무용수 '백 번째 죽음'|frenzy,twin|
암전 오페라|지휘봉이 내려오면 빛이 꺼진다|arena|boss|stage|maestro|그림자 지휘자||
별의 난간|발아래에 하늘이 있다|line|hunt|star|starseraph|난간지기 '첫 별'|volley|
부서진 성운교|다리는 빛이 건너던 길이었다|isles|hunt|star|voidstag|성운뿔 '먼지길'|leaper,blink|
공허 사슴의 숲|나무 대신 뿔이 자란다|cross|seal|nebula|voidstag|겨울뿔 '빈 숲'|twin,frost|frostknight
이름을 잃은 별자리|선을 다시 이어 주시오|star|embers|star|starseraph|잃은 별 '북쪽'|storm,volley,shield|
식어 가는 태양의 방|아직 손을 녹일 수는 있다|ring|defend|dusk|slagbrute|식은 해 '저녁'|fire,giant,quake|slagbrute,emberdrake
천 개의 꺼진 등|모두 같은 손이 껐다|ladder|embers|nebula|starseraph|등지기 '구백아흔아홉'|summon,frenzy,volley|marionette
중력의 뜰|떨어지는 방향을 고르시오|isles|hunt|star|voidstag|무게 '아래로'|quake,leaper,swift|curtainbeast
되감기는 계단|이 층은 전에 지나온 적이 있다|spiral|hunt|nebula|mosshound|돌아온 '모로'|giant,frenzy,storm,twin|mosshound,saltcrab,rustraptor
마지막 점등사의 방|네 등불과 똑같은 등불이 놓여 있다|canyon|defend|star|starseraph|그림자 등불 '너보다 먼저 온 자'|shield,blink,storm,frenzy|marionette,voidstag
백 번째 등불|처음 켠 자가, 처음으로 껐다|arena|boss|last|firstkeeper|첫 번째 점등사||
"""
BIOMES = [
 dict(key='b1', glow='#ffd080', name='이끼 온실', en='The Moss Conservatory', mons=['mosshound', 'thornling'], sky='b1', ground='forrest_ground_01', path='mossy_cobblestone', wall='mossy_rock', tint=['#98a088', '#9c9e94', '#8c9484'], sun='#ffe2b0', sune=1.35, amb='#8fb0a0', fog='#9db8a4', fogd=.010, style='cliff', liquid='', grass=9000, grasscol=['#5f8a3a', '#9ab85a'], part='pollen'),
 dict(key='b2', glow='#70c8ff', name='소금 갱도', en='The Salt Mines', mons=['saltcrab', 'minerghoul'], sky='b2', ground='rock_ground_02', path='gray_rocks', wall='rock_face_03', tint=['#a8b0b8', '#98a0ac', '#8c98a8'], sun='#b8dcff', sune=.75, amb='#6888a8', fog='#5a7890', fogd=.022, style='cave', liquid='', grass=0, grasscol=['#ffffff', '#ffffff'], part='dust'),
 dict(key='b3', glow='#50e0f0', name='잠긴 서고', en='The Drowned Archive', mons=['inkeel', 'pagewraith'], sky='b3', ground='monastery_stone_floor', path='marble_mosaic_tiles', wall='castle_brick_07', tint=['#8898a0', '#a0a8a0', '#7c8c98'], sun='#a8d8e0', sune=.85, amb='#508098', fog='#2c5468', fogd=.024, style='built', liquid='water', grass=0, grasscol=['#ffffff', '#ffffff'], part='bubble'),
 dict(key='b4', glow='#ffc070', name='녹슨 풍차 들판', en='The Rusted Mills', mons=['rustraptor', 'gearbeetle'], sky='b4', ground='aerial_grass_rock', path='stone_pathway', wall='rock_face', tint=['#9c9a80', '#a49c8c', '#9c9080'], sun='#ffd090', sune=1.55, amb='#a8a8b8', fog='#b8a48c', fogd=.006, style='drop', liquid='cloud', grass=11000, grasscol=['#a89848', '#d8c070'], part='seed'),
 dict(key='b5', glow='#50c8ff', name='야광버섯 시장', en='The Glowcap Bazaar', mons=['sporeling', 'moth'], sky='b5', ground='mud_forest', path='forest_leaves_03', wall='rock_pitted_mossy', tint=['#70687c', '#6c5c6c', '#6c6480'], sun='#b898e8', sune=.75, amb='#6c58a0', fog='#4c3c70', fogd=.020, style='mound', liquid='glow', grass=6000, grasscol=['#3a5a78', '#7a68b8'], part='spore'),
 dict(key='b6', glow='#90d0ff', name='서리 종루', en='The Frost Belfry', mons=['frostknight', 'icespider'], sky='b6', ground='snow_02', path='cobblestone_floor_08', wall='castle_brick_02_white', tint=['#c8d0dc', '#a4acb8', '#98a4b4'], sun='#fff0e0', sune=1.35, amb='#88a4c8', fog='#a4b8d0', fogd=.015, style='cliff', liquid='', grass=0, grasscol=['#ffffff', '#ffffff'], part='snow'),
 dict(key='b7', glow='#ff7020', name='잿불 주물소', en='The Ember Foundry', mons=['slagbrute', 'emberdrake'], sky='b7', ground='burned_ground_01', path='metal_plate', wall='rock_wall_10', tint=['#68625f', '#6c6866', '#605a5a'], sun='#ffc0a0', sune=.95, amb='#8c7888', fog='#40221e', fogd=.015, style='moat', liquid='lava', grass=0, grasscol=['#ffffff', '#ffffff'], part='ember'),
 dict(key='b8', glow='#ffe0a0', name='거울 사막', en='The Mirror Desert', mons=['glassscorpion', 'mirrormask'], sky='b8', ground='sand_02', path='red_sandstone_pavement', wall='cliff_side', tint=['#a49480', '#9c8878', '#a08878'], sun='#ffe6c0', sune=1.55, amb='#8890b0', fog='#c8a888', fogd=.008, style='canyon', liquid='', grass=1500, grasscol=['#a89060', '#c8b078'], part='sand'),
 dict(key='b9', glow='#ffb060', name='그림자 극장', en='The Umbral Theatre', mons=['marionette', 'curtainbeast'], sky='b9', ground='dark_wooden_planks', path='velour_velvet', wall='dark_paneled_wood', tint=['#8c7a70', '#a03c48', '#847068'], sun='#ffd8b0', sune=1.15, amb='#a08098', fog='#281824', fogd=.020, style='built', liquid='', grass=0, grasscol=['#ffffff', '#ffffff'], part='mote'),
 dict(key='b10', glow='#90a8ff', name='별바다 정상', en='The Starless Crown', mons=['starseraph', 'voidstag'], sky='b10', ground='marble_01', path='patterned_slate_tiles', wall='marble_cliff_03', tint=['#747a94', '#5a6078', '#6c7290'], sun='#d0d8ff', sune=1.0, amb='#586098', fog='#20244c', fogd=.010, style='isle', liquid='', grass=0, grasscol=['#ffffff', '#ffffff'], part='star')]
MOODS = {  # sun colour, sun energy mul, ambient mul, fog density mul, exposure, yaw, pitch
 'dawn': ('#ffd8b8', .95, .95, 1.1, 1.0, 60, 24), 'noon': ('#ffffff', 1.15, 1.05, .8, 1.0, 30, 56), 'dusk': ('#ffb890', .95, .9, 1.0, 1.0, -50, 22), 'night': ('#a8b8f0', .75, .8, 1.1, .95, 120, 40), 'mist': ('#e8f0f0', .75, 1.1, 2.0, 1.0, 20, 48), 'storm': ('#c8d4e4', .75, .9, 1.7, .95, 80, 50), 'dim': ('#ffffff', .9, .9, 1.0, 1.0, 40, 60), 'dark': ('#c8d0f0', .65, .72, 1.25, .95, 10, 62), 'glow': ('#c8f0ff', 1.05, 1.15, .85, 1.05, -30, 55), 'deep': ('#b8e8ff', .9, .95, 1.15, 1.0, 25, 64), 'cold': ('#d0dcff', .85, .95, 1.0, 1.0, -65, 46), 'coral': ('#ffd8d8', 1.05, 1.05, .85, 1.0, 45, 52), 'snow': ('#ffffff', .95, 1.05, 1.5, 1.0, 35, 38), 'ember': ('#ffd0a0', 1.0, 1.0, 1.0, 1.0, 20, 48), 'ash': ('#d8d0d0', .8, 1.0, 1.6, .95, 70, 44), 'stage': ('#ffe8c8', 1.1, .95, .9, 1.0, 0, 58), 'star': ('#ffffff', 1.0, 1.0, 1.0, 1.0, 40, 48), 'nebula': ('#f0c8ff', .9, 1.15, 1.2, 1.0, -40, 42), 'last': ('#ffd8a0', 1.1, .8, 1.3, 1.0, 0, 26)}
def floors():
    out = []
    for i, l in enumerate(x for x in F.strip().split('\n')):
        n, sub, lay, ob, mood, g, gn, af, ex = l.split('|'); out.append(dict(n=i+1, name=n, sub=sub, layout=lay, obj=ob, mood=mood, guard=g, gname=gn, affix=[a for a in af.split(',') if a], extra=[a for a in ex.split(',') if a], biome=i//10))
    return out
if __name__ == '__main__':
    fs = floors(); print(len(fs)); names = [f['name'] for f in fs]; assert len(set(names)) == 100 and len({f['gname'] for f in fs}) == 100 and len({f['sub'] for f in fs}) == 100
    from collections import Counter; print(Counter(f['layout'] for f in fs), Counter(f['obj'] for f in fs), Counter(a for f in fs for a in f['affix'])); assert all(f['mood'] in MOODS for f in fs); assert all((i % 10 == 9) == (f['obj'] == 'boss') for i, f in enumerate(fs))
    import json, os; os.makedirs('../game/assets/data', exist_ok=True)
    json.dump(dict(floors=fs, biomes=BIOMES, moods={k: list(v) for k, v in MOODS.items()}), open('../game/assets/data/floors.json', 'w'), ensure_ascii=False, indent=0)
