extends Node3D
## Boots XR, owns the player, moves between places, opens panels.
var stage: Stage; var player: Player; var busy := false; var ui: Panel3D; var place_n := 0
func _ready() -> void:
	Game.main = self; var xr := XRServer.find_interface("OpenXR"); var arg := OS.get_cmdline_user_args()
	if xr and (xr.is_initialized() or xr.initialize()):
		Game.xr = true; get_viewport().use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var r = xr.get_available_display_refresh_rates()
		if 72.0 in r: xr.display_refresh_rate = 72.0
		get_viewport().msaa_3d = Viewport.MSAA_4X; xr.session_stopping.connect(Save.write); xr.session_visible.connect(func(): get_tree().paused = true); xr.session_focussed.connect(func(): get_tree().paused = false)   # the system menu pauses the fight
	else: DisplayServer.window_set_title("백등탑")
	quality(); player = Player.new(); add_child(player); var b := -1
	for a in arg: if a.begins_with("floor="): b = int(a.substr(6))
	for a in arg: if a.begins_with("duel="): var du = load("res://dev/duel.gd").new(); player.bot = du; add_child(du); return
	for a in arg: if a.begins_with("bot"): var bt = load("res://scripts/bot.gd").new(); bt.opts = arg; player.bot = bt; add_child(bt)
	for a in arg: if a == "xrtest": add_child(load("res://dev/xrtest.gd").new())
	for a in arg: if a == "prims": add_child(load("res://dev/prims.gd").new())
	for a in arg: if a == "dbg": add_child(load("res://dev/dbg.gd").new())
	for a in arg: if a.begins_with("shot="): var sh = load("res://dev/shot.gd").new(); sh.opts = arg; add_child(sh); return
	if player.bot: return
	if b >= 0: travel(b)
	else: await travel(0); title()
## Render scale per headset: Quest 2 and Pro have less than half the GPU of a Quest 3.
func quality() -> void:
	if not Game.xr: return
	var xr = XRServer.find_interface("OpenXR"); var nm := str(xr.get_system_info().get("XRRuntimeName", "")) + str(xr.get_system_info()); var weak := "Quest 2" in nm or "Quest2" in nm or "Quest Pro" in nm
	xr.render_target_size_multiplier = [.75, .9, 1.0][int(Save.opt("gfx"))] if weak else [.85, 1.0, 1.2][int(Save.opt("gfx"))]
	if xr.has_method("set_cpu_level"): xr.set_cpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH); xr.set_gpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH)
func travel(n: int) -> void:
	if busy: return
	busy = true; close(); player.frozen = true; await _fade(1.0, .5 if stage else .01)
	if stage: stage.queue_free(); await get_tree().process_frame
	Game.floor_n = n; Game.stage = null; Save.write(); player.hitcd.clear(); await get_tree().process_frame
	stage = Stage.new(); add_child(stage); stage.build(n); Game.stage = stage; Game.run = {}; Game.combo = 0; Game.refill(); await _warm(); var s: Dictionary = stage.bk.hd.start; var p := stage.v3(s.p); p.y = stage.bk.ground(p.x, p.z); player.place(p, float(s.yaw)); Sfx.music("hub" if n == 0 else stage.bio.key); Sfx.ui("lift" if n > 0 else "ignite", -8); player.toastq.clear(); player.frozen = false; busy = false
	player.toast(("%d층 — %s" % [n, stage.info.name]) if n > 0 else "첫불", stage.info.sub); player.say(stage.goal_text(), 9); _hints(n); _fade(0.0, 1.1)
## Draw every effect once behind the black screen so the headset never compiles a shader mid-fight.
func _warm() -> void:
	var c := player.eyes(); var p := c.global_position - c.global_basis.z * 3.0; var tmp := []
	if stage.n > 0: for k in stage._keys(): var m := Monster.make(k, stage, {"floor": 1}); stage.add_child(m); m.position = p; m.set_process(false); tmp.append(m)
	stage.fx.sparks(p, Color.WHITE); stage.fx.flash(p, 1, Color.WHITE); stage.fx.ring(p, 1, Color.WHITE); stage.fx.number(p, 1); player.ward.visible = true
	for i in 3: await get_tree().process_frame
	for m in tmp: m.queue_free()
	player.ward.visible = false
func _fade(v: float, t: float) -> void: var w := create_tween(); w.tween_property(player, "fade", v, t); await w.finished
func _hints(n: int) -> void:
	var h: Dictionary = Save.d.hints
	if n in [1, 2, 3, 8, 15, 25] and not h.has(str(n)):
		h[str(n)] = 1; await get_tree().create_timer(4.5).timeout; var x := Game.xr
		match n:
			1: player.toast("검을 크게 휘두르세요" if x else "마우스 왼쪽: 베기", "왼쪽 스틱 이동 · 오른쪽 스틱 회전 · A 회피" if x else "WASD 이동 · 스페이스 회피 · 오른쪽 버튼 방패 · Q 불씨탄 · R 등유"); player.toast("작은 불씨를 따라가세요", "B를 누르면 목표를 다시 볼 수 있습니다" if x else "Tab을 누르면 목표를 다시 볼 수 있습니다")
			2: player.toast("왼손 방아쇠", "짧게 당기면 불씨탄, 길게 당기면 등불 방패") if x else null; player.toast("적이 빛나는 순간", "칼이나 방패를 맞대면 받아칩니다")
			_: for k in Db.ARTS: if int(Db.ARTS[k][1]) == n: player.toast("점화술 — " + Db.ARTS[k][0], ("오른손 방아쇠를 당겨 칼을 달군 뒤, " if x else "왼쪽 버튼을 길게 눌러 칼을 달군 뒤 놓으면, ") + Db.ARTS[k][5], Color(1, .7, .35), 4.5)
func died() -> void:
	Save.d.deaths = int(Save.d.deaths) + 1; Sfx.set_fight(false); Sfx.ui("die", 0, .7); player.toastq.clear(); Game.run.deaths = int(Game.run.get("deaths", 0)) + 1; stage.shots.clear_enemy(); await get_tree().create_timer(.6).timeout; player.toast("불이 꺼졌습니다", Db.TIPS.pick_random(), Color(.8, .85, 1), 3.0); await _fade(1.0, 2.4); player.frozen = true
	for m: Monster in stage.mons:
		if not m.alive(): continue
		if m.guard or m.node >= 900: m.queue_free()
		else: m.hp = m.mhp; m.place(m.home, m.yaw); m.state = Monster.IDLE; m.play("idle")
	stage.mons = stage.mons.filter(func(m): return is_instance_valid(m) and not m.is_queued_for_deletion()); stage.guards.clear(); stage.tokens.clear()
	if stage.phase >= 1: stage._veil(true)
	if stage.phase == 2: stage.phase = 1; Sfx.music(stage.bio.key)
	var f: int = Game.flasks; Game.refill(); Game.flasks = maxi(f, 1); Game.revived = false; var p := stage.v3(stage.bk.hd.start.p); var y: float = stage.bk.hd.start.yaw
	if stage.phase >= 1: p = stage.gate.p - Vector3(sin(stage.gate.yaw), 0, cos(stage.gate.yaw)) * 4.0; p = stage.bk.push(p, .4); y = stage.gate.yaw
	p.y = stage.bk.ground(p.x, p.z); player.place(p, y); player.inv = 2.0; await get_tree().create_timer(.3).timeout; player.frozen = false; Game.stats.emit(); _fade(0.0, 1.2)
func cleared(st: Stage) -> void:
	var n := st.n; var first := n > int(Save.d.cleared); if first: Save.d.cleared = n
	var t: float = Game.run.get("t", 0.0); var stars := 1 + int(int(Game.run.get("deaths", 0)) == 0) + int(int(Game.run.get("chests", 0)) >= st.chests.size()); Save.d.stars[str(n)] = maxi(stars, int(Save.d.stars.get(str(n), 0))); var bonus := int((60 if first else 20) * Db.scale(n) * (2.5 if n % 10 == 0 else 1.0)); Game.gain_ash(bonus); Game.gain_xp(int((40 if first else 12) * Db.scale(n))); var got := 0
	for i in 12: if int(Db.SWORDS[i][1]) == n and n > 0 and Game.give_sword(i + 1): got = i + 1
	Save.write(); player.toast("%d번째 등불이 켜졌다" % n, st.info.name, Color(1, .8, .45), 3.0)
	if got: player.toast(Db.SWORDS[got - 1][0], Db.SWORDS[got - 1][4], Color(1, .85, .5), 4.0)
	if player.bot: return
	await get_tree().create_timer(3.6 if not got else 7.0).timeout
	if n == 100: ending(); return
	open(func(p): _clear_ui(p, st, stars, t, bonus))
## ---------------------------------------------------------------- panels
func open(f: Callable) -> void:
	close(); ui = Panel3D.new(); add_child(ui); player.panel = ui; if stage and stage.n > 0 and stage.phase < 3: stage.process_mode = Node.PROCESS_MODE_DISABLED   # menus stop the fight
	f.call(ui); ui.present(player); Sfx.ui("ui_click", -6)
	if not Game.xr: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func close() -> void:
	if stage: stage.process_mode = Node.PROCESS_MODE_INHERIT
	if ui: ui.queue_free(); ui = null; player.panel = null; if not Game.xr and not player.bot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func toggle_menu() -> void:
	if ui: close(); Sfx.ui("ui_back")
	elif not busy and Game.hp > 0: open(_menu_ui)
func title() -> void: open(_title_ui)
func elder() -> void: open(_elder_ui)
func smith() -> void: open(_smith_ui)
func shop() -> void: open(_shop_ui)
func lift() -> void: open(_lift_ui)
func ending() -> void: Save.d.ended = true; Save.write(); Sfx.music("credits"); open(_end_ui)
func _title_ui(p: Panel3D) -> void:
	p.head("백등탑", "Hundred Lantern Spire"); p.text("별도 뜨지 않는 바다 한가운데, 백 개의 등불이 꺼진 탑이 서 있다.\n가장 아래에서부터, 하나씩 다시 켜라.", 30); p.gap(16)
	var c := int(Save.d.cleared); p.btn("이어서 오르기  ·  %d층" % mini(100, c + 1) if c > 0 else "첫 번째 등불을 켜러 가기", func(): travel(mini(100, c + 1)), true); p.btn("마을 둘러보기", close); p.btn("설정", func(): open(_set_ui)); if c > 0: p.btn("처음부터 다시", func(): open(func(q): q.head("처음부터 다시 할까요?", "켜 둔 등불과 검, 부적이 모두 사라집니다"); q.btn("그대로 두기", title, true); q.btn("모두 지우고 새로 시작", func(): Save.wipe(); player.equip(); Game.stats.emit(); travel(0))))
func _menu_ui(p: Panel3D) -> void:
	p.head("쉼표", ("%d층 %s" % [stage.n, stage.info.name]) if stage.n > 0 else "첫불 마을"); p.text(stage.goal_text() + "\n공격력 %d · 체력 %d · 켠 등불 %d/100" % [Game.attack(), Game.max_hp(), int(Save.d.cleared)], 28); p.btn("계속하기", close, true); p.btn("부적과 검 바꾸기", func(): open(_gear_ui)); p.btn("설정", func(): open(_set_ui)); if stage.n > 0: p.btn("이 층 다시 시작", func(): travel(stage.n)); p.btn("마을로 돌아가기", func(): travel(0))
	if not Game.xr: p.btn("게임 끝내기", func(): Save.write(); get_tree().quit())
func _set_ui(p: Panel3D) -> void:
	p.head("설정", ""); var s := func(k: String, nm: String, op: Array): p.pick(nm, op, op.map(func(o): return o[1]).find(Save.opt(k)), func(i: int): Save.d["set"][k] = op[i][1]; Save.write(); Sfx.volumes(); quality(); if player.sword: player.hudy = player.eyes().global_rotation.y)
	s.call("diff", "난이도", [["편안하게", 0], ["보통", 1], ["매섭게", 2]]); s.call("gfx", "화질", [["가볍게", 0], ["보통", 1], ["선명하게", 2]]); s.call("turn", "회전", [["30도씩", 0], ["부드럽게", 1], ["45도씩", 2]]); s.call("vig", "이동할 때 시야 좁히기", [["켬", true], ["끔", false]]); s.call("hand_dir", "이동 기준", [["머리", false], ["왼손", true]]); s.call("left", "검을 드는 손", [["오른손", false], ["왼손", true]]); s.call("lean", "칼날 각도", [["많이 눕힘", -30.0], ["눕힘", -15.0], ["기본", 0.0], ["세움", 15.0]]); s.call("height", "키 보정", [["-10cm", -.1], ["0", 0.0], ["+10cm", .1], ["앉아서 +40cm", .4]]); s.call("hap", "진동", [["켬", true], ["끔", false]]); s.call("mus", "음악", [["끔", 0.0], ["작게", .35], ["보통", .7], ["크게", 1.0]]); s.call("sfx", "효과음", [["끔", 0.0], ["작게", .5], ["보통", .9], ["크게", 1.0]]); p.btn("닫기", close, true)
func _clear_ui(p: Panel3D, st: Stage, stars: int, t: float, bonus: int) -> void:
	var n := st.n; p.head("%d층의 등불이 켜졌습니다" % n, st.info.name); p.text("★".repeat(stars) + "☆".repeat(3 - stars), 60, Color(1, .8, .4)); p.text("걸린 시간 %d:%02d   쓰러뜨린 적 %d   받아치기 %d\n상자 %d/%d   얻은 재 %d (보너스 %d)" % [int(t) / 60, int(t) % 60, int(Game.run.get("kills", 0)), int(Game.run.get("parry", 0)), int(Game.run.get("chests", 0)), st.chests.size(), int(Game.run.get("ash", 0)), bonus], 28)
	if n < 100: p.btn("다음 층으로  ·  %d층 %s" % [n + 1, Db.fl(n + 1).name], func(): travel(n + 1), true)
	p.btn("마을로 내려가기", func(): travel(0)); p.btn("조금 더 머무르기", close)
var tab := -1
func _lift_ui(p: Panel3D) -> void:
	var c := int(Save.d.cleared); if tab < 0: tab = clampi(c / 10, 0, 9)
	p.head("승강기", "켠 등불 %d / 100" % c); var tabs := []; for i in 10: tabs.append([str(i * 10 + 1) + "–" + str(i * 10 + 10), func(): tab = i; open(_lift_ui), i == tab, i * 10 <= c])
	p.grid(tabs, 5); var b: Dictionary = Db.biomes[tab]; p.text(b.name + "  ·  " + b.en, 30, Color.html(b.glow)); var fl := []
	for i in 10: var n: int = tab * 10 + i + 1; var s := int(Save.d.stars.get(str(n), 0)); fl.append(["%d  %s\n%s" % [n, Db.fl(n).name if n <= c + 1 else "???", ("★".repeat(s) + "☆".repeat(3 - s)) if n <= c else (Db.fl(n).gname if n == c + 1 else "")], func(): travel(n), n == c + 1, n <= c + 1])
	p.grid(fl, 2, 25); p.btn("닫기", close)
func _elder_ui(p: Panel3D) -> void:
	var c := int(Save.d.cleared); var key := 0
	for k in Db.LORE: if k <= c: key = k
	p.head("점등 장로 '밀랍'", ""); p.text("\n\n".join(PackedStringArray(Db.LORE[key])), 32); Save.d.talked = key; p.gap(10); p.text("켠 등불 %d/100   쓰러뜨린 적 %d   꺼진 횟수 %d   함께한 시간 %d시간 %d분" % [c, int(Save.d.kills), int(Save.d.deaths), int(Save.d.time) / 3600, int(Save.d.time) / 60 % 60], 24, Color(.75, .75, .85)); p.btn("고마워요", close, true)
func _smith_ui(p: Panel3D) -> void:
	p.head("대장장이 '풀무'", "재 %d" % int(Save.d.ash)); var own: Array = Save.d.swords.keys().map(func(k): return int(k)); own.sort(); p.text("검은 층주를 쓰러뜨리면 얻습니다. 재로 +5까지 벼릴 수 있습니다.", 24, Color(.8, .8, .88)); p.scroll()
	for i in own: var q: Array = Db.SWORDS[i - 1]; var u := int(Save.d.swords[str(i)]); var cost := Db.up_cost(i, u); p.item("%s%s" % [q[0], " +%d" % u if u else ""], "공격력 %d · 치명타 %d%%\n%s" % [Db.sword_atk(i, u), int(q[2] * 100), q[4]], "들고 있음" if i == int(Save.d.sword) else "들기", func(): Save.d.sword = i; player.equip(); Sfx.ui("anvil", -6); open(_smith_ui), i != int(Save.d.sword), "벼리기 %d" % cost if u < 5 else "완성", func(): _forge(i, cost), u < 5 and int(Save.d.ash) >= cost)
	p.endscroll(); p.btn("닫기", close, true)
func _forge(i: int, c: int) -> void: Save.d.ash = int(Save.d.ash) - c; Save.d.swords[str(i)] = int(Save.d.swords[str(i)]) + 1; Sfx.ui("anvil"); Save.write(); Game.stats.emit(); open(_smith_ui)
func _shop_ui(p: Panel3D) -> void:
	p.head("떠돌이 상인 '방글'", "재 %d  ·  부적은 세 개까지 달 수 있어요" % int(Save.d.ash)); p.scroll()
	for k in Db.CHARMS: _charm(p, k, _shop_ui)
	p.endscroll(); p.btn("닫기", close, true)
func _charm(p: Panel3D, k: String, back: Callable) -> void:
	var q: Array = Db.CHARMS[k]; var own: bool = k in Save.d.charms; var worn: bool = k in Save.d.worn; var cost := Db.charm_cost(k)
	if own: p.item(q[0], q[1], "떼기" if worn else "달기", func(): (Save.d.worn.erase(k) if worn else (Save.d.worn.append(k) if Save.d.worn.size() < 3 else Sfx.ui("deny"))); Game.stats.emit(); Save.write(); open(back), true, "", Callable(), false, worn)
	else: p.item(q[0], q[1], "사기 %d" % cost, _buy.bind(k, cost, back), int(Save.d.ash) >= cost)
func _buy(k: String, cost: int, back: Callable) -> void:
	Save.d.ash = int(Save.d.ash) - cost; Save.d.charms.append(k)
	if Save.d.worn.size() < 3: Save.d.worn.append(k)
	Sfx.ui("buy"); Game.stats.emit(); Save.write(); open(back)
func _gear_ui(p: Panel3D) -> void:
	p.head("부적과 검", "부적은 세 개까지"); p.scroll()
	for k in Save.d.charms: _charm(p, k, _gear_ui)
	for s in Save.d.swords: var i := int(s); p.item(Db.SWORDS[i - 1][0], Db.SWORDS[i - 1][4], "들고 있음" if i == int(Save.d.sword) else "들기", func(): Save.d.sword = i; player.equip(); open(_gear_ui), i != int(Save.d.sword))
	p.endscroll(); p.btn("닫기", close, true)
func _end_ui(p: Panel3D) -> void:
	p.head("백 개의 등불", "그리고, 별"); p.text("\n".join(PackedStringArray(Db.LORE[100])) + "\n\n백 번째 등불이 켜지자 바다 위의 배들이 하나둘 불을 밝혔다.\n빛은 별을 가리지 않았다. 처음부터, 그 둘은 같은 것이었으므로.", 30); p.text("쓰러뜨린 적 %d   꺼진 횟수 %d   함께한 시간 %d시간 %d분" % [int(Save.d.kills), int(Save.d.deaths), int(Save.d.time) / 3600, int(Save.d.time) / 60 % 60], 26, Color(1, .82, .5)); p.btn("마을로 돌아가기", func(): travel(0), true)
func _notification(w: int) -> void: if w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_WM_CLOSE_REQUEST: Save.write()
