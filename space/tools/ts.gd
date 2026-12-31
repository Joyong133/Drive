extends Node3D
## 개발용: 항성계 렌더 스크린샷
var sp: Space
func _ready():
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; add_child(e)
	var c := Camera3D.new(); add_child(c); c.fov = 75; sp = Space.new(); add_child(sp)
	var a := Array(OS.get_cmdline_user_args()).filter(func(x): return x != "--fresh"); var out: String = a[0]
	G.d.opt.lines = 1
	var sid: String = a[1] if a.size() > 1 else "sol"
	if sid.is_valid_int():
		var l: Array = G.cat.near(Vector3(3000, 40, 100) if int(sid) > 100 else Vector3(40, 10, 5), 30, 0); sid = l[int(sid) % 100].id
	var t0 := Time.get_ticks_msec(); await sp.load_system(G.cat.by_id(sid)); print(sid, " load ms ", Time.get_ticks_msec() - t0, " bodies ", sp.bodies.map(func(b): return b.name + "/" + b.kind))
	var n := 0
	var list: Array = sp.bodies.filter(func(b): return b.kind != "station")
	if a.size() > 2: list = list.filter(func(b): return a[2].split(",").has(b.name))
	for b: Body in list.slice(0, 9):
		b.update(G.time); for bb in sp.bodies: bb.update(G.time)
		var k := 3.2 if b.kind != "bh" else 22.0; if b.ring.y > 0: k = 5.0
		var s := sp.bodies[0]; var sd := Vector3(s.x - b.x, s.y - b.y, s.z - b.z).normalized() if b.a > 0 else Vector3(1, .2, .1).normalized()
		var v := (sd * .75 + sd.cross(Vector3.UP).normalized() * .7 + Vector3(0, .28, 0)).normalized()
		var px := b.x + v.x * b.R * k; var py := b.y + v.y * b.R * k; var pz := b.z + v.z * b.R * k
		sp.render(px, py, pz, Basis.looking_at(-v, Vector3.UP).inverse())
		RenderingServer.global_shader_parameter_set("u_t", 3.0)
		for i in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%d.png" % [out, n]); n += 1
	get_tree().quit()
