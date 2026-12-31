class_name Sol
## 실제 태양계: JPL 근사 궤도요소(J2000)와 실측 물리량
static func _p(s: Body, nm: String, kd: String, el: Array, R: float, day_h: float, tilt: float, g: float, temp: float, atm: float, ac: Color, an: String, tex: String, desc: String) -> Body:
	var b := Body.new(); b.parent = s; b.name = nm; b.kind = kd; b.a = el[0] * U.AU; b.e = el[1]; b.inc = deg_to_rad(el[2]); b.node = deg_to_rad(el[5]); b.peri = deg_to_rad(el[4] - el[5]); b.m0 = deg_to_rad(el[3] - el[4])
	b.period = 360.0 / el[6] * 36525.0 * 86400.0; b.R = R * 1e3; b.spin = day_h * 3600.0; b.tilt = deg_to_rad(tilt); b.g = g; b.temp = temp; b.atm = atm; b.atm_col = ac; b.atm_name = an; b.desc = desc; b.crater = 0.8
	b.seed = hash(nm) & 0xffff
	if tex: b.tex = tex; b.macro = tex
	return b

static func _m(p: Body, nm: String, kd: String, a_km: float, days: float, R: float, g: float, temp: float, pal: Array, desc: String) -> Body:
	var b := Body.new(); b.parent = p; b.name = nm; b.kind = kd; b.a = a_km * 1e3; b.period = absf(days) * 86400.0; b.spin = b.period; b.R = R * 1e3; b.g = g; b.temp = temp; b.pal = pal; b.desc = desc; b.crater = 0.7
	b.inc = p.tilt; b.node = p.node + PI * 0.5; b.m0 = U.hf(hash(nm)) * TAU; b.seed = hash(nm) & 0xffff; b.ores = ["철", "니켈", "티타늄", "헬륨-3"]; return b

static func system() -> Array[Body]:
	var o: Array[Body] = []
	var s := Body.new(); s.name = "태양"; s.kind = "star"; s.R = 6.957e8; s.temp = 5772; s.spin = 2.19e6; s.desc = "태양계 질량의 99.86%. 중심에서는 매초 수소 6억 톤이 헬륨으로 바뀐다."; o.append(s)
	var me := _p(s, "수성", "rock", [.38709927, .20563593, 7.00497902, 252.2503235, 77.45779628, 48.33076593, 149472.67411175], 2439.7, 1407.6, .03, 3.7, 440, 0, Color.WHITE, "없음", "mercury", "태양에 가장 가까운 행성. 낮은 430도, 밤은 영하 180도까지 떨어진다."); me.ores = ["철", "니켈", "티타늄", "백금"]; o.append(me)
	var ve := _p(s, "금성", "desert", [.72333566, .00677672, 3.39467605, 181.9790995, 131.60246718, 76.67984255, 58517.81538729], 6051.8, -5832.5, 2.6, 8.87, 737, 1.2, Color(1, .82, .5), "이산화탄소 92기압", "venus", "두꺼운 구름 아래 납도 녹는 지옥. 황산 비가 내리다 땅에 닿기 전에 증발한다."); ve.macro = "venus_surface"; ve.crater = .1; ve.ores = ["철", "티타늄", "루비"]; o.append(ve)
	var ea := _p(s, "지구", "terra", [1.00000261, .01671123, 0.0, 100.46457166, 102.93768193, 0, 35999.37244981], 6371.0, 23.9345, 23.44, 9.81, 288, 1.0, Color(.35, .58, 1), "질소 78% + 산소 21%", "earth", "우리가 아는 한 유일하게 생명이 사는 곳. 창백한 푸른 점."); ea.sea = .35; ea.life = 2; ea.crater = 0; ea.cloud = .5; ea.node = PI * 0.5; ea.peri = deg_to_rad(102.93768193 - 90.0); ea.ores = ["철", "금", "리튬"]; o.append(ea)
	var mo := _m(ea, "달", "rock", 384399, 27.3217, 1737.4, 1.62, 250, [], "인류가 발을 디딘 유일한 다른 천체. 고요의 바다에 아폴로 11호의 흔적이 남아 있다."); mo.tex = "moon"; mo.macro = "moon"; mo.e = .0549; mo.inc = deg_to_rad(5.145); mo.node = deg_to_rad(125.044); mo.peri = deg_to_rad(318.308); mo.poi = "apollo"; mo.atm_name = "없음"; mo.m0 = 2.3555; o.append(mo)
	var iss := Gen.station(ea, "국제우주정거장 ISS", 11, 1.0635); iss.R = 60; iss.poi = "iss"; iss.inc = deg_to_rad(51.6); iss.desc = "2000년부터 사람이 살고 있는 축구장 크기의 연구소. 하루에 지구를 16바퀴 돈다."; o.append(iss)
	o.append(Gen.station(ea, "가온 정거장", 12, 3.2))
	var ma := _p(s, "화성", "desert", [1.52371034, .0933941, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 19140.30268499], 3389.5, 24.6229, 25.19, 3.71, 210, .35, Color(.85, .58, .42), "이산화탄소 0.006기압", "mars", "붉은 산화철의 행성. 태양계에서 가장 높은 올림푸스산(22km)이 있다. 해질녘은 푸르다."); ma.crater = .35; ma.poi = "rover"; ma.ores = ["철", "니켈", "금", "루비"]; o.append(ma)
	o.append(_m(ma, "포보스", "rock", 9376, .31891, 11.3, .0057, 233, [Color(.2, .17, .15), Color(.3, .26, .23), Color(.36, .31, .27), Color(.45, .4, .36)], "해마다 화성에 2cm씩 가까워져 언젠가 부서져 고리가 될 위성."))
	o.append(_m(ma, "데이모스", "rock", 23463, 1.263, 6.2, .003, 233, [Color(.3, .26, .22), Color(.38, .33, .28), Color(.45, .4, .34), Color(.52, .47, .41)], "점프만 잘해도 탈출할 수 있을 만큼 작은 위성."))
	o.append(Gen.station(ma, "올림푸스 정거장", 13, 1.8))
	var ce := _p(s, "세레스", "rock", [2.7675, .0758, 10.593, 95.99 + 153.9, 153.9, 80.305, 7820.0], 469.7, 9.07, 4, .28, 168, 0, Color.WHITE, "없음", "", "소행성대의 왜행성. 밝은 소금 평원이 빛난다."); ce.pal = [Color(.25, .25, .25), Color(.33, .32, .31), Color(.42, .41, .4), Color(.85, .85, .85)]; ce.ores = ["철", "니켈", "백금", "금"]; o.append(ce)
	var ju := _p(s, "목성", "gas", [5.202887, .04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, 3034.74612775], 69911, 9.925, 3.13, 24.79, 165, .6, Color(.9, .78, .62), "수소 + 헬륨", "jupiter", "태양계 최대 행성. 대적점은 지구보다 큰 폭풍으로 최소 190년째 불고 있다."); ju.ores = ["헬륨-3"]; o.append(ju)
	var io := _m(ju, "이오", "lava", 421700, 1.769, 1821.6, 1.796, 130, [Color(.25, .12, .05), Color(.85, .75, .35), Color(.9, .85, .6), Color(.8, .45, .15)], "화산이 400개가 넘는 태양계에서 가장 뜨거운 위성."); io.poi = "io"; io.atm = .08; io.atm_col = Color(.6, .7, 1); io.atm_name = "희박한 이산화황"; io.ores = ["철", "루비", "다크매터 결정"]; o.append(io)
	var eu := _m(ju, "유로파", "ice", 671034, 3.551, 1560.8, 1.314, 102, [Color(.5, .3, .2), Color(.8, .76, .7), Color(.9, .9, .88), Color(.97, .97, 1)], "얼음 껍질 아래 지구보다 많은 물의 바다가 있다. 외계 생명 탐사의 1순위."); eu.crater = 0; eu.poi = "europa"; eu.ores = ["수정", "헬륨-3"]; o.append(eu)
	o.append(_m(ju, "가니메데", "rock", 1070412, 7.155, 2634.1, 1.428, 110, [Color(.28, .25, .22), Color(.42, .39, .35), Color(.58, .55, .5), Color(.8, .8, .8)], "수성보다 큰 태양계 최대의 위성. 스스로 자기장을 만든다."))
	o.append(_m(ju, "칼리스토", "rock", 1882709, 16.689, 2410.3, 1.235, 134, [Color(.16, .14, .12), Color(.25, .22, .2), Color(.34, .31, .28), Color(.75, .75, .75)], "40억 년 동안 거의 변하지 않은, 크레이터로 가득한 표면."))
	var sa := _p(s, "토성", "gas", [9.53667594, .05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, 1222.49362201], 58232, 10.656, 26.73, 10.44, 134, .6, Color(.95, .85, .62), "수소 + 헬륨", "saturn", "물에 뜰 만큼 가벼운 행성. 고리의 두께는 고작 10m 안팎이다."); sa.ring = Vector2(1.239, 2.27); sa.ring_tex = "saturn_ring"; sa.ores = ["헬륨-3"]; o.append(sa)
	var en := _m(sa, "엔셀라두스", "ice", 237948, 1.37, 252.1, .113, 75, [Color(.6, .75, .85), Color(.88, .93, .97), Color(.95, .97, 1), Color(1, 1, 1)], "남극에서 바닷물 간헐천을 우주로 뿜는다. 그 물이 토성의 E고리가 된다."); en.crater = .2; en.ores = ["수정", "헬륨-3"]; o.append(en)
	var ti := _m(sa, "타이탄", "desert", 1221870, 15.945, 2574.7, 1.352, 94, [Color(.1, .07, .04), Color(.45, .3, .14), Color(.6, .42, .2), Color(.7, .55, .3)], "지구보다 짙은 대기와 메탄 호수가 있는 위성. 날개만 달면 사람도 날 수 있다."); ti.atm = 1.3; ti.atm_col = Color(1, .66, .25); ti.atm_name = "질소 1.45기압"; ti.crater = 0; ti.sea = .34; ti.ores = ["리튬", "헬륨-3", "코발트"]; o.append(ti)
	o.append(Gen.station(sa, "카시니 정거장", 14, .55))
	var ur := _p(s, "천왕성", "icegiant", [19.18916464, .04725744, .77263783, 313.23810451, 170.9542763, 74.01692503, 428.48202785], 25362, -17.24, 97.77, 8.69, 76, .7, Color(.65, .9, .95), "수소 + 헬륨 + 메탄", "uranus", "옆으로 누워 구르는 행성. 극지방은 42년 낮과 42년 밤을 겪는다."); ur.ring = Vector2(1.6, 2.0); ur.ores = ["헬륨-3"]; o.append(ur)
	var ne := _p(s, "해왕성", "icegiant", [30.06992276, .00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 218.45945325], 24622, 16.11, 28.32, 11.15, 72, .8, Color(.35, .5, 1), "수소 + 헬륨 + 메탄", "neptune", "시속 2,100km의 태양계 최고속 바람이 분다. 수학으로 먼저 발견된 행성."); ne.ores = ["헬륨-3"]; o.append(ne)
	var tr := _m(ne, "트리톤", "ice", 354759, 5.877, 1353.4, .779, 38, [Color(.55, .5, .5), Color(.75, .68, .66), Color(.86, .8, .78), Color(.95, .93, .93)], "거꾸로 도는 위성. 카이퍼 벨트에서 붙잡혀 왔고, 질소 간헐천이 솟는다."); tr.crater = .1; tr.ores = ["수정", "헬륨-3", "백금"]; o.append(tr)
	var pl := _p(s, "명왕성", "ice", [39.48211675, .2488273, 17.14001206, 238.92903833, 224.06891629, 110.30393684, 145.20780515], 1188.3, -153.29, 119.6, .62, 44, .12, Color(.5, .65, 1), "희박한 질소", "", "하트 모양 질소 빙원을 가진 왜행성. 뉴허라이즌스가 9년 반을 날아가 만났다."); pl.pal = [Color(.3, .16, .1), Color(.62, .48, .38), Color(.82, .74, .66), Color(.95, .92, .88)]; pl.crater = .2; pl.ores = ["수정", "헬륨-3", "다크매터 결정"]; o.append(pl)
	o.append(_m(pl, "카론", "rock", 19591, 6.387, 606, .288, 53, [Color(.35, .2, .17), Color(.4, .38, .37), Color(.5, .48, .47), Color(.6, .58, .57)], "명왕성과 서로 마주 보며 도는 쌍둥이 같은 위성."))
	for i in o.size(): o[i].id = i
	return o
