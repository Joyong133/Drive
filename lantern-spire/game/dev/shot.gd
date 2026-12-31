extends Node
## Screenshots while the bot (or nobody) plays: gdx --path . --fixed-fps 30 -- [bot floors=5] shot=/tmp/a%d.png at=4,9,15 [size=960x600] [ui=title]
var opts: PackedStringArray; var at := []; var out := ""; var t := 0.0; var k := 0; var warm := 0; var ui := ""; var view := ""
func _ready() -> void:
	process_priority = 50; var sz := Vector2i(960, 600)
	for a in opts:
		if a.begins_with("shot="): out = a.substr(5)
		if a.begins_with("at="): at = Array(a.substr(3).split(",")).map(func(s): return float(s))
		if a.begins_with("size="): var q := a.substr(5).split("x"); sz = Vector2i(int(q[0]), int(q[1]))
		if a.begins_with("ui="): ui = a.substr(3)
		if a.begins_with("view="): view = a.substr(5)
	get_window().size = sz
	if not Game.player.bot: var n := 0; for a in opts: if a.begins_with("floor="): n = int(a.substr(6))
	RenderingServer.render_loop_enabled = false   # nothing is drawn while waiting; the last 5 frames before a shot are
	if not Game.player.bot: _solo()
func _solo() -> void:
	var n := 0
	for a in opts: if a.begins_with("floor="): n = int(a.substr(6))
	Save.d = Save.DEF.duplicate(true); Save.d.cleared = maxi(0, n - 1 if n > 0 else 37); Save.d.ash = 3200; Save.d.swords = {"1": 2, "2": 0, "3": 1, "4": 0}; Save.d.charms = ["wick", "edge"]; Save.d.worn = ["edge"]; Save.d.stars = {"1": 3, "2": 2, "3": 3, "31": 2, "32": 1}; Game.player.bot = self; await Game.main.travel(n)
	if view != "": var v := Array(view.split(",")).map(func(s): return float(s)); var p := Game.player as Player; p.pos = Vector3(v[0], Game.stage.bk.ground(v[0], v[1]), v[1]); p.yaw = v[2]; p.pitch = v[3]
	for a in opts:
		if a.begins_with("meet="):   # stand this far from the guardian
			var st: Stage = Game.stage; var p := Game.player as Player; st._open_gate(true); st._start_guard(); var g: Vector3 = st.guards[0].position; var y: float = st.bk.hd.gate.yaw; var q := g - Vector3(sin(y), 0, cos(y)) * float(a.substr(5)); q = st.bk.push(q, .4); p.place(Vector3(q.x, st.bk.ground(q.x, q.z), q.z), y); p.inv = 1e6
		if a == "relit": var st: Stage = Game.stage; st.phase = 3; var p := Game.player as Player; var g: Vector3 = st.v3(st.bk.hd.guard.p); p.place(Vector3(g.x, st.bk.ground(g.x, g.z), g.z), atan2(st.lamp.x - g.x, st.lamp.z - g.z)); await get_tree().create_timer(1.0).timeout; st.relight()
	if ui != "":
		match ui:
			"clear": Game.run = {"kills": 14, "parry": 6, "chests": 1, "ash": 420}; Game.main.open(func(p): Game.main._clear_ui(p, Game.stage, 2, 143.0, 120))
			"_set_ui", "_gear_ui", "_end_ui", "_menu_ui": Game.main.open(Callable(Game.main, ui))
			_: Game.main.call(ui)
func _process(dt: float) -> void:
	if Game.stage == null or Game.main.busy: return
	t += dt
	if k >= at.size(): get_tree().quit(); return
	if t > at[k] - .17: RenderingServer.render_loop_enabled = true; warm += 1
	if t >= at[k] and warm > 5:
		k += 1; warm = 0; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out.replace("%d", str(k))); print("shot ", k, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); RenderingServer.render_loop_enabled = false
