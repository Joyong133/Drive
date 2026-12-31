extends Node
## Static game data: floors (baked JSON), monsters, swords, charms, arts, words.
var floors: Array; var biomes: Array; var moods: Dictionary; var mdata := {}
const G := 1.04   # everything grows 4% a floor
const MON := {   # Korean name, hits to kill, damage, xp, poise
	"mosshound": ["이끼사냥개", 5.0, 12, 10, 3.0], "thornling": ["가시망울", 3.5, 9, 8, 2.0], "saltcrab": ["소금집게", 6.0, 13, 12, 4.0], "minerghoul": ["눈먼 광부", 6.0, 14, 12, 3.5],
	"inkeel": ["먹물장어", 5.0, 12, 12, 3.0], "pagewraith": ["책갈피 망령", 4.5, 13, 12, 2.5], "rustraptor": ["녹깃 달음새", 5.5, 14, 13, 3.0], "gearbeetle": ["태엽 풍뎅이", 7.0, 13, 14, 5.0],
	"sporeling": ["버섯 난쟁이", 4.5, 12, 11, 2.5], "moth": ["등불나방", 4.5, 12, 12, 2.0], "frostknight": ["서리 파수병", 8.0, 17, 17, 5.5], "icespider": ["고드름 거미", 5.5, 13, 13, 3.0],
	"slagbrute": ["쇳물 장정", 9.0, 19, 18, 6.0], "emberdrake": ["잿불 도마뱀", 6.0, 13, 14, 3.5], "glassscorpion": ["유리전갈", 6.5, 15, 15, 4.0], "mirrormask": ["거울가면", 5.5, 14, 14, 3.0],
	"marionette": ["꼭두각시 무사", 6.5, 16, 16, 3.5], "curtainbeast": ["장막 짐승", 7.5, 16, 16, 4.0], "starseraph": ["별조각 파수", 6.5, 16, 17, 3.0], "voidstag": ["공허 사슴", 8.0, 17, 18, 4.5],
	"gardener": ["쇠가위 정원사", 70.0, 17, 260, 16.0], "saltking": ["결정거인", 84.0, 19, 280, 20.0], "archivist": ["심해 사서", 84.0, 18, 300, 18.0], "stormroc": ["돛날개 폭풍매", 82.0, 19, 320, 17.0], "mycelqueen": ["균사 여왕", 90.0, 18, 340, 18.0],
	"bellringer": ["종치기 거인", 100.0, 21, 360, 22.0], "forgedragon": ["용광로 용", 112.0, 20, 400, 24.0], "sandserpent": ["유리비늘 대사", 104.0, 20, 400, 22.0], "maestro": ["그림자 지휘자", 112.0, 20, 430, 20.0], "firstkeeper": ["첫 번째 점등사", 150.0, 22, 800, 26.0]}
const TITLE := {"gardener": "모든 가지에는 제 길이가 있다", "saltking": "자라는 것을 멈추지 못한 왕", "archivist": "여덟 팔로 백만 권을 안은 자", "stormroc": "돛으로 지은 날개", "mycelqueen": "한 송이의 여왕, 천 갈래의 신하", "bellringer": "열두 번째 종을 기다리는 자", "forgedragon": "불은 처음부터 그의 것이었다", "sandserpent": "사막이라는 이름의 허물", "maestro": "빛이 꺼져야 막이 오른다", "firstkeeper": "처음으로 켠 자, 처음으로 끈 자"}
const AFFIX := {"thorns": "가시", "swift": "재빠름", "giant": "거대", "twin": "쌍둥이", "summon": "부름", "frenzy": "광란", "shield": "빛껍질", "quake": "지진", "volley": "연사", "blink": "점멸", "regen": "재생", "leaper": "도약", "storm": "낙뢰", "fire": "불길", "frost": "서리"}
const SWORDS := [   # name, floor it becomes available, crit, reach text, perk id, description
	["견습 점등검", 0, .05, "", "모든 점등사가 처음 받는 검. 혈조에 심지가 흐른다."],
	["가지치기 검", 10, .06, "bloom", "정원사의 가위를 녹여 벼렸다. 적을 쓰러뜨리면 상처가 아문다."],
	["소금결정 검", 20, .14, "shatter", "부서지며 자라는 날. 약점을 벨 때 결정 파편이 터진다."],
	["먹빛 서검", 30, .08, "ink", "마르지 않는 먹으로 담금질했다. 점화술의 심지 소모가 줄어든다."],
	["태엽 대검", 40, .07, "wind", "연달아 벨수록 태엽이 감긴다. 연격이 이어질수록 강해진다."],
	["야광 곡도", 50, .10, "spore", "여왕의 갓에서 자란 칼. 벤 자리에 포자가 피어 천천히 스민다."],
	["서리종 검", 60, .08, "frost", "종소리가 얼어붙은 날. 베인 적이 느려진다."],
	["용비늘 대검", 70, .08, "fire", "용광로 용의 비늘. 다섯 번째 베기마다 불길이 터진다."],
	["신기루 유리검", 80, .16, "mirage", "휘두르면 한 박자 늦게 같은 궤적이 한 번 더 베어진다."],
	["앙코르", 90, .12, "encore", "무대가 끝나도 박수는 이어진다. 튕겨 내기에 성공하면 피해가 크게 오른다."],
	["별조각 검", 95, .14, "star", "공허에서 건진 별. 강하게 벨 때 별빛이 날아간다."],
	["백등(百燈)", 100, .20, "hundred", "백 개의 등불이 한 자루에 깃들었다."]]
const CHARMS := {   # id: name, text, price tier
	"heart": ["붉은 유리심장", "최대 체력 +20%", 1], "wick": ["긴 심지", "심지 최대치 +30", 1], "oil": ["맑은 등유", "등유병 +1개, 회복량 +20%", 1], "edge": ["숫돌 부적", "공격력 +12%", 2], "eye": ["올빼미 눈", "치명타 확률 +10%", 2], "guard": ["거북 등딱지", "받는 피해 -15%", 2], "step": ["바람 신발끈", "이동 속도 +12%, 회피 간격 -30%", 2], "greed": ["구멍 없는 주머니", "재 획득 +40%", 1], "parry": ["은빛 장갑", "튕겨 내기 판정이 넉넉해진다", 3], "leech": ["모기 병", "벨 때마다 체력을 조금 흡수한다", 3], "burst": ["화약 심지", "점화술 피해 +25%", 3], "last": ["꺼지지 않는 불씨", "층마다 한 번, 쓰러져도 되살아난다", 4]}
const ARTS := {   # swing direction: name, unlock floor, cost, multiplier, colour, help
	"h": ["초승달 심지", 3, 30, 2.4, Color(1, .62, .22), "가로로 베면 불꽃 초승달이 날아간다"], "v": ["낙등(落燈)", 8, 34, 3.4, Color(1, .36, .16), "내리치면 땅이 갈라지며 불기둥이 솟는다"],
	"t": ["유성 찌르기", 15, 30, 3.0, Color(.55, .8, 1), "찌르면 빛이 되어 앞으로 꿰뚫는다"], "u": ["개화(開花)", 25, 40, 2.8, Color(1, .8, .4), "올려 베면 둥근 불꽃이 피어나 주위를 태우고 체력을 채운다"]}
const LORE := {   # what the elder says after a boss is defeated (key = highest floor cleared)
	0: ["어서 와요, 새 점등사.", "이 탑에는 백 개의 층이 있고, 층마다 커다란 등불이 하나씩 있답니다. 전부 꺼져 버렸지요.", "아래에서부터 하나씩, 다시 켜 주세요. 별도 뜨지 않는 바다에서 우리가 기댈 빛은 그것뿐이니까요."],
	1: ["첫 등불을 켰군요. 여기까지 따뜻해요.", "층지기들은 원래 등불을 돌보던 이들이었어요. 어둠이 오래되면, 돌보던 마음도 굳어 버린답니다."],
	10: ["정원사가 잠들었군요. 그는 매일 아침 열 층의 화분에 물을 주던 사람이었어요.", "가위를 든 건 등불이 꺼진 다음 날부터였지요."],
	20: ["소금은 눈물에서 온다고, 광부들이 그러더군요.", "그 왕도 처음엔 작은 결정 하나였을 거예요."],
	30: ["사서가 품고 있던 책에 이런 글이 있었어요.", "'등불을 끈 것은 어둠이 아니라 점등사였다.' …누군가 그 다음 장을 찢어 갔네요."],
	40: ["바람이 다시 부네요. 풍차 소리가 들려요.", "폭풍매는 원래 길 잃은 배를 찾아 주던 새였답니다."],
	50: ["절반이에요. 돌아보면 쉰 개의 불빛이 바다에 비치고 있어요.", "저 아래 배들이, 처음으로 이쪽을 향해 뱃머리를 돌렸답니다."],
	60: ["열두 번째 종이 울렸다지요. 그 소리를 듣고 울었어요.", "종치기는 자정이 지나면 모두가 떠날까 봐 무서웠던 거예요."],
	70: ["용의 불이 다시 대장간으로 돌아왔어요.", "그런데 이상하지요. 용은 불을 빼앗긴 게 아니라, 맡아 두고 있었다고 해요. 누구의 부탁이었을까요."],
	80: ["거울 사막에서 당신 얼굴을 보았나요?", "저는 오래전 그곳에서 등불을 든 사람을 보았어요. 당신과 똑같은 등불을요."],
	90: ["무대가 비었군요. 이제 숨길 수 없겠네요.", "첫 번째 점등사는 제 스승이었어요. 백 번째 등불을 켜던 날, 그는 빛이 너무 밝아 별이 보이지 않는다고 했지요.", "그래서 하나씩, 껐답니다."],
	100: ["…하늘을 보세요. 별이 떠 있어요. 등불이 전부 켜졌는데도.", "그가 틀렸어요. 빛은 별을 가리지 않아요. 고마워요, 점등사."]}
const TIPS := ["검을 휘두르는 속도가 빠를수록 피해가 커집니다.", "적이 빛날 때가 튕겨 낼 순간입니다. 칼날을 공격에 맞대세요.", "왼손 방아쇠를 짧게 당기면 불씨탄, 길게 당기면 등불 방패입니다.", "빛나는 약점을 베면 피해가 크게 늘어납니다.", "오른손 방아쇠를 당겨 칼이 달아오르면 휘둘러 점화술을 쓰세요.", "날아오는 탄환도 벨 수 있습니다. 빠르게 베면 되돌아갑니다.", "비틀거리는 적은 훨씬 큰 피해를 입습니다.", "곁길 끝에는 상자가 숨어 있습니다.", "항아리를 깨면 재와 등유가 나옵니다.", "A 버튼으로 재빨리 피할 수 있습니다. 피하는 동안에는 다치지 않습니다."]
func _ready() -> void:
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/data/floors.json")); floors = J.floors; biomes = J.biomes; moods = J.moods
func fl(n: int) -> Dictionary: return floors[n - 1] if n > 0 else {"n": 0, "name": "첫불", "sub": "꺼지지 않은 단 하나의 등불 아래", "mood": "night", "biome": 3, "obj": "hub", "guard": "", "gname": "", "affix": []}
func biome(n: int) -> Dictionary:
	var b: Dictionary = biomes[int(fl(n).biome)]
	if n == 0: b = b.duplicate(); b.merge({"sun": "#c0c8f0", "sune": .8, "amb": "#8480b0", "fog": "#403c60", "fogd": .007, "grasscol": ["#38503c", "#708858"]}, true)
	return b
func mon(n: String) -> Dictionary:
	if not mdata.has(n): mdata[n] = JSON.parse_string(FileAccess.get_file_as_string("res://assets/monsters/%s.json" % n))
	return mdata[n]
func scale(n: float) -> float: return pow(G, n - 1.0)
func sword_atk(i: int, up: int) -> float: return 10.0 * pow(G, [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 104][i - 1]) * (1.0 + .06 * up)
func need_xp(l: int) -> int: return int((60.0 if l < 3 else 150.0) * pow(G, l - 1))
func up_cost(i: int, up: int) -> int: return int(60 * pow(1.55, i - 1) * (1 + up * .8)) if i < 7 else int(60 * pow(1.55, 6) * (1 + (i - 7) * .35) * (1 + up * .8))
func charm_cost(id: String) -> int: return [0, 180, 420, 900, 1600][CHARMS[id][2]]
