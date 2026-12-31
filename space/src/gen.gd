class_name Gen
## 별 ID -> 항성계. 같은 별은 언제 와도 같은 모습 (결정론적, 무한)
const ORES := ["철", "니켈", "티타늄", "코발트", "리튬", "백금", "금", "헬륨-3", "수정", "루비", "다크매터 결정", "고대 합금"]
const ORE_PRICE := {"철": 12, "니켈": 18, "티타늄": 35, "코발트": 48, "리튬": 60, "백금": 140, "금": 180, "헬륨-3": 220, "수정": 90, "루비": 260, "다크매터 결정": 900, "고대 합금": 600}
const ORE_COL := {"철": Color(.62, .42, .34), "니켈": Color(.7, .7, .62), "티타늄": Color(.75, .8, .88), "코발트": Color(.2, .35, .95), "리튬": Color(.95, .6, .75), "백금": Color(.9, .92, .95), "금": Color(1, .78, .2), "헬륨-3": Color(.5, 1, .85), "수정": Color(.55, .85, 1), "루비": Color(1, .15, .25), "다크매터 결정": Color(.6, .15, 1), "고대 합금": Color(.2, 1, .6)}

## 채취물. m 모델, p 값, c 색, gy 쥐는 높이, up 바닥에서 띄움, r 굴림 반지름, soft 줄기 있음, eat 먹는 효과, n 한 번에 얻는 양, made 만든 것
const BIO := {
	"산딸기": {"m": "berry", "p": 14, "c": Color(.95, .22, .28), "gy": .15, "soft": 1, "eat": "run", "t": "새콤달콤한 산딸기. 발이 가벼워집니다"},
	"갓버섯": {"m": "mush", "p": 22, "c": Color(.90, .42, .22), "gy": .06, "soft": 1, "eat": "jump", "t": "쫄깃한 갓버섯. 다리에 힘이 솟습니다"},
	"들꽃": {"m": "flower", "p": 12, "c": Color(1, .88, .62), "gy": .17, "soft": 1, "t": "은은한 꽃향기가 납니다"},
	"약초": {"m": "herb", "p": 18, "c": Color(.62, .85, .48), "gy": .14, "soft": 1, "eat": "jet", "t": "쌉싸름한 약초. 숨이 편해져 제트팩을 오래 씁니다"},
	"나무열매": {"m": "fruit", "p": 16, "c": Color(.95, .40, .22), "gy": 0.0, "up": .034, "r": .036, "eat": "jet", "t": "아삭한 나무열매. 제트팩이 가득 찼습니다"},
	"조개껍데기": {"m": "shell", "p": 26, "c": Color(1, .74, .62), "gy": .01, "up": .002, "r": .006, "t": "귀에 대면 파도 소리가 들립니다"},
	"목재": {"m": "log", "p": 9, "c": Color(.80, .58, .36), "gy": 0.0, "up": .07, "r": .068, "n": 2, "t": "나이테가 선명한 통나무. 연료나 조각 재료가 됩니다"},
	"외계 목질": {"m": "log", "p": 26, "c": Color(.76, .60, .86), "gy": 0.0, "up": .07, "r": .068, "n": 2, "t": "지구의 나무와는 다른 냄새가 납니다"},
	"발광버섯": {"m": "glow", "p": 65, "c": Color(.45, .92, 1), "gy": .10, "soft": 1, "eat": "lamp", "t": "박하 맛 발광버섯. 어둠이 환하게 보입니다"},
	"포자 주머니": {"m": "spore", "p": 48, "c": Color(.92, .55, .45), "gy": .06, "soft": 1, "t": "간질간질... 재채기가 나올 것 같습니다"},
	"별꽃": {"m": "star", "p": 80, "c": Color(.70, .62, 1), "gy": .19, "soft": 1, "t": "별빛을 모아 피는 꽃. 바닐라 향이 납니다"},
	"젤리 열매": {"m": "jelly", "p": 55, "c": Color(1, .55, .80), "gy": .10, "soft": 1, "eat": "float", "t": "말랑한 젤리 열매. 몸이 둥실 가벼워집니다"},
	"수정꽃": {"m": "crystal", "p": 120, "c": Color(.62, .85, 1), "gy": .07, "t": "건드리면 맑은 종소리가 납니다"},
	"서리꽃": {"m": "frost", "p": 70, "c": Color(.80, .94, 1), "gy": .03, "t": "손안에서도 녹지 않는 얼음 결정"},
	"사막장미": {"m": "rose", "p": 45, "c": Color(.95, .74, .52), "gy": 0.0, "up": .030, "r": .035, "t": "모래와 바람이 빚은 석고 결정"},
	"흑요석": {"m": "obsid", "p": 40, "c": Color(.55, .50, .62), "gy": 0.0, "up": .024, "r": .03, "t": "용암이 순식간에 식어 생긴 화산 유리"},
	"운석 조각": {"m": "meteor", "p": 60, "c": Color(.78, .60, .50), "gy": 0.0, "up": .024, "r": .034, "t": "45억 년 전 태양계의 재료일지도 모릅니다"},
	"토양 샘플": {"m": "vial", "p": 20, "c": Color(.72, .56, .40), "gy": 0.0, "r": .02, "t": "이 행성의 흙. 연구소에서 값을 쳐 줍니다"},
	"물": {"m": "vial", "p": 8, "c": Color(.45, .75, .95), "gy": 0.0, "r": .02, "t": "맑은 물. 요리와 향수에 씁니다"},
	"산성 용액": {"m": "vial", "p": 34, "c": Color(.70, .90, .25), "gy": 0.0, "r": .02, "t": "마시면 안 됩니다. 절대로"},
	"용암 시료": {"m": "vial", "p": 52, "c": Color(1, .42, .10), "gy": 0.0, "r": .02, "t": "특수 유리병 덕분에 손을 데지 않았습니다"},
	"수소": {"m": "vial", "p": 15, "c": Color(.75, .92, 1), "gy": 0.0, "r": .02, "t": "가스 행성의 구름에서 모은 수소. 점프 연료 재료입니다"},
	"딸기잼": {"m": "vial", "p": 120, "c": Color(.85, .08, .16), "gy": 0.0, "r": .02, "made": 1, "eat": "run", "t": "빵이 있었으면 좋았을 텐데. 발이 날아갈 것 같습니다"},
	"버섯 수프": {"m": "vial", "p": 160, "c": Color(.82, .62, .38), "gy": 0.0, "r": .02, "made": 1, "eat": "jump", "t": "속이 든든해집니다"},
	"은하 젤리": {"m": "vial", "p": 340, "c": Color(.90, .45, 1), "gy": 0.0, "r": .02, "made": 1, "eat": "float", "t": "입안에서 작은 은하가 터집니다"},
	"야광 물약": {"m": "vial", "p": 260, "c": Color(.30, 1, .80), "gy": 0.0, "r": .02, "made": 1, "eat": "lamp", "t": "밤이 낮처럼 보입니다"},
	"들꽃 향수": {"m": "vial", "p": 130, "c": Color(1, .80, .55), "gy": 0.0, "r": .02, "made": 1, "t": "들판 한가운데 서 있는 기분"},
	"별빛 향수": {"m": "vial", "p": 420, "c": Color(.62, .60, 1), "gy": 0.0, "r": .02, "made": 1, "t": "정거장 사람들이 줄을 서서 사는 향수"},
	"목각 고양이": {"m": "cat", "p": 170, "c": Color(.85, .62, .40), "gy": 0.0, "r": .045, "made": 1, "t": "흑요석 눈을 단 고양이. 야옹"}}
## 조합: [이름, 재료, 연료(0이면 물건)]
const CRAFT := [["바이오 연료", {"목재": 4, "나무열매": 1}, 30], ["외계 바이오 연료", {"외계 목질": 4}, 40], ["수소 연료", {"수소": 8}, 45], ["딸기잼", {"산딸기": 4}, 0], ["버섯 수프", {"갓버섯": 2, "약초": 1, "물": 1}, 0], ["은하 젤리", {"젤리 열매": 3, "산딸기": 1}, 0], ["야광 물약", {"발광버섯": 2, "물": 1}, 0], ["들꽃 향수", {"들꽃": 4, "물": 1}, 0], ["별빛 향수", {"별꽃": 2, "서리꽃": 1}, 0], ["목각 고양이", {"목재": 3, "흑요석": 1}, 0]]
static func col(k: String) -> Color: return ORE_COL[k] if ORE_COL.has(k) else (BIO[k].c if BIO.has(k) else Color(.8, .8, .8))
static func cost(k: String) -> int: return ORE_PRICE[k] if ORE_PRICE.has(k) else (int(BIO[k].p) if BIO.has(k) else 20)

static func syll(r: RandomNumberGenerator) -> String:
	var a := ["아", "카", "벨", "토", "라", "네", "시", "루", "엘", "오", "자", "미", "크", "하", "베", "노", "타", "이", "제", "모", "유", "페", "가", "솔"]
	var b := ["르", "리", "나", "로", "스", "디", "라", "온", "티", "바", "쿠", "레", "마", "세"]
	var c := ["스", "온", "아", "르", "움", "리스", "나", "투스", "라", "엔", "칸", "디아", "모스", "넬"]
	var s: String = a[r.randi() % a.size()]
	if r.randf() < 0.7: s += b[r.randi() % b.size()]
	return s + c[r.randi() % c.size()]

static func star_name(sd: int) -> String:
	var r := U.rng(sd); return syll(r) + (" %d" % r.randi_range(2, 999) if r.randf() < 0.5 else "")

static func system(star: Dictionary) -> Array[Body]:
	if star.id == "sol": return Sol.system()
	var sd: int = hash(star.id); var r := U.rng(sd); var out: Array[Body] = []
	var s := Body.new(); s.name = star.name; s.kind = star.kind; s.seed = sd & 0xffff
	var cls: int = star.cls; var lum := pow(10.0, 0.4 * (4.74 - float(star.absmag))); lum = clampf(lum, 1e-4, 3e5)
	s.temp = [35000, 18000, 8800, 6700, 5700, 4500, 3200, 12000][clampi(cls, 0, 7)]
	s.R = clampf(6.957e8 * sqrt(lum) * pow(5772.0 / s.temp, 2), 6.0e6, 6.0e11); s.spin = 2e6
	s.desc = "분광형 %s 별. 밝기는 태양의 %s배." % [["O", "B", "A", "F", "G", "K", "M", "백색왜성"][clampi(cls, 0, 7)], str(snappedf(lum, 0.0001 if lum < 0.1 else 0.1))]
	if s.kind == "bh": s.R = star.get("rs", 6.0e4); s.desc = star.get("desc", "빛조차 빠져나올 수 없는 시공간의 구멍. 사건의 지평선을 넘으면 다른 은하로 이어진다는 소문이 있다."); lum = 0.6
	if s.kind == "neutron": s.R = 1.2e4; s.temp = 600000; s.desc = star.get("desc", "도시만 한 크기에 태양보다 무거운 물질이 뭉친 별. 초당 수십 번 회전한다."); lum = 0.5
	out.append(s)
	var n := r.randi_range(2, 8) if s.kind == "star" else r.randi_range(1, 3)
	var hz := sqrt(lum); var au := maxf(maxf(0.18, hz * 0.25) * r.randf_range(0.8, 1.5), s.R / U.AU * 3.5)
	if s.kind == "bh": au = maxf(0.05, s.R / U.AU * 30.0)
	for i in n:
		var b := _planet(r, s, au, hz, i, star); out.append(b)
		var nm := 0
		if b.is_gas(): nm = r.randi_range(1, 4)
		elif r.randf() < 0.45: nm = r.randi_range(1, 2)
		var ma := b.R * r.randf_range(5.0, 9.0) + (b.ring.y * b.R if b.ring.y > 0 else 0.0)
		for j in nm:
			out.append(_moon(r, b, ma, j)); ma *= r.randf_range(1.5, 2.1)
		au *= r.randf_range(1.45, 2.2)
	_stations(r, out)
	for i in out.size(): out[i].id = i
	return out

static func _stations(r: RandomNumberGenerator, out: Array[Body]) -> void:
	var c: Array = out.filter(func(b: Body) -> bool: return b.parent != null and b.parent.is_star())
	if c.is_empty(): return
	var n := 1 + (1 if r.randf() < 0.3 else 0)
	for i in mini(n, c.size()):
		var p: Body = c[r.randi() % c.size()]; c.erase(p); out.append(station(p, syll(r) + " 정거장", r.randi()))

static func station(p: Body, nm: String, sd: int, alt := 1.6) -> Body:
	var b := Body.new(); b.kind = "station"; b.name = nm; b.parent = p; b.R = 260.0; b.a = p.R * alt + (p.R * p.ring.y if p.ring.y > 0 else 0.0); b.seed = sd & 0xffff
	b.period = TAU * sqrt(pow(b.a, 3) / maxf(p.g * p.R * p.R, 1.0)); b.inc = 0.2; b.m0 = U.hf(sd) * TAU; b.g = 0; b.desc = "연료 보급, 거래, 의뢰, 함선 개조가 가능하다."; return b

static func _planet(r: RandomNumberGenerator, s: Body, au: float, hz: float, i: int, star: Dictionary) -> Body:
	var b := Body.new(); b.parent = s; b.seed = r.randi() & 0xffff; b.a = au * U.AU; b.e = r.randf() * 0.08; b.inc = r.randfn(0, 0.04); b.node = r.randf() * TAU; b.peri = r.randf() * TAU; b.m0 = r.randf() * TAU
	b.period = 3.156e7 * sqrt(pow(au, 3)); b.spin = r.randf_range(0.4, 2.6) * 86400.0 * (-1 if r.randf() < 0.1 else 1); b.tilt = absf(r.randfn(0, 0.35))
	b.name = "%s %s" % [star.name.split(" (")[0], ["b", "c", "d", "e", "f", "g", "h", "i", "j"][mini(i, 8)]]
	var q := au / maxf(hz, 0.01); b.temp = 278.0 / sqrt(maxf(q, 0.02)); var x := r.randf(); var k := "rock"
	if q < 0.35: k = "lava" if x < 0.55 else "rock"
	elif q < 0.75: k = "desert" if x < 0.4 else "toxic" if x < 0.55 else "rock" if x < 0.75 else "crystal" if x < 0.85 else "gas"
	elif q < 1.7: k = "terra" if x < 0.45 else "toxic" if x < 0.65 else "desert" if x < 0.8 else "crystal" if x < 0.9 else "gas"
	elif q < 4.0: k = "gas" if x < 0.45 else "ice" if x < 0.65 else "desert" if x < 0.8 else "crystal" if x < 0.88 else "rock"
	else: k = "icegiant" if x < 0.4 else "gas" if x < 0.6 else "ice" if x < 0.9 else "crystal"
	b.kind = k; style(b, r)
	if b.is_gas():
		b.R = r.randf_range(4.0e7, 9.5e7) if k == "gas" else r.randf_range(1.8e7, 3.2e7); b.g = r.randf_range(9, 27)
		if r.randf() < 0.45: b.ring = Vector2(r.randf_range(1.25, 1.6), r.randf_range(1.9, 2.7))
	else:
		b.R = r.randf_range(2.6e6, 9.5e6); b.g = 9.8 * pow(b.R / 6.371e6, 1.1) * r.randf_range(0.8, 1.2)
		if r.randf() < 0.07: b.ring = Vector2(r.randf_range(1.5, 1.8), r.randf_range(2.1, 2.6))
	return b

static func _moon(r: RandomNumberGenerator, p: Body, ma: float, j: int) -> Body:
	var b := Body.new(); b.parent = p; b.seed = r.randi() & 0xffff; b.a = ma; b.e = r.randf() * 0.02; b.inc = r.randfn(0, 0.08) + p.tilt * 0.3; b.node = p.node; b.m0 = r.randf() * TAU
	b.period = TAU * sqrt(pow(ma, 3) / (p.g * p.R * p.R)); b.spin = b.period; b.R = r.randf_range(3.0e5, 2.4e6); b.g = 9.8 * pow(b.R / 6.371e6, 1.0) * r.randf_range(0.6, 1.0)
	b.temp = p.temp; b.name = "%s-%s" % [p.name, ["I", "II", "III", "IV", "V"][mini(j, 4)]]
	var x := r.randf(); b.kind = ("lava" if x < 0.1 else "rock" if x < 0.5 else "ice" if x < 0.8 else "crystal" if x < 0.88 else "terra" if x < 0.95 and p.temp > 220 and p.temp < 340 else "rock"); style(b, r)
	if b.kind != "terra": b.atm *= 0.25
	return b

static func hsv(r: RandomNumberGenerator, h0: float, h1: float, s0: float, s1: float, v0: float, v1: float) -> Color:
	return Color.from_hsv(fposmod(r.randf_range(h0, h1), 1.0), r.randf_range(s0, s1), r.randf_range(v0, v1))

static func style(b: Body, r: RandomNumberGenerator) -> void:
	b.ores = ["철", "니켈"]
	match b.kind:
		"rock": 
			var h := r.randf(); b.pal = [hsv(r, h, h, .05, .2, .2, .3), hsv(r, h, h + .05, .05, .25, .3, .42), hsv(r, h, h + .08, .05, .3, .45, .6), hsv(r, h, h, .0, .15, .65, .8)]
			b.crater = r.randf_range(.5, 1.0); b.atm = 0.0 if r.randf() < .7 else .15; b.atm_name = "거의 없음"; b.atm_col = Color(.7, .7, .8); b.ores += ["티타늄", "코발트", "백금", "헬륨-3"]
		"desert":
			b.pal = [hsv(r, .02, .09, .5, .75, .25, .4), hsv(r, .03, .1, .45, .7, .5, .65), hsv(r, .06, .12, .35, .6, .65, .8), hsv(r, .08, .13, .15, .35, .8, .92)]
			b.crater = r.randf_range(0, .35); b.atm = r.randf_range(.25, .6); b.cloud = r.randf() * .15; b.ice = r.randf() * .25; b.atm_col = hsv(r, .04, .1, .4, .6, .8, .95); b.atm_name = "이산화탄소"; b.ores += ["금", "코발트", "루비"]
		"terra":
			b.pal = [hsv(r, .52, .62, .7, .9, .25, .4), hsv(r, .2, .36, .45, .7, .22, .38), hsv(r, .22, .33, .35, .6, .3, .45), Color(.55, .5, .46)]
			b.sea = r.randf_range(.42, .56); b.cloud = r.randf_range(.35, .75); b.ice = r.randf_range(.1, .45); b.crater = 0; b.atm = 1.0; b.atm_col = hsv(r, .54, .62, .5, .7, .95, 1.0); b.atm_name = "질소 + 산소"; b.life = 2; b.ores += ["금", "리튬", "루비"]; b.temp = r.randf_range(268, 305)
		"toxic":
			var h := r.randf(); b.pal = [hsv(r, h + .4, h + .6, .6, .85, .25, .45), hsv(r, h, h + .1, .5, .8, .25, .4), hsv(r, h + .1, h + .25, .5, .75, .35, .55), hsv(r, h + .5, h + .6, .4, .7, .6, .8)]
			b.sea = r.randf_range(.35, .52); b.cloud = r.randf_range(.3, .8); b.crater = 0; b.atm = 1.1; b.atm_col = hsv(r, h + .3, h + .6, .4, .7, .85, 1.0); b.atm_name = "메탄 + 암모니아"; b.life = 2; b.ores += ["리튬", "수정", "고대 합금"]
		"ice":
			b.pal = [hsv(r, .5, .6, .3, .55, .45, .6), hsv(r, .52, .6, .1, .3, .7, .82), hsv(r, .52, .6, .03, .12, .85, .95), Color(.96, .98, 1)]
			b.crater = r.randf_range(.05, .5); b.atm = r.randf_range(0, .4); b.atm_col = Color(.65, .82, 1); b.atm_name = "희박한 질소"; b.ice = .6; b.ores += ["헬륨-3", "수정", "백금"]
		"lava":
			b.pal = [Color(1, .3, .05), hsv(r, .0, .06, .1, .3, .08, .14), hsv(r, .0, .05, .1, .35, .14, .22), hsv(r, .02, .08, .1, .3, .25, .35)]
			b.sea = r.randf_range(.36, .5); b.crater = r.randf() * .4; b.atm = r.randf_range(.3, .7); b.atm_col = Color(1, .4, .2); b.atm_name = "이산화황"; b.temp = r.randf_range(900, 1700); b.ores += ["티타늄", "루비", "금", "다크매터 결정"]
		"crystal":
			var h := r.randf(); b.pal = [hsv(r, h, h + .05, .5, .8, .25, .4), hsv(r, h, h + .1, .3, .6, .3, .45), hsv(r, h + .1, h + .2, .3, .6, .5, .7), hsv(r, h + .4, h + .5, .3, .6, .8, 1)]
			b.crater = .15; b.atm = r.randf_range(.2, .7); b.atm_col = hsv(r, h + .3, h + .6, .4, .6, .9, 1); b.atm_name = "아르곤 + 네온"; b.ores = ["수정", "루비", "다크매터 결정", "고대 합금"]
		"gas":
			var h := r.randf_range(-.02, .14) if r.randf() < .6 else r.randf(); b.pal = [hsv(r, h, h + .04, .25, .6, .45, .65), hsv(r, h, h + .08, .1, .35, .8, .95), hsv(r, h - .04, h + .1, .4, .7, .5, .8), hsv(r, h - .06, h, .5, .8, .6, .85)]
			b.crater = 0; b.atm = .75; b.atm_col = b.pal[1]; b.atm_name = "수소 + 헬륨"; b.ores = ["헬륨-3"]
		"icegiant":
			var h := r.randf_range(.48, .66); b.pal = [hsv(r, h, h + .04, .5, .75, .5, .7), hsv(r, h, h + .04, .3, .5, .75, .95), hsv(r, h - .05, h, .4, .6, .7, .9), Color(.9, .95, 1)]
			b.crater = 0; b.atm = .8; b.atm_col = b.pal[1]; b.atm_name = "수소 + 헬륨 + 메탄"; b.ores = ["헬륨-3"]
