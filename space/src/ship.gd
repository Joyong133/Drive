class_name Ship
extends Node3D
## 함선 "나래호": 조종석 + 객실 + 외부 모델. 앞 = -Z, 바닥 y=0, 좌석 머리 (0,1.25,0)
const SEAT := Vector3(0, 1.22, .02)
const THR := Vector3(-.47, .74, -.34)
const STK := Vector3(.45, .74, -.34)
var mats: Array = []
var body_mat: ShaderMaterial
var hull_mat: ShaderMaterial
var decal_mat: ShaderMaterial
var inner: Node3D
var throttle_node: Node3D
var stick_node: Node3D
var throttle := 0.0                # -0.2..1
var stick := Vector3.ZERO          # pitch, yaw, roll (-1..1)
var buttons: Array = []            # {node,pos,id,label,t,mesh}
var dash: VRPanel
var orrery: Node3D
var _orb: Array = []
var lamp_on := false
var toys: Array = []
var gear: Node3D
var flames: Array = []
var boost := 0.0
var zero_g := true
var shelf: Node3D
var ext: Node3D
const PAINT := [Color(.93, .94, .97), Color(.95, .5, .15), Color(.12, .14, .2), Color(.85, .2, .25), Color(.2, .6, .9), Color(.95, .8, .3)]

func _ready() -> void:
	body_mat = U.shader_mat("res://shaders/lit.gdshader")
	var em := StandardMaterial3D.new(); em.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; em.vertex_color_use_as_albedo = true; em.vertex_color_is_srgb = true; em.cull_mode = BaseMaterial3D.CULL_DISABLED
	mats = [body_mat, em, U.shader_mat("res://shaders/glass.gdshader", 8)]
	hull_mat = hull(); decal_mat = decal(); _build(); rebuild(); _controls(); _toys(); lights(1.3, 1.5)

static func hull() -> ShaderMaterial:
	var m := U.shader_mat("res://shaders/hull.gdshader"); m.set_shader_parameter("hull", U.tex_arr("res://assets/tex/hull.webp")); return m
static func decal() -> ShaderMaterial:
	var m := U.shader_mat("res://shaders/decal.gdshader", 1); m.set_shader_parameter("tex", U.tex2(("res://assets/tex/decals.webp"))); return m

func _part(p: Node3D, nm: String, mat: Material, shadow := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF) -> MeshInstance3D:
	var mi := U.inst(p, load("res://assets/mesh/%s.res" % nm), mat); mi.cast_shadow = shadow; return mi

func _build() -> void:
	## 모델은 tools/build_ship.py 가 만들고 조명을 구워 둔 것
	ext = Node3D.new(); add_child(ext); inner = Node3D.new(); add_child(inner)
	_part(ext, "ship_ext", hull_mat); _part(ext, "ship_ext_d", decal_mat); _part(ext, "ship_shadow", hull_mat, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	_part(inner, "ship_int", hull_mat); _part(inner, "ship_int_c", hull_mat); _part(inner, "ship_int_d", decal_mat); _part(inner, "ship_glass", mats[2])
	var pt := func(n: String, p: Vector3, sc: float, ry: float) -> void:
		var pm := U.shader_mat("res://shaders/potted.gdshader"); pm.set_shader_parameter("tex", U.tex2("res://assets/tex/pl_%s.webp" % n)); var q := U.inst(inner, load("res://assets/mesh/%s_0.res" % n), pm, p); q.scale = Vector3.ONE * sc; q.rotation.y = ry; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pt.call("potted_plant_04", Vector3(-1.08, 0, 1.0), 1.0, .4); pt.call("anthurium_botany_01", Vector3(1.23, 1.354, 4.64), .38, 1.0)
	for s in [-1, 1]:
		var f := MB.new(); f.cone(Vector3.ZERO, Vector3(0, 0, .8), .4, .3, 20, Color(.5, .8, 1), false, Color(.15, .3, .9)); f.cone(Vector3(0, 0, .8), Vector3(0, 0, 4), .3, 0, 20, Color(.15, .3, .9), false, Color(0, 0, 0)); var fm := StandardMaterial3D.new(); fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; fm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; fm.vertex_color_use_as_albedo = true; fm.cull_mode = BaseMaterial3D.CULL_DISABLED; flames.append(U.inst(ext, f.build(), fm, Vector3(s * 2.05, .72, 6.0)))
	gear = Node3D.new(); ext.add_child(gear); _part(gear, "ship_gear", hull_mat)

func rebuild() -> void:
	hull_mat.set_shader_parameter("accent", PAINT[1 + int(G.d.paint) % (PAINT.size() - 1)])

func lights(cabin: float, cockpit: float) -> void:
	for m in [hull_mat, decal_mat, body_mat]: m.set_shader_parameter("lamp", cabin); m.set_shader_parameter("lampc", cockpit)

func _controls() -> void:
	throttle_node = Node3D.new(); add_child(throttle_node); _prop(throttle_node, "throttle"); stick_node = Node3D.new(); add_child(stick_node); stick_node.position = STK - Vector3(0, .08, 0); _prop(stick_node, "stick")
	# 물리 버튼: 손끝으로 누르거나 레이저+트리거
	var defs := [["auto", "자동항법", Color(.3, .8, 1)], ["action", "실행", Color(1, .7, .2)], ["jump", "점프", Color(.7, .45, 1)], ["menu", "메뉴", Color(.4, 1, .6)], ["scan", "스캔", Color(.3, .9, .9)], ["lamp", "전조등", Color(1, .95, .7)], ["music", "음악", Color(1, .5, .75)], ["stand", "일어서기", Color(.8, .85, .9)]]
	for i in defs.size():
		var side := -1 if i < 4 else 1; var k := i % 4; var b := Basis(Vector3.UP, -side * .45) * Basis(Vector3.RIGHT, .55); var p := Vector3(side * .74, .826, -.78) + b * Vector3((k % 2 - .5) * .2, 0, (k / 2 - .5) * .15); _button(defs[i][0], defs[i][1], defs[i][2], Transform3D(b, p), .055)
	_button("exit", "하선", Color(.3, 1, .5), Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(.98, 1.2, 5.2)), .09); _button("coffee", "커피", Color(.9, .6, .3), Transform3D(Basis(Vector3(0, 0, 1), PI / 2), Vector3(.95, 1.17, 4.68)), .03); _button("sit", "조종석 앉기", Color(.3, .8, 1), Transform3D(Basis(Vector3.RIGHT, PI / 2) * Basis(Vector3(0, 1, 0), PI), Vector3(.45, 1.35, .69)), .07)
	dash = VRPanel.make(Vector2i(900, 300), Vector2(.93, .31)); add_child(dash); dash.clickable = false; dash.transform = Transform3D(Basis(Vector3.RIGHT, -.95), Vector3(0, .795, -.772)); dash.quad.material_override.render_priority = 9
	orrery = Node3D.new(); orrery.position = Vector3(0, 1.02, -1.02); add_child(orrery); shelf = Node3D.new(); add_child(shelf)

func _prop(p: Node3D, nm: String) -> void:
	_part(p, nm, body_mat); if ResourceLoader.exists("res://assets/mesh/%s_e.res" % nm): _part(p, nm + "_e", mats[1])

func _button(id: String, text: String, c: Color, t: Transform3D, r: float) -> void:
	var n := Node3D.new(); n.transform = t; add_child(n); _part(n, "btn_ring", body_mat).scale = Vector3(r, r * .6, r)
	var cm := U.shader_mat("res://shaders/btn.gdshader"); cm.set_shader_parameter("color", c); var cap := Node3D.new(); n.add_child(cap); _part(cap, "btn_cap", cm).scale = Vector3(r, r * .55, r)
	var l := U.label(n, text, .021 if r < .08 else .05, Vector3(0, .009, r * 1.22 if r >= .05 else .05), Color(.85, .95, 1)); l.rotation.x = -PI / 2; l.render_priority = 9; buttons.append({"node": n, "id": id, "r": r, "t": 0.0, "mesh": cap, "mat": cm})

func _toys() -> void:
	## 객실 무중력 장난감. 잡아서 던질 수 있다
	for i in 7:
		var n := Node3D.new(); add_child(n); var r := .13 if i == 6 else .085
		if i == 5: # 월석
			var rm := U.shader_mat("res://shaders/lit.gdshader"); rm.set_shader_parameter("tint", Color(.42, .41, .40)); rm.set_shader_parameter("rough", .95); var q := _part(n, "rock_3_0", rm); q.scale = Vector3.ONE * .075; q.position.y = -.05
		else: _prop(n, "toy_%d" % i)
		n.position = Vector3((-1.0 if i % 2 else 1.0) * randf_range(.45, .75), randf_range(1.0, 1.7), randf_range(1.6, 3.6)); n.rotation = Vector3(randf_range(-.4, .4), randf() * TAU, randf_range(-.4, .4)); toys.append({"node": n, "v": Vector3(randf(), randf(), randf()) * .06 - Vector3.ONE * .03, "w": Vector3(randf(), randf(), randf()) * .6 - Vector3.ONE * .3, "r": r, "held": false, "cat": i == 6})

func show_inside(on: bool) -> void:
	inner.visible = on; dash.visible = on; orrery.visible = on; shelf.visible = on; throttle_node.visible = on; stick_node.visible = on
	for t in toys: t.node.visible = on
	for b in buttons: b.node.visible = on

func tick_toys(dt: float, acc: Vector3, g: float) -> void:
	for t in toys:
		if t.held: continue
		var n: Node3D = t.node; t.v += (acc + Vector3(0, -g, 0)) * dt; var p := n.position + (t.v as Vector3) * dt; var lo := Vector3(-1.2 + t.r, .03 + t.r, .72 + t.r); var hi := Vector3(1.2 - t.r, 2.1 - t.r, 5.18 - t.r)
		if p.x > .75 and p.z > 3.05 and p.y < .97 + t.r: p.y = .97 + t.r; t.v.y = absf(t.v.y) * .4; t.v *= .97
		for i in 3:
			if p[i] < lo[i]: p[i] = lo[i]; _hit(t, i); 
			elif p[i] > hi[i]: p[i] = hi[i]; _hit(t, i)
		n.position = p
		if (t.w as Vector3).length() > .001: n.rotate((t.w as Vector3).normalized(), (t.w as Vector3).length() * dt)
		if g > .1 and p.y <= lo.y + .01: t.v *= pow(.05, dt); t.w *= pow(.03, dt)

func _hit(t: Dictionary, i: int) -> void:
	if absf(t.v[i]) > .5: Sfx.play("meow" if t.cat else "bounce", -10)
	t.v[i] = -t.v[i] * .55; t.w = (t.w + Vector3(randf() - .5, randf() - .5, randf() - .5) * absf(t.v[i]) * 3.0) * .9

func set_orrery(bodies: Array[Body], cur: Body) -> void:
	for c in orrery.get_children(): c.queue_free()
	_orb.clear(); if bodies.is_empty(): return
	var hm := U.shader_mat("res://shaders/holo.gdshader", 9); var mx := 0.0; for b in bodies: if b.parent and b.parent.is_star(): mx = maxf(mx, b.a)
	var sm := MB.new(); sm.sphere(Vector3.ZERO, Vector3.ONE * .016, Color.WHITE, 6); var mesh := sm.build(); var st := U.shader_mat("res://shaders/holo.gdshader", 9); st.set_shader_parameter("color", Color(1, .8, .4, 1)); U.inst(orrery, mesh, st); var i := 0
	for b in bodies:
		if b.parent == null or not b.parent.is_star(): continue
		var r := .035 + .16 * pow(b.a / mx, .45); var rm := MB.new(); rm.torus(Vector3.ZERO, Basis(Vector3.RIGHT, PI / 2), r, .0006, 40, 3, Color.WHITE); var a := U.inst(orrery, rm.build(), hm); a.rotation.x = b.inc
		var pm := U.shader_mat("res://shaders/holo.gdshader", 10); pm.set_shader_parameter("color", Color(1, .5, .2, 1) if b == cur else Color(b.atm_col.r, b.atm_col.g, b.atm_col.b, 1) if b.atm > .1 else Color(.7, .75, .8, 1)); var o := U.inst(orrery, mesh, pm); o.scale = Vector3.ONE * (.7 if b.is_gas() else .4) * (1.5 if b == cur else 1.0); _orb.append([o, b, r]); i += 1

func update_orrery(fr: Basis) -> void:
	orrery.basis = Basis(Vector3.RIGHT, .35); if _orb.is_empty(): return
	for o in _orb: var b: Body = o[1]; var d := Vector3(b.x - b.parent.x, 0, b.z - b.parent.z).normalized(); o[0].position = d * o[2]

func set_shelf() -> void:
	for c in shelf.get_children(): c.queue_free()
	var i := 0
	for k in G.d.cargo:
		if int(G.d.cargo[k]) <= 0 or i >= 6: continue
		var at := Vector3(1.24, 1.37, 3.6 + i * .19); i += 1
		if Gen.BIO.has(k): # 채취물은 실물 그대로 진열
			var me: Mesh = Forage.mesh(k); var bb: AABB = me.get_aabb(); var m: ShaderMaterial = Forage.mats(null, k, 0)[0]; m.set_shader_parameter("inn", 1.0); var s := minf(.15 / bb.get_longest_axis_size(), 1.0); var q := U.inst(shelf, me, m, at - Vector3(0, .012 + bb.position.y * s, 0)); q.scale = Vector3.ONE * s; q.rotation.y = 1.2
		else: var n := U.inst(shelf, Flora.ore_mesh(k, hash(k)), Flora.mat(), at); n.scale = Vector3.ONE * .09

func update_controls(dt: float, thrust: float) -> void:
	throttle_node.position = THR + Vector3(0, 0, .12 - throttle * .24); stick_node.basis = Basis.from_euler(Vector3(stick.x * .35, -stick.y * .4, -stick.z * .35))
	for f in flames.size(): var s := .15 + thrust * (.9 + randf() * .15) + boost * .6; flames[f].scale = Vector3(.8 + thrust * .25, .8 + thrust * .25, maxf(s, .01)); flames[f].visible = thrust > .01
	for b in buttons: b.t = maxf(b.t - dt * 5.0, 0); b.mesh.position.y = -.008 * b.t; b.mat.set_shader_parameter("press", b.t)
