class_name Menus
extends RefCounted
## 메뉴 UI. 패널 안 2D 컨트롤로 만든다
var M                                # main.gd
var panel: VRPanel
var page := "nav"
var _bag := true
var _here := true # 표면에서: 이 행성의 장소 보기
var sel_star := {}
var _th: Theme
var _scroll := 0
const TABS := [["nav", "항성계"], ["map", "별지도"], ["mission", "의뢰"], ["cargo", "화물·가방"], ["craft", "조합"], ["up", "함선 개조"], ["build", "기지"], ["codex", "도감"], ["set", "설정"], ["help", "도움말"]]

func _init(m, p: VRPanel) -> void:
	M = m; panel = p; _th = Theme.new(); _th.default_font = G.font; _th.default_font_size = 24
	var sb := func(c: Color, b: Color, r := 10) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = b; s.set_border_width_all(1 if b.a > 0 else 0); s.set_corner_radius_all(r); s.content_margin_left = 16; s.content_margin_right = 16; s.content_margin_top = 9; s.content_margin_bottom = 9; return s
	_th.set_stylebox("normal", "Button", sb.call(Color(.08, .17, .26, .95), Color(.25, .5, .7, .6))); _th.set_stylebox("hover", "Button", sb.call(Color(.13, .36, .52), Color(.5, .85, 1))); _th.set_stylebox("pressed", "Button", sb.call(Color(.2, .6, .8), Color(.7, 1, 1))); _th.set_stylebox("focus", "Button", StyleBoxEmpty.new()); _th.set_stylebox("disabled", "Button", sb.call(Color(.06, .09, .12, .8), Color(.2, .25, .3, .4)))
	_th.set_color("font_color", "Button", Color(.86, .96, 1)); _th.set_color("font_disabled_color", "Button", Color(.4, .47, .52)); _th.set_color("font_color", "Label", Color(.82, .93, 1)); _th.set_stylebox("panel", "PanelContainer", sb.call(Color(.025, .06, .1, .93), Color(.3, .65, .9, .7), 20)); _th.set_constant("separation", "VBoxContainer", 8); _th.set_constant("separation", "HBoxContainer", 10)

func lab(p: Node, t: String, sz := 24, c = null, exp := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", sz); if c != null: l.add_theme_color_override("font_color", c)
	if exp: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.clip_text = true
	p.add_child(l); return l
func para(p: Node, t: String, sz := 22, c = null) -> Label:
	var l := lab(p, t, sz, c); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 100; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; return l
func btn(p: Node, t: String, f: Callable, on := true, w := 0) -> Button:
	var b := Button.new(); b.text = t; b.disabled = not on; b.focus_mode = Control.FOCUS_NONE; b.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS; if w: b.custom_minimum_size.x = w
	b.pressed.connect(func(): Sfx.play("click"); f.call()); b.mouse_entered.connect(func(): Sfx.play("hover")); p.add_child(b); return b
func row(p: Node) -> HBoxContainer: var h := HBoxContainer.new(); h.size_flags_horizontal = Control.SIZE_EXPAND_FILL; p.add_child(h); return h

func open(pg := "") -> void:
	if pg != "": page = pg; _scroll = 0
	var root := PanelContainer.new(); root.theme = _th; root.set_anchors_preset(Control.PRESET_FULL_RECT); var h := HBoxContainer.new(); root.add_child(h)
	var tabs := VBoxContainer.new(); tabs.custom_minimum_size.x = 168; h.add_child(tabs); lab(tabs, "나래호", 30, Color(1, .8, .4))
	for t in TABS: var b := btn(tabs, t[1], open.bind(t[0])); b.toggle_mode = true; b.set_pressed_no_signal(t[0] == page); b.set_meta("tab", 1)
	btn(tabs, "닫기", M.close_menu).set_meta("tab", 2)
	var body := VBoxContainer.new(); body.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(body); var top := row(body)
	lab(top, "Lv.%d %s" % [G.level(), G.rank()], 24, Color(1, .85, .5), true); lab(top, "%s cr" % U.comma(G.d.credits), 24, Color(.6, 1, .7)); lab(top, "연료 %d/%d" % [G.d.fuel, G.fuel_max()], 24, Color(.6, .85, 1)); lab(top, "화물 %d/%d" % [G.cargo_used(), G.cargo_max()], 24); lab(top, "가방 %d/%d" % [G.bag_used(), G.bag_max()], 24)
	match page:
		"nav": _nav(body)
		"map": _map(body)
		"mission": _mission(body)
		"cargo": _cargo(body)
		"up": _up(body)
		"craft": _craft(body)
		"build": _build(body)
		"codex": _codex(body)
		"set": _settings(body)
		"help": _help(body)
	panel.set_ui(root)

func _paged(p: Node, items: Array, per: int, f: Callable) -> void:
	_scroll = clampi(_scroll, 0, maxi((items.size() - 1) / per, 0)); for i in items.slice(_scroll * per, (_scroll + 1) * per): f.call(i)
	if items.size() > per: var r := row(p); btn(r, "◀ 이전", func(): _scroll -= 1; open(), _scroll > 0, 140); lab(r, "%d / %d" % [_scroll + 1, (items.size() - 1) / per + 1], 22); var nx := btn(r, "다음 ▶", func(): _scroll += 1; open(), (_scroll + 1) * per < items.size(), 140); if not nx.disabled: nx.set_meta("next", 1)

func _nav(p: Node) -> void:
	var T: Travel = M.travel; var q := row(p); var surf: bool = M.loc == "SURF" # 지금 할 수 있는 일
	for e in T.extras().slice(0, 5): var b := btn(q, e[0], func(): M.panel.visible = false; e[1].call()); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.add_theme_color_override("font_color", Color(1, .88, .55)); b.custom_minimum_size.y = 56
	if surf:
		var r0 := row(p); for t in [["%s의 장소" % M.surface.body.name, true], ["다른 행성", false]]: var b := btn(r0, t[0], func(): _here = t[1]; _scroll = 0; open()); b.toggle_mode = true; b.set_pressed_no_signal(_here == t[1]); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if surf and _here:
		var L: Array = T.places(); if M.mode == "FOOT": L.push_front({"n": "나래호", "d": M.player.head().length(), "ship": 1})
		if L.is_empty(): para(p, "가까이에 갈 만한 곳이 없어요. 날거나 걸어서 둘러보면 신호가 잡힙니다.", 21)
		_paged(p, L, 7, func(e): var r := row(p); lab(r, e.n, 24, Color(.6, 1, .75) if e.has("ship") else Color(1, .85, .5) if not e.done else null, true); lab(r, U.dist_str(e.d), 20, Color(.7, .85, .95)); btn(r, "가기", func(): if e.has("ship"): T.go_ship() 
		else: T.go_place(e.p, e.n), true, 120).set_meta("def", 1))
		return
	lab(p, "%s 항성계" % M.space.star.name, 28, Color(.7, .95, 1)); var bs: Array = M.space.bodies.duplicate()
	_paged(p, bs, 6 if surf else 7, func(b: Body):
		var r := row(p); var ind := "" if b.parent == null else "   " if b.parent.is_star() else "        ㄴ "; var at: bool = surf and M.surface.body == b or M.docked == b; lab(r, ind + b.name, 23, Color(1, .8, .4) if b == M.target else null, true); lab(r, b.kind_ko(), 18, Color(.55, .7, .8)); lab(r, "지금 여기" if at else U.dist_str(maxf(b.dist - b.R, 0)), 19, Color(.7, .85, .95))
		var g := btn(r, "가기", T.go.bind(b), not at, 92); if not at: g.set_meta("def", 1) 
		var w: Array = Travel.land_word(b); btn(r, w[0] if w[0] != "" else "-", T.go.bind(b, w[1]), w[0] != "" and not at, 92))
	btn(p, "무한 유람 " + ("멈추기" if M.tour else "시작: 알아서 별과 행성을 끝없이 여행"), func(): M.toggle_tour(); if M.panel.visible: open())
	if M.target and not surf: para(p, "%s: %s" % [M.target.name, M.target.desc if M.target.desc else M.target.facts().replace("\n", " · ")], 19, Color(.7, .85, .9))

func _map(p: Node) -> void:
	var st: Dictionary = M.space.star; var rng := G.jump_range(); var r := row(p); lab(r, "별지도  점프 거리 %.1f광년" % (rng * 3.2616), 27, Color(.7, .95, 1), true); if not G.d.get("route", {}).is_empty(): btn(r, "항로 취소", func(): G.d.route = {}; open())
	var h := row(p); var mp := StarMap.new(); mp.custom_minimum_size = Vector2(440, 440); mp.menus = self; mp.stars = G.cat.near(st.pos, rng * 1.6, st.gal, 90); mp.center = st.pos; mp.rng = rng; h.add_child(mp)
	var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(v)
	if sel_star.is_empty() or sel_star.gal != st.gal: para(v, "별을 눌러 고르세요. 원 안은 한 번에 갈 수 있는 별, 밖은 여러 번 점프로 이어집니다.", 21)
	else:
		var d := (sel_star.pos as Vector3).distance_to(st.pos); para(v, sel_star.name, 28, Color(1, .85, .5)); lab(v, "거리 %.2f 광년" % (d * 3.2616), 22); lab(v, ["O형 청색", "B형 청백색", "A형 흰색", "F형 황백색", "G형 노란색", "K형 주황색", "M형 적색", "백색왜성"][sel_star.cls] if sel_star.kind == "star" else {"bh": "블랙홀", "neutron": "중성자별"}[sel_star.kind], 22, U.star_color(sel_star.cls)); lab(v, "방문함" if G.d.visited.has(sel_star.id) else "미탐사", 20, Color(.5, 1, .7)); lab(v, "연료 %d 필요" % G.jump_cost(minf(d, rng)), 20)
		btn(v, "가기 (점프)" if d <= rng else "가기 (약 %d회 점프)" % ceili(d / rng * 1.25), M.travel.go_star.bind(sel_star), d > .0001).custom_minimum_size.y = 70
	lab(p, "이름난 별", 22, Color(.6, .8, .9)); var g := GridContainer.new(); g.columns = 5; p.add_child(g)
	if st.gal == 0: for n in ["sol", "센타우루스자리 알파 A", "시리우스", "베가 (직녀성)", "알타이르 (견우성)", "란 (에리다누스자리 엡실론)", "폴라리스 (북극성)", "베텔게우스", "안타레스", "리겔"]:
		var s: Dictionary = G.cat.sol() if n == "sol" else G.cat.cat_star(G.cat.names.find(n)); btn(g, s.name.split(" (")[0].replace("센타우루스자리 ", ""), func(): sel_star = s; open()).add_theme_font_size_override("font_size", 19)

func _mission(p: Node) -> void:
	lab(p, "진행 중인 의뢰 %d/6" % G.d.missions.size(), 26, Color(.7, .95, 1))
	if G.d.missions.is_empty(): para(p, "정거장에 도킹하면 새 의뢰를 받을 수 있어요. 의뢰는 끝없이 새로 올라옵니다.", 21)
	for m in G.d.missions: var r := row(p); lab(r, "%s  (%d/%d)" % [m.title, m.have, m.need], 22, null, true); lab(r, "%s cr" % U.comma(m.cr), 20, Color(.6, 1, .7)); if m.type == "deliver": btn(r, "가기", func(): M.travel.go_star(G.cat.by_id(m.star), "dock"), true, 92)
	if not G.d.missions.is_empty(): btn(p, "맨 위 의뢰 포기", func(): G.d.missions.pop_front(); open())
	if M.docked:
		lab(p, "%s 게시판" % M.docked.name, 26, Color(1, .85, .5)); var have: Array = G.d.missions.map(func(q): return q.id)
		for m in Missions.offers(M.space.star, M.space.bodies, M.docked).filter(func(q): return not have.has(q.id)).slice(0, 5): var r := row(p); var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(v); v.add_theme_constant_override("separation", 0); lab(v, m.title, 22); para(v, m.text, 17, Color(.6, .75, .85)); lab(r, "%s cr" % U.comma(m.cr), 21, Color(.6, 1, .7)); btn(r, "수락", func(): Missions.accept(m); open())

func price(o: String) -> int: return int(Gen.cost(o) * (.7 + .8 * U.hf(hash(M.space.star.id), hash(o), int(Time.get_unix_time_from_system() / 3600.0))))
func _cargo(p: Node) -> void:
	var r0 := row(p); var bio := _bag; for t in [["채집 가방", true], ["화물칸 (광물)", false]]: var b := btn(r0, t[0], func(): _bag = t[1]; _scroll = 0; open()); b.toggle_mode = true; b.set_pressed_no_signal(_bag == t[1])
	var ks: Array = G.d.cargo.keys().filter(func(k): return int(G.d.cargo[k]) > 0 and Gen.BIO.has(k) == bio)
	if ks.is_empty(): para(p, "비어 있어요. 행성에 내려 꽃, 열매, 버섯, 수정을 손으로 따 보세요. 나무는 레이저로 벨 수 있어요." if bio else "비어 있어요. 행성의 빛나는 광맥이나 소행성을 캐 보세요.", 21)
	_paged(p, ks, 7, func(k):
		var r := row(p); lab(r, "◆ %s  x%d" % [k, G.d.cargo[k]], 23, Gen.col(k).lightened(.3), true)
		if bio and Gen.BIO[k].has("eat"): btn(r, "먹기", func(): G.d.cargo[k] = int(G.d.cargo[k]) - 1; M.forage.eat(k); G.changed.emit(); open(), true, 78)
		if bio and M.on_foot_surface(): btn(r, "꺼내기", func(): M.forage.take_out(k); M.toggle_menu(), true, 96)
		if M.docked: lab(r, "개당 %d" % price(k), 20); btn(r, "모두 팔기 +%s" % U.comma(price(k) * int(G.d.cargo[k])), func(): var n := int(G.d.cargo[k]); G.d.cargo.erase(k); G.credits(price(k) * n); G.xp(n); Sfx.play("pickup"); open()))
	if M.docked:
		var c := int((G.fuel_max() - G.d.fuel) * 4); btn(p, "연료 가득 채우기 (%s cr)" % U.comma(c), func(): if G.d.credits >= c: G.credits(-c); G.d.fuel = G.fuel_max(); Sfx.play("confirm"); open() 
		else: Sfx.play("error"), c > 0)
		if M.space.star.gal == 0:
			lab(p, "은하 관문: 머나먼 명소로 바로 이동", 24, Color(.8, .6, 1)); var g := GridContainer.new(); g.columns = 2; p.add_child(g)
			for s in G.cat.specials: var cr := 4000 if (s.pos as Vector3).length() < 500 else 12000 if s.id != "s:sgra" else 25000; btn(g, "%s  %s cr" % [s.name.split(" (")[0], U.comma(cr)], func(): M.gate(s, cr), G.d.credits >= cr and s.id != M.space.star.id).add_theme_font_size_override("font_size", 20)
			btn(g, "태양계 귀환  500 cr", func(): M.gate(G.cat.sol(), 500), G.d.credits >= 500 and M.space.star.id != "sol").add_theme_font_size_override("font_size", 20)
	else: para(p, "판매, 보급, 은하 관문은 우주정거장에서 쓸 수 있어요. 연료는 별 가까이에서 태양풍을 모으면 공짜로 찹니다.", 19, Color(.6, .75, .85))

func _craft(p: Node) -> void:
	lab(p, "조합대", 26, Color(.7, .95, 1)); para(p, "모은 재료로 연료, 음식, 선물을 만듭니다. 만든 음식은 효과가 오래갑니다.", 19, Color(.6, .75, .85))
	_paged(p, Gen.CRAFT, 7, func(c):
		var r := row(p); var can := true; var need := PackedStringArray(); for k in c[1]: var h := int(G.d.cargo.get(k, 0)); can = can and h >= c[1][k]; need.append("%s %d/%d" % [k, h, c[1][k]])
		lab(r, c[0], 23, Gen.col(c[0]).lightened(.3) if c[2] == 0 else Color(.6, .85, 1), true); lab(r, "  ".join(need), 18, Color(1, .85, .5) if can else Color(.55, .62, .68)); lab(r, "연료 +%d" % c[2] if c[2] else "%d cr" % Gen.cost(c[0]), 18, Color(.6, 1, .7)); btn(r, "만들기", func(): _make(c), can, 96))
func _make(c: Array) -> void:
	for k in c[1]: G.d.cargo[k] = int(G.d.cargo[k]) - int(c[1][k])
	Sfx.play("confirm"); G.xp(6); if c[2]: G.d.fuel = minf(G.d.fuel + c[2], G.fuel_max()); G.say("%s 완성. 연료 +%d" % [c[0], c[2]], Color(.6, .85, 1)); G.changed.emit()
	else: M.forage.got(c[0], 1)
	open()

func _up(p: Node) -> void:
	lab(p, "함선 개조" + ("" if M.docked else "  (정거장에서 가능)"), 26, Color(.7, .95, 1))
	var val := {"engine": "%d c" % G.max_c(), "jump": "%.1f 광년" % (G.jump_range() * 3.2616), "tank": "%d" % G.fuel_max(), "cargo": "%d칸" % G.cargo_max(), "laser": "x%.1f" % (1 + .4 * (G.up("laser") - 1)), "scan": "x%.1f" % (1 + .4 * (G.up("scan") - 1)), "jet": "x%.1f" % (1 + .35 * (G.up("jet") - 1))}
	for k in G.UP: var r := row(p); lab(r, "%s  Lv.%d" % [G.UP[k][0], G.up(k)], 23, null, true); lab(r, "%s %s" % [G.UP[k][1], val[k]], 19, Color(.6, .8, .9)); btn(r, "%s cr" % U.comma(G.up_cost(k)), func(): G.credits(-G.up_cost(k)); G.d.up[k] = G.up(k) + 1; Sfx.play("levelup"); G.xp(25); open(), M.docked != null and G.d.credits >= G.up_cost(k), 170)
	var r2 := row(p); lab(r2, "도색", 23, null, true); for i in 5: var b := btn(r2, "●", func(): G.d.paint = i; M.ship.rebuild(); open(), true, 60); b.add_theme_color_override("font_color", Ship.PAINT[i + 1])
	para(p, "업그레이드에는 상한이 없습니다.", 19, Color(.6, .75, .85))

func _build(p: Node) -> void:
	var ok: bool = M.on_foot_surface(); lab(p, "기지 건설" + ("" if ok else "  (행성에 내려서 사용)"), 26, Color(.7, .95, 1))
	for k in Structs.BASES:
		var b: Array = Structs.BASES[k]; var need := ""; var can: bool = ok and G.d.credits >= b[2]
		for o in b[1]: need += "%s %d  " % [o, b[1][o]]; can = can and int(G.d.cargo.get(o, 0)) >= b[1][o]
		var r := row(p); lab(r, b[0], 23); lab(r, b[3], 17, Color(.6, .75, .85), true); lab(r, need + ("%d cr" % b[2] if b[2] else "무료"), 18, Color(1, .85, .5)); btn(r, "설치", func(): M.build(k); open(), can, 80)

func _codex(p: Node) -> void:
	var s: Dictionary = G.d.stats; lab(p, "탐험 기록", 26, Color(.7, .95, 1)); para(p, "항성계 %d곳 · 점프 %d회 · 착륙 %d회 · 발견 %d종 · 채굴 %d개 · 채취 %d개 · 완료 의뢰 %d건\n비행 %s · 걸음 %s · 여행 시간 %s" % [G.d.visited.size(), s.jumps, s.lands, G.d.disc.size(), s.mined, s.get("picked", 0), s.get("done", 0), U.dist_str(s.dist), U.dist_str(s.steps), U.time_str(s.time)], 21)
	lab(p, "업적 %d/%d" % [G.d.ach.size(), G.ACH.size()], 24, Color(1, .85, .5)); var g := GridContainer.new(); g.columns = 3; p.add_child(g)
	for k in G.ACH: lab(g, ("★ " if G.d.ach.has(k) else "☆ ") + G.ACH[k][0] + "   ", 18, Color(1, .85, .4) if G.d.ach.has(k) else Color(.45, .55, .62)).tooltip_text = G.ACH[k][1]
	var bk: Array = Gen.BIO.keys().filter(func(k): return not Gen.BIO[k].has("made")); var fd := bk.filter(func(k): return G.d.disc.has("bio|" + k)); para(p, "채취 도감 %d/%d   " % [fd.size(), bk.size()] + ", ".join(bk.map(func(k): return k if fd.has(k) else "???")), 18, Color(.7, 1, .75))
	lab(p, "최근 발견", 24, Color(1, .85, .5)); var vs: Array = G.d.disc.values(); vs.reverse(); _paged(p, vs, 5, func(v): lab(p, "· " + str(v), 20))

func _settings(p: Node) -> void:
	lab(p, "설정", 26, Color(.7, .95, 1)); var o: Dictionary = G.d.opt
	var step := func(name: String, k: String, vals: Array, names: Array) -> void:
		var r := row(p); lab(r, name, 22, null, true)
		for i in vals.size(): var b := btn(r, str(names[i]), func(): o[k] = vals[i]; M.apply_settings(); open()); b.toggle_mode = true; b.set_pressed_no_signal(absf(float(o[k]) - float(vals[i])) < .001); b.add_theme_font_size_override("font_size", 20)
	step.call("음악", "music", [0, .35, .7, 1], ["끔", "작게", "보통", "크게"]); step.call("효과음", "sfx", [0, .4, .8, 1], ["끔", "작게", "보통", "크게"]); step.call("스냅턴", "turn", [30, 45, 90, 0], ["30°", "45°", "90°", "부드럽게"]); step.call("멀미 방지 시야 축소", "vignette", [0, 1, 1.4], ["끔", "보통", "강하게"]); step.call("별자리·궤도선", "lines", [0, 1], ["끔", "켬"]); step.call("천체 이름표", "labels", [0, 1], ["끔", "켬"]); step.call("조종간 상하 반전", "invert", [0, 1], ["끔", "켬"]); step.call("화질(해상도)", "scale", [.8, 1, 1.2], ["성능", "보통", "선명"]); step.call("화면 주사율", "hz", [72, 90], ["72Hz", "90Hz"])
	var r := row(p); lab(r, "시간 흐름", 22, null, true); for i in [1, 60, 600, 3600]: var b := btn(r, "x%d" % i, func(): G.time_scale = i; open()); b.toggle_mode = true; b.set_pressed_no_signal(G.time_scale == i); b.add_theme_font_size_override("font_size", 20)
	btn(p, "시점 다시 맞추기", M.recenter)

func _help(p: Node) -> void:
	for t in [["메뉴", "손에서 나오는 레이저로 가리키고 트리거   또는 스틱으로 칸을 옮기고 A   B: 닫기"], ["조종석", "왼손 그립: 추력 레버   오른손 그립: 조종간 (손목을 기울이고 비틀기)\n그립 없이도 왼쪽 스틱 위아래=속도, 좌우=롤 / 오른쪽 스틱=방향\n행성이나 별을 가리키고 트리거: 이동 창 (가기 / 착륙)   A: 화면에 뜨는 행동   B: 목표로 출발, 멈추기\n조종간을 쥔 채 트리거: 레이저   왼손 Y: 좌석에서 일어서기   X: 메뉴"], ["걸을 때", "왼쪽 스틱: 이동   오른쪽 스틱 좌우: 회전   앞으로 밀고 놓기: 가리킨 곳으로 순간 이동   A: 점프 (길게: 제트팩)\n나래호나 ◇ 신호를 가리키고 트리거: 그곳으로 이동\n오른손 트리거: 채굴 레이저   왼손 트리거: 스캔   B: 호버바이크 부르기\nY: 함선 타기, 조사하기"], ["채취", "꽃·열매·버섯·수정에 손을 대고 그립을 쥔 채 당기면 뜯깁니다. 멀리 있으면 가리키고 그립: 손으로 날아옵니다.\n놓으면 가방, 휘두르며 놓으면 던지기, 입에 가져가면 먹기. 동물에게 내밀면 친구가 됩니다.\n오른손 트리거로 나무를 베면 통나무가 나오고, 발밑을 가리키고 그립을 쥐면 흙이나 물을 담습니다."], ["맨손", "핀치=트리거, 주먹=그립. 허공에서 핀치한 채 손을 끌면 스틱처럼 이동/회전합니다.\n왼손 손목을 보면 메뉴/행동/점프/바이크 버튼이 있습니다."], ["팁", "처음엔 B를 눌러 달까지 자동항법으로 가서 A로 착륙해 보세요.\n연료가 떨어지면 별 가까이 가면 채워집니다. 블랙홀에 뛰어들면 다른 은하로 갑니다."]]: lab(p, t[0], 24, Color(1, .85, .5)); para(p, t[1], 19)

class StarMap extends Control:
	var stars: Array; var center: Vector3; var rng := 5.0; var menus: Menus; var _hov := -1
	func _pos(s: Dictionary) -> Vector2: var d: Vector3 = (s.pos as Vector3) - center; var k := d.length(); var q := Vector2(d.x, d.z).normalized() * k if Vector2(d.x, d.z).length() > .001 else Vector2(0, 0); return size / 2 + q / (rng * 1.6) * size.x * .49
	func _draw() -> void:
		var c := size / 2; draw_circle(c, size.x * .5, Color(.02, .05, .09, .9)); draw_arc(c, size.x * .49 / 1.6, 0, TAU, 64, Color(.3, .7, 1, .7), 2, true); for i in 3: draw_arc(c, size.x * .16 * (i + 1), 0, TAU, 48, Color(.2, .35, .5, .35), 1, true)
		for i in stars.size():
			var s: Dictionary = stars[i]; var p := _pos(s); var col := U.star_color(s.cls); var r := clampf(7.0 - s.absmag * .32, 2.5, 9.0)
			if s.kind == "bh": draw_circle(p, 8, Color(1, .6, .2)); draw_circle(p, 6, Color.BLACK)
			else: draw_circle(p, r * 1.9, Color(col.r, col.g, col.b, .18)); draw_circle(p, r, col)
			if menus.sel_star.get("id", "") == s.id: draw_arc(p, 15, 0, TAU, 24, Color(1, .8, .3), 2.5, true); draw_line(c, p, Color(1, .8, .3, .5), 1.5, true)
			if G.d.visited.has(s.id): draw_arc(p, r + 4, 0, TAU, 20, Color(.4, 1, .6, .6), 1.2, true)
			if i < 14 or i == _hov: draw_string(G.font, p + Vector2(10, 5), s.name.split(" (")[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 15 if i != _hov else 20, Color(.75, .88, 1, .8 if i != _hov else 1.0))
	func dots() -> Array: return stars.map(_pos)
	func hov(i: int) -> void: if i != _hov: _hov = i; queue_redraw()
	func pick(i: int) -> void: Sfx.play("click"); menus.sel_star = stars[i]; menus.open.call_deferred()
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouse:
			var b := -1; var bd := 26.0
			for i in stars.size(): var d := _pos(stars[i]).distance_to(e.position); if d < bd: bd = d; b = i
			if b != _hov: _hov = b; queue_redraw()
			if e is InputEventMouseButton and e.pressed and b >= 0: Sfx.play("click"); menus.sel_star = stars[b]; menus.open.call_deferred()
