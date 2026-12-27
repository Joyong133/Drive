extends Control
## 지도 메뉴와 승강기 단추판. 그리면서 누를 자리(hits)를 함께 만든다.
const C_BG := Color(.055, .075, .115, .97); const C_CARD := Color(.115, .15, .215); const C_HOT := Color(.18, .26, .40); const C_ON := Color(.10, .45, .90); const C_T := Color(.95, .97, 1.); const C_D := Color(.66, .73, .84); const MP := Vector2(30, 96)
var mode := "menu"; var fb: FontFile; var fr: FontFile; var map: Texture2D; var N: Dictionary; var I; var opt := {}; var dirty := Callable(); var acted := Callable()
var tab := 0; var page := 0; var hot := -1; var hits := []; var pos := Vector2.ZERO; var yaw := 0.; var b := ""; var k := 0; var lst := []; var poly := {}; var byid := {}; var cabs = null; var hotb := ""
const SPOTS := [["정문", "부산대학로 끝, 캠퍼스 들어가는 길", "gate"], ["시계탑", "넉넉한터 옆에 새로 세운 탑", "clock"], ["넉넉한터", "축제가 열리는 넓은 광장", "plaza"], ["지하주차장", "넉넉한터 밑, 걸어 들어갈 수 있는 곳", "park"], ["무지개문", "김중업이 설계한 1957년 옛 정문", "arch"], ["웅비의 탑", "옛 정문 위 언덕의 흰 탑", "tower"], ["인문관", "휘어진 유리벽의 옛 본관", 2050], ["새벽벌도서관", "언덕 위의 큰 도서관", 31], ["중앙도서관", "서가와 열람실", 9510], ["10.16기념관", "부마민주항쟁을 기리는 공연장", 1999], ["콰이강의 다리", "미리내골을 건너는 다리", "bridge"], ["민주언덕", "이름돌이 선 둥근 잔디 언덕", "hill"], ["예원정", "도서관 뒤 숲속 돌 정원", "yew"], ["대운동장", "산 아래 트랙과 운동장", "field"], ["경암체육관", "실내 체육관", 2172], ["박물관", "유물 전시실", 1934], ["선박예인수조", "100 m 길이의 배 실험 수조", 2008]]
const ROWS := [["이동", "smooth", [["걷기", true], ["순간이동", false]]], ["걷는 속도", "speed", [["천천히", 0], ["보통", 1], ["빠르게", 2]]], ["돌기", "turn", [["30도씩", 0], ["부드럽게", 1]]], ["멀미 줄이기", "vig", [["켬", true], ["끔", false]]], ["앉아서 하기", "seat", [["켬", true], ["끔", false]]], ["소리", "vol", [["끔", 0.], ["작게", .45], ["크게", 1.]]], ["화면 품질", "q", [["자동", 0], ["높음", 1], ["낮음", 2]]]]
const HELP := [["왼쪽 스틱", "걷기. 누른 채 밀면 달리기"], ["오른쪽 스틱 ← →", "몸 돌리기"], ["오른쪽 스틱 ↑", "가리킨 곳으로 순간이동"], ["A 또는 X", "이 지도 열고 닫기"], ["트리거", "고르기"], ["문", "다가가면 저절로 열려요"], ["승강기", "문 앞에 서면 오고, 타서 층을 눌러요"], ["실제로 걷기", "방 안에서 걸은 만큼 움직여요"]]
func setup(n: Dictionary, i):
	N = n; I = i; var d: Dictionary = load("res://gen/ui.res").d; fb = FontFile.new(); fb.data = d.fb; fr = FontFile.new(); fr.data = d.fr; var im := Image.new(); im.load_webp_from_buffer(d.map); map = ImageTexture.create_from_image(im)
	for p in N.places:
		byid[str(int(p.id))] = p
		if p.name != "": lst.append(p)
	lst.sort_custom(func(x, y): return x.name.naturalnocasecmp_to(y.name) < 0)
	for q in I.bld: poly[q] = I.bld[q].wings.map(func(w): return PackedVector2Array(w.map(func(v): return m2p(Vector2(v[0], v[1])))))
func m2p(v: Vector2) -> Vector2: return MP + Vector2(v.x - float(N.x0), float(N.y0) + 1000. - v.y)
func redo(): queue_redraw(); if dirty.is_valid(): dirty.call()
func fname(f: int) -> String: return "%d층" % (f + 1) if f >= 0 else "지하 %d층" % -f
func box(r: Rect2, c: Color, rad := 14): var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(rad); s.anti_aliasing = true; draw_style_box(s, r)
func txt(p: Vector2, s: String, z := 28, c := C_T, bold := false, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.): draw_string(fb if bold else fr, p, s, al, w, z, c)
func btn(r: Rect2, s: String, a: String, v = null, on := false, z := 28, al := HORIZONTAL_ALIGNMENT_CENTER):
	var i := hits.size(); hits.append([r, a, v]); box(r, C_ON if on else C_HOT if hot == i else C_CARD)
	txt(Vector2(r.position.x + (0. if al == HORIZONTAL_ALIGNMENT_CENTER else 22.), r.position.y + r.size.y * .5 + z * .36), s, z, C_T, on or hot == i, al, r.size.x if al == HORIZONTAL_ALIGNMENT_CENTER else r.size.x - 30.)
func _draw():
	if fb == null: return
	hits = []; box(Rect2(Vector2.ZERO, size), C_BG, 34)
	if mode == "lift": lift()
	else: menu()
func menu():
	txt(Vector2(36, 64), "부산대학교 장전캠퍼스", 40, C_T, true); txt(Vector2(0, 62), "건물을 가리키고 트리거를 누르면 그 앞으로 가요", 24, C_D, false, HORIZONTAL_ALIGNMENT_RIGHT, 1150.); draw_texture(map, MP)
	for id in poly:                                 # 지도 위 건물
		if id != hotb and id != b: continue
		for q in poly[id]: draw_colored_polygon(q, Color(1., .72, .16) if id == hotb else Color(.2, .62, 1.))
	var me := m2p(pos)
	if Rect2(MP, Vector2(1120, 1000)).has_point(me):
		var f := Vector2(-sin(yaw), -cos(yaw)); draw_circle(me, 15, Color(1, 1, 1)); draw_circle(me, 11, Color(.93, .15, .2)); draw_colored_polygon(PackedVector2Array([me + f * 32, me + f.orthogonal() * 10 + f * 12, me - f.orthogonal() * 10 + f * 12]), Color(.93, .15, .2))
	if hotb != "" and byid.has(hotb):
		var p = byid[hotb]; var s: String = p.name if p.name != "" else "이름 미상 건물"; var c := m2p(Vector2(p.cx, p.cy)); var tw := fb.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x + 36; var r := Rect2(clampf(c.x - tw / 2, MP.x + 4, MP.x + 1116 - tw), c.y - 74 if c.y > MP.y + 100 else c.y + 30, tw, 50); box(r, Color(.03, .04, .07, .94), 12); txt(r.position + Vector2(18, 35), s, 28, C_T, true)
	var x := 1180.
	for i in 4: btn(Rect2(x + i * 149, 96, 140, 62), ["건물", "명소", "설정", "도움말"][i], "tab", i, tab == i)
	match tab:
		0:
			var n := 12; var np := ceili(lst.size() / float(n)); page = clampi(page, 0, np - 1)
			for i in range(page * n, mini(lst.size(), page * n + n)):
				var p = lst[i]; var r := Rect2(x, 176 + (i - page * n) * 63, 587, 56); btn(r, p.name, "go", str(int(p.id)), false, 27, HORIZONTAL_ALIGNMENT_LEFT); txt(r.position + Vector2(0, 38), "%d개 층" % int(p.nf), 22, C_D, false, HORIZONTAL_ALIGNMENT_RIGHT, 565.)
			btn(Rect2(x, 936, 180, 56), "이전", "page", page - 1); txt(Vector2(x, 973), "%d / %d" % [page + 1, np], 26, C_D, false, HORIZONTAL_ALIGNMENT_CENTER, 587.); btn(Rect2(x + 407, 936, 180, 56), "다음", "page", page + 1)
		1:
			for i in SPOTS.size():
				var r := Rect2(x, 174 + i * 49, 587, 44); btn(r, "", "spot", SPOTS[i][2]); txt(r.position + Vector2(18, 31), SPOTS[i][0], 25, C_T, true); txt(r.position + Vector2(0, 30), SPOTS[i][1], 19, C_D, false, HORIZONTAL_ALIGNMENT_RIGHT, 571.)
		2:
			for i in ROWS.size():
				var y := 184. + i * 108.; txt(Vector2(x + 4, y + 26), ROWS[i][0], 25, C_D); var O: Array = ROWS[i][2]; var bw := (587. - (O.size() - 1) * 10.) / O.size()
				for j in O.size(): btn(Rect2(x + j * (bw + 10), y + 38, bw, 56), O[j][0], "opt", [ROWS[i][1], O[j][1]], opt.get(ROWS[i][1]) == O[j][1], 26)
		3:
			for i in HELP.size():
				var y := 214. + i * 78.; txt(Vector2(x + 4, y), HELP[i][0], 27, C_T, true); txt(Vector2(x + 4, y + 33), HELP[i][1], 24, C_D)
			for i in 4: txt(Vector2(x + 4, 868 + i * 29), ["지도 © OpenStreetMap 기여자(ODbL), Overture Maps", "지형 Copernicus DEM · 질감 Poly Haven(CC0)", "글꼴 나눔스퀘어라운드(네이버, OFL)", "실내 구조와 일부 외관은 추정해서 만들었어요"][i], 19, Color(.5, .57, .68))
	var s := "지금은 바깥이에요"
	if b != "": s = "%s %s" % [byid[b].name if byid.has(b) and byid[b].name != "" else "건물 안", fname(k)]
	txt(Vector2(x + 4, 1056), s, 27, C_T, true, HORIZONTAL_ALIGNMENT_LEFT, 360. if b != "" else 580.)
	if b != "": btn(Rect2(x + 377, 1014, 210, 66), "밖으로", "out")
func lift():                                      # 승강기 조작반: 표시창, 층 단추, 열림·닫힘, 비상벨
	var ks: Array = cabs.ks if cabs != null else []; var X := size.x; var mv: bool = cabs != null and cabs.st in ["close", "move"]
	draw_rect(Rect2(Vector2.ZERO, size), Color(.70, .715, .73)); var rg := RandomNumberGenerator.new(); rg.seed = 7
	for i in 150: var x := rg.randf() * X; draw_line(Vector2(x, 0), Vector2(x, size.y), Color(1, 1, 1, rg.randf() * .10) if i % 2 else Color(.2, .22, .26, rg.randf() * .10), 1. + rg.randf() * 2.)
	box(Rect2(34, 40, X - 68, 236), Color(.045, .047, .055), 14); box(Rect2(42, 48, X - 84, 220), Color(.015, .012, .014), 10)
	var red := Color(1., .23, .10); txt(Vector2(112, 212), ("%d" % (k + 1)) if k >= 0 else "B%d" % -k, 164, red, true, HORIZONTAL_ALIGNMENT_CENTER, X - 150.)
	if mv: var u: float = 1. if cabs.to > k else -1.; for q in 2: var o := Vector2(94, 158 - u * (q * 44. - 22.)); draw_colored_polygon(PackedVector2Array([o + Vector2(0, -26 * u), o + Vector2(32, 14 * u), o + Vector2(-32, 14 * u)]), Color(red, 1. - q * .45))
	txt(Vector2(0, 322), "승객용 15인승 1,000 kg", 23, Color(.17, .18, .21), true, HORIZONTAL_ALIGNMENT_CENTER, X)
	var n := ks.size(); var c := 1 if n <= 6 else 2 if n <= 14 else 3; var rows := ceili(n / float(c)); var ph := minf(132., 860. / rows); var rr := minf(50., ph * .42)
	for i in n:
		var j := n - 1 - i; var f: int = ks[j]; var r := rows - 1 - j / c; var cx := X * .5 + ((j % c) - (c - 1) * .5) * (136. if c == 2 else 118.); var o := Vector2(cx, 356. + (860. - rows * ph) * .5 + (r + .5) * ph)
		key(o, rr, ("%d" % (f + 1)) if f >= 0 else "B%d" % -f, "floor", f, mv and cabs.to == f)
	draw_line(Vector2(50, 1240), Vector2(X - 50, 1240), Color(.42, .44, .47), 2.)
	key(Vector2(X * .5 - 74, 1318), 50, "", "door", true, false); key(Vector2(X * .5 + 74, 1318), 50, "", "door", false, false)
	for q in 2:
		var o := Vector2(X * .5 - 74 + q * 148, 1318); var ink := Color(.14, .15, .18); draw_rect(Rect2(o.x - 2, o.y - 22, 4, 44), ink)
		for s in [-1., 1.]: var a := 28. if q == 0 else 9.; var z := 9. if q == 0 else 28.; draw_colored_polygon(PackedVector2Array([o + Vector2(s * a, 0), o + Vector2(s * z, -15), o + Vector2(s * z, 15)]), ink)
	txt(Vector2(X * .5 - 134, 1404), "열림", 24, Color(.17, .18, .21), true, HORIZONTAL_ALIGNMENT_CENTER, 120.); txt(Vector2(X * .5 + 14, 1404), "닫힘", 24, Color(.17, .18, .21), true, HORIZONTAL_ALIGNMENT_CENTER, 120.)
	var e := Vector2(X * .5 - 74, 1492); key(e, 44, "", "bell", 0, false, Color(.98, .80, .16)); var bk := Color(.16, .14, .08); draw_circle(e + Vector2(0, -4), 15, bk); draw_rect(Rect2(e.x - 15, e.y - 4, 30, 16), bk); draw_rect(Rect2(e.x - 21, e.y + 11, 42, 5), bk); draw_circle(e + Vector2(0, 20), 5, bk)
	for i in 6: for j in 6: draw_circle(Vector2(X * .5 + 34 + i * 16, 1452 + j * 16), 4.2, Color(.10, .11, .13))
	txt(Vector2(X * .5 - 134, 1572), "비상벨", 23, Color(.17, .18, .21), true, HORIZONTAL_ALIGNMENT_CENTER, 120.); txt(Vector2(X * .5 + 14, 1572), "인터폰", 23, Color(.17, .18, .21), true, HORIZONTAL_ALIGNMENT_CENTER, 120.)
func key(o: Vector2, r: float, s: String, a: String, v, lit: bool, face := Color(.95, .95, .93)):      # 둥근 단추
	var i := hits.size(); hits.append([Rect2(o - Vector2(r, r) * 1.12, Vector2(r, r) * 2.24), a, v]); var h := hot == i; draw_circle(o + Vector2(0, 3), r * 1.10, Color(.30, .32, .35), true, -1., true); draw_circle(o, r * 1.08, Color(1., .42, .10) if lit else Color(.16, .55, 1.) if h else Color(.50, .52, .55), true, -1., true); draw_circle(o, r * .93, face.lerp(Color(1., .78, .50), .8 if lit else 0.), true, -1., true); draw_circle(o + Vector2(0, -r * .06), r * .86, face.lightened(.35) if not lit else Color(1., .86, .64), true, -1., true)
	if s != "": txt(o + Vector2(-r, r * .36), s, int(r * 1.02), Color(.75, .16, .02) if lit else Color(.12, .13, .16), true, HORIZONTAL_ALIGNMENT_CENTER, r * 2.)
func point(p):                                    # 레이저 위치 -> 바뀐 게 있으면 다시 그림
	var h := -1; var hb := ""
	if p != null:
		for i in hits.size():
			if hits[i][0].has_point(p): h = i
		if h < 0 and mode == "menu" and Rect2(MP, Vector2(1120, 1000)).has_point(p):
			for id in poly:
				for q in poly[id]: if Geometry2D.is_point_in_polygon(p, q): hb = id
		if h >= 0 and hits[h][1] == "go": hb = hits[h][2]
	if h != hot or hb != hotb:
		var ch := h >= 0 or hb != ""; hot = h; hotb = hb; redo(); return ch
	return false
func click():
	if hot >= 0 and hot < hits.size():
		var q = hits[hot]
		match q[1]:
			"tab": tab = q[2]; redo()
			"page": page = q[2]; redo()
			_: acted.call(q[1], q[2])
		return true
	if hotb != "": acted.call("go", hotb); return true
	return false
